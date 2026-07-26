import pdfplumber
import io
import requests
from typing import Optional, Dict, Any

class ExtractionService:
    def __init__(self):
        pass

    def extract_from_pdf(self, file_bytes: bytes) -> str:
        text = ""
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text(x_tolerance=2, y_tolerance=3)
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting PDF: {e}")
        return text

    def fetch_arxiv_text(self, url: str) -> str:
        # Simplistic approach: if url is arxiv abstract, convert to pdf link and download
        if "abs" in url:
            url = url.replace("abs", "pdf")
        if not url.endswith(".pdf"):
            url += ".pdf"
        
        response = requests.get(url)
        if response.status_code == 200:
            return self.extract_from_pdf(response.content)
        return ""

    def get_metadata(self, text: str) -> Dict[str, Any]:
        # A real implementation would use LLM or specific regex to pull title/authors
        # For now, we return a mock or first few lines
        lines = text.split("\n")
        title = lines[0] if len(lines) > 0 else "Unknown Title"
        authors = lines[1] if len(lines) > 1 else "Unknown Authors"
        return {
            "title": title,
            "authors": authors
        }

extraction_service = ExtractionService()
