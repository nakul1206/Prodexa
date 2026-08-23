from app.validator import validate_attribute

def test_validate_attribute_numeric():
    assert validate_attribute("Weight", "10", "kg", "10") == True
    assert validate_attribute("Weight", "abc", "kg", "abc") == False

def test_validate_attribute_negative():
    # Weight shouldn't be negative
    assert validate_attribute("Weight", "-5", "kg", "-5") == False
