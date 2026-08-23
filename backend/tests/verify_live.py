import io
import json
import urllib.error
import urllib.request

base_url = "http://127.0.0.1:8000"


def fetch(path, method="GET", data=None, headers=None):
    req = urllib.request.Request(f"{base_url}{path}", data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(req) as resp:
        content = resp.read()
        try:
            body = json.loads(content.decode("utf-8"))
        except Exception:
            body = content.decode("utf-8")
        return resp.status, dict(resp.info()), body


def run_checks():
    # 1. GET /docs
    s, h, d = fetch("/docs")
    assert s == 200 and "swagger" in d.lower()
    print("[OK] GET /docs -> 200 (Swagger UI available)")

    # 2. GET /api/products
    s, h, d = fetch("/api/products", headers={"Origin": "http://localhost:5173"})
    assert s == 200 and d["total"] >= 1
    assert h.get("access-control-allow-origin") == "http://localhost:5173"
    print("[OK] GET /api/products -> 200, total =", d["total"], "| CORS origin allowed")

    # 3. GET /api/products/HV-200
    s, h, d = fetch("/api/products/HV-200")
    assert s == 200 and d["product_id"] == "HV-200" and len(d["attributes"]) == 5
    print("[OK] GET /api/products/HV-200 -> 200, product_name =", d["product_name"])

    # 4. POST /api/analyze with PDF (multipart/form-data)
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<< /Title (Hydraulic Valve HV-200) >>\nendobj\n%%EOF"

    part_header = f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"datasheet.pdf\"\r\nContent-Type: application/pdf\r\n\r\n".encode(
        "utf-8"
    )
    part_footer = f"\r\n--{boundary}--\r\n".encode("utf-8")
    body_bytes = part_header + dummy_pdf + part_footer

    headers = {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Origin": "http://localhost:5173",
    }
    s, h, d = fetch("/api/analyze", method="POST", data=body_bytes, headers=headers)
    assert s == 200 and d["product_id"] == "HV-200" and d["status"] == "completed"
    print("[OK] POST /api/analyze (PDF upload) -> 200, product_id =", d["product_id"], "status =", d["status"])

    # 5. GET /api/products/{product_id} after analysis
    s, h, d = fetch(f"/api/products/{d['product_id']}")
    assert s == 200 and d["product_id"] == "HV-200" and len(d["attributes"]) == 5
    print("[OK] GET /api/products/{product_id} -> 200, retrieved canonical product successfully")

    # 6. GET /api/products/HV-200/attributes
    s, h, d = fetch("/api/products/HV-200/attributes")
    assert s == 200 and d["total"] == 5
    print("[OK] GET /api/products/HV-200/attributes -> 200, total =", d["total"])

    # 7. GET /api/products/HV-200/evidence
    s, h, d = fetch("/api/products/HV-200/evidence")
    assert s == 200 and d["total"] == 5
    print("[OK] GET /api/products/HV-200/evidence -> 200, total =", d["total"])

    # 8. GET /api/products/HV-200/conflicts
    s, h, d = fetch("/api/products/HV-200/conflicts")
    assert s == 200 and d["total"] == 1
    print("[OK] GET /api/products/HV-200/conflicts -> 200, total =", d["total"])

    # 9. GET /api/products/HV-200/export
    s, h, d = fetch("/api/products/HV-200/export")
    assert s == 200 and "HV-200_export.json" in h.get("content-disposition", "")
    print("[OK] GET /api/products/HV-200/export -> 200, attachment header =", h.get("content-disposition"))

    # 10. Invalid file test (POST /api/analyze with .txt file)
    try:
        bad_part = f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"notes.txt\"\r\nContent-Type: text/plain\r\n\r\nhello\r\n--{boundary}--\r\n".encode(
            "utf-8"
        )
        fetch("/api/analyze", method="POST", data=bad_part, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        assert False, "Expected HTTP 400"
    except urllib.error.HTTPError as e:
        assert e.code == 400
        err_data = json.loads(e.read().decode("utf-8"))
        assert err_data["code"] == "INVALID_FILE"
        print("[OK] POST /api/analyze with invalid file (.txt) -> 400 INVALID_FILE:", err_data)

    # 11. Missing product test (GET /api/products/DOES-NOT-EXIST)
    try:
        fetch("/api/products/DOES-NOT-EXIST")
        assert False, "Expected HTTP 404"
    except urllib.error.HTTPError as e:
        assert e.code == 404
        err_data = json.loads(e.read().decode("utf-8"))
        assert err_data["code"] == "PRODUCT_NOT_FOUND"
        print("[OK] GET /api/products/DOES-NOT-EXIST -> 404 PRODUCT_NOT_FOUND:", err_data)

    print("\n==================================================")
    print("ALL LIVE INTEGRATION AND ENDPOINT TESTS PASSED!")
    print("==================================================")


if __name__ == "__main__":
    run_checks()
