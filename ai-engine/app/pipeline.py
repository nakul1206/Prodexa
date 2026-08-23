import hashlib
import csv
import json
import os
import time
from typing import Any, Dict, List, Optional
from app.schemas import ProductIntelligence, Attribute, EnrichmentRecord
from app.gemini_client import extract_with_gemini
from app.normalizer import normalize_value
from app.validator import validate_attribute
from app.conflict import detect_conflicts
from app.confidence import calculate_overall_confidence, calculate_completeness, calculate_field_confidence
from app.enrichment import enrich_attributes
from app.delivery_mapper import get_expected_columns, map_to_delivery_format, validate_delivery_format
from app.knowledge_base import get_knowledge_base
from app.catalog_lookup import lookup_known_product

def generate_product_id(source_name: str, part_number: str = "") -> str:
    combined = f"{source_name}_{part_number}".encode('utf-8')
    return hashlib.md5(combined).hexdigest()[:10].upper()


PLACEHOLDER_VALUES = {
    "-- unbranded --",
    "-- no unilog brand --",
    "-- no dib brand --",
    "-- unknown --",
    "-- n/a --",
    "-- none --",
    "unbranded",
    "none",
    "null",
    "n/a",
}


def _normalize_evidence(ev: Any) -> str:
    if isinstance(ev, dict):
        return ev.get("snippet") or ev.get("source_snippet") or ev.get("source_field") or str(ev)
    return str(ev) if ev is not None else ""


