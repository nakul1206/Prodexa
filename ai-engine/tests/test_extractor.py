import os
import pandas as pd
from app.extractor import extract_csv

def test_extract_csv(tmp_path):
    csv_file = tmp_path / "test.csv"
    df = pd.DataFrame({"col1": ["val1", "val2"], "col2": ["val3", None]})
    df.to_csv(csv_file, index=False)
    
    extracted = extract_csv(str(csv_file))
    
    assert len(extracted) == 2
    assert extracted[0]["fields"]["col1"] == "val1"
    assert extracted[0]["fields"]["col2"] == "val3"
    assert extracted[1]["fields"]["col1"] == "val2"
    assert "col2" not in extracted[1]["fields"]
