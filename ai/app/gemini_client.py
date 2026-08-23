import json
import os
import hashlib
import time
from typing import Any, Dict
from google import genai
from pydantic import BaseModel, ValidationError
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
from app.config import GEMINI_API_KEY, GEMINI_MODEL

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
"""

def extract_with_gemini(source_content: Any) -> Dict[str, Any]:
    if not GEMINI_API_KEY:
        return _mock_gemini_extraction(source_content)
        
    cache_dir = "data/output/gemini_cache"
    os.makedirs(cache_dir, exist_ok=True)
    
    # Simple hash based on input content
    content_str = json.dumps(source_content, sort_keys=True)
    req_hash = hashlib.sha256(content_str.encode('utf-8')).hexdigest()
    cache_file = os.path.join(cache_dir, f"{req_hash}.json")
    
    if os.path.exists(cache_file):
        with open(cache_file, "r") as f:
            return json.load(f)

    client = genai.Client(api_key=GEMINI_API_KEY)
    
    # We ask for a JSON object with specific keys
    prompt = f"{EXTRACTION_PROMPT}\n\nInput Content:\n{content_str}\n\nOutput strict JSON with keys:\nproduct_id (string),\nproduct_name (string),\ncategory (string),\nmanufacturer (string),\nattributes (list of objects with: name, value, unit, evidence),\ndescriptions (dict mapping type to object with keys: value, source_field, source_snippet),\nfeatures (list of objects with keys: value, source_field, source_snippet)."
    
    @retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(3))
    def call_api():
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )
        return json.loads(response.text)
        
    try:
        data = call_api()
        
        # Cache it
        with open(cache_file, "w") as f:
            json.dump(data, f)
            
        return data
    except Exception as e:
        print(f"Gemini API error or JSON parsing error: {e}")
        # Return fallback or raise depending on preference. We'll raise to trigger error handling in pipeline.
        raise RuntimeError(f"Gemini extraction failed: {e}")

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
