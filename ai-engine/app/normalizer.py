from typing import Tuple, Optional

def normalize_value(value: str, unit: Optional[str], attribute_name: str) -> Tuple[Optional[str], Optional[str]]:
    if not value:
        return None, None
    if not unit:
        return value, None
        
    unit = unit.strip().lower()
    try:
        float_val = float(value)
    except ValueError:
        return value, unit
        
    # Pressure
    if unit in ['mpa', 'bar', 'psi']:
        if unit == 'mpa':
            return str(float_val * 10), 'bar'
        elif unit == 'psi':
            return str(float_val * 0.0689476), 'bar'
        return str(float_val), 'bar'
        
    # Length
    if unit in ['mm', 'cm', 'm', 'inch', 'in']:
        if unit == 'mm':
            return str(float_val), 'mm'
        elif unit == 'cm':
            return str(float_val * 10), 'mm'
        elif unit == 'm':
            return str(float_val * 1000), 'mm'
        elif unit in ['inch', 'in']:
            return str(float_val * 25.4), 'mm'
            
    # Temperature
    if unit in ['°c', 'c', '°f', 'f']:
        if unit in ['°f', 'f']:
            celsius = (float_val - 32) * 5.0/9.0
            return str(round(celsius, 2)), '°c'
        return str(float_val), '°c'
        
    # Weight
    if unit in ['kg', 'g', 'lb']:
        if unit == 'g':
            return str(float_val / 1000), 'kg'
        elif unit == 'lb':
            return str(float_val * 0.453592), 'kg'
        return str(float_val), 'kg'
        
    # Unknown unit
    return value, unit
