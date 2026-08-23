# Prodexa Backend — API Documentation & Frontend Handoff Guide

Welcome to the **Prodexa Backend API Documentation**. This document is designed for frontend developers, AI pipeline team members, and collaborators to easily understand, test, and integrate with the Prodexa backend services without needing to read Python or backend source code.


---

## Table of Contents

1. [Backend URLs & CORS](#backend-urls--cors)
2. [Environment Configuration (.env)](#environment-configuration-env)
3. [Quick Start — How to Run the Backend Locally](#quick-start--how-to-run-the-backend-locally)
4. [Running Automated Tests (pytest)](#running-automated-tests-pytest)
5. [ProductIQ Canonical Data Rules](#productiq-canonical-data-rules)
6. [Standard Error Format](#standard-error-format)
7. [Working Example Product (HV-200)](#working-example-product-hv-200)
8. [API Endpoints Reference](#api-endpoints-reference)
   - [1. GET / (Health Check)](#1-get--health-check)
   - [2. GET /api/products (List Products)](#2-get-apiproducts-list-products)
   - [3. GET /api/products/{product_id} (Full Product Details)](#3-get-apiproductsproduct_id-full-product-details)
   - [4. GET /api/products/{product_id}/attributes (Product Attributes)](#4-get-apiproductsproduct_idattributes-product-attributes)
   - [5. GET /api/products/{product_id}/evidence (Product Evidence Citations)](#5-get-apiproductsproduct_idevidence-product-evidence-citations)
   - [6. GET /api/products/{product_id}/conflicts (Product Conflicts)](#6-get-apiproductsproduct_idconflicts-product-conflicts)
   - [7. GET /api/products/{product_id}/export (Download JSON File)](#7-get-apiproductsproduct_idexport-download-json-file)
   - [8. POST /api/analyze (Ingest / Upsert Product Data)](#8-post-apianalyze-ingest--upsert-product-data)
9. [Architecture & AI Integration Boundary](#architecture--ai-integration-boundary)
10. [Frontend Integration Guide](#frontend-integration-guide)

---

## Backend URLs & CORS

- **Base URL:** `http://localhost:8000` (or `http://127.0.0.1:8000`)
- **Interactive Swagger API Documentation:** `http://localhost:8000/docs`
- **OpenAPI Schema (JSON):** `http://localhost:8000/openapi.json`

### CORS (Cross-Origin Resource Sharing)

FastAPI `CORSMiddleware` is configured to allow the frontend development server (Vite) by default:
- `http://localhost:5173`
- `http://127.0.0.1:5173`

Allowed HTTP Methods: `*` (GET, POST, OPTIONS, etc.)  
Allowed Headers: `*`  
Credentials: `true`

Allowed origins can also be dynamically customized via the `CORS_ORIGINS` environment variable in `.env`.

---

## Environment Configuration (.env)

The backend provides sensible defaults for local development and does not require an existing `.env` file to start. To customize settings, create a `.env` file in the `backend/` directory based on `.env.example`:

```env
# Server Configuration
PORT=8000
HOST=127.0.0.1

# Database Configuration (defaults to local SQLite productiq.db if unset)
DATABASE_URL=sqlite:///./productiq.db

# CORS Allowed Origins (comma-separated list for frontend dev servers)
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

---

## Quick Start — How to Run the Backend Locally

Follow these step-by-step instructions in Windows PowerShell to run the backend locally:

### 1. Open Terminal in the Backend Folder
```powershell
cd C:\Studies\ProductIQ\backend
```

### 2. (Optional) Activate the Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. (Optional) Install Dependencies
```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
```

### 4. Initialize Database & Seed Demo Data
To create all database tables and populate the canonical `HV-200` demo product into `productiq.db`:
```powershell
.\.venv\Scripts\python database\seed_mock_data.py
```
*(Running this script is idempotent and safe; it will never create duplicate records).*

### 5. Start the FastAPI Development Server
```powershell
.\.venv\Scripts\uvicorn main:app --reload --port 8000
```

### 6. Verify in Browser / Swagger UI
Open your browser and navigate to:
- **[http://localhost:8000/docs](http://localhost:8000/docs)** to test all endpoints interactively.
- **[http://localhost:8000/api/products/HV-200](http://localhost:8000/api/products/HV-200)** to view the live product.

### 7. How to Stop the Server
Press `Ctrl + C` in the PowerShell terminal window.

---

## Running Automated Tests (pytest)

The backend includes a test suite powered by `pytest` and FastAPI `TestClient`. Tests run against an isolated in-memory SQLite database so that local demo data (`productiq.db`) is never modified or corrupted.

### Run All Tests
```powershell
.\.venv\Scripts\pytest
```

### Run Tests in Verbose Mode
```powershell
.\.venv\Scripts\pytest -v
```

---

## ProductIQ Canonical Data Rules

> [!WARNING]
> **THESE FIELD NAMES AND STATUS VALUES ARE FROZEN.**
> The frontend and AI pipelines should strictly expect and send these exact field names, nested structures, and casing.

### Data Types & Value Constraints

- **`confidence`**: Integer between `0` and `100` (percentage score).
- **`completeness_score`**: Integer between `0` and `100` (percentage score).
- **`overall_confidence`**: Integer between `0` and `100` (percentage score).
- **`manufacturer`**: String or `null` (e.g. `"Example Industries"` or `null`).
- **`page`**: Integer or `null` (e.g. `4` or `null`).
- **`review_required`**: Boolean (`true` or `false`).
- **`source`**: Must always be an object containing `{ "file": "string", "page": integer | null }`.
- **`evidence`**: String containing exact excerpt text citing the source.
- **`conflicts`**: Array of conflict objects containing `id`, `attribute_name`, `status`, and `conflicting_values`.

### Allowed Attribute Status Values

The `status` field in any attribute **MUST** be one of these exact 5 lowercase strings:

1. `"verified"` — Attribute extracted with high confidence from a primary source.
2. `"inferred"` — Attribute deduced or calculated from context.
3. `"review"` — Low confidence or ambiguous extraction requiring human review.
4. `"conflict"` — Conflicting values detected across multiple documents.
5. `"missing"` — Expected attribute not found in the documents.

---

## Standard Error Format

Whenever an API request fails, the server returns a standardized error payload:

```json
{
  "error": "Human-readable description of the error",
  "code": "ERROR_CODE"
}
```

### Implemented Error Codes

| HTTP Status | Error Code | Description |
| :--- | :--- | :--- |
| `404 Not Found` | `PRODUCT_NOT_FOUND` | The requested `product_id` does not exist in the database. |
| `422 Unprocessable Entity` | `VALIDATION_ERROR` | The submitted JSON payload failed schema contract validation. |
| `500 Internal Server Error` | `INTERNAL_SERVER_ERROR` | An unexpected server or database error occurred. |

---

## Working Example Product (HV-200)

The backend comes pre-seeded with a complete industrial valve product: **`HV-200`**.

### How to Fetch
`GET http://localhost:8000/api/products/HV-200`

### Complete Canonical JSON Response
```json
{
  "product_id": "HV-200",
  "product_name": "Hydraulic Valve HV-200",
  "category": "Industrial Valve",
  "manufacturer": "Example Industries",
  "completeness_score": 100,
  "overall_confidence": 89,
  "attributes": [
    {
      "id": "attr_001",
      "name": "Maximum Pressure",
      "value": "200",
      "unit": "bar",
      "normalized_value": "200",
      "normalized_unit": "bar",
      "confidence": 98,
      "status": "verified",
      "source": {
        "file": "datasheet.pdf",
        "page": 4
      },
      "evidence": "Maximum operating pressure: 200 bar"
    },
    {
      "id": "attr_002",
      "name": "Material",
      "value": "SS316",
      "unit": null,
      "normalized_value": "SS316",
      "normalized_unit": null,
      "confidence": 94,
      "status": "verified",
      "source": {
        "file": "datasheet.pdf",
        "page": 2
      },
      "evidence": "Body material: Stainless Steel 316 (SS316)"
    },
    {
      "id": "attr_003",
      "name": "Operating Temperature",
      "value": "-20 to 120",
      "unit": "°C",
      "normalized_value": "-20 to 120",
      "normalized_unit": "°C",
      "confidence": 91,
      "status": "verified",
      "source": {
        "file": "datasheet.pdf",
        "page": 4
      },
      "evidence": "Operating temperature range: -20°C to 120°C"
    },
    {
      "id": "attr_004",
      "name": "Weight",
      "value": "4.8",
      "unit": "kg",
      "normalized_value": "4.8",
      "normalized_unit": "kg",
      "confidence": 63,
      "status": "inferred",
      "source": {
        "file": "catalog.pdf",
        "page": 7
      },
      "evidence": "Approximate unit shipping weight: 4.8 kg"
    },
    {
      "id": "attr_005",
      "name": "Certification",
      "value": "ISO 9001",
      "unit": null,
      "normalized_value": "ISO 9001",
      "normalized_unit": null,
      "confidence": 97,
      "status": "verified",
      "source": {
        "file": "spec_sheet.pdf",
        "page": 1
      },
      "evidence": "Manufactured under ISO 9001 certified quality management"
    }
  ],
  "conflicts": [
    {
      "id": "conf_001",
      "attribute_id": null,
      "attribute_name": "Maximum Pressure",
      "description": null,
      "conflicting_values": [
        {
          "value": "200 bar",
          "unit": null,
          "source": {
            "file": "website",
            "page": null
          },
          "evidence": null
        },
        {
          "value": "250 bar",
          "unit": null,
          "source": {
            "file": "catalog.pdf",
            "page": 7
          },
          "evidence": null
        }
      ],
      "status": "review"
    }
  ],
  "review_required": true
}
```

---

## API Endpoints Reference

---

### 1. GET / (Health Check)
- **Method:** `GET`
- **URL:** `http://localhost:8000/`
- **Purpose:** Quick health check to verify the backend server is running.

#### Success Response (`200 OK`)
```json
{
  "status": "ok"
}
```

---

### 2. GET /api/products (List Products)
- **Method:** `GET`
- **URL:** `http://localhost:8000/api/products`
- **Purpose:** Retrieve a lightweight list of all products in the database with summary metrics (useful for product catalog tables and cards).

#### Success Response (`200 OK`)
```json
{
  "total": 1,
  "products": [
    {
      "product_id": "HV-200",
      "product_name": "Hydraulic Valve HV-200",
      "category": "Industrial Valve",
      "manufacturer": "Example Industries",
      "completeness_score": 100,
      "overall_confidence": 89,
      "review_required": true,
      "total_attributes": 5,
      "total_conflicts": 1
    }
  ]
}
```

---

### 3. GET /api/products/{product_id} (Full Product Details)
- **Method:** `GET`
- **URL:** `http://localhost:8000/api/products/{product_id}`
- **Purpose:** Retrieve the full canonical ProductIQ data model including all attributes, citations, and conflicts.
- **Path Parameters:**
  - `product_id` (string, required) — e.g. `HV-200`

#### Success Response (`200 OK`)
Returns the complete canonical JSON object (see [Working Example Product](#working-example-product-hv-200)).

#### Error Response (`404 Not Found`)
```json
{
  "error": "Product not found",
  "code": "PRODUCT_NOT_FOUND"
}
```

---

### 4. GET /api/products/{product_id}/attributes (Product Attributes)
- **Method:** `GET`
- **URL:** `http://localhost:8000/api/products/{product_id}/attributes`
- **Purpose:** Retrieve only the attribute list for a product without extra wrapper fields.

#### Success Response (`200 OK`)
```json
{
  "product_id": "HV-200",
  "total": 5,
  "attributes": [
    {
      "id": "attr_001",
      "name": "Maximum Pressure",
      "value": "200",
      "unit": "bar",
      "normalized_value": "200",
      "normalized_unit": "bar",
      "confidence": 98,
      "status": "verified",
      "source": {
        "file": "datasheet.pdf",
        "page": 4
      },
      "evidence": "Maximum operating pressure: 200 bar"
    }
  ]
}
```

#### Error Response (`404 Not Found`)
```json
{
  "error": "Product not found",
  "code": "PRODUCT_NOT_FOUND"
}
```

---

### 5. GET /api/products/{product_id}/evidence (Product Evidence Citations)
- **Method:** `GET`
- **URL:** `http://localhost:8000/api/products/{product_id}/evidence`
- **Purpose:** Retrieve all evidence citations, source files, and page numbers linked to attributes of a product.

#### Success Response (`200 OK`)
```json
{
  "product_id": "HV-200",
  "total": 5,
  "evidence": [
    {
      "attribute_id": "attr_001",
      "attribute_name": "Maximum Pressure",
      "evidence": "Maximum operating pressure: 200 bar",
      "source": {
        "file": "datasheet.pdf",
        "page": 4
      },
      "confidence": 98
    }
  ]
}
```

#### Error Response (`404 Not Found`)
```json
{
  "error": "Product not found",
  "code": "PRODUCT_NOT_FOUND"
}
```

---

### 6. GET /api/products/{product_id}/conflicts (Product Conflicts)
- **Method:** `GET`
- **URL:** `http://localhost:8000/api/products/{product_id}/conflicts`
- **Purpose:** Retrieve all discrepancies and conflicting values detected across sources for a product.

#### Success Response (`200 OK`)
```json
{
  "product_id": "HV-200",
  "total": 1,
  "conflicts": [
    {
      "id": "conf_001",
      "attribute_id": null,
      "attribute_name": "Maximum Pressure",
      "description": null,
      "conflicting_values": [
        {
          "value": "200 bar",
          "unit": null,
          "source": {
            "file": "website",
            "page": null
          },
          "evidence": null
        },
        {
          "value": "250 bar",
          "unit": null,
          "source": {
            "file": "catalog.pdf",
            "page": 7
          },
          "evidence": null
        }
      ],
      "status": "review"
    }
  ]
}
```

#### Error Response (`404 Not Found`)
```json
{
  "error": "Product not found",
  "code": "PRODUCT_NOT_FOUND"
}
```

---

### 7. GET /api/products/{product_id}/export (Download JSON File)
- **Method:** `GET`
- **URL:** `http://localhost:8000/api/products/{product_id}/export`
- **Purpose:** Download the complete canonical product data as a `.json` file attachment directly in the browser.
- **Response Headers:**
  - `Content-Disposition: attachment; filename="{product_id}_export.json"`
  - `Content-Type: application/json`

#### Success Response (`200 OK`)
Triggers a file download in the browser named `{product_id}_export.json` containing the full canonical JSON payload.

#### Error Response (`404 Not Found`)
```json
{
  "error": "Product not found",
  "code": "PRODUCT_NOT_FOUND"
}
```

---

### 8. POST /api/analyze (Analyze PDF Document or Ingest Product Data)
- **Method:** `POST`
- **URL:** `http://localhost:8000/api/analyze`
- **Purpose:** Analyze an uploaded product datasheet PDF document using AI intelligence or ingest structured JSON data. If the `product_id` already exists, it updates/replaces the product without creating duplicate child rows.
- **Content-Type:** `multipart/form-data` (for PDF uploads) OR `application/json` (for direct JSON ingestion)

#### A. PDF File Upload (React Frontend Flow)
- **Content-Type:** `multipart/form-data`
- **Form Field:** `file` (a `.pdf` document)

##### Example JavaScript / React Fetch
```javascript
const formData = new FormData();
formData.append("file", pdfFile); // File object from <input type="file" />

const response = await fetch("http://localhost:8000/api/analyze", {
  method: "POST",
  body: formData,
});

const data = await response.json();
// data: { product_id: "HV-200", status: "completed" }

// Step 2: Fetch full canonical product
const productRes = await fetch(`http://localhost:8000/api/products/${data.product_id}`);
const product = await productRes.json();
```

#### B. Direct JSON Ingestion (AI Pipeline Flow)
- **Content-Type:** `application/json`
- **Body:** Canonical structured JSON payload

#### Success Response (`200 OK`)
```json
{
  "product_id": "HV-200",
  "status": "completed",
  "message": "Product analyzed and stored successfully"
}
```

#### Invalid File Error Response (`400 Bad Request`)
```json
{
  "error": "Invalid file. Only PDF files (.pdf) are supported.",
  "code": "INVALID_FILE"
}
```

#### Validation Error Response (`422 Unprocessable Entity`)
```json
{
  "error": "Validation failed",
  "code": "VALIDATION_ERROR"
}
```

#### Internal Server Error Response (`500 Internal Server Error`)
```json
{
  "error": "Internal server error",
  "code": "INTERNAL_SERVER_ERROR"
}
```

---

## Architecture & AI Integration Boundary

The ProductIQ system architecture is cleanly separated into specialized layers:

```
Member 1 (AI Pipeline)
└── Analyzes PDFs / datasheets and extracts structured attributes
           ↓
POST /api/analyze (JSON Ingestion Endpoint)
           ↓
Member 1 Adapter (backend/services/member1_adapter.py)
└── Enforces strict Pydantic contract validation
           ↓
Product Persistence Service (backend/services/product_service.py)
└── Handles atomic database upserts and cascades without duplicates
           ↓
SQLite Database (backend/productiq.db)
           ↓
ProductIQ APIs (backend/routes/products.py, export.py)
           ↓
Member 3 Frontend (Vite / React on http://localhost:5173)
```

> [!NOTE]
> **No PDF Uploads at Backend API Level:**
> `POST /api/analyze` accepts already-structured JSON generated by Member 1's AI pipeline. The backend is responsible for validation, relational persistence, duplicate prevention, and serving the data to the frontend.

---

## Frontend Integration Guide

1. **Start the Backend:** Run `uvicorn main:app --reload --port 8000`.
2. **CORS:** Frontend running on `http://localhost:5173` or `http://127.0.0.1:5173` can make direct `fetch()` or `axios` calls without browser CORS errors.
3. **Product Catalog:** Call `GET /api/products` to populate tables or card grids.
4. **Product Details:** Call `GET /api/products/{product_id}` to render the full product page, attribute specifications, evidence drawer, and conflict warnings.
5. **JSON Export:** Wire your download button directly to `GET /api/products/{product_id}/export`.
6. **Submitting Extractions:** When AI analysis produces a structured product model, send it via `POST /api/analyze`.
