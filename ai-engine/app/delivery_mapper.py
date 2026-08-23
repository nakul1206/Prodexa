import csv
from app.schemas import ProductIntelligence
from typing import List, Dict, Any

def get_expected_columns(csv_path: str) -> List[str]:
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        return next(reader)

def map_to_delivery_format(product_intelligence: ProductIntelligence, expected_columns: List[str]) -> Dict[str, Any]:
    output = {}
    
    # 1. Initialize all expected columns with None/empty string
    for col in expected_columns:
        output[col] = None
        
    if "Product Name" in expected_columns:
        output["Product Name"] = product_intelligence.product_name
    if "MANUFACTURER_NAME" in expected_columns:
        output["MANUFACTURER_NAME"] = product_intelligence.manufacturer
    if "BRAND_NAME" in expected_columns:
        output["BRAND_NAME"] = product_intelligence.brand
    # Create case-insensitive mapping
    expected_upper = {c.upper(): c for c in expected_columns}
    
    # 3. Canonical Attributes -> ATTRIBUTE_LABEL/VALUE/UOM
    attr_idx = 1
    for attr in product_intelligence.attributes:
        if attr.status != "missing" and attr.value:
            # First try direct column match (case-insensitive)
            upper_name = attr.name.upper()
            if upper_name in expected_upper:
                orig_col = expected_upper[upper_name]
                output[orig_col] = attr.value
                uom_col_upper = f"{upper_name}_UOM"
                if uom_col_upper in expected_upper:
                    output[expected_upper[uom_col_upper]] = attr.unit
                continue # Prevent duplicate mapping to ATTRIBUTE_LABEL
            
            # Map to generic ATTRIBUTE_X
            label_col = f"ATTRIBUTE_LABEL {attr_idx}"
            value_col = f"ATTRIBUTE_VALUE {attr_idx}"
            uom_col = f"ATTRIBUTE_UOM {attr_idx}"
            
            if label_col in expected_columns:
                output[label_col] = attr.name
                if value_col in expected_columns:
                    output[value_col] = attr.value
                if uom_col in expected_columns:
                    output[uom_col] = attr.unit
                attr_idx += 1
                if attr_idx > 50:
                    break
                    
    # 4. Enriched / Delivery Specific Fields
    for field, record in product_intelligence.delivery_fields.items():
        if field in expected_columns and record.status != "missing":
            output[field] = record.value
            
    return output

def validate_delivery_format(output_row: Dict[str, Any], expected_columns: List[str]) -> bool:
    if len(output_row) != len(expected_columns):
        raise ValueError(f"Column count mismatch. Expected {len(expected_columns)}, got {len(output_row)}")
    for col in expected_columns:
        if col not in output_row:
            raise ValueError(f"Missing expected column: {col}")
    return True
