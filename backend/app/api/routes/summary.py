from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.llm_service import llm_service
from app.core.db import papers_db

router = APIRouter()

class SummaryRequest(BaseModel):
    paper_id: str
    summary_type: str # executive, technical, expert

class SummaryResponse(BaseModel):
    summary: str

@router.post("/generate", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """
    Generate multiple types of summaries based on the uploaded paper.
    """
    if request.paper_id not in papers_db:
        raise HTTPException(status_code=404, detail="Paper not found")
        
    paper = papers_db[request.paper_id]
    text = paper["text"]
    
    summary_key = f"summary_{request.summary_type}"
    if summary_key in paper:
        return {"summary": paper[summary_key]}
    
    # We might want to truncate text if it's too long, but let's assume Gemini handles large context
    # Usually we chunk it, but for a simple summary, we'll send the first 10k chars for now to save tokens
    summary = await llm_service.generate_summary(text[:10000], request.summary_type)
    
    paper[summary_key] = summary
    papers_db[request.paper_id] = paper
        
    return {"summary": summary}
