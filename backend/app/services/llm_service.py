import json
import logging
import os
import re

import groq
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from typing import List, Dict, Any
from fastapi import HTTPException

logger = logging.getLogger(__name__)


def provider_error(error: Exception, task: str) -> HTTPException:
    """Turn a failed model call into an error that says what actually went wrong.

    Every failure used to be reported as "API Quota Reached", which hid the real
    cause when Groq retired the model this app used."""
    logger.error("Groq call failed while trying to %s: %r", task, error)
    if isinstance(error, groq.RateLimitError):
        return HTTPException(status_code=429, detail=f"The AI provider's rate limit was reached while trying to {task}. Please wait a minute and try again.")
    if isinstance(error, groq.AuthenticationError):
        return HTTPException(status_code=503, detail="The AI provider rejected this server's API key, so AI features are unavailable right now.")
    if isinstance(error, (groq.NotFoundError, groq.BadRequestError)) and "model" in str(error).lower():
        return HTTPException(status_code=503, detail=f"The AI model ({settings.GROQ_MODEL}) is unavailable right now, so this server couldn't {task}.")
    if isinstance(error, (groq.APIConnectionError, groq.APITimeoutError)):
        return HTTPException(status_code=503, detail=f"The AI provider couldn't be reached while trying to {task}. Please try again.")
    return HTTPException(status_code=502, detail=f"Something went wrong while trying to {task}. Please try again.")


def plain(text: str) -> str:
    """The interface shows plain text, so drop Markdown bold markers and heading hashes."""
    text = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: m.group(1) or m.group(2), text)
    return re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)


def parse_json(text: str, opening: str = "{"):
    """Read the first JSON object or array in a model reply, ignoring ``` fences or extra words."""
    closing = "}" if opening == "{" else "]"
    match = re.search(re.escape(opening) + r".*" + re.escape(closing), text, re.DOTALL)
    return json.loads(match.group(0) if match else text.strip())


