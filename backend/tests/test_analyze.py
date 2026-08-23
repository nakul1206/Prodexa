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

def _create_test_pdf(text: str = "") -> bytes:
    """Helper to generate a valid PDF with embedded text for testing."""
    import fitz
    doc = fitz.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes


def test_analyze_valid_pdf_upload(client, monkeypatch):
    """Test POST /api/analyze with valid text-based PDF file invoking AI pipeline without triggering OCR."""
    ocr_called = []
    def track_ocr(page):
        ocr_called.append(True)
        return ""
    monkeypatch.setattr("services.ai_engine._ocr_page_fallback", track_ocr)

    def mock_gemini_extraction(source_content):
        # Assert Gemini receives non-empty extracted text
        assert "Centrifugal Pump CP-450" in source_content.get("full_text", "")
        return {
            "product_id": "CP-450",
            "product_name": "Centrifugal Pump CP-450",
            "category": "Industrial Pumps",
            "manufacturer": "FlowTech Dynamics",
            "attributes": [
                {
                    "name": "Flow Rate",
                    "value": "450",
                    "unit": "L/min",
                    "evidence": "Rated flow capacity: 450 L/min",
                },
                {
                    "name": "Maximum Head",
                    "value": "35",
                    "unit": "m",
                    "evidence": "Maximum delivery head: 35 meters",
                },
            ],
            "descriptions": {
                "SHORT_DESC": {
                    "value": "High-efficiency industrial centrifugal pump.",
                    "source_field": "Part_Desc",
                    "source_snippet": "Centrifugal Pump CP-450",
                }
            },
            "features": [
                {
                    "value": "Corrosion resistant impeller",
                    "source_field": "Part_Desc",
                    "source_snippet": "Centrifugal Pump CP-450",
                }
            ],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_gemini_extraction)

    # Create a PDF with embedded text >= 20 chars so OCR fallback is not needed
    test_pdf = _create_test_pdf("Centrifugal Pump CP-450 Technical Specifications Sheet. Rated capacity 450 L/min.")
    files = {"file": ("cp450_datasheet.pdf", io.BytesIO(test_pdf), "application/pdf")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 200
    assert len(ocr_called) == 0  # Confirms OCR was NOT invoked unnecessarily on text-bearing PDF
    data = response.json()
    assert data["product_id"] == "CP-450"
    assert data["status"] == "completed"

    # Verify that the analyzed product is retrievable via GET
    get_res = client.get("/api/products/CP-450")
    assert get_res.status_code == 200
    pdata = get_res.json()
    assert pdata["product_id"] == "CP-450"
    assert pdata["product_name"] == "Centrifugal Pump CP-450"
    assert len(pdata["attributes"]) == 2
    assert pdata["attributes"][0]["name"] == "Flow Rate"


def test_analyze_scanned_pdf_triggers_ocr_fallback(client, monkeypatch):
    """Test that a scanned/image PDF with sparse embedded text triggers per-page OCR fallback."""
    ocr_called = []

    def mock_ocr(page):
        ocr_called.append(getattr(page, "number", 0) + 1)
        return "OCR Extracted Text: FlowTech Pump CP-450, 450 L/min flow rate, 35m head"

    monkeypatch.setattr("services.ai_engine._ocr_page_fallback", mock_ocr)

    gemini_received = []

    def mock_gemini_extraction(source_content):
        # Assert Gemini receives the OCR-extracted text
        gemini_received.append(source_content)
        assert "OCR Extracted Text" in source_content.get("full_text", "")
        return {
            "product_id": "CP-450-OCR",
            "product_name": "Centrifugal Pump CP-450 (OCR)",
            "category": "Industrial Pumps",
            "manufacturer": "FlowTech Dynamics",
            "attributes": [
                {
                    "name": "Flow Rate",
                    "value": "450",
                    "unit": "L/min",
                    "evidence": "450 L/min flow rate",
                }
            ],
            "descriptions": {},
            "features": [],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_gemini_extraction)

    # Create blank/image page PDF (< 20 chars embedded text)
    scanned_pdf = _create_test_pdf("")
    files = {"file": ("scanned_cp450.pdf", io.BytesIO(scanned_pdf), "application/pdf")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 200
    assert len(ocr_called) == 1  # OCR fallback was called for page 1
    assert len(gemini_received) == 1
    assert "OCR Extracted Text" in gemini_received[0]["full_text"]
    data = response.json()
    assert data["product_id"] == "CP-450-OCR"


def test_analyze_blank_pdf_returns_no_text_extracted_error(client):
    """Test that a truly blank PDF with no embedded text and no OCR result returns 422 NO_TEXT_EXTRACTED."""
    blank_pdf = _create_test_pdf("")
    files = {"file": ("blank_document.pdf", io.BytesIO(blank_pdf), "application/pdf")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 422
    data = response.json()
    assert data["code"] == "NO_TEXT_EXTRACTED"
    assert "No extractable text" in data["error"]


def test_analyze_pdf_missing_api_key(client, monkeypatch):
    """Test POST /api/analyze returns 500 ANALYSIS_FAILED when GROQ_API_KEY is not configured."""
    monkeypatch.setattr("app.config.GROQ_API_KEY", "")
    monkeypatch.setattr("app.gemini_client.GROQ_API_KEY", "")

    # Unique content that won't match any pre-existing cache file
    test_pdf = _create_test_pdf("Unique Document Nonce 998877 Content for Missing Key Test")
    files = {"file": ("unique_unknown_doc.pdf", io.BytesIO(test_pdf), "application/pdf")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 500
    data = response.json()
    assert data["code"] == "ANALYSIS_FAILED"
    assert "GROQ_API_KEY" in data["error"]


def test_analyze_empty_file(client):
    """Test POST /api/analyze rejects empty file with HTTP 400."""
    files = {"file": ("empty.pdf", io.BytesIO(b""), "application/pdf")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 400
    data = response.json()
    assert data["code"] == "INVALID_FILE"


def test_analyze_valid_csv_batch_upload(client, monkeypatch):
    """Test POST /api/analyze with valid CSV file processing multiple products."""
    def mock_gemini(source_content):
        part_num = source_content.get("Mfg_Part_Num", "PN-001")
        return {
            "product_id": part_num,
            "product_name": f"Product {part_num}",
            "category": "Abrasives",
            "manufacturer": source_content.get("Part_Manuf", "Test Manuf"),
            "attributes": [
                {
                    "name": "Grit",
                    "value": "80",
                    "unit": "P",
                    "evidence": "P80",
                }
            ],
            "descriptions": {},
            "features": [],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_gemini)

    csv_content = (
        "Mfg_Part_Num,Part_Desc,E1_Brand,Unilog_Brand,DIB_Brand,Part_Manuf\n"
        "DCB518ASTS06G,Diablo 1/2\"x18\" Sanding Belt 6pc,-- Unbranded --,-- No Unilog Brand --,-- No DIB Brand --,Freud Inc\n"
        "3MABR-7100075678,3M 775L Stikit Film P150,-- Unbranded --,-- No Unilog Brand --,-- No DIB Brand --,3M\n"
    ).encode("utf-8")

    files = {"file": ("products_input.csv", io.BytesIO(csv_content), "text/csv")}
    response = client.post("/api/analyze", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["is_batch"] is True
    assert data["processed"] == 2
    assert data["failed"] == 0
    assert "DCB518ASTS06G" in data["product_ids"]
    assert "3MABR-7100075678" in data["product_ids"]

    # Verify products are queryable
    get_res = client.get("/api/products/DCB518ASTS06G")
    assert "DCB518ASTS06G" in get_res.json()["product_name"] or "Diablo" in get_res.json()["product_name"]


def test_analyze_csv_with_partial_row_failures(client, monkeypatch):
    """Test POST /api/analyze with CSV containing a failing row continues processing remaining rows."""
    call_count = 0

    def mock_gemini_with_failure(source_content):
        nonlocal call_count
        call_count += 1
        part_num = source_content.get("Mfg_Part_Num", "")
        if part_num == "FAIL-ROW":
            raise ValueError("Intentional AI extraction failure on bad row")
        return {
            "product_id": part_num,
            "product_name": f"Product {part_num}",
            "category": "Tools",
            "manufacturer": "Maker",
            "attributes": [],
            "descriptions": {},
            "features": [],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_gemini_with_failure)

    csv_content = (
        "Mfg_Part_Num,Part_Desc,E1_Brand,Unilog_Brand,DIB_Brand,Part_Manuf\n"
        "GOOD-ROW-1,Good Product 1,Brand,Brand,Brand,Maker\n"
        "FAIL-ROW,Failing Product,Brand,Brand,Brand,Maker\n"
        "GOOD-ROW-2,Good Product 2,Brand,Brand,Brand,Maker\n"
    ).encode("utf-8")

    files = {"file": ("mixed_input.csv", io.BytesIO(csv_content), "text/csv")}
    response = client.post("/api/analyze", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["is_batch"] is True
    assert data["processed"] == 2
    assert data["failed"] == 1
    assert "GOOD-ROW-1" in data["product_ids"]
    assert "GOOD-ROW-2" in data["product_ids"]
    assert len(data["errors"]) == 1
    assert data["errors"][0]["part_num"] == "FAIL-ROW"


def test_analyze_invalid_file_extension(client):
    """Test POST /api/analyze rejects non-PDF/non-CSV files with HTTP 400 and INVALID_FILE."""
    files = {"file": ("manual.txt", io.BytesIO(b"Hello world"), "text/plain")}

    response = client.post("/api/analyze", files=files)
    assert response.status_code == 400
    data = response.json()
    assert data["code"] == "INVALID_FILE"
    assert "PDF" in data["error"] or "CSV" in data["error"]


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
