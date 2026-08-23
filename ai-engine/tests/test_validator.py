from app.validator import validate_attribute


def test_validate_attribute_numeric():
    assert validate_attribute("Weight", "10", "kg", "10") is True
    assert validate_attribute("Weight", "abc", "kg", "abc") is False
    assert validate_attribute("Flow Rate", "450", "L/min", "450") is True


def test_validate_attribute_negative():
    # Weight and Flow Rate shouldn't be negative
    assert validate_attribute("Weight", "-5", "kg", "-5") is False
    assert validate_attribute("Flow Rate", "-10", "L/min", "-10") is False


def test_validate_attribute_categorical_text():
    # Text attributes without units must validate as True if non-empty
    assert validate_attribute("Model", "CP-450", None, "CP-450") is True
    assert validate_attribute("Manufacturer", "FlowTech Dynamics", None, "FlowTech Dynamics") is True
    assert validate_attribute("Category", "Industrial Pumps", None, "Industrial Pumps") is True
    assert validate_attribute("Housing Material", "Stainless Steel 316", None, "Stainless Steel 316") is True
    assert validate_attribute("Country of Origin", "Germany", None, "Germany") is True

    # Empty or null categorical values should fail
    assert validate_attribute("Material", "", None, "") is False
    assert validate_attribute("Material", None, None, None) is False
    assert validate_attribute("Material", "N/A", None, "N/A") is False
