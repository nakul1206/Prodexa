def test_cors_headers_on_get(client):
    """Test CORS headers are returned when Origin is provided."""
    headers = {
        "Origin": "http://localhost:5173",
    }
    response = client.get("/api/products", headers=headers)
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_cors_preflight_options(client):
    """Test CORS preflight OPTIONS request for frontend API endpoints."""
    headers = {
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type",
    }
    response = client.options("/api/analyze", headers=headers)
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "POST" in response.headers.get("access-control-allow-methods", "")


def test_cors_127_origin(client):
    """Test CORS headers are also returned for 127.0.0.1:5173 origin."""
    headers = {
        "Origin": "http://127.0.0.1:5173",
    }
    response = client.get("/api/products/HV-200", headers=headers)
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://127.0.0.1:5173"
