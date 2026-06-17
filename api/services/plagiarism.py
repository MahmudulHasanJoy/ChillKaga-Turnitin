"""Plagiarism detection via TF-IDF cosine similarity against peer submissions."""

import re
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def check_plagiarism(
    query_text: str,
    corpus: list[dict[str, Any]],
    *,
    min_report_pct: float = 8.0,
) -> dict[str, Any]:
    """
    Compare query_text against a list of corpus entries:
      [{"id": int, "student_name": str, "text": str}, ...]
    Returns overall plagiarism_score (0–100) = highest match %.
    """
    if not query_text.strip():
        return {"plagiarism_score": 0.0, "matches": [], "flagged": False}

    if not corpus:
        return {"plagiarism_score": 0.0, "matches": [], "flagged": False}

    query = normalize_text(query_text)
    normalized = [normalize_text(c["text"]) for c in corpus]

    if not query or all(not t for t in normalized):
        return {"plagiarism_score": 0.0, "matches": [], "flagged": False}

    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 3), stop_words="english", min_df=1)
        matrix = vectorizer.fit_transform(normalized + [query])
        query_vec = matrix[-1]
        corpus_matrix = matrix[:-1]
        similarities = cosine_similarity(query_vec, corpus_matrix).flatten()
    except ValueError:
        return {"plagiarism_score": 0.0, "matches": [], "flagged": False}

    matches = []
    for idx, score in enumerate(similarities):
        pct = round(float(score) * 100, 2)
        if pct >= min_report_pct:
            matches.append({
                "submission_id": corpus[idx]["id"],
                "student_name": corpus[idx]["student_name"],
                "similarity": pct,
            })

    matches.sort(key=lambda m: m["similarity"], reverse=True)
    max_score = matches[0]["similarity"] if matches else 0.0

    return {
        "plagiarism_score": max_score,
        "matches": matches[:10],
        "flagged": max_score >= 25.0,
        "match_count": len([m for m in matches if m["similarity"] >= 25.0]),
    }


def build_corpus_from_submissions(submissions, exclude_id: int | None = None) -> list[dict[str, Any]]:
    corpus = []
    for s in submissions:
        if exclude_id and s.id == exclude_id:
            continue
        corpus.append({
            "id": s.id,
            "student_name": s.student_name,
            "text": s.content_text,
        })
    return corpus