class LLMService:
    def __init__(self):
        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY,
            temperature=0.2,
            max_retries=3,
            reasoning_effort="low",  # gpt-oss thinks before answering; low keeps replies fast
        )
    
    async def generate_summary(self, text: str, summary_type: str) -> str:
        prompt_templates = {
            "executive": "Provide a concise 5-6 line executive summary of the following research paper:\n\n{text}",
            "technical": "Provide a detailed technical summary focusing on the Dataset, Architecture, Algorithm, Training, and Evaluation of this paper:\n\n{text}",
            "expert": "Provide an expert-level summary focusing exclusively on the contributions, novelty, and theoretical implications of this paper:\n\n{text}"
        }
        prompt_str = prompt_templates.get(summary_type, prompt_templates["executive"])
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        
        try:
            response = await chain.ainvoke({"text": text})
            return plain(response.content)
        except groq.APIError as e:
            raise provider_error(e, "generate the summary")

    async def answer_question(self, context: str, question: str) -> str:
        prompt_str = """You are an AI Research Assistant. Use the following context from a research paper to answer the question. If the answer is not in the context, say so. Do not use outside information.

Context:
{context}

Question:
{question}

Answer:"""
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        
        try:
            response = await chain.ainvoke({"context": context, "question": question})
            return plain(response.content)
        except groq.APIError as e:
            raise provider_error(e, "answer the question")

    async def extract_gaps(self, text: str) -> List[str]:
        prompt_str = """Identify 3-5 research gaps, limitations, underexplored areas, or future opportunities mentioned in this paper. Return them as a bulleted list.

Text:
{text}
"""
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({"text": text})
            # Robust parsing for bullets or numbers
            import re
            gaps = []
            for line in plain(response.content).split("\n"):
                line = line.strip()
                if re.match(r'^[-*]\s|^\d+[\.)]\s', line):
                    cleaned = re.sub(r'^[-*]\s|^\d+[\.)]\s', '', line).strip()
                    if cleaned:
                        gaps.append(cleaned)
            
            if not gaps:
                gaps = [line.strip() for line in plain(response.content).split("\n") if len(line.strip()) > 10 and not line.strip().endswith(":")]
                
            return gaps
        except groq.APIError as e:
            raise provider_error(e, "find research gaps")
        
    async def generate_literature_review(self, texts: List[str]) -> str:
        combined_text = "\n\n---\n\n".join([f"Paper {i+1}:\n{text}" for i, text in enumerate(texts)])
        prompt_str = """Generate a comprehensive Literature Review based on the provided papers.
Include sections for: Overview of the field, Common methods, Major findings, Research trends, Challenges, and Future work.

Papers:
{combined_text}

Literature Review:"""
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({"combined_text": combined_text})
            return plain(response.content)
        except groq.APIError as e:
            raise provider_error(e, "write the literature review")

    async def extract_methodology(self, text: str) -> List[Dict[str, str]]:
        prompt_str = """Extract the key methodology steps from the following research paper text. 
Return EXACTLY a JSON list of objects, where each object has a "label" (short 2-5 word description of the step) and "description" (1 sentence detail). 
Keep it to 4-6 major steps in chronological order. Do NOT wrap the JSON in markdown code blocks like ```json. Just output the raw JSON array.

Text:
{text}
"""
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({"text": text})
        except groq.APIError as e:
            raise provider_error(e, "extract the methodology")
        try:
            return parse_json(response.content, "[")
        except (ValueError, AttributeError) as e:
            logger.warning("Methodology reply wasn't valid JSON: %r", e)
            raise HTTPException(status_code=502, detail="The model's methodology answer couldn't be read. Please try again.")

    async def generate_citations(self, metadata: dict) -> dict:
        prompt_str = """Based on the following metadata and text from the first page of a research paper, generate accurate citations in IEEE, APA, MLA, Chicago, and BibTeX formats.
Title: {title}
Authors: {authors}
Year: {year}
Source URL: {arxiv_url}
First page context:
{context}

CRITICAL EXTRACTION INSTRUCTIONS:
- Source Extraction: From the provided URL or context, extract the complete and exact author names, title, publication date, and DOI/arXiv ID from the official source. Do not use the author list from any secondary source.
- Search the text carefully for any arXiv IDs (e.g., arXiv:2607.21377), submission or publication dates (e.g., July 23, 2026), and publication statuses (e.g., "Under review by JBI").
- If the exact year or date is explicitly mentioned in the text, use it. Do NOT use "n.d." if a date is present.

FORMATTING AND HALLUCINATION PREVENTION:
- Author Names: Copy author names exactly as they appear on the official source page (arXiv.org) or without the superscript artifacts (e.g., 'Huanga' -> 'Huang'). Do not add, remove, or change any letters.
- Formatting: Once the data is verified, format the citation according to the specified style (e.g., IEEE, APA). For author names in APA and MLA, you must use the "last name, first initial" format (e.g., "Huang, Y.").
- Year: Use the year from the arXiv submission date, NOT "n.d.".
- Source: Include the arXiv ID as the publication source.
- BibTeX: Use @article with eprint and archivePrefix fields, not @misc.
- Hallucination Prevention: If you cannot find a specific piece of information, you must state "[information not found]" instead of inventing a value or using "n.d.".
- Conflict of Information: If there is a discrepancy in the author's name, use the version from the official source and flag the discrepancy by adding a note at the end of the citation.
- Verification: After generating citations, double-check every author's spelling against the source URL before outputting.

Return EXACTLY a JSON object with the keys "ieee", "apa", "mla", "chicago", and "bibtex".
CRITICAL: The value for each key MUST be a single plain text STRING of the formatted citation. Do NOT return nested JSON objects.
Example: {{"ieee": "J. Doe, 'Paper Title', 2023.", "apa": "Doe, J. (2023)..."}}
Do NOT wrap in markdown blocks.
"""
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({
                "title": metadata.get("title", ""),
                "authors": metadata.get("authors", ""),
                "year": metadata.get("year", "") or "[not given; take it from the text]",
                "context": metadata.get("context", ""),
                "arxiv_url": metadata.get("arxiv_url", "")
            })
        except groq.APIError as e:
            raise provider_error(e, "generate citations")
        try:
            return parse_json(response.content, "{")
        except (ValueError, AttributeError) as e:
            logger.warning("Citation reply wasn't valid JSON: %r", e)
            return {"ieee": "Error", "apa": "Error", "mla": "Error", "chicago": "Error", "bibtex": "Error"}

    async def generate_recommendations(self, text: str) -> dict:
        prompt_str = """Based on the following research paper, recommend other real academic papers.
Categorize them into 4 areas: "similar" (papers on the same topic), "opposing" (papers with opposing viewpoints or alternative methods), "survey" (broad review papers), and "foundational" (classic foundational work).
Return EXACTLY a JSON object with those 4 keys. Each key should contain a list of 2-3 paper recommendations (title + short 1-line reason). Do NOT wrap in markdown blocks.

Text:
{text}
"""
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({"text": text})
        except groq.APIError as e:
            raise provider_error(e, "recommend related papers")
        try:
            return parse_json(response.content, "{")
        except (ValueError, AttributeError) as e:
            logger.warning("Reply for 'recommend related papers' wasn't valid JSON: %r", e)
            return {"similar": [], "opposing": [], "survey": [], "foundational": []}

    async def recommend_datasets(self, text: str) -> List[str]:
        prompt_str = """Based on the topic of the following research paper, recommend 3-5 real-world datasets from platforms like Kaggle or Hugging Face that would be useful for related research.
Return EXACTLY a JSON array of strings, where each string is the dataset name and a short description. Do NOT wrap in markdown blocks.

Text:
{text}
"""
        prompt = PromptTemplate.from_template(prompt_str)
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({"text": text})
        except groq.APIError as e:
            raise provider_error(e, "recommend datasets")
        try:
            return parse_json(response.content, "[")
        except (ValueError, AttributeError) as e:
            logger.warning("Reply for 'recommend datasets' wasn't valid JSON: %r", e)
            return []

    async def extract_title_authors(self, first_page: str) -> Dict[str, str]:
        """Read the paper's real title and authors from its first page.

        The first lines of a PDF are often a licence notice or a journal header, not the title."""
        prompt = PromptTemplate.from_template(
            """Here is the start of a research paper. Return ONLY a JSON object with two keys:
"title" (the paper's full title) and "authors" (the author names separated by commas, without
affiliations, emails or footnote marks). Use "" for anything you can't find.

{text}"""
        )
        try:
            response = await (prompt | self.llm).ainvoke({"text": first_page[:3000]})
            data = parse_json(response.content, "{")
            return {"title": str(data.get("title", "")).strip(), "authors": str(data.get("authors", "")).strip()}
        except (groq.APIError, ValueError, AttributeError) as e:
            logger.warning("Couldn't read title and authors with the model: %r", e)
            return {"title": "", "authors": ""}

llm_service = LLMService()
