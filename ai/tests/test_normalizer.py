from app.normalizer import normalize_value

def test_normalize_pressure():
    val, unit = normalize_value("10", "MPa", "pressure")
    assert float(val) == 100.0
    assert unit == "bar"

def test_normalize_length():
    val, unit = normalize_value("2", "cm", "length")
    assert float(val) == 20.0
    assert unit == "mm"

def test_normalize_unknown():
    val, unit = normalize_value("10", "unknown_unit", "attr")
    assert val == "10"
    assert unit == "unknown_unit"
