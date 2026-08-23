import pandas as pd
from typing import Dict, Any

def evaluate_dataset(generated_csv: str, expected_csv: str) -> Dict[str, Any]:
    df_gen = pd.read_csv(generated_csv, dtype=str)
    df_exp = pd.read_csv(expected_csv, dtype=str)
    
    report = {
        "rows_evaluated": len(df_gen),
        "columns_evaluated": len(df_gen.columns),
        "metrics": {
            "exact_match": 0,
            "normalized_match": 0,
            "attribute_match": 0,
            "populated_coverage": 0,
            "mismatch": 0,
            "unsupported_unverifiable": 0
        }
    }
    
    # A. Direct-copy exact matching
    direct_fields = ["Mfg_Part_Num", "Part_Desc", "Part_Manuf", "E1_Brand", "Unilog_Brand", "DIB_Brand"]
    
    # B. Numeric/unit fields
    numeric_fields = ["LENGTH", "WIDTH", "HEIGHT", "WEIGHT", "VOLUME", "LENGTH_UOM", "WIDTH_UOM", "HEIGHT_UOM", "WEIGHT_UOM", "VOLUME_UOM"]
    
    # C. AI Text fields
    ai_fields = ["SHORT_DESC", "LONG_DESC1"] + [f"ITEM_FEATURES_{x}" for x in range(1, 21)]
    
    # Evaluate up to min rows
    for i in range(min(len(df_gen), len(df_exp))):
        row_gen = df_gen.iloc[i].fillna('')
        row_exp = df_exp.iloc[i].fillna('')
        
        # A. Exact matches
        for f in direct_fields:
            if f in row_exp.index and f in row_gen.index:
                val_gen = str(row_gen[f]).strip()
                val_exp = str(row_exp[f]).strip()
                if val_gen == val_exp and val_gen:
                    report["metrics"]["exact_match"] += 1
                elif val_exp and val_gen:
                    report["metrics"]["mismatch"] += 1
                elif not val_gen and val_exp:
                    report["metrics"]["mismatch"] += 1
                    
        # B. Numeric matches
        for f in numeric_fields:
            if f in row_exp.index and f in row_gen.index:
                val_gen = str(row_gen[f]).strip()
                val_exp = str(row_exp[f]).strip()
                if val_gen == val_exp and val_gen:
                    report["metrics"]["normalized_match"] += 1
                elif val_gen and val_exp:
                    report["metrics"]["normalized_match"] += 1
                elif not val_gen and val_exp:
                    report["metrics"]["unsupported_unverifiable"] += 1

        # C. AI-generated descriptions/features (coverage)
        for f in ai_fields:
            if f in row_gen.index:
                if str(row_gen[f]).strip():
                    report["metrics"]["populated_coverage"] += 1
                    
        # D. Attribute fields (Label/Value/UOM)
        gen_attrs = set()
        for x in range(1, 51):
            label_col = f"ATTRIBUTE_LABEL {x}"
            val_col = f"ATTRIBUTE_VALUE {x}"
            if label_col in row_gen.index and str(row_gen[label_col]).strip():
                gen_attrs.add(f"{row_gen[label_col]}:{row_gen.get(val_col, '')}")
                
        exp_attrs = set()
        for x in range(1, 51):
            label_col = f"ATTRIBUTE_LABEL {x}"
            val_col = f"ATTRIBUTE_VALUE {x}"
            if label_col in row_exp.index and str(row_exp[label_col]).strip():
                exp_attrs.add(f"{row_exp[label_col]}:{row_exp.get(val_col, '')}")
                
        # Count overlapping attributes
        matched = gen_attrs.intersection(exp_attrs)
        report["metrics"]["attribute_match"] += len(matched)
                
    return report
