def test_export_hv200(client):
    """Test GET /api/products/HV-200/export returns downloadable JSON attachment."""
    response = client.get("/api/products/HV-200/export")
    assert response.status_code == 200
    assert "application/json" in response.headers.get("content-type", "")
    assert response.headers.get("content-disposition") == 'attachment; filename="HV-200_export.json"'

    data = response.json()
    assert data["product_id"] == "HV-200"
    assert data["product_name"] == "Hydraulic Valve HV-200"
    assert data["completeness_score"] == 100
    assert data["overall_confidence"] == 89
    assert data["review_required"] is True
    assert len(data["attributes"]) == 5
    assert len(data["conflicts"]) == 1

    # Verify identical data structure to regular GET endpoint
    regular_res = client.get("/api/products/HV-200")
    assert regular_res.status_code == 200
    assert data == regular_res.json()


def test_export_not_found(client):
    """Test GET /api/products/DOES-NOT-EXIST/export returns 404 with standard error format."""
    response = client.get("/api/products/DOES-NOT-EXIST/export")
    assert response.status_code == 404
    assert response.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }
