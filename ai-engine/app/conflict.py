from app.schemas import Attribute, Conflict
from typing import List, Dict

def detect_conflicts(attributes: List[Attribute]) -> List[Conflict]:
    conflicts = []
    # Group by attribute name
    grouped: Dict[str, List[Attribute]] = {}
    for attr in attributes:
        grouped.setdefault(attr.name, []).append(attr)
        
    for name, attrs in grouped.items():
        if len(attrs) > 1:
            # Check for differing normalized values
            first_val = attrs[0].normalized_value or attrs[0].value
            for other in attrs[1:]:
                other_val = other.normalized_value or other.value
                if first_val != other_val:
                    conflicts.append(
                        Conflict(
                            attribute_name=name,
                            source_1=attrs[0].source,
                            value_1=str(first_val) if first_val is not None else "",
                            source_2=other.source,
                            value_2=str(other_val) if other_val is not None else "",
                            resolution_status="review"
                        )
                    )
                    attrs[0].status = "conflict"
                    other.status = "conflict"
                    
    return conflicts
