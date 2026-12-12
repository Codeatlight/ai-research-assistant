from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import uuid
from app.services.extraction_service import extraction_service
from app.services.vector_store import vector_store
from app.core.db import papers_db

router = APIRouter()

@router.post("/upload")
async def upload_paper(
    file: Optional[UploadFile] = File(None),
    arxiv_url: Optional[str] = Form(None),
    doi: Optional[str] = Form(None)
):
    """
    Endpoint to upload a paper via PDF, arXiv URL, or DOI.
    Extracts text, metadata, sections, etc.
    """
    text = ""
    pdf_info = {}
    if file:
        file_bytes = await file.read()
        text = extraction_service.extract_from_pdf(file_bytes)
        pdf_info = extraction_service.pdf_metadata(file_bytes)
    elif arxiv_url:
        if not extraction_service.arxiv_id(arxiv_url):
            raise HTTPException(status_code=400, detail="That doesn't look like an arXiv link, for example https://arxiv.org/abs/1706.03762")
        text = extraction_service.fetch_arxiv_text(arxiv_url)
    else:
        raise HTTPException(status_code=400, detail="Must provide file or arxiv_url")

    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from the provided source")

    # Title and authors, best source first: arXiv's own record, the PDF's stored details,
    # the model reading the first page, and finally a guess from the first lines.
    paper_id = str(uuid.uuid4())
    metadata = extraction_service.arxiv_metadata(arxiv_url) if arxiv_url else {}
    if not metadata.get("title"):
        metadata = pdf_info if pdf_info.get("title") else {}
    if not metadata.get("title"):
        from app.services.llm_service import llm_service
        metadata = await llm_service.extract_title_authors(text)
    if not metadata.get("title"):
        metadata = extraction_service.get_metadata(text)
    metadata.setdefault("authors", "")
    if not metadata["authors"]:
        metadata["authors"] = "Unknown Authors"

    # Store in mock DB
    papers_db[paper_id] = {
        "id": paper_id,
        "title": metadata.get("title", "Unknown Title"),
        "authors": metadata.get("authors", "Unknown Authors"),
        "year": metadata.get("year", ""),
        "text": text,
        "arxiv_url": arxiv_url or ""
    }
    
    # Chunk and store in vector DB for chat
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        is_separator_regex=False,
    )
    chunks = text_splitter.split_text(text)
    metadatas = [{"paper_id": paper_id} for _ in chunks]
    vector_store.add_documents(collection_name="papers", texts=chunks, metadatas=metadatas)
    
    return {"message": "Upload successful", "paper_id": paper_id, "metadata": metadata}

@router.get("/{paper_id}/metadata")
async def get_metadata(paper_id: str):
    """
    Retrieve extracted metadata for a given paper.
    """
    if paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
    paper = papers_db[paper_id]
    
    preview = paper["text"][:2500]
    if len(paper["text"]) > 2500:
        preview = preview.rsplit(' ', 1)[0] + "..."
        
    return {"paper_id": paper_id, "title": paper["title"], "authors": paper["authors"], "text_preview": preview}

@router.get("/{paper_id}/gaps")
async def get_gaps(paper_id: str):
    if paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
    paper = papers_db[paper_id]
    
    if "gaps" in paper:
        return {"gaps": paper["gaps"]}
        
    from app.services.llm_service import llm_service
    gaps = await llm_service.extract_gaps(paper["text"][:10000])
    
    # Cache only if it's not the rate limit fallback
    if gaps and not gaps[0].startswith("API Limit"):
        paper["gaps"] = gaps
        papers_db[paper_id] = paper
        
    return {"gaps": gaps}

@router.get("/{paper_id}/datasets")
async def get_datasets(paper_id: str):
    if paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
    paper = papers_db[paper_id]
    
    if "datasets_cache" in paper:
        return paper["datasets_cache"]
        
    from app.services.llm_service import llm_service
    # Simple extraction via prompt
    prompt = f"Extract a bulleted list of any datasets used, mentioned, or evaluated on in the following text. If none, say 'No specific datasets mentioned.'\n\nText: {paper['text'][:10000]}"
    from app.services.llm_service import PromptTemplate
    from app.services.llm_service import provider_error
    import groq
    chain = PromptTemplate.from_template("{prompt}") | llm_service.llm
    try:
        response = await chain.ainvoke({"prompt": prompt})
    except groq.APIError as e:
        raise provider_error(e, "find the datasets")
    
    import re
    datasets = []
    for line in response.content.split("\n"):
        line = line.strip()
        if re.match(r'^[-*]\s|^\d+[\.)]\s', line):
            cleaned = re.sub(r'^[-*]\s|^\d+[\.)]\s', '', line).strip()
            if cleaned:
                datasets.append(cleaned)
    
    if not datasets:
        # Fallback to lines that are just text if it didn't format as a list
        datasets = [line.strip() for line in response.content.split("\n") if len(line.strip()) > 3 and not line.strip().endswith(":")]
        
    if not datasets or (len(datasets) == 1 and "no" in datasets[0].lower()):
        datasets = []
        
    related = await llm_service.recommend_datasets(paper["text"][:10000])
    
    result = {"datasets": datasets, "related_datasets": related}
    paper["datasets_cache"] = result
    papers_db[paper_id] = paper
    
    return result

@router.get("/{paper_id}/methodology")
async def get_methodology(paper_id: str):
    if paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
    paper = papers_db[paper_id]
    
    if "methodology" in paper:
        return {"steps": paper["methodology"]}
        
    from app.services.llm_service import llm_service
    steps = await llm_service.extract_methodology(paper["text"][:10000])
    
    # If it's not the generic fallback, cache it
    if len(steps) != 3 or steps[0].get("label") != "Data Processing":
        paper["methodology"] = steps
        papers_db[paper_id] = paper
        
    return {"steps": steps}

@router.get("/{paper_id}/citations")
async def get_citations(paper_id: str):
    if paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
    paper = papers_db[paper_id]
    
    if "citations" in paper:
        return paper["citations"]
        
    from app.services.llm_service import llm_service
    metadata = {
        "title": paper.get("title", ""), 
        "authors": paper.get("authors", ""),
        "year": paper.get("year", ""),
        "context": paper.get("text", "")[:3000],
        "arxiv_url": paper.get("arxiv_url", "")
    }
    citations = await llm_service.generate_citations(metadata)
    
    if citations.get("ieee") != "Error":
        paper["citations"] = citations
        papers_db[paper_id] = paper
        
    return citations

@router.get("/{paper_id}/recommendations")
async def get_recommendations(paper_id: str):
    if paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
    paper = papers_db[paper_id]
    
    if "recommendations" in paper:
        return paper["recommendations"]
        
    from app.services.llm_service import llm_service
    recommendations = await llm_service.generate_recommendations(paper["text"][:10000])
    
    paper["recommendations"] = recommendations
    papers_db[paper_id] = paper
    
    return recommendations
