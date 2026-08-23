import pytest


def test_update_attribute_success(client):
    """Test successful PATCH /api/products/{product_id}/attributes/{attr_id}."""
    payload = {
        "normalized_value": "5.0",
        "status": "verified",
    }
    res = client.patch("/api/products/HV-200/attributes/attr_004", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["product_id"] == "HV-200"

    # Find the updated attribute in the product response
    attr = next((a for a in data["attributes"] if a["id"] == "attr_004"), None)
    assert attr is not None
    assert attr["normalized_value"] == "5.0"
    assert attr["status"] == "verified"

    # Verify persistence via separate GET call
    get_res = client.get("/api/products/HV-200/attributes")
    assert get_res.status_code == 200
    get_attr = next((a for a in get_res.json()["attributes"] if a["id"] == "attr_004"), None)
    assert get_attr is not None
    assert get_attr["normalized_value"] == "5.0"
    assert get_attr["status"] == "verified"


def test_update_attribute_recomputes_review_required(client):
    """Test that server-side review_required transitions dynamically when attributes and conflicts are updated."""
    # Initially, HV-200 has review_required=True because conf_001 has status 'review'
    initial_res = client.get("/api/products/HV-200")
    assert initial_res.json()["review_required"] is True

    # 1. Resolve conflict conf_001
    resolve_res = client.post(
        "/api/products/HV-200/conflicts/conf_001/resolve",
        json={"status": "resolved", "value": "200 bar", "source": "website"},
    )
    assert resolve_res.status_code == 200
    # Note: attr_004 is 'inferred' (not review/conflict), all conflicts resolved -> review_required should be False
    assert resolve_res.json()["review_required"] is False

    # 2. Update an attribute to status 'review'
    flag_res = client.patch(
        "/api/products/HV-200/attributes/attr_001",
        json={"status": "review"},
    )
    assert flag_res.status_code == 200
    assert flag_res.json()["review_required"] is True

    # 3. Verify it back to 'verified'
    verify_res = client.patch(
        "/api/products/HV-200/attributes/attr_001",
        json={"status": "verified"},
    )
    assert verify_res.status_code == 200
    assert verify_res.json()["review_required"] is False


def test_update_attribute_product_not_found(client):
    """Test PATCH with non-existent product_id returns 404 PRODUCT_NOT_FOUND."""
    res = client.patch(
        "/api/products/NONEXISTENT-PROD/attributes/attr_001",
        json={"status": "verified"},
    )
    assert res.status_code == 404
    assert res.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }


def test_update_attribute_attribute_not_found(client):
    """Test PATCH with non-existent attr_id returns 404 ATTRIBUTE_NOT_FOUND."""
    res = client.patch(
        "/api/products/HV-200/attributes/attr_9999",
        json={"status": "verified"},
    )
    assert res.status_code == 404
    data = res.json()
    assert data["code"] == "ATTRIBUTE_NOT_FOUND"
    assert "attr_9999" in data["error"]


def test_update_attribute_invalid_payload(client):
    """Test PATCH rejects invalid confidence (>100) and invalid status with 422."""
    # Invalid confidence
    res1 = client.patch(
        "/api/products/HV-200/attributes/attr_001",
        json={"confidence": 120},
    )
    assert res1.status_code == 422

    # Invalid status
    res2 = client.patch(
        "/api/products/HV-200/attributes/attr_001",
        json={"status": "not_a_valid_status"},
    )
    assert res2.status_code == 422


def test_resolve_conflict_success(client):
    """Test successful POST /api/products/{product_id}/conflicts/{conflict_id}/resolve."""
    payload = {
        "resolved_value": "200 bar",
        "chosen_source": "website",
        "status": "resolved",
    }
    res = client.post("/api/products/HV-200/conflicts/conf_001/resolve", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["product_id"] == "HV-200"

    # Verify conflict status is 'resolved'
    conf = next((c for c in data["conflicts"] if c["id"] == "conf_001"), None)
    assert conf is not None
    assert conf["status"] == "resolved"

    # Verify persistence via separate GET call
    get_res = client.get("/api/products/HV-200/conflicts")
    assert get_res.status_code == 200
    get_conf = next((c for c in get_res.json()["conflicts"] if c["id"] == "conf_001"), None)
    assert get_conf is not None
    assert get_conf["status"] == "resolved"


def test_resolve_conflict_product_not_found(client):
    """Test POST resolve conflict with non-existent product_id returns 404 PRODUCT_NOT_FOUND."""
    res = client.post(
        "/api/products/NONEXISTENT-PROD/conflicts/conf_001/resolve",
        json={"status": "resolved"},
    )
    assert res.status_code == 404
    assert res.json() == {
        "error": "Product not found",
        "code": "PRODUCT_NOT_FOUND",
    }


def test_resolve_conflict_conflict_not_found(client):
    """Test POST resolve conflict with non-existent conflict_id returns 404 CONFLICT_NOT_FOUND."""
    res = client.post(
        "/api/products/HV-200/conflicts/conf_9999/resolve",
        json={"status": "resolved"},
    )
    assert res.status_code == 404
    data = res.json()
    assert data["code"] == "CONFLICT_NOT_FOUND"
    assert "conf_9999" in data["error"]
