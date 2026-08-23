NUMERIC_KEYWORDS = {
    "weight", "length", "width", "height", "depth", "diameter", "thickness",
    "power", "power output", "voltage", "supply voltage", "current", "flow rate", "flow",
    "head", "maximum head", "pressure", "operating pressure", "speed", "frequency",
    "torque", "rpm", "efficiency", "volume", "capacity"
}

NON_NEGATIVE_ATTRIBUTES = {
    "weight", "length", "width", "height", "depth", "diameter", "thickness",
    "flow rate", "flow", "power", "power output", "maximum head", "head",
    "operating pressure", "pressure", "rpm", "speed", "torque"
}


def validate_numeric(value: str) -> bool:
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def _is_numeric_attribute(name: str, unit: str = None) -> bool:
    if unit and str(unit).strip():
        return True
    name_clean = str(name).lower().strip().replace("_", " ")
    return name_clean in NUMERIC_KEYWORDS


def validate_attribute(name: str, value: str, unit: str, normalized_val: str) -> bool:
    if value is None or str(value).strip() in ("", "null", "None", "N/A", "undefined"):
        return False

    name_clean = str(name).lower().strip().replace("_", " ")
    check_val = normalized_val if normalized_val is not None else value

    if _is_numeric_attribute(name, unit):
        if not validate_numeric(check_val):
            return False
        
        num = float(check_val)
        if name_clean in NON_NEGATIVE_ATTRIBUTES and num < 0:
            return False
        return True

    # Categorical / text attributes (Model, Manufacturer, Category, Housing Material, Country of Origin, etc.)
    return bool(str(check_val).strip())
