import io
import logging
import re
import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional

import pdfplumber
import requests

logger = logging.getLogger(__name__)

ARXIV_ID = re.compile(r"(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})(v\d+)?", re.IGNORECASE)
ATOM = {"atom": "http://www.w3.org/2005/Atom"}
# Lines at the top of a PDF that are clearly not the title
NOT_A_TITLE = re.compile(r"permission|copyright|licen[cs]e|arxiv|preprint|proceedings|journal|conference|vol\.|doi|http|@|\d{4}\s*$", re.IGNORECASE)


class ExtractionService:
    def extract_from_pdf(self, file_bytes: bytes) -> str:
        text = ""
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text(x_tolerance=2, y_tolerance=3)
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning("Error extracting PDF text: %r", e)
        return text

    def pdf_metadata(self, file_bytes: bytes) -> Dict[str, str]:
        """Title and author stored in the PDF file itself, when they look real."""
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                info = pdf.metadata or {}
        except Exception:
            return {}
        title = str(info.get("Title") or "").strip()
        authors = str(info.get("Author") or "").strip()
        # Word and LaTeX often store placeholders such as "Microsoft Word - draft3.docx"
        if len(title.split()) < 3 or re.search(r"\.(docx?|tex|pdf)$|^microsoft word|^untitled", title, re.IGNORECASE):
            title = ""
        return {"title": title, "authors": authors if title else ""}

    @staticmethod
    def arxiv_id(url: str) -> Optional[str]:
        match = ARXIV_ID.search(url.split("arxiv.org/")[-1])
        return match.group(1) if match else None

    def fetch_arxiv_text(self, url: str) -> str:
        paper_id = self.arxiv_id(url)
        if not paper_id:
            return ""
        response = requests.get(f"https://arxiv.org/pdf/{paper_id}", timeout=60)
        if response.status_code == 200:
            return self.extract_from_pdf(response.content)
        return ""

    def arxiv_metadata(self, url: str) -> Dict[str, str]:
        """Exact title, authors and year from arXiv's own records."""
        paper_id = self.arxiv_id(url)
        if not paper_id:
            return {}
        try:
            response = requests.get("https://export.arxiv.org/api/query",
                                    params={"id_list": paper_id}, timeout=30)
            response.raise_for_status()
            entry = ET.fromstring(response.content).find("atom:entry", ATOM)
            if entry is None or entry.find("atom:title", ATOM) is None:
                return {}
            title = " ".join(entry.findtext("atom:title", "", ATOM).split())
            authors = ", ".join(a.findtext("atom:name", "", ATOM).strip()
                                for a in entry.findall("atom:author", ATOM))
            year = entry.findtext("atom:published", "", ATOM)[:4]
            return {"title": title, "authors": authors, "year": year, "arxiv_id": paper_id}
        except (requests.RequestException, ET.ParseError) as e:
            logger.warning("arXiv metadata lookup failed for %s: %r", paper_id, e)
            return {}

    def get_metadata(self, text: str) -> Dict[str, Any]:
        """Last-resort guess: the first substantial line that isn't a notice or header."""
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        title_index = next((i for i, line in enumerate(lines[:15])
                            if len(line.split()) >= 3 and not NOT_A_TITLE.search(line)), 0)
        title = lines[title_index] if lines else "Unknown Title"
        authors = lines[title_index + 1] if len(lines) > title_index + 1 else "Unknown Authors"
        return {"title": title, "authors": authors}


extraction_service = ExtractionService()
