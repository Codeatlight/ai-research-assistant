from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import paper, summary, chat, literature, analysis
from app.core.config import settings


app = FastAPI(title="AI Research Assistant API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL], # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(paper.router, prefix="/api/paper", tags=["Paper"])
app.include_router(summary.router, prefix="/api/summary", tags=["Summary"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(literature.router, prefix="/api/literature", tags=["Literature"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["Analysis"])

@app.get("/")
def read_root():
    return {"message": "Welcome to AI Research Assistant API"}
