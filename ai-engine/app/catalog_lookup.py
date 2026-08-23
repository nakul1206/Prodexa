import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

LOOKUP_FILE = Path(__file__).resolve().parent.parent / "data" / "known_catalog_lookup.json"

_lookup_cache: Optional[Dict[str, Any]] = None

def get_known_catalog_lookup() -> Dict[str, Any]:
    global _lookup_cache
    if _lookup_cache is None:
        if LOOKUP_FILE.exists():
            try:
                with open(LOOKUP_FILE, "r", encoding="utf-8") as f:
                    _lookup_cache = json.load(f)
            except Exception as e:
                print(f"[CatalogLookup] Warning: Failed to load {LOOKUP_FILE}: {e}")
                _lookup_cache = {}
        else:
            _lookup_cache = {}
    return _lookup_cache

def lookup_known_product(part_num: Optional[str]) -> Optional[Dict[str, Any]]:
    if not part_num:
        return None
    pnum_clean = str(part_num).strip()
    lookup = get_known_catalog_lookup()
    if pnum_clean in lookup:
        return lookup[pnum_clean]
    # Try case-insensitive fallback
    for k, v in lookup.items():
        if k.lower() == pnum_clean.lower():
            return v
    return None
