import json
from typing import Any, Dict, List, Optional, Union
from pydantic import ValidationError

from schemas.product import Product


class Member1ValidationError(Exception):
    """Custom exception raised when Member 1 AI output fails contract validation."""

    def __init__(self, message: str, errors: list = None):
        super().__init__(message)
        self.message = message
        self.errors = errors or []


def _clean_source(source_obj: Any) -> Dict[str, Any]:
    """Ensure source contains strictly {"file": str, "page": Optional[int]}."""
    if isinstance(source_obj, dict):
        file_val = str(source_obj.get("file") or "")
        page_val = source_obj.get("page")
        if page_val is not None:
            try:
                page_val = int(page_val)
            except (ValueError, TypeError):
                page_val = None
        return {"file": file_val, "page": page_val}
    elif isinstance(source_obj, str):
        return {"file": source_obj, "page": None}
    return {"file": "", "page": None}


def _transform_attribute(attr_data: Any, idx: int, product_id: str = "") -> Dict[str, Any]:
    """Sanitize attribute data to match canonical Attribute schema."""
    if not isinstance(attr_data, dict):
        return attr_data

    raw_id = str(attr_data.get("id") or "")
    if not raw_id:
        attr_id = f"attr_{product_id}_{idx+1}" if product_id else f"attr_{idx+1:03d}"
    elif product_id and not raw_id.startswith(f"attr_{product_id}") and not raw_id.startswith(f"{product_id}_"):
        attr_id = f"attr_{product_id}_{raw_id}"
    else:
        attr_id = raw_id

    clean_attr = {
        "id": attr_id,
        "name": str(attr_data.get("name") or f"attr_{idx+1}"),
        "value": str(attr_data["value"]) if attr_data.get("value") is not None else None,
        "unit": str(attr_data["unit"]) if attr_data.get("unit") is not None else None,
        "normalized_value": str(attr_data["normalized_value"]) if attr_data.get("normalized_value") is not None else None,
        "normalized_unit": str(attr_data["normalized_unit"]) if attr_data.get("normalized_unit") is not None else None,
        "confidence": attr_data.get("confidence"),
        "status": attr_data.get("status"),
        "source": _clean_source(attr_data.get("source")),
        "evidence": str(attr_data["evidence"]) if attr_data.get("evidence") is not None else None,
    }
    return clean_attr


def _transform_conflict(conf_data: Any, idx: int, product_id: str = "") -> Dict[str, Any]:
    """Transform AI Engine (source_1/source_2) or legacy conflict into canonical Conflict schema."""
    if not isinstance(conf_data, dict):
        return conf_data

    raw_id = str(conf_data.get("id") or "")
    if not raw_id:
        conf_id = f"conf_{product_id}_{idx+1}" if product_id else f"conf_{idx+1:03d}"
    elif product_id and not raw_id.startswith(f"conf_{product_id}") and not raw_id.startswith(f"{product_id}_"):
        conf_id = f"conf_{product_id}_{raw_id}"
    else:
        conf_id = raw_id

    attr_id = conf_data.get("attribute_id")
    attr_name = str(conf_data.get("attribute_name") or "")
    desc = conf_data.get("description")
    status = conf_data.get("status") or conf_data.get("resolution_status") or "unresolved"

    # 1. AI Engine format (source_1, value_1, source_2, value_2)
    if "source_1" in conf_data or "value_1" in conf_data or "source_2" in conf_data or "value_2" in conf_data:
        val1 = str(conf_data.get("value_1", ""))
        src1 = _clean_source(conf_data.get("source_1"))
        val2 = str(conf_data.get("value_2", ""))
        src2 = _clean_source(conf_data.get("source_2"))

        conflicting_values = [
            {"value": val1, "unit": None, "source": src1, "evidence": None},
            {"value": val2, "unit": None, "source": src2, "evidence": None},
        ]

    # 2. Frontend / mock format (values: [{ source, value, page }])
    elif "values" in conf_data and isinstance(conf_data["values"], list):
        conflicting_values = []
        for val_item in conf_data["values"]:
            if isinstance(val_item, dict):
                src_val = val_item.get("source")
                page_val = val_item.get("page")
                if isinstance(src_val, dict):
                    source_dict = _clean_source(src_val)
                else:
                    source_dict = {"file": str(src_val or ""), "page": page_val if isinstance(page_val, int) else None}

                conflicting_values.append({
                    "value": str(val_item.get("value", "")),
                    "unit": val_item.get("unit"),
                    "source": source_dict,
                    "evidence": val_item.get("evidence"),
                })
            else:
                conflicting_values.append(val_item)

    # 3. Canonical format (conflicting_values: [{ value, unit, source, evidence }])
    elif "conflicting_values" in conf_data and isinstance(conf_data["conflicting_values"], list):
        conflicting_values = []
        for val_item in conf_data["conflicting_values"]:
            if isinstance(val_item, dict):
                conflicting_values.append({
                    "value": str(val_item.get("value", "")),
                    "unit": val_item.get("unit"),
                    "source": _clean_source(val_item.get("source")),
                    "evidence": val_item.get("evidence"),
                })
            else:
                conflicting_values.append(val_item)
    else:
        conflicting_values = []

    return {
        "id": conf_id,
        "attribute_id": attr_id,
        "attribute_name": attr_name,
        "description": desc,
        "conflicting_values": conflicting_values,
        "status": status,
    }


