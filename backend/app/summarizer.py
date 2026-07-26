"""Summarization logic for the academic paper summarizer backend."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, Iterable, List, Sequence

import textstat
import yake
from transformers import pipeline

from .utils import chunk_sentences, split_into_sentences


@dataclass(frozen=True)
class SummaryLevel:
    key: str
    label: str
    description: str
    max_tokens: int
    min_tokens: int


LEVELS: Sequence[SummaryLevel] = (
    SummaryLevel(
        key="basic",
        label="Basic",
        description="Conversational overview with key ideas and simple phrasing.",
        max_tokens=142,  # Use full BART capacity
        min_tokens=100,
    ),
    SummaryLevel(
        key="intermediate",
        label="Intermediate",
        description="Balanced detail focused on methodology and major findings.",
        max_tokens=142,
        min_tokens=100,
    ),
    SummaryLevel(
        key="expert",
        label="Expert",
        description="High-level abstract emphasizing implications and novelty.",
        max_tokens=142,
        min_tokens=100,
    ),
)


def summarize_levels(text: str) -> Dict[str, Dict[str, object]]:
    """Generate summaries for each comprehension level."""

    cleaned_text = strip_citations(text)
    keywords = extract_meaningful_keywords(cleaned_text)
    
    summaries = {}
    for level in LEVELS:
        summary_text = summarize_text(cleaned_text, level)
        sentences = split_into_sentences(summary_text)
        metrics = build_metrics(summary_text)
        
        payload = {
            "title": level.label,
            "description": level.description,
            "summary": summary_text,
            "sentences": sentences,
            "metrics": metrics,
        }
        
        # Add mode-specific features
        if level.key == "basic":
            payload["key_terms"] = build_basic_glossary(keywords, cleaned_text)
            payload["takeaways"] = extract_basic_takeaways(cleaned_text, summary_text)
        elif level.key == "intermediate":
            payload["highlights"] = extract_methodology_findings(cleaned_text, summary_text)
            payload["key_metrics"] = extract_metrics(cleaned_text)
        else:
            payload["implications"] = extract_implications(cleaned_text, summary_text)
            payload["novelty"] = extract_novelty_points(cleaned_text)

        summaries[level.key] = payload

    return summaries


def summarize_text(text: str, level: SummaryLevel) -> str:
    """Generate a comprehensive summary using multi-pass strategy for longer outputs."""

    summarizer = get_model()
    sentences = split_into_sentences(text)
    
    # For very short documents, summarize directly
    if len(sentences) < 20:
        return strip_citations(
            run_model_summary(
                summarizer=summarizer,
                text=text,
                max_tokens=level.max_tokens,
                min_tokens=level.min_tokens,
            )
        )
    
    # Strategy: Create multiple focused summaries and combine them
    # This allows us to exceed BART's single-pass limit
    chunk_size = 50  # Sentences per chunk
    chunks = list(chunk_sentences(sentences, chunk_size=chunk_size))
    
    # Summarize each chunk with near-max length
    chunk_summaries: List[str] = []
    for chunk in chunks:
        chunk_text = " ".join(chunk)
        chunk_sum = run_model_summary(
            summarizer=summarizer,
            text=chunk_text,
            max_tokens=140,  # Near max for each chunk
            min_tokens=80,
        )
        if chunk_sum.strip() and len(chunk_sum.strip()) > 30:
            chunk_summaries.append(chunk_sum)
    
    if not chunk_summaries:
        # Fallback: summarize entire text
        return strip_citations(
            run_model_summary(
                summarizer=summarizer,
                text=text[:2000],  # First 2000 chars if chunking fails
                max_tokens=level.max_tokens,
                min_tokens=level.min_tokens,
            )
        )
    
    # Combine chunk summaries
    combined = " ".join(chunk_summaries)
    
    # If we have multiple chunks, create a final refined summary
    if len(chunk_summaries) > 1:
        # Final pass: create cohesive summary from combined chunks
        final_summary = run_model_summary(
            summarizer=summarizer,
            text=combined,
            max_tokens=level.max_tokens,
            min_tokens=level.min_tokens,
        )
        return strip_citations(final_summary)
    else:
        return strip_citations(combined)


@lru_cache(maxsize=1)
def get_model():
    """Load the summarization pipeline once per process."""

    return pipeline(
        "summarization",
        model="facebook/bart-large-cnn",
        device=-1,
    )


def run_model_summary(
    summarizer, text: str, max_tokens: int, min_tokens: int
) -> str:
    """Run the model with proper token limits."""
    max_length = min(max_tokens, 142)
    min_length = max(40, min(min_tokens, max_length - 30))
    
    try:
        # Truncate input if too long (BART max input is 1024 tokens)
        words = text.split()
        if len(words) > 700:
            text = " ".join(words[:700])
        
        response = summarizer(
            text,
            max_length=max_length,
            min_length=min_length,
            do_sample=False,
            truncation=True,
        )
        result = response[0]["summary_text"].strip()
        
        if len(result) < 30:
            return text[:300]  # Fallback
        return result
    except Exception:
        return text[:300] if len(text) > 300 else text


def extract_meaningful_keywords(text: str, max_terms: int = 8) -> List[str]:
    """Extract technical keywords, filtering out author names and affiliations."""
    try:
        # Extract keywords using YAKE
        extractor = yake.KeywordExtractor(lan="en", n=3, top=max_terms * 2)
        keywords = extractor.extract_keywords(text)
        
        # Filter out common non-technical terms
        filtered = []
        skip_patterns = [
            r"university",
            r"college",
            r"department",
            r"author",
            r"et al",
            r"figure",
            r"table",
            r"page",
            r"doi",
            r"http",
            r"www\.",
        ]
        
        for term, score in keywords:
            term_lower = term.lower()
            # Skip if matches skip patterns or is too short
            if any(re.search(pattern, term_lower) for pattern in skip_patterns):
                continue
            if len(term.split()) > 4:  # Skip very long phrases
                continue
            if len(term.strip()) < 3:
                continue
            
            # Prefer technical-sounding terms (contain numbers, acronyms, or technical words)
            if re.search(r'\d+|ML|DL|AI|CNN|LSTM|RNN|SVM|KNN|AUC|ROC|PPV|NPV', term, re.IGNORECASE):
                filtered.append(term)
            elif len(filtered) < max_terms:
                filtered.append(term)
            
            if len(filtered) >= max_terms:
                break
        
        return filtered[:max_terms] if filtered else [term for term, _ in keywords[:max_terms]]
    except Exception:
        return []


def build_basic_glossary(keywords: Sequence[str], full_text: str) -> List[Dict[str, str]]:
    """Build glossary with context-aware explanations for basic mode."""
    glossary = []
    
    for term in keywords[:6]:  # Top 6 terms
        # Try to find context around the term
        explanation = extract_term_context(term, full_text)
        if not explanation:
            explanation = f"{term} is an important concept or method discussed in this research."
        
        glossary.append({
            "term": term,
            "explanation": explanation,
        })
    
    return glossary


def extract_term_context(term: str, text: str) -> str:
    """Extract a sentence or phrase that explains the term."""
    # Find sentences containing the term
    sentences = split_into_sentences(text)
    for sentence in sentences:
        if term.lower() in sentence.lower():
            # Clean up the sentence
            cleaned = strip_citations(sentence)
            if len(cleaned) > 20 and len(cleaned) < 150:
                return cleaned
    return ""


def extract_basic_takeaways(full_text: str, summary: str) -> List[str]:
    """Extract practical, simplified takeaways for basic mode."""
    takeaways = []
    
    # Look for key findings, results, conclusions
    sentences = split_into_sentences(full_text)
    
    # Find sentences with numbers (metrics, percentages, results)
    result_sentences = []
    for sent in sentences:
        if re.search(r'\d+\.?\d*%|\d+\.?\d*\s*(accuracy|precision|recall|AUC|F1)', sent, re.IGNORECASE):
            cleaned = strip_citations(sent)
            if len(cleaned) > 30 and len(cleaned) < 200:
                result_sentences.append(cleaned)
    
    # Find conclusion-like sentences
    conclusion_keywords = ["conclusion", "finding", "result", "shows", "demonstrates", "achieves", "proves"]
    conclusion_sentences = []
    for sent in sentences[-20:]:  # Check last 20 sentences (often conclusions)
        if any(kw in sent.lower() for kw in conclusion_keywords):
            cleaned = strip_citations(sent)
            if len(cleaned) > 30 and len(cleaned) < 200:
                conclusion_sentences.append(cleaned)
    
    # Combine and deduplicate
    all_takeaways = (result_sentences[:2] + conclusion_sentences[:2] + 
                     split_into_sentences(summary)[:2])
    
    seen = set()
    for takeaway in all_takeaways:
        takeaway_clean = takeaway.strip()
        if takeaway_clean and takeaway_clean not in seen and len(takeaway_clean) > 20:
            seen.add(takeaway_clean)
            takeaways.append(takeaway_clean)
            if len(takeaways) >= 5:
                break
    
    return takeaways[:5] if takeaways else split_into_sentences(summary)[:5]


def extract_methodology_findings(full_text: str, summary: str) -> List[str]:
    """Extract methodology and key findings for intermediate mode."""
    highlights = []
    
    sentences = split_into_sentences(full_text)
    
    # Find methodology sentences
    method_keywords = ["method", "approach", "model", "algorithm", "technique", "framework", "architecture"]
    method_sentences = []
    for sent in sentences:
        if any(kw in sent.lower() for kw in method_keywords):
            cleaned = strip_citations(sent)
            if len(cleaned) > 40 and len(cleaned) < 250:
                method_sentences.append(cleaned)
    
    # Find result sentences with metrics
    result_pattern = r'\d+\.?\d*%|\d+\.?\d*\s*(accuracy|precision|recall|AUC|F1-score|F1)'
    result_sentences = []
    for sent in sentences:
        if re.search(result_pattern, sent, re.IGNORECASE):
            cleaned = strip_citations(sent)
            if len(cleaned) > 40 and len(cleaned) < 250:
                result_sentences.append(cleaned)
    
    # Combine: 2 methodology + 2 findings
    highlights = (method_sentences[:2] + result_sentences[:2])
    
    # Deduplicate
    seen = set()
    unique_highlights = []
    for h in highlights:
        h_clean = h.strip()
        if h_clean and h_clean not in seen:
            seen.add(h_clean)
            unique_highlights.append(h_clean)
            if len(unique_highlights) >= 4:
                break
    
    return unique_highlights[:4] if unique_highlights else split_into_sentences(summary)[:4]


def extract_metrics(full_text: str) -> List[str]:
    """Extract numerical metrics and results."""
    metrics = []
    
    # Find percentage metrics
    percent_pattern = r'(\d+\.?\d*%[^.]*)'
    matches = re.findall(percent_pattern, full_text)
    for match in matches[:3]:
        cleaned = strip_citations(match.strip())
        if len(cleaned) > 10:
            metrics.append(cleaned)
    
    # Find accuracy/precision/recall metrics
    metric_pattern = r'(\d+\.?\d*%?\s*(?:accuracy|precision|recall|AUC|F1-score|F1)[^.]*)'
    matches = re.findall(metric_pattern, full_text, re.IGNORECASE)
    for match in matches[:3]:
        cleaned = strip_citations(match[0].strip() if isinstance(match, tuple) else match.strip())
        if len(cleaned) > 10 and cleaned not in metrics:
            metrics.append(cleaned)
    
    return metrics[:4]


def extract_implications(full_text: str, summary: str) -> List[str]:
    """Extract implications and significance for expert mode."""
    implications = []
    
    sentences = split_into_sentences(full_text)
    
    # Look for implication keywords
    impl_keywords = ["implication", "significance", "contribution", "impact", "advance", "novel", "important"]
    impl_sentences = []
    for sent in sentences:
        if any(kw in sent.lower() for kw in impl_keywords):
            cleaned = strip_citations(sent)
            if len(cleaned) > 50 and len(cleaned) < 300:
                impl_sentences.append(cleaned)
    
    # Also check conclusion section
    for sent in sentences[-30:]:
        if any(kw in sent.lower() for kw in ["conclusion", "future work", "limitation"]):
            cleaned = strip_citations(sent)
            if len(cleaned) > 50 and len(cleaned) < 300:
                impl_sentences.append(cleaned)
    
    # Deduplicate
    seen = set()
    for impl in impl_sentences[:5]:
        impl_clean = impl.strip()
        if impl_clean and impl_clean not in seen:
            seen.add(impl_clean)
            implications.append(impl_clean)
            if len(implications) >= 3:
                break
    
    return implications[:3] if implications else split_into_sentences(summary)[:3]


def extract_novelty_points(full_text: str) -> List[str]:
    """Extract novel contributions and innovations."""
    novelty = []
    
    sentences = split_into_sentences(full_text)
    
    # Look for novelty indicators
    novelty_keywords = ["novel", "new", "propose", "introduce", "first", "innovative", "original"]
    novelty_sentences = []
    for sent in sentences:
        if any(kw in sent.lower() for kw in novelty_keywords):
            cleaned = strip_citations(sent)
            if len(cleaned) > 40 and len(cleaned) < 250:
                novelty_sentences.append(cleaned)
    
    # Deduplicate
    seen = set()
    for nov in novelty_sentences[:3]:
        nov_clean = nov.strip()
        if nov_clean and nov_clean not in seen:
            seen.add(nov_clean)
            novelty.append(nov_clean)
            if len(novelty) >= 3:
                break
    
    return novelty[:3] if novelty else ["This research presents new findings in the field."]


def build_metrics(summary_text: str) -> Dict[str, float]:
    """Calculate readability metrics."""
    try:
        grade = max(textstat.flesch_kincaid_grade(summary_text), 0)
    except Exception:
        grade = 0.0
    metrics = {
        "reading_time_min": round(len(summary_text.split()) / 180, 2),
        "flesch_kincaid": round(grade, 2),
    }
    return metrics


def strip_citations(text: str) -> str:
    """Remove citations and clean up text."""
    text = re.sub(r"\[[^\]]*\]", "", text)
    text = re.sub(r"\([^)]*\d{4}[^)]*\)", "", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()
