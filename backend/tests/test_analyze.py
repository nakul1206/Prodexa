import copy
import io

SAMPLE_PRODUCT_PAYLOAD = {
    "product_id": "TEST-AUTOTEST-001",
    "product_name": "Digital Pressure Sensor DPS-10",
    "category": "Pressure Sensor",
    "manufacturer": "SensorTech Solutions",
    "completeness_score": 95,
    "overall_confidence": 92,
    "attributes": [
        {
            "id": "attr_dps_01",
            "name": "Pressure Range",
            "value": "0-10",
            "unit": "bar",
            "normalized_value": "0-10",
            "normalized_unit": "bar",
            "confidence": 99,
            "status": "verified",
            "source": {
                "file": "dps10_datasheet.pdf",
                "page": 1,
            },
            "evidence": "Pressure measuring range: 0 to 10 bar",
        },
        {
            "id": "attr_dps_02",
            "name": "Output Signal",
            "value": "4-20",
            "unit": "mA",
            "normalized_value": "4-20",
            "normalized_unit": "mA",
            "confidence": 95,
            "status": "verified",
            "source": {
                "file": "dps10_datasheet.pdf",
                "page": 2,
            },
            "evidence": "Analog output current: 4-20 mA",
        },
    ],
    "conflicts": [
        {
            "id": "conf_dps_01",
            "attribute_id": "attr_dps_01",
            "attribute_name": "Pressure Range",
            "description": "Catalog states 0-16 bar for optional variant",
            "conflicting_values": [
                {
                    "value": "0-10 bar",
                    "unit": "bar",
                    "source": {
                        "file": "dps10_datasheet.pdf",
                        "page": 1,
                    },
                    "evidence": "0-10 bar standard",
                },
                {
                    "value": "0-16 bar",
                    "unit": "bar",
                    "source": {
                        "file": "catalog.pdf",
                        "page": 12,
                    },
                    "evidence": "0-16 bar optional",
                },
            ],
            "status": "review",
        }
    ],
    "review_required": True,
}


# ==========================================
# 1. PDF File Upload Tests (Frontend Flow)
# ==========================================

