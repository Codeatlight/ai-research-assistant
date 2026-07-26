from fastapi import APIRouter
from typing import List
from pydantic import BaseModel
from app.services.llm_service import llm_service
from app.core.db import papers_db

router = APIRouter()

@router.get("/generate_all")
async def generate_literature_review_all():
    """
    Generate a comprehensive literature review from all uploaded papers in the database.
    """
    if not papers_db:
        return {"review": "No papers uploaded yet. Please upload papers to generate a literature review."}
        
    texts = [paper["text"][:10000] for paper in papers_db.values()]
    
    review = await llm_service.generate_literature_review(texts)
    
    return {"review": review}
