def validate_numeric(value: str) -> bool:
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False

def validate_attribute(name: str, value: str, unit: str, normalized_val: str) -> bool:
    if normalized_val is not None:
        if not validate_numeric(normalized_val):
            return False
        
        # Generic validation: prevent negative weight/length
        if name.lower() in ['weight', 'length', 'width', 'height']:
            if float(normalized_val) < 0:
                return False
                
    return True
