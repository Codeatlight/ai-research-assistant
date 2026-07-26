from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.llm_service import llm_service
from app.services.vector_store import vector_store
from app.core.db import papers_db

router = APIRouter()

class ChatRequest(BaseModel):
    paper_id: str
    message: str

class ChatResponse(BaseModel):
    response: str

@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """
    Ask a question against the uploaded paper using Vector DB RAG.
    """
    if request.paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
        
    paper = papers_db[request.paper_id]
    
    try:
        relevant_chunks = vector_store.search(
            collection_name="papers", 
            query=request.message, 
            top_k=4, 
            filter={"paper_id": request.paper_id}
        )
        text_context = "\n\n---\n\n".join(relevant_chunks)
        if not text_context.strip():
            # Fallback if chunks are empty
            text_context = paper.get("text", "")[:8000]
    except Exception as e:
        print(f"Vector search failed: {e}")
        text_context = paper.get("text", "")[:8000]
    
    response = await llm_service.answer_question(text_context, request.message)
    
    return {"response": response}
