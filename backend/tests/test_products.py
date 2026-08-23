def test_get_products_list(client):
    """Test GET /api/products returns product list."""
    response = client.get("/api/products")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "products" in data
    assert data["total"] == 1
    assert data["products"][0]["product_id"] == "HV-200"
    assert data["products"][0]["total_attributes"] == 5
    assert data["products"][0]["total_conflicts"] == 1


def test_get_product_hv200(client):
    """Test GET /api/products/HV-200 returns complete canonical product data."""
    response = client.get("/api/products/HV-200")
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == "HV-200"
    assert data["product_name"] == "Hydraulic Valve HV-200"
    assert data["category"] == "Industrial Valve"
    assert data["manufacturer"] == "Example Industries"
    assert data["completeness_score"] == 100
    assert data["overall_confidence"] == 89
    assert data["review_required"] is True
    assert len(data["attributes"]) == 5
    assert len(data["conflicts"]) == 1

    # Check attribute structure
    attr = data["attributes"][0]
    assert attr["id"] == "attr_001"
    assert attr["name"] == "Maximum Pressure"
    assert attr["value"] == "200"
    assert attr["unit"] == "bar"
    assert attr["confidence"] == 98
    assert attr["status"] == "verified"
    assert attr["source"]["file"] == "datasheet.pdf"
    assert attr["source"]["page"] == 4
    assert attr["evidence"] == "Maximum operating pressure: 200 bar"

    # Check conflict structure
    conflict = data["conflicts"][0]
    assert conflict["id"] == "conf_001"
    assert conflict["attribute_name"] == "Maximum Pressure"
    assert conflict["status"] == "review"
    assert len(conflict["conflicting_values"]) == 2
    assert conflict["conflicting_values"][0]["value"] == "200 bar"
    assert conflict["conflicting_values"][0]["source"]["file"] == "website"
    assert conflict["conflicting_values"][1]["value"] == "250 bar"
    assert conflict["conflicting_values"][1]["source"]["file"] == "catalog.pdf"
    assert conflict["conflicting_values"][1]["source"]["page"] == 7


def test_get_product_attributes(client):
    """Test GET /api/products/HV-200/attributes returns 5 attributes."""
    response = client.get("/api/products/HV-200/attributes")
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == "HV-200"
    assert data["total"] == 5
    assert len(data["attributes"]) == 5


def test_get_product_evidence(client):
    """Test GET /api/products/HV-200/evidence returns 5 evidence records."""
    response = client.get("/api/products/HV-200/evidence")
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == "HV-200"
    assert data["total"] == 5
    assert len(data["evidence"]) == 5
    assert data["evidence"][0]["evidence"] == "Maximum operating pressure: 200 bar"
    assert data["evidence"][0]["source"]["file"] == "datasheet.pdf"


def test_get_product_conflicts(client):
    """Test GET /api/products/HV-200/conflicts returns 1 conflict."""
    response = client.get("/api/products/HV-200/conflicts")
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == "HV-200"
    assert data["total"] == 1
    assert len(data["conflicts"]) == 1
    assert data["conflicts"][0]["attribute_name"] == "Maximum Pressure"


def test_get_product_not_found(client):
    """Test GET /api/products/DOES-NOT-EXIST returns 404 with standard error format."""
    response = client.get("/api/products/DOES-NOT-EXIST")
    assert response.status_code == 404
    assert response.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }


def test_get_product_attributes_not_found(client):
    """Test GET /api/products/DOES-NOT-EXIST/attributes returns 404."""
    response = client.get("/api/products/DOES-NOT-EXIST/attributes")
    assert response.status_code == 404
    assert response.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }


def test_get_product_evidence_not_found(client):
    """Test GET /api/products/DOES-NOT-EXIST/evidence returns 404."""
    response = client.get("/api/products/DOES-NOT-EXIST/evidence")
    assert response.status_code == 404
    assert response.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }


def test_get_product_conflicts_not_found(client):
    """Test GET /api/products/DOES-NOT-EXIST/conflicts returns 404."""
    response = client.get("/api/products/DOES-NOT-EXIST/conflicts")
    assert response.status_code == 404
    assert response.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }
