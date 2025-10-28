import os
import re
import json
from pdf2image import convert_from_path
from PIL import Image
import pytesseract
from pdfminer.high_level import extract_text as pdf_extract_text
from google import genai   # google-genai SDK

def extract_text_from_file(file_path):
    text = ""
    try:
        text = pdf_extract_text(file_path)
    except Exception:
        text = ""

    if not text or len(text.strip()) < 50:
        try:
            pages = convert_from_path(file_path, dpi=200)
            ocr_texts = []
            for page in pages:
                ocr_texts.append(pytesseract.image_to_string(page))
            text = "\n".join(ocr_texts)
        except Exception:
            try:
                im = Image.open(file_path)
                text = pytesseract.image_to_string(im)
            except Exception as e:
                raise RuntimeError(f"OCR failed: {e}")
    return text

def call_google_genai_for_invoice(text, model="gemini-2.5-flash"):
    """
    Uses google-genai SDK with API key from env var (GEMINI_API_KEY or GOOGLE_API_KEY).
    Returns parsed dict and raw model response.
    """
    # Prefer GEMINI_API_KEY, else GOOGLE_API_KEY; if not set allow passing key via client param
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Google API key not set. Set GEMINI_API_KEY or GOOGLE_API_KEY in env.")

    # Initialize client with API key
    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an invoice-parsing assistant. I will give you extracted text from an invoice.
Return EXACTLY a JSON object with keys: invoice_date, invoice_number, amount, due_date.
Use YYYY-MM-DD where possible; if missing return null. For amount prefer 'Total', 'Amount Due', or 'Grand Total'.
Return only JSON, nothing else.

---BEGIN---
{text}
---END---
"""

    # Use client's generate_content (sample quickstart usage)
    resp = client.models.generate_content(model=model, contents=prompt)
    raw = getattr(resp, "text", None) or str(resp)

    # try extract JSON object
    try:
        m = re.search(r'(\{[\s\S]*\})', raw)
        if m:
            jtext = m.group(1)
            parsed = json.loads(jtext)
        else:
            parsed = json.loads(raw)
    except Exception:
        parsed = heuristic_parse_from_text(raw)

    # normalize parsed fields (basic sanity)
    parsed = sanitize_parsed(parsed)
    return parsed, raw

def heuristic_parse_from_text(raw_text):
    import dateparser
    result = {"invoice_date": None, "invoice_number": None, "amount": None, "due_date": None}

    # invoice number
    m = re.search(r'(Invoice\s*(?:No\.?|#|Number)[:\s]*([A-Z0-9\-_/]+))', raw_text, re.IGNORECASE)
    if m:
        result['invoice_number'] = m.group(2)

    # dates
    date_matches = re.findall(r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\w+\s\d{1,2},\s?\d{4}|\d{1,2}\s\w+\s\d{4})', raw_text)
    if date_matches:
        try:
            parsed = dateparser.parse(date_matches[0])
            if parsed:
                result['invoice_date'] = parsed.strftime("%Y-%m-%d")
        except Exception:
            result['invoice_date'] = date_matches[0]

    # amount
    am = re.search(r'([₹$€£]\s?[0-9,]+(?:\.\d{1,2})?)', raw_text)
    if am:
        result['amount'] = am.group(1)
    else:
        m = re.search(r'(?:Total Due|Amount Due|Grand Total|Total)[:\s]*([0-9,.,\s₹$€£]+)', raw_text, re.IGNORECASE)
        if m:
            result['amount'] = m.group(1).strip()

    # due date
    m = re.search(r'(?:Due Date|Payment Due|Pay By)[:\s]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\w+\s\d{1,2},\s?\d{4})', raw_text, re.IGNORECASE)
    if m:
        try:
            parsed = dateparser.parse(m.group(1))
            if parsed:
                result['due_date'] = parsed.strftime("%Y-%m-%d")
        except Exception:
            result['due_date'] = m.group(1)

    return result

def sanitize_parsed(parsed):
    # ensure keys exist and null instead of Python None handled by JSONField later
    out = {"invoice_date": None, "invoice_number": None, "amount": None, "due_date": None}
    if not isinstance(parsed, dict):
        return out
    for k in out.keys():
        if k in parsed and parsed[k] not in [None, "", "null"]:
            out[k] = parsed[k]
    return out
