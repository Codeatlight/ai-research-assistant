from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    # Groq retires models from time to time (llama-3.1-8b-instant was shut down on
    # 16 August 2026), so the model is a setting rather than hard-coded.
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    CHROMA_PERSIST_DIRECTORY: str = os.getenv(
    "CHROMA_PERSIST_DIRECTORY",
    "./chroma_db")
    FRONTEND_URL: str = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173")

settings = Settings()
