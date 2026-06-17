import json
import re

from pages.humanize_text import (
    count_sentences,
    count_words,
    extract_citations,
    minimal_rewriting,
    preserve_linebreaks_rewrite,
    restore_citations,
)
from utils.ai_detection_utils import classify_text_hf
from utils.pdf_utils import extract_text_from_pdf, generate_annotated_pdf, word_count


def run_detection(text: str) -> dict:
    classification_map, percentages = classify_text_hf(text)
    ai_score = round(
        percentages.get("AI-generated", 0) + percentages.get("AI-generated & AI-refined", 0),
        2,
    )
    return {
        "ai_score": ai_score,
        "percentages": percentages,
        "classification_map": classification_map,
        "sentence_count": len(classification_map),
    }


def run_humanize(text: str, p_syn: float = 0.2, p_trans: float = 0.2, preserve_linebreaks: bool = True) -> dict:
    orig_wc = count_words(text)
    orig_sc = count_sentences(text)
    no_refs_text, placeholders = extract_citations(text)

    if preserve_linebreaks:
        rewritten = preserve_linebreaks_rewrite(no_refs_text, p_syn=p_syn, p_trans=p_trans)
    else:
        rewritten = minimal_rewriting(no_refs_text, p_syn=p_syn, p_trans=p_trans)

    final_text = restore_citations(rewritten, placeholders)
    final_text = re.sub(r"[ \t]+([.,;:!?])", r"\1", final_text)
    final_text = re.sub(r"(\()[ \t]+", r"\1", final_text)
    final_text = re.sub(r"[ \t]+(\))", r"\1", final_text)
    final_text = re.sub(r"[ \t]{2,}", " ", final_text)
    final_text = re.sub(r"``\s*(.+?)\s*''", r'"\1"', final_text)

    new_wc = count_words(final_text)
    new_sc = count_sentences(final_text)
    return {
        "humanized_text": final_text,
        "orig_word_count": orig_wc,
        "orig_sentence_count": orig_sc,
        "new_word_count": new_wc,
        "new_sentence_count": new_sc,
        "words_added": new_wc - orig_wc,
        "sentences_added": new_sc - orig_sc,
    }


def extract_pdf_text(pdf_bytes: bytes) -> str:
    return extract_text_from_pdf(pdf_bytes)


def run_pdf_detection(pdf_bytes: bytes) -> dict:
    text = extract_text_from_pdf(pdf_bytes)
    if not text.strip():
        raise ValueError("No selectable text found in PDF")
    result = run_detection(text)
    preview = text[:500] + ("…" if len(text) > 500 else "")
    result["extracted_preview"] = preview
    result["word_count"] = word_count(text)
    result["full_text"] = text
    return result


def build_annotated_pdf(pdf_bytes: bytes, classification_map: dict) -> bytes:
    buffer = generate_annotated_pdf(pdf_bytes, classification_map)
    buffer.seek(0)
    return buffer.read()


def analysis_to_json(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)
