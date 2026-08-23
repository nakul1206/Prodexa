"""
AI Intelligence Engine Integration Service.
Bridges the FastAPI backend directly to the real AI Engine pipeline in ai-engine/.
Adheres strictly to the canonical Prodexa product contract.
"""
import logging
import os
import shutil
import sys
import io
from pathlib import Path
from typing import Any, Dict, List
import fitz  # PyMuPDF

logger = logging.getLogger(__name__)

# Ensure ai-engine directory is on sys.path so its internal modules (app.*) resolve cleanly
AI_ENGINE_DIR = Path(__file__).resolve().parent.parent.parent / "ai-engine"
if str(AI_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_DIR))

try:
    from app.pipeline import process_product
except ImportError as e:
    raise ImportError(f"Failed to import AI Engine from {AI_ENGINE_DIR}: {e}")


def _configure_tesseract():
    """Detect and configure Tesseract executable path if not in system PATH."""
    if shutil.which("tesseract"):
        return
    
    # Common Windows installation directories (UB-Mannheim, standard Program Files)
    potential_paths = [
        os.environ.get("TESSERACT_PATH"),
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
    ]
    for p in potential_paths:
        if p and os.path.isfile(p):
            try:
                import pytesseract
                pytesseract.pytesseract.tesseract_cmd = p
                logger.info("Configured Tesseract binary at %s", p)
            except Exception:
                pass
            break


_configure_tesseract()


class InvalidFileError(Exception):
    """Raised when an uploaded file is invalid, unsupported, or corrupted."""
    pass


class AnalysisError(Exception):
    """Raised when document intelligence processing fails."""
    pass


class NoTextExtractedError(AnalysisError):
    """Raised when a PDF document contains no extractable text layer or readable content even after OCR."""
    pass


def _ocr_page_fallback(page: fitz.Page) -> str:
    """
    Attempt OCR on an image-based/scanned page using PyMuPDF's OCR or pytesseract.
    Returns stripped OCR text or empty string if OCR engine/tessdata is unavailable.
    """
    page_num = getattr(page, "number", 0) + 1

    # 1. Try PyMuPDF built-in OCR support
    try:
        tp = page.get_textpage_ocr(dpi=150, language="eng")
        ocr_text = page.get_text("text", textpage=tp).strip()
        if ocr_text:
            logger.info("PyMuPDF OCR successfully extracted text from page %d (%d chars)", page_num, len(ocr_text))
            return ocr_text
    except Exception as e:
        logger.warning(
            "PyMuPDF get_textpage_ocr failed on page %d: %s. (Tesseract / tessdata may not be installed or configured)",
            page_num,
            e,
        )

    # 2. Try pytesseract as secondary fallback
    try:
        import pytesseract
        from PIL import Image

        _configure_tesseract()
        pix = page.get_pixmap(dpi=150)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        ocr_text = pytesseract.image_to_string(img).strip()
        if ocr_text:
            logger.info("pytesseract successfully extracted text from page %d (%d chars)", page_num, len(ocr_text))
            return ocr_text
    except Exception as e:
        logger.warning(
            "pytesseract OCR fallback failed on page %d: %s. (Ensure Tesseract-OCR binary is installed on your system)",
            page_num,
            e,
        )

    return ""


def extract_pdf_pages_from_bytes(
    file_bytes: bytes,
    filename: str,
    ocr_threshold: int = 20,
) -> List[Dict[str, Any]]:
    """
    Extract page text structures from raw PDF bytes using PyMuPDF.
    If a page has fewer characters than ocr_threshold, it attempts per-page OCR fallback.
    """
    pages = []
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text("text").strip()

            # If page text is sparse/empty (e.g. scanned image), attempt OCR for that page only
            if len(text) < ocr_threshold:
                ocr_text = _ocr_page_fallback(page)
                if ocr_text:
                    text = ocr_text

            pages.append({
                "page": page_num + 1,
                "text": text,
            })
    except Exception as e:
        raise InvalidFileError(f"Corrupted or unreadable PDF document '{filename}': {e}")
    return pages