def transform_and_sanitize_payload(raw_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Transform raw AI Engine or external data dictionary into a dictionary strictly matching
    the canonical backend Product schema, discarding extraneous fields (e.g. delivery_fields).
    """
    if not isinstance(raw_dict, dict):
        return raw_dict

    product_id = str(raw_dict.get("product_id") or "")

    # Transform attributes
    raw_attrs = raw_dict.get("attributes", [])
    if isinstance(raw_attrs, list):
        transformed_attrs = [_transform_attribute(a, idx, product_id) for idx, a in enumerate(raw_attrs)]
    else:
        transformed_attrs = raw_attrs

    # Transform conflicts
    raw_confs = raw_dict.get("conflicts", [])
    if isinstance(raw_confs, list):
        transformed_confs = [_transform_conflict(c, idx, product_id) for idx, c in enumerate(raw_confs)]
    else:
        transformed_confs = raw_confs

    sanitized: Dict[str, Any] = {
        "product_id": raw_dict.get("product_id"),
        "product_name": raw_dict.get("product_name"),
        "category": raw_dict.get("category"),
        "manufacturer": raw_dict.get("manufacturer"),
        "brand": raw_dict.get("brand"),
        "completeness_score": raw_dict.get("completeness_score"),
        "overall_confidence": raw_dict.get("overall_confidence"),
        "attributes": transformed_attrs,
        "conflicts": transformed_confs,
        "review_required": raw_dict.get("review_required"),
    }

    return sanitized


def validate_member1_output(raw_data: Union[Dict[str, Any], str]) -> Product:
    """
    Validate raw structured data received from Member 1 / AI Engine against the canonical Product contract.
    Transforms AI Engine specifics (e.g. source_1/source_2 conflicts, delivery_fields, source.field)
    into the canonical backend format before strict Pydantic validation.

    Accepts:
        raw_data: Dict or JSON string representing extracted product data.

    Returns:
        Product: Validated canonical Pydantic Product model.

    Raises:
        Member1ValidationError: If data fails contract schema validation.
    """
    try:
        if isinstance(raw_data, str):
            raw_dict = json.loads(raw_data)
        elif isinstance(raw_data, dict):
            raw_dict = raw_data
        else:
            raise Member1ValidationError(
                f"Expected dictionary or JSON string from Member 1, received {type(raw_data).__name__}"
            )

        sanitized_dict = transform_and_sanitize_payload(raw_dict)
        return Product.model_validate(sanitized_dict)
    except json.JSONDecodeError as e:
        raise Member1ValidationError(f"Invalid JSON string from Member 1: {str(e)}") from e
    except ValidationError as e:
        formatted_errors = []
        for err in e.errors():
            loc = " -> ".join(str(item) for item in err.get("loc", []))
            msg = err.get("msg", "")
            formatted_errors.append(f"Field '{loc}': {msg}")

        summary_msg = "Member 1 data failed ProductIQ contract validation:\n" + "\n".join(formatted_errors)
        raise Member1ValidationError(summary_msg, errors=e.errors()) from e

