import fitz  # PyMuPDF
import requests
from bs4 import BeautifulSoup
import pandas as pd
from typing import List, Dict, Any, Optional

def extract_pdf(file_path: str) -> List[Dict[str, Any]]:
    extracted = []
    try:
        doc = fitz.open(file_path)
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text("text")
            extracted.append({
                "page": page_num + 1,
                "text": text.strip()
            })
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF {file_path}: {e}")
    return extracted

def extract_website(url: str) -> Dict[str, str]:
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        text = soup.get_text(separator=' ', strip=True)
        return {
            "url": url,
            "title": soup.title.string if soup.title else "",
            "text": text
        }
    except Exception as e:
        raise RuntimeError(f"Failed to read website {url}: {e}")

def extract_csv(file_path: str) -> List[Dict[str, Any]]:
    extracted = []
    try:
        df = pd.read_csv(file_path)
        for idx, row in df.iterrows():
            fields = {col: str(val) for col, val in row.items() if pd.notna(val) and str(val).strip() != ""}
            if fields:
                extracted.append({
                    "source_file": file_path,
                    "page": None,
                    "row_id": idx + 1,
                    "fields": fields
                })
    except Exception as e:
        raise RuntimeError(f"Failed to read CSV {file_path}: {e}")
    return extracted
