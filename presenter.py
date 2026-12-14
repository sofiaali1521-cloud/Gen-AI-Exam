"""
Answer Presentation Layer for NovaPay HR Policy Assistant.

Cleans raw PDF boilerplate (document headers, page banners, separator lines),
filters out unrelated trailing sentences using question-keyword relevance,
and formats answers into readable paragraphs/bullets with bolded key values.
"""

import re
from typing import Dict, List

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "is", "it", "me", "my", "of",
    "on", "or", "our", "the", "their", "them", "they", "this", "to", "us",
    "was", "we", "what", "when", "where", "which", "who", "why", "will",
    "with", "would", "you", "your", "novapay", "policy", "company", "must",
}

_BOILERPLATE_PATTERNS = [
    r"NovaPay Global Human Resources,\s*Compensation\s*&\s*Benefits Manual\s*-\s*Official Reference Corpus Document\s*Page\s*\d+\s*of\s*\d+",
    r"CHAPTER\s+\d+\s*\|\s*MODULE\s+\d+\.\d+:\s*[A-Z0-9\s,&/\-]+",
    r"={5,}",
    r"SECTION\s+\d+\.\d+:\s*[A-Z0-9\s,&/\(\)\-]+",
    r"Operational Compliance Note\s*\(Ref-[^)]+\):.*?(?=\.\s|$)",
    r"All routine records associated with.*?(?=\.\s|$)",
]


def _keywords(text: str) -> set:
    return {
        t for t in re.findall(r"[a-zA-Z0-9]+", text.lower())
        if len(t) > 2 and t not in _STOPWORDS
    }


def clean_extracted_text(raw_text: str) -> str:
    """Remove repetitive PDF headers, module banners, and separator lines."""
    cleaned = raw_text
    for pattern in _BOILERPLATE_PATTERNS:
        cleaned = re.sub(pattern, " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned


def _highlight_key_values(text: str) -> str:
    """Bold key numerical thresholds, currencies, percentages, and durations."""
    patterns = [
        r"(\$\d+(?:,\d{3})*(?:\.\d+)?\s*(?:USD|EUR|GBP)?(?:\s*per\s*night|/night)?)",
        r"(\b\d+(?:\.\d+)?%)",
        r"(\b\d+-(?:year|month|week|day)\b(?:\s*\(\d+-(?:month|week|day)s?\))?)",
        r"(\b\d+\s+(?:years?|months?|weeks?|working\s+days?|days?|quarters?)(?:\s*\(\d+\s+(?:months?|weeks?|working\s+days?|days?)\))?)",
    ]
    result = text
    for pat in patterns:
        result = re.sub(pat, r"**\1**", result)
    result = re.sub(r"\*{4,}", "**", result)
    return result


def format_answer_for_display(
    raw_answer: str,
    sources: List[int],
    question: str = "",
) -> Dict:
    """
    Format raw RAG output into a clean, user-friendly presentation payload.
    Preserves exact '[not found]' semantics when no evidence is available.
    """
    if not raw_answer or raw_answer.strip() == "[not found]" or not sources:
        return {
            "found": False,
            "markdown": (
                "**[not found]** — This information could not be found in the "
                "available NovaPay HR policy documents."
            ),
            "plain_text": "[not found]",
            "sources": [],
        }

    cleaned = clean_extracted_text(raw_answer) or raw_answer.strip()
    sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+", cleaned)
        if len(s.strip()) > 10
    ]

    # Filter sentences by relevance to the question to drop unrelated boilerplate
    q_kw = _keywords(question)
    if q_kw and len(sentences) > 1:
        relevant = [s for s in sentences if len(q_kw & _keywords(s)) > 0]
        if relevant:
            sentences = relevant

    if not sentences:
        formatted_md = _highlight_key_values(cleaned)
        plain_out = cleaned
    elif len(sentences) == 1:
        formatted_md = _highlight_key_values(sentences[0])
        plain_out = sentences[0]
    else:
        lead = _highlight_key_values(sentences[0])
        details = "\n".join(f"- {_highlight_key_values(s)}" for s in sentences[1:])
        formatted_md = f"{lead}\n\n{details}"
        plain_out = " ".join(sentences)

    return {
        "found": True,
        "markdown": formatted_md,
        "plain_text": plain_out,
        "sources": sorted(set(sources)),
    }
