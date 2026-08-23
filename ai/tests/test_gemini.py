import pytest
import os
from app.gemini_client import extract_with_gemini

@pytest.mark.skipif(not os.getenv("GEMINI_API_KEY"), reason="No GEMINI_API_KEY found")
def test_live_gemini():
    # Only runs if GEMINI_API_KEY is available
    content = {"Mfg_Part_Num": "TEST1", "Part_Desc": "Industrial valve 5 inch"}
    
    res = extract_with_gemini(content)
    assert isinstance(res, dict)
    assert "product_name" in res
    assert "attributes" in res
    assert isinstance(res["attributes"], list)
