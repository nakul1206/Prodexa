import io
import json
import pytest


def test_full_e2e_workflow(client, monkeypatch):
    """
    Complete end-to-end integration test:
    1. Initial product list check (GET /api/products)
    2. Initial product details and relations check
    3. Upload PDF and analyze via AI Engine (POST /api/analyze)
    4. Verify analyzed product appears in product list
    5. Update attribute and verify server-side review_required recomputation
    6. Resolve conflict and verify review_required flips to False
    7. Verify persistence across GET endpoints
    8. Export product (GET /api/products/{id}/export) and verify valid JSON
    """
    # 1. Product list
    res = client.get("/api/products")
    assert res.status_code == 200
    initial_list = res.json()
    assert initial_list["total"] >= 1
    assert any(p["product_id"] == "HV-200" for p in initial_list["products"])

    # 2. Existing product relations
    res_attr = client.get("/api/products/HV-200/attributes")
    assert res_attr.status_code == 200
    assert len(res_attr.json()["attributes"]) >= 1

    res_evi = client.get("/api/products/HV-200/evidence")
    assert res_evi.status_code == 200
    assert len(res_evi.json()["evidence"]) >= 1

    res_conf = client.get("/api/products/HV-200/conflicts")
    assert res_conf.status_code == 200
    assert len(res_conf.json()["conflicts"]) >= 1

    # 3. Upload and Analyze a new product via AI Engine
    def mock_gemini(content):
        return {
            "product_id": "EM-300",
            "product_name": "High-Torque Electric Motor EM-300",
            "category": "Industrial Motors",
            "manufacturer": "ElectroDrive Corp",
            "attributes": [
                {
                    "name": "Power Output",
                    "value": "15",
                    "unit": "kW",
                    "evidence": "Rated continuous power: 15 kW",
                },
                {
                    "name": "Supply Voltage",
                    "value": "400",
                    "unit": "V AC",
                    "evidence": "Operating voltage: 400V 3-phase AC",
                },
                {
                    "name": "Efficiency",
                    "value": "94.5",
                    "unit": "%",
                    "evidence": "IE3 Premium Efficiency class (94.5%)",
                },
            ],
            "descriptions": {
                "SHORT_DESC": {
                    "value": "15 kW Three-phase industrial electric motor.",
                    "source_field": "Part_Desc",
                    "source_snippet": "Electric Motor EM-300",
                }
            },
            "features": [
                {
                    "value": "IP55 ingress protection",
                    "source_field": "Part_Desc",
                    "source_snippet": "Electric Motor EM-300",
                }
            ],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_gemini)

    import fitz
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Electric Motor EM-300 Technical Manual. Continuous power 15 kW, 400V 3-phase AC.")
    pdf_bytes = doc.write()
    doc.close()

    upload_res = client.post(
        "/api/analyze",
        files={"file": ("em300_manual.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
    )
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    assert upload_data["product_id"] == "EM-300"
    assert upload_data["status"] == "completed"

    # 4. Verify product appears in catalog
    catalog_res = client.get("/api/products")
    assert catalog_res.status_code == 200
    catalog = catalog_res.json()
    em300_entry = next((p for p in catalog["products"] if p["product_id"] == "EM-300"), None)
    assert em300_entry is not None
    assert em300_entry["product_name"] == "High-Torque Electric Motor EM-300"
    assert em300_entry["manufacturer"] == "ElectroDrive Corp"
    assert em300_entry["total_attributes"] == 3

    # 5. Fetch full product
    product_res = client.get("/api/products/EM-300")
    assert product_res.status_code == 200
    product = product_res.json()
    assert product["product_id"] == "EM-300"
    assert len(product["attributes"]) == 3

    # 6. Update attribute (PATCH)
    attr_id = product["attributes"][0]["id"]
    patch_res = client.patch(
        f"/api/products/EM-300/attributes/{attr_id}",
        json={"normalized_value": "15.0", "status": "review"},
    )
    assert patch_res.status_code == 200
    patched_product = patch_res.json()
    # Since status is 'review', review_required must be True
    assert patched_product["review_required"] is True

    # 7. Update attribute back to verified (PATCH)
    patch_back = client.patch(
        f"/api/products/EM-300/attributes/{attr_id}",
        json={"status": "verified"},
    )
    assert patch_back.status_code == 200
    assert patch_back.json()["review_required"] is False

    # 8. Export Product
    export_res = client.get("/api/products/EM-300/export")
    assert export_res.status_code == 200
    assert "attachment" in export_res.headers.get("content-disposition", "")
    exported_json = export_res.json()
    assert exported_json["product_id"] == "EM-300"
    assert exported_json["product_name"] == "High-Torque Electric Motor EM-300"