def analyze_pdf_document(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Process an uploaded PDF document through the real AI Engine pipeline.

    1. Validates PDF format and signature.
    2. Extracts real page content and text streams (with per-page OCR fallback).
    3. Verifies that the document contains readable text content.
    4. Invokes AI pipeline (Gemini extraction, unit normalization, logical validation,
       confidence calculation, conflict detection, attribute enrichment).
    5. Returns the raw ProductIntelligence dictionary output for downstream canonical adaptation.
    """
    if not filename or not filename.lower().endswith(".pdf"):
        raise InvalidFileError("Invalid file type. Only PDF documents (.pdf) are supported.")

    if not file_bytes or len(file_bytes) == 0:
        raise InvalidFileError("Uploaded file is empty.")

    if not file_bytes.startswith(b"%PDF") and b"%PDF" not in file_bytes[:1024]:
        raise InvalidFileError("Invalid PDF header. File is not a valid PDF document.")

    clean_filename = filename.strip()

    # 1. Extract real text and pages from PDF (with per-page OCR fallback)
    extracted_pages = extract_pdf_pages_from_bytes(file_bytes, clean_filename)

    full_text = "\n\n".join(
        f"[Page {p['page']}]\n{p['text']}" for p in extracted_pages if p.get("text")
    )

    # 2. Check if the document truly has no extractable text
    if not full_text or len(full_text.strip()) < 10:
        raise NoTextExtractedError(
            f"No extractable text found in '{clean_filename}'. The document appears to be a blank or scanned image without an OCR-readable text layer."
        )

    source_data = {
        "filename": clean_filename,
        "Part_Desc": full_text[:4000],
        "full_text": full_text,
        "pages": extracted_pages,
    }

    # 3. Invoke real AI Engine pipeline
    try:
        product_intelligence = process_product(source_data, clean_filename)
        return product_intelligence.model_dump()
    except Exception as e:
        raise AnalysisError(f"AI Engine extraction failed: {str(e)}")


PLACEHOLDER_VALUES = {
    "-- unbranded --",
    "-- no unilog brand --",
    "-- no dib brand --",
    "-- unknown --",
    "-- n/a --",
    "-- none --",
    "unbranded",
    "none",
    "null",
    "n/a",
}


def _clean_csv_value(val: Any) -> str:
    if val is None:
        return ""
    val_str = str(val).strip()
    if val_str.lower() in PLACEHOLDER_VALUES:
        return ""
    return val_str


from concurrent.futures import ThreadPoolExecutor, as_completed


def _process_single_csv_row(row_idx: int, cleaned_row: Dict[str, str], clean_filename: str):
    """Worker function to process a single CSV row in a thread pool."""
    try:
        product_intelligence = process_product(cleaned_row, clean_filename)
        return (
            row_idx,
            {
                "row_index": row_idx,
                "product": product_intelligence.model_dump(),
            },
            None,
        )
    except Exception as e:
        logger.warning("Failed to process row %d in CSV %s: %s", row_idx, clean_filename, e)
        return (
            row_idx,
            None,
            {
                "row_index": row_idx,
                "part_num": cleaned_row.get("Mfg_Part_Num", ""),
                "error": str(e),
            },
        )


def analyze_csv_document(file_bytes: bytes, filename: str, max_workers: int = 5) -> Dict[str, Any]:
    """
    Process an uploaded CSV dataset of product records through the AI Engine pipeline
    concurrently using a ThreadPoolExecutor.
    
    - Parses CSV records, stripping placeholder/unbranded values.
    - Runs rows concurrently via ThreadPoolExecutor (capped at max_workers=5 to avoid 429 rate limit spikes).
    - Collects per-row successes and catches row-level failures gracefully.
    - Reassembles results in original row order.
    - Returns structured batch results containing all products and error details.
    """
    import csv

    if not filename or not filename.lower().endswith(".csv"):
        raise InvalidFileError("Invalid file type. Only CSV documents (.csv) are supported.")

    if not file_bytes or len(file_bytes) == 0:
        raise InvalidFileError("Uploaded CSV file is empty.")

    clean_filename = filename.strip()
    
    try:
        csv_text = file_bytes.decode("utf-8-sig", errors="replace")
    except Exception as e:
        raise InvalidFileError(f"Could not decode CSV text: {e}")

    stream = io.StringIO(csv_text)
    reader = csv.DictReader(stream)

    if not reader.fieldnames:
        raise InvalidFileError("CSV file has no header row or columns.")

    valid_rows = []
    total_rows = 0

    for row_idx, raw_row in enumerate(reader, start=1):
        total_rows += 1
        
        # Clean row values
        cleaned_row = {
            k.strip(): _clean_csv_value(v)
            for k, v in raw_row.items()
            if k is not None
        }

        # Check if row has any non-empty content
        has_content = any(cleaned_row.values())
        if not has_content:
            logger.info("Skipping empty row %d in CSV %s", row_idx, clean_filename)
            continue

        valid_rows.append((row_idx, cleaned_row))

    # Process valid rows concurrently using ThreadPoolExecutor
    raw_results = []
    if valid_rows:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(_process_single_csv_row, row_idx, cleaned_row, clean_filename)
                for row_idx, cleaned_row in valid_rows
            ]
            for future in as_completed(futures):
                raw_results.append(future.result())

    # Reassemble results in original sequential row order
    raw_results.sort(key=lambda x: x[0])

    products = []
    errors = []
    for _, prod_item, err_item in raw_results:
        if prod_item is not None:
            products.append(prod_item)
        if err_item is not None:
            errors.append(err_item)

    if not products and errors:
        raise AnalysisError(f"All {len(errors)} rows in CSV failed processing: {errors[0]['error']}")

    return {
        "filename": clean_filename,
        "total_rows": total_rows,
        "processed": len(products),
        "failed": len(errors),
        "products": products,
        "errors": errors,
    }
