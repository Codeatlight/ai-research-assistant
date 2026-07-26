import os
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from typing import List, Dict, Any
from fastapi import HTTPException

class LLMService:
    def __init__(self):
        self.llm = ChatGroq(
            model_name="llama-3.1-8b-instant",
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0.2,
            max_retries=5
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
            return response.content
        except Exception as e:
            print(f"Error generating summary: {e}")
            raise HTTPException(status_code=429, detail="API Quota Reached: The AI provider's rate limit was exceeded. Please wait a moment and try again, or consider upgrading your API key.")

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
            return response.content
        except Exception as e:
            print(f"Error answering question: {e}")
            raise HTTPException(status_code=429, detail="API Quota Reached: I apologize, but I am currently experiencing high traffic and hit an API limit. Please wait a moment and try asking again.")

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
            for line in response.content.split("\n"):
                line = line.strip()
                if re.match(r'^[-*]\s|^\d+[\.)]\s', line):
                    cleaned = re.sub(r'^[-*]\s|^\d+[\.)]\s', '', line).strip()
                    if cleaned:
                        gaps.append(cleaned)
            
            if not gaps:
                gaps = [line.strip() for line in response.content.split("\n") if len(line.strip()) > 10 and not line.strip().endswith(":")]
                
            return gaps
        except Exception as e:
            print(f"Error extracting gaps: {e}")
            raise HTTPException(status_code=429, detail="API Limit Reached: Could not extract gaps. Please try again in a minute.")
        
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
            return response.content
        except Exception as e:
            print(f"Error generating literature review: {e}")
            raise HTTPException(status_code=429, detail="API Quota Reached: There was an issue generating the literature review, most likely due to an API quota limit. Please try again in a minute.")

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
            import json
            # Attempt to clean up markdown if present
            cleaned = response.content.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            return json.loads(cleaned.strip())
        except Exception as e:
            print(f"Error extracting methodology: {e}")
            raise HTTPException(status_code=429, detail="API Limit Reached: Could not extract methodology.")

    async def generate_citations(self, metadata: dict) -> dict:
        prompt_str = """Based on the following metadata and text from the first page of a research paper, generate accurate citations in IEEE, APA, MLA, Chicago, and BibTeX formats.
Title: {title}
Authors: {authors}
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
                "context": metadata.get("context", ""),
                "arxiv_url": metadata.get("arxiv_url", "")
            })
            import json
            import re
            
            cleaned = response.content.strip()
            json_match = re.search(r'\{.*\}', cleaned, re.DOTALL)
            if json_match:
                cleaned = json_match.group(0)
                
            return json.loads(cleaned.strip())
        except Exception as e:
            print(f"Error generating citations: {e}")
            print(f"Raw response: {response.content if 'response' in locals() else 'None'}")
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
            import json
            cleaned = response.content.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            return json.loads(cleaned.strip())
        except Exception as e:
            print(f"Error generating recommendations: {e}")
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
            import json
            cleaned = response.content.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            return json.loads(cleaned.strip())
        except Exception as e:
            print(f"Error generating related datasets: {e}")
            return []

llm_service = LLMService()
