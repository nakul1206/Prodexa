import json
import pandas as pd
import os

def generate_dataset_profile(input_csv: str, output_csv: str, output_profile_path: str):
    df_in = pd.read_csv(input_csv, dtype=str)
    df_out = pd.read_csv(output_csv, dtype=str)
    
    input_cols = list(df_in.columns)
    output_cols = list(df_out.columns)
    
    in_pop = [c for c in input_cols if df_in[c].notna().any()]
    out_pop = [c for c in output_cols if df_out[c].notna().any()]
    
    # Heuristics for mappings
    direct_mapping = [c for c in in_pop if c in output_cols]
    
    # Enrichment fields are typically descriptions and features
    ai_enrichment = [c for c in output_cols if "DESC" in c or "FEATURE" in c]
    
    profile = {
        "input_file": input_csv,
        "output_file": output_csv,
        "input_row_count": len(df_in),
        "input_columns": input_cols,
        "output_columns": output_cols,
        "direct_mapping_fields": direct_mapping,
        "derived_fields": ["Product Name", "MANUFACTURER_NAME", "BRAND_NAME"],
        "ai_enrichment_fields": ai_enrichment,
        "retrieval_fields": ["MFR URL", "Ref URL 1", "Specification Sheet"],
        "unsupported_fields": ["UPC", "EAN", "GTIN", "Warranty", "List Price"]
    }
    
    os.makedirs(os.path.dirname(output_profile_path), exist_ok=True)
    with open(output_profile_path, "w") as f:
        json.dump(profile, f, indent=2)
    
    return profile
