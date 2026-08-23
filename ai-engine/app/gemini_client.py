import json
import os
import hashlib
import time
from pathlib import Path
from typing import Any, Dict
from groq import Groq
from pydantic import BaseModel, ValidationError
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
from app.config import GROQ_API_KEY, GROQ_MODEL

EXTRACTION_PROMPT = """
You are an AI intelligence engine extracting product specifications and generating commerce-ready descriptions.
The input is sparse product information (e.g., descriptions, part numbers).
You must output STRICT JSON corresponding to the requested schema.

Rules for AI Enrichment:
- ONLY derive facts from explicit available source content.
- Gemini MUST NOT invent dimensions, certifications, country of origin, URLs, pricing, warranty, technical specifications, safety claims, compliance claims, compatibility claims, performance claims unless explicitly supported by the provided input/evidence.
- If unsupported, return null/empty rather than guessing.
- Do NOT fabricate UPC, EAN, GTIN, Warranty, List Price, URLs, document links, or compliance claims.
- Identify attributes, preserving exact values and units.
- Return null or missing when information is unavailable.
- For SHORT_DESC, generate concise product identification based ONLY on input facts.
- For LONG_DESC1, generate a detailed commerce description based ONLY on input facts.
- For ITEM_FEATURES, extract concise factual bullet-style statements based ONLY on input facts.
- For EVERY generated description and feature, you must provide the exact input 'source_field' and 'source_snippet' you used as evidence.

Rules for Manufacturer and Brand Identification:
- Two separate fields are required: "manufacturer" (the company that actually makes/owns the product line) and "brand" (the trademark/product-line name it's sold under). These are frequently different companies (e.g. Freud manufactures tools sold under the Diablo brand; some appliance OEMs manufacture units sold under a retailer's house brand).
- The input field "Part_Manuf" is the DISTRIBUTOR or SUPPLIER who sold the item, not the manufacturer. Never use it to populate "brand". Only use it as a last-resort fallback for "manufacturer" if nothing else below identifies one.
- First, look for explicit brand/manufacturer signals in Part_Desc, E1_Brand, Unilog_Brand, or DIB_Brand (ignore placeholder values like "-- Unbranded --", "-- No Unilog Brand --", "-- No DIB Brand --", "N/A").
- If no explicit signal exists in the input text, you may use your general knowledge of the product's part number, model prefix, or category to identify the likely brand and manufacturer (for example, recognizing that a given alphanumeric part-number prefix pattern is conventionally used by a specific brand in that product category). This is reasoning from general knowledge, not fabrication — it is allowed here specifically, unlike specs/certifications/pricing, which must never be guessed. If you are not reasonably confident, return null for that field rather than guessing.
- Do NOT treat a manufacturer's own product-line, series, or technology name (e.g. 3M's "Cubitron II", Bosch's "Blue" line) as a separate brand. Only set "brand" to a different value than "manufacturer" when it is a genuinely distinct company or trademark the manufacturer sells under (e.g. Freud manufactures tools sold under the separate Diablo brand). If in doubt, brand = manufacturer.
- If manufacturer and brand are the same company (the common case — e.g. 3M, Mirka), it is correct to return the same value for both fields.
"""

CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "output" / "gemini_cache"


import threading

class ProactiveRateLimiter:
    """
    Thread-safe proactive rate limiter tuned for Groq's token/request limits.
    Prevents triggering 429 rate limit errors by enforcing minimum intervals between requests.
    """
    def __init__(self, requests_per_second: float = 2.0):
        self.min_interval = 1.0 / max(requests_per_second, 0.1)
        self.last_call = 0.0
        self._lock = threading.Lock()

    def acquire(self):
        with self._lock:
            now = time.time()
            elapsed = now - self.last_call
            if elapsed < self.min_interval:
                time.sleep(self.min_interval - elapsed)
            self.last_call = time.time()


_rate_limiter = ProactiveRateLimiter(requests_per_second=2.0)


def extract_with_gemini(source_content: Any, model: Optional[str] = None) -> Dict[str, Any]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    target_model = model or GROQ_MODEL
    
    # Hash based on input content, prompt version, and model
    content_str = json.dumps(source_content, sort_keys=True)
    cache_payload = f"{target_model}\n{EXTRACTION_PROMPT}\n---\n{content_str}"
    req_hash = hashlib.sha256(cache_payload.encode('utf-8')).hexdigest()
    cache_file = CACHE_DIR / f"{req_hash}.json"
    
    if cache_file.exists():
        with open(cache_file, "r", encoding="utf-8") as f:
            cached_data = json.load(f)
            cached_data["_source"] = "cache"
            cached_data["_latency_sec"] = 0.0
            return cached_data

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is not configured. Please set GROQ_API_KEY in your environment or .env file."
        )

    client = Groq(api_key=GROQ_API_KEY, timeout=30.0)
    
    # We ask for a JSON object with specific keys
    prompt = f"{EXTRACTION_PROMPT}\n\nInput Content:\n{content_str}\n\nOutput strict JSON with keys:\nproduct_id (string),\nproduct_name (string),\ncategory (string),\nmanufacturer (string),\nbrand (string),\nattributes (list of objects with: name, value, unit, evidence),\ndescriptions (dict mapping type to object with keys: value, source_field, source_snippet),\nfeatures (list of objects with keys: value, source_field, source_snippet)."
    
    @retry(
        wait=wait_exponential(multiplier=1, min=1, max=4),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def call_api():
        _rate_limiter.acquire()
        t_net_start = time.time()
        response = client.chat.completions.create(
            model=target_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_completion_tokens=2048,
            timeout=30.0,
        )
        latency_sec = time.time() - t_net_start
        content = response.choices[0].message.content or "{}"
        clean_content = content.strip()
        if clean_content.startswith("```"):
            lines = clean_content.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            clean_content = "\n".join(lines).strip()
        parsed = json.loads(clean_content)
        parsed["_latency_sec"] = round(latency_sec, 2)
        parsed["_source"] = "live"
        return parsed
        
    try:
        data = call_api()
        
        # Cache it
        with open(cache_file, "w") as f:
            json.dump(data, f)
            
        return data
    except Exception as e:
        print(f"Groq API error or JSON parsing error: {e}")
        # Return fallback or raise depending on preference. We'll raise to trigger error handling in pipeline.
        raise RuntimeError(f"Groq extraction failed: {e}")

def _mock_gemini_extraction(source_content: Any) -> Dict[str, Any]:
    return {
        "product_id": "MOCK-123",
        "product_name": "Mock Product",
        "category": "Mock Category",
        "manufacturer": "Mock Manufacturer",
        "attributes": [
            {
                "name": "Weight",
                "value": "10.5",
                "unit": "kg",
                "evidence": "Weight: 10.5 kg"
            }
        ],
        "descriptions": {
            "SHORT_DESC": {
                "value": "Mock short desc",
                "source_field": "Part_Desc",
                "source_snippet": "Mock description from source"
            }
        },
        "features": [
            {
                "value": "Mock feature 1",
                "source_field": "Part_Desc",
                "source_snippet": "Mock feature evidence"
            }
        ]
    }
