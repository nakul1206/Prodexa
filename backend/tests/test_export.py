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


def test_export_product_csv_route(client):
    """Test GET /api/products/{id}/export.csv returns CSV attachment with MANUFACTURER_NAME and BRAND_NAME."""
    import csv, io
    response = client.get("/api/products/HV-200/export.csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers.get("content-type", "")
    assert response.headers.get("content-disposition") == 'attachment; filename="HV-200_export.csv"'

    reader = csv.DictReader(io.StringIO(response.text))
    row = next(reader)
    assert row.get("MANUFACTURER_NAME") == "Example Industries"
    assert row.get("BRAND_NAME") == "Example Brand"
    assert row.get("Product Name") == "Hydraulic Valve HV-200"


def test_export_product_format_csv_query_param(client):
    """Test GET /api/products/{id}/export?format=csv returns CSV attachment."""
    import csv, io
    response = client.get("/api/products/HV-200/export?format=csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers.get("content-type", "")
    assert response.headers.get("content-disposition") == 'attachment; filename="HV-200_export.csv"'

    reader = csv.DictReader(io.StringIO(response.text))
    row = next(reader)
    assert row.get("MANUFACTURER_NAME") == "Example Industries"
    assert row.get("BRAND_NAME") == "Example Brand"


def test_export_csv_not_found(client):
    """Test GET /api/products/DOES-NOT-EXIST/export.csv returns 404."""
    response = client.get("/api/products/DOES-NOT-EXIST/export.csv")
    assert response.status_code == 404
    assert response.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }

