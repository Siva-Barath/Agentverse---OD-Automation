"""Agent 1 — Document & Verification Agent
Extracts structured data from uploaded proof documents using OCR + LLM.
"""
import json
import hashlib
import os
from agents.llm_interface import get_llm_response


SYSTEM_PROMPT = """You are a document verification agent for a college OD (On-Duty) system.
Extract structured information from the provided document text and validate authenticity.
Return ONLY valid JSON with keys: student_name, event_name, event_type, date_start, date_end,
location, organizer, confidence (0-1), flags (list of issues), verified (bool)."""


def extract_text_from_file(file_path: str) -> str:
    """Extract text from PDF or image using available tools."""
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == ".pdf":
            from pdf2image import convert_from_path
            import pytesseract
            pages = convert_from_path(file_path, dpi=200)
            return "\n".join(pytesseract.image_to_string(p) for p in pages)
        elif ext in (".png", ".jpg", ".jpeg", ".webp"):
            import pytesseract
            from PIL import Image
            return pytesseract.image_to_string(Image.open(file_path))
    except Exception as e:
        return f"[OCR unavailable: {e}] Filename: {os.path.basename(file_path)}"
    return ""


def compute_file_hash(file_path: str) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def run_verification_agent(file_path: str) -> dict:
    """Main entry point for Agent 1."""
    raw_text = extract_text_from_file(file_path)
    file_hash = compute_file_hash(file_path)

    prompt = f"""Extract and verify OD proof from this document text:

---
{raw_text[:3000]}
---

Filename: {os.path.basename(file_path)}
"""
    raw = get_llm_response(prompt, system=SYSTEM_PROMPT)

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {"verified": False, "flags": ["LLM parse error"], "confidence": 0.0}

    result["proof_hash"] = file_hash
    result["raw_text_preview"] = raw_text[:500]
    return result
