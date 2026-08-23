import pytest
import os
from app.gemini_client import extract_with_gemini

@pytest.mark.skipif(not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY").startswith("gsk_placeholder"), reason="No valid GROQ_API_KEY found")
def test_live_gemini():
    # Only runs if GEMINI_API_KEY is available
    content = {"Mfg_Part_Num": "TEST1", "Part_Desc": "Industrial valve 5 inch"}
    
    demo_model = os.getenv("GROQ_MODEL_DEMO", "openai/gpt-oss-20b")
    try:
        res = extract_with_gemini(content, model=demo_model)
    except Exception as e:
        if "429" in str(e) or "rate_limit" in str(e).lower():
            pytest.skip(f"Skipping live test due to Groq rate limit: {e}")
        raise
    assert isinstance(res, dict)
    assert "product_name" in res
    assert "attributes" in res
    assert isinstance(res["attributes"], list)
