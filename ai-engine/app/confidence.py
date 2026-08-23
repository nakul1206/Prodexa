from app.schemas import Attribute, Conflict
from typing import List

def calculate_field_confidence(source_reliability: int, status: str) -> int:
    base = source_reliability
    if status == "verified":
        pass
    elif status == "inferred":
        base -= 20
    elif status == "conflict":
        base -= 50
    elif status == "review":
        base -= 40
    elif status == "missing":
        base = 0
    return max(0, min(100, base))

def calculate_completeness(attributes: List[Attribute], core_fields_populated: int = 4) -> int:
    # Base Score
    base_score = min(core_fields_populated / 4.0, 1.0) * 50.0
    
    # Richness Score
    populated_attributes = set()
    for attr in attributes:
        if attr.value and attr.status != "missing":
            populated_attributes.add(attr.name)
            
    attribute_count = len(populated_attributes)
    richness_score = min(attribute_count / 10.0, 1.0) * 50.0
        
    return int(round(base_score + richness_score))

def calculate_overall_confidence(attributes: List[Attribute], conflicts: List[Conflict]) -> int:
    if not attributes:
        return 0
        
    total_conf = sum(attr.confidence for attr in attributes)
    avg_conf = total_conf / len(attributes)
    
    # Proportional penalties
    penalty = 0.0
    
    # Conflict penalty: scaled by conflict ratio vs total attributes
    if conflicts:
        conflict_ratio = min(1.0, len(conflicts) / max(1, len(attributes)))
        penalty += conflict_ratio * 30.0 + min(len(conflicts) * 5.0, 15.0)
    
    # Review status penalty: scaled proportionally by review-status ratio
    review_count = sum(1 for a in attributes if a.status == "review")
    if review_count > 0:
        review_ratio = review_count / len(attributes)
        penalty += review_ratio * 10.0
    
    overall = int(round(avg_conf - penalty))
    return max(0, min(100, overall))
