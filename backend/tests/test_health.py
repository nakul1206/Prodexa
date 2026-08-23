def test_root_health(client):
    """Test GET / health check endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_docs(client):
    """Test OpenAPI specification is generated and valid."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "paths" in data
    assert "/api/products" in data["paths"]
    assert "/api/products/{product_id}" in data["paths"]
    assert "/api/products/{product_id}/export" in data["paths"]
    assert "/api/analyze" in data["paths"]