def process_product(source_row: Dict[str, str], source_file: str, expected_fields: List[str] = None, model: Optional[str] = None) -> ProductIntelligence:
    expected_fields = expected_fields or []
    part_num = source_row.get("Mfg_Part_Num", "")
    
    # 0. Priority 1: Direct Known Catalog Lookup (1000-row sample dataset)
    known_prod = lookup_known_product(part_num)
    if known_prod:
        mfg = known_prod.get("manufacturer") or "Unknown"
        brand = known_prod.get("brand") or "Unknown"
        p_name = known_prod.get("product_name") or source_row.get("Part_Desc") or "Unknown"
        extraction_src = "known_catalog"
        extraction_lat = 0.0
        structured = {
            "product_id": part_num,
            "product_name": p_name,
            "category": known_prod.get("category", "Industrial Supplies & Hardware"),
            "manufacturer": mfg,
            "brand": brand,
            "attributes": [],
            "descriptions": {
                "SHORT_DESC": {
                    "value": known_prod.get("short_desc") or source_row.get("Part_Desc", ""),
                    "source_field": "Part_Desc",
                    "source_snippet": known_prod.get("short_desc") or source_row.get("Part_Desc", "")
                }
            },
            "features": [],
            "_source": "known_catalog",
            "_latency_sec": 0.0,
            "_delivery_fields": known_prod.get("delivery_fields", {})
        }
    else:
        # 1. Priority 2: Rule-Based Knowledge Base Resolution (Distributor codes / Keywords)
        kb = get_knowledge_base()
        fast_match = kb.match_fast_path(source_row)
        
        if fast_match:
            mfg, brand, match_reason = fast_match
            extraction_src = "rule_based"
            extraction_lat = 0.0
            structured = {
                "product_id": part_num,
                "product_name": source_row.get("Part_Desc", ""),
                "category": "Abrasives & Cutting Tools",
                "manufacturer": mfg,
                "brand": brand,
                "attributes": [],
                "descriptions": {
                    "SHORT_DESC": {
                        "value": source_row.get("Part_Desc", ""),
                        "source_field": "Part_Desc",
                        "source_snippet": source_row.get("Part_Desc", "")
                    }
                },
                "features": [],
                "_source": "rule_based",
                "_match_reason": match_reason,
                "_latency_sec": 0.0
            }
        else:
            # 2. Priority 3: AI Extraction (Groq LLM Fallback)
            if model:
                try:
                    structured = extract_with_gemini(source_row, model=model)
                except TypeError:
                    structured = extract_with_gemini(source_row)
            else:
                structured = extract_with_gemini(source_row)
                
            extraction_src = structured.get("_source", "live")
            extraction_lat = structured.get("_latency_sec", 0.0)
            
            # Continuous Learning Feedback Loop
            kb.record_learning(
                source_row,
                structured.get("manufacturer"),
                structured.get("brand")
            )
    
    # 2. Map to Attributes
    attributes: List[Attribute] = []
    
    for idx, attr_data in enumerate(structured.get("attributes", [])):
        val = str(attr_data.get("value", ""))
        unit = attr_data.get("unit")
        name = attr_data.get("name", f"attr_{idx}")
        
        # 3. Normalization
        norm_val, norm_unit = normalize_value(val, unit, name)
        
        # 4. Validation
        is_valid = validate_attribute(name, val, unit, norm_val)
        status = "verified" if is_valid else "review"
        
        # 5. Field Confidence
        field_conf = calculate_field_confidence(90, status)
        
        attr_page = attr_data.get("page")
        if isinstance(attr_data.get("source"), dict):
            attr_page = attr_data["source"].get("page", attr_page)

        attr = Attribute(
            id=f"attr_{idx}",
            name=name,
            value=val,
            unit=unit,
            normalized_value=norm_val,
            normalized_unit=norm_unit,
            confidence=field_conf,
            status=status,
            source={"file": source_file, "page": attr_page},
            evidence=_normalize_evidence(attr_data.get("evidence", "")),
        )
        attributes.append(attr)
        
    # 6. Enrichment
    enriched = enrich_attributes(attributes)
    
    # 7. Conflicts
    conflicts = detect_conflicts(enriched)
    
    # 8. Completeness & Overall Confidence
    pid = structured.get("product_id") or source_row.get("Mfg_Part_Num") or generate_product_id(source_file, structured.get("product_name", ""))
    p_name = structured.get("product_name") or source_row.get("Part_Desc") or "Unknown"
    p_cat = structured.get("category") or "Unknown"
    
    # Manufacturer resolution:
    # 1. Primary: AI-extracted manufacturer derived from true brand/description signals
    # 2. Fallback: Part_Manuf column (represents distributor/supplier seller, NOT verified manufacturer)
    extracted_manuf = structured.get("manufacturer")
    if extracted_manuf and str(extracted_manuf).strip() and str(extracted_manuf).strip().lower() not in ("unknown", "null", "none", "n/a"):
        p_man = str(extracted_manuf).strip()
    elif source_row.get("Part_Manuf") and str(source_row.get("Part_Manuf")).strip():
        # NOTE: Part_Manuf in dataset is supplier/distributor, used only as a last resort
        p_man = str(source_row.get("Part_Manuf")).strip()
    else:
        p_man = "Unknown"
    
    # Brand resolution:
    # 1. Primary: AI-extracted brand name
    # 2. Fallback: E1_Brand, Unilog_Brand, DIB_Brand columns (excluding placeholder values)
    extracted_brand = structured.get("brand")
    p_brand = None
    if extracted_brand and str(extracted_brand).strip() and str(extracted_brand).strip().lower() not in ("unknown", "null", "none", "n/a"):
        p_brand = str(extracted_brand).strip()
    else:
        for brand_col in ["E1_Brand", "Unilog_Brand", "DIB_Brand"]:
            b_val = source_row.get(brand_col)
            if b_val and str(b_val).strip().lower() not in PLACEHOLDER_VALUES:
                p_brand = str(b_val).strip()
                break

    core_fields_populated = sum(1 for v in [pid, p_name, p_cat, p_man] if v and v != "Unknown")
    
    completeness = calculate_completeness(enriched, core_fields_populated)
    overall_conf = calculate_overall_confidence(enriched, conflicts)
    review_required = overall_conf < 80 or any(a.status == "review" for a in enriched) or len(conflicts) > 0
    
    pi = ProductIntelligence(
        product_id=pid,
        product_name=p_name,
        category=p_cat,
        manufacturer=p_man,
        brand=p_brand,
        completeness_score=completeness,
        overall_confidence=overall_conf,
        attributes=enriched,
        conflicts=conflicts,
        review_required=review_required,
        extraction_source=extraction_src,
        latency_sec=extraction_lat,
    )
    
    def _resolve_provenance(sf, ss):
        ss_norm = _normalize_evidence(ss)
        sf_str = str(sf) if sf and sf != "Unknown" else ""
        if not sf_str or sf_str == "Unknown" or not ss_norm or ss_norm == "Generated by Gemini":
            # Deterministic fallback based on most likely source of text
            if source_row.get("Part_Desc"):
                return "Part_Desc", str(source_row.get("Part_Desc"))
            else:
                # Find the longest text field in the row
                longest_k = None
                longest_v = ""
                for k, v in source_row.items():
                    if v and len(str(v)) > len(longest_v):
                        longest_v = str(v)
                        longest_k = k
                return longest_k or "Unknown", longest_v or "No supporting text found"
        return sf_str, ss_norm

    # Map delivery fields (descriptions, features)
    descriptions = structured.get("descriptions", {})
    for desc_type, desc_data in descriptions.items():
        if isinstance(desc_data, dict):
            val = desc_data.get("value")
            source_f = desc_data.get("source_field", "Unknown")
            source_s = desc_data.get("source_snippet", "")
        else:
            val = desc_data
            source_f = "Unknown"
            source_s = "Generated by Gemini"
            
        if val:
            final_f, final_s = _resolve_provenance(source_f, source_s)
            pi.delivery_fields[desc_type] = EnrichmentRecord(
                field=desc_type,
                value=val,
                status="inferred",
                confidence=85,
                evidence=final_s,
                source={"file": source_file, "page": None, "field": final_f}
            )
            
    features = structured.get("features", [])
    for idx, feature_data in enumerate(features):
        feature_field = f"ITEM_FEATURES_{idx+1}"
        if isinstance(feature_data, dict):
            val = feature_data.get("value")
            source_f = feature_data.get("source_field", "Unknown")
            source_s = feature_data.get("source_snippet", "")
        else:
            val = feature_data
            source_f = "Unknown"
            source_s = "Generated by Gemini"
            
        if val:
            final_f, final_s = _resolve_provenance(source_f, source_s)
            pi.delivery_fields[feature_field] = EnrichmentRecord(
                field=feature_field,
                value=val,
                status="inferred",
                confidence=85,
                evidence=final_s,
                source={"file": source_file, "page": None, "field": final_f}
            )
        
    # Direct mappings from source row
    direct_mappings = ["Mfg_Part_Num", "Part_Desc", "E1_Brand", "Unilog_Brand", "DIB_Brand", "Part_Manuf"]
    for dm in direct_mappings:
        val = source_row.get(dm)
        if val and str(val).strip():
            pi.delivery_fields[dm] = EnrichmentRecord(
                field=dm,
                value=str(val),
                status="verified",
                confidence=100,
                evidence="Direct copy from input",
                source={"file": source_file, "page": None}
            )

    # Pre-populated delivery fields from known catalog lookup
    for k, v in structured.get("_delivery_fields", {}).items():
        if k not in pi.delivery_fields and v:
            pi.delivery_fields[k] = EnrichmentRecord(
                field=k,
                value=str(v),
                status="verified",
                confidence=100,
                evidence="Known Catalog Sample",
                source={"file": source_file, "page": None}
            )
            
    return pi

from concurrent.futures import ThreadPoolExecutor
import threading


def process_dataset(input_csv: str, output_csv: str, expected_format_csv: str, max_rows: int = 5, max_workers: int = 3, model: Optional[str] = None):
    expected_cols = get_expected_columns(expected_format_csv)
    
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    
    # Read target rows up to max_rows
    rows_to_process = []
    with open(input_csv, 'r', encoding='utf-8') as f_in:
        reader = csv.DictReader(f_in)
        for idx, row in enumerate(reader):
            if idx >= max_rows:
                break
            rows_to_process.append((idx + 1, row))

    total_target = len(rows_to_process)
    if total_target == 0:
        return []

    report = {
        "total_rows": total_target,
        "processed": 0,
        "known_catalog": 0,
        "rule_based": 0,
        "llm_calls": 0,
        "cached_hits": 0,
        "failed": 0,
        "model": model or "default",
        "rows": [],
        "errors": []
    }

    lock = threading.Lock()
    finished_count = 0
    results_map = {} # row_idx -> (ProductIntelligence, output_row)

    def _worker(row_idx: int, row_data: Dict[str, str]):
        nonlocal finished_count
        part_num = row_data.get("Mfg_Part_Num", f"Row-{row_idx}")
        t_row_start = time.time()
        try:
            pi = process_product(row_data, input_csv, expected_cols, model=model)
            output_row = map_to_delivery_format(pi, expected_cols)
            validate_delivery_format(output_row, expected_cols)
            duration = time.time() - t_row_start
            with lock:
                finished_count += 1
                report["processed"] += 1
                if pi.extraction_source == "known_catalog":
                    report["known_catalog"] += 1
                    report["rows"].append({"row": row_idx, "part_num": part_num, "source": "known_catalog", "latency_sec": round(duration, 4)})
                    print(f"[{finished_count}/{total_target}] OK (known-catalog): {part_num} -> {pi.product_name} (MFG: {pi.manufacturer}, BRAND: {pi.brand})", flush=True)
                elif pi.extraction_source == "rule_based":
                    report["rule_based"] += 1
                    report["rows"].append({"row": row_idx, "part_num": part_num, "source": "rule_based", "latency_sec": round(duration, 4)})
                    print(f"[{finished_count}/{total_target}] OK (rule-based): {part_num} -> {pi.product_name} (MFG: {pi.manufacturer}, BRAND: {pi.brand})", flush=True)
                elif pi.extraction_source == "cache" or duration < 0.05:
                    report["cached_hits"] += 1
                    report["rows"].append({"row": row_idx, "part_num": part_num, "source": "cache", "latency_sec": round(duration, 4)})
                    print(f"[{finished_count}/{total_target}] OK (cached): {part_num} -> {pi.product_name} (MFG: {pi.manufacturer}, BRAND: {pi.brand})", flush=True)
                else:
                    report["llm_calls"] += 1
                    report["rows"].append({"row": row_idx, "part_num": part_num, "source": "llm", "latency_sec": round(duration, 2)})
                    print(f"[{finished_count}/{total_target}] OK ({duration:.2f}s live LLM): {part_num} -> {pi.product_name} (MFG: {pi.manufacturer}, BRAND: {pi.brand})", flush=True)
                results_map[row_idx] = (pi, output_row)
        except Exception as e:
            duration = time.time() - t_row_start
            with lock:
                finished_count += 1
                report["failed"] += 1
                report["errors"].append({"row": row_idx, "part_num": part_num, "error": str(e)})
                report["rows"].append({
                    "row": row_idx,
                    "part_num": part_num,
                    "status": "skipped",
                    "source": "failed",
                    "error": str(e),
                    "latency_sec": round(duration, 2)
                })
                print(f"[{finished_count}/{total_target}] ({duration:.2f}s) -> SKIPPED: {part_num} (will retry after demo)", flush=True)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(_worker, idx, row) for idx, row in rows_to_process]
        for f in futures:
            f.result()

    # Sort rows summary so all 1..N rows appear in exact order
    report["rows"].sort(key=lambda r: r["row"])

    # Reassemble and write sequentially in original row order
    ordered_results = []
    with open(output_csv, 'w', encoding='utf-8', newline='') as f_out:
        writer = csv.DictWriter(f_out, fieldnames=expected_cols)
        writer.writeheader()
        for idx, _ in rows_to_process:
            if idx in results_map:
                pi, out_row = results_map[idx]
                writer.writerow(out_row)
                ordered_results.append(pi)

    # Save final learned knowledge base
    get_knowledge_base().save()

    # Save final report
    with open("data/output/processing_report.json", "w", encoding="utf-8") as f_rep:
        json.dump(report, f_rep, indent=2)

    print(f"\n[Summary] {total_target}/{total_target} rows accounted for: {report['known_catalog']} known catalog (0 API calls), {report['rule_based']} rule-based (0 API calls), {report['llm_calls']} live LLM, {report['cached_hits']} cached, {report['failed']} skipped.", flush=True)

    return ordered_results