def test_analyze_valid_pdf_upload(client):
    """Test POST /api/analyze with valid multipart/form-data PDF file."""
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<< /Title (Hydraulic Valve HV-200) >>\nendobj\n%%EOF"
    files = {"file": ("datasheet.pdf", io.BytesIO(dummy_pdf), "application/pdf")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == "HV-200"
    assert data["status"] == "completed"

    # Verify that the analyzed product is retrievable via GET
    get_res = client.get("/api/products/HV-200")
    assert get_res.status_code == 200
    pdata = get_res.json()
    assert pdata["product_id"] == "HV-200"
    assert len(pdata["attributes"]) == 5
    assert len(pdata["conflicts"]) == 1


def test_analyze_invalid_file_extension(client):
    """Test POST /api/analyze rejects non-PDF files with HTTP 400 and INVALID_FILE."""
    files = {"file": ("manual.txt", io.BytesIO(b"Hello world"), "text/plain")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 400
    data = response.json()
    assert data["code"] == "INVALID_FILE"
    assert "PDF" in data["error"]


def test_analyze_corrupted_pdf(client):
    """Test POST /api/analyze rejects corrupted PDF without %PDF header with HTTP 400."""
    files = {"file": ("corrupted.pdf", io.BytesIO(b"not a valid pdf"), "application/pdf")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 400
    data = response.json()
    assert data["code"] == "INVALID_FILE"


def test_analyze_null_manufacturer_and_page(client):
    """Test product with null manufacturer and null source page does not crash."""
    payload = copy.deepcopy(SAMPLE_PRODUCT_PAYLOAD)
    payload["product_id"] = "TEST-NULL-001"
    payload["manufacturer"] = None
    payload["attributes"][0]["source"]["page"] = None

    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200

    get_res = client.get("/api/products/TEST-NULL-001")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["manufacturer"] is None
    assert data["attributes"][0]["source"]["page"] is None


def test_analyze_inferred_attribute_status_preserved(client):
    """Test product with inferred attribute preserves status 'inferred'."""
    payload = copy.deepcopy(SAMPLE_PRODUCT_PAYLOAD)
    payload["product_id"] = "TEST-INFERRED-001"
    payload["attributes"][0]["status"] = "inferred"

    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200

    get_res = client.get("/api/products/TEST-INFERRED-001")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["attributes"][0]["status"] == "inferred"


# ==========================================
# 2. Structured JSON Ingestion Tests
# ==========================================

def test_analyze_valid_new_product(client):
    """Test POST /api/analyze persists a new product successfully."""
    response = client.post("/api/analyze", json=SAMPLE_PRODUCT_PAYLOAD)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["product_id"] == "TEST-AUTOTEST-001"


def test_analyze_get_persisted_product(client):
    """Test newly analyzed product is retrievable via GET /api/products/{id}."""
    # First persist
    post_res = client.post("/api/analyze", json=SAMPLE_PRODUCT_PAYLOAD)
    assert post_res.status_code == 200

    # Then retrieve
    get_res = client.get("/api/products/TEST-AUTOTEST-001")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["product_id"] == "TEST-AUTOTEST-001"
    assert data["product_name"] == "Digital Pressure Sensor DPS-10"
    assert len(data["attributes"]) == 2
    assert len(data["conflicts"]) == 1


def test_analyze_upsert_same_product(client):
    """Test POST /api/analyze with same product_id updates existing data without duplicate rows."""
    # First persist
    client.post("/api/analyze", json=SAMPLE_PRODUCT_PAYLOAD)

    # Modify payload
    updated_payload = copy.deepcopy(SAMPLE_PRODUCT_PAYLOAD)
    updated_payload["product_name"] = "Digital Pressure Sensor DPS-10 Pro"
    updated_payload["attributes"].append({
        "id": "attr_dps_03",
        "name": "Supply Voltage",
        "value": "24",
        "unit": "V DC",
        "normalized_value": "24",
        "normalized_unit": "V",
        "confidence": 98,
        "status": "verified",
        "source": {
            "file": "dps10_datasheet.pdf",
            "page": 3,
        },
        "evidence": "Power supply: 24V DC",
    })

    # Second persist
    update_res = client.post("/api/analyze", json=updated_payload)
    assert update_res.status_code == 200

    # Verify retrieval
    get_res = client.get("/api/products/TEST-AUTOTEST-001")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["product_name"] == "Digital Pressure Sensor DPS-10 Pro"
    assert len(data["attributes"]) == 3
    assert len(data["conflicts"]) == 1

    # Verify list count remains exactly 2 (HV-200 + TEST-AUTOTEST-001)
    list_res = client.get("/api/products")
    assert list_res.json()["total"] == 2


def test_analyze_invalid_confidence(client):
    """Test POST /api/analyze rejects confidence > 100 with HTTP 422."""
    invalid_payload = copy.deepcopy(SAMPLE_PRODUCT_PAYLOAD)
    invalid_payload["attributes"][0]["confidence"] = 150

    response = client.post("/api/analyze", json=invalid_payload)
    assert response.status_code == 422
    assert response.json() == {
        "error": "Validation failed",
        "code": "VALIDATION_ERROR",
    }


def test_analyze_invalid_status(client):
    """Test POST /api/analyze rejects unsupported attribute status with HTTP 422."""
    invalid_payload = copy.deepcopy(SAMPLE_PRODUCT_PAYLOAD)
    invalid_payload["attributes"][0]["status"] = "unsupported_status"

    response = client.post("/api/analyze", json=invalid_payload)
    assert response.status_code == 422
    assert response.json() == {
        "error": "Validation failed",
        "code": "VALIDATION_ERROR",
    }
