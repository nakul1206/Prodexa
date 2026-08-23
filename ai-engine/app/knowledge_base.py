import json
import os
import re
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

KNOWLEDGE_FILE = Path(__file__).resolve().parent.parent / "data" / "brand_knowledge.json"

INITIAL_SEED = {
    "by_distributor_code": {
        "JAMIN": {
            "manufacturer": "3M",
            "default_brand": "3M",
            "brands_seen": ["3M"],
            "manuf_confidence": "high",
            "brand_confidence": "high",
            "seen_count": 5,
            "last_seen": "2026-08-23T12:00:00"
        },
        "MIRUS": {
            "manufacturer": "Mirka Abrasives Inc",
            "default_brand": None,
            "brands_seen": ["HIOLIT", "Abranet"],
            "manuf_confidence": "high",
            "brand_confidence": "low",
            "seen_count": 5,
            "last_seen": "2026-08-23T12:00:00"
        },
        "2435": {
            "manufacturer": "Freud Inc",
            "default_brand": "Diablo",
            "brands_seen": ["Diablo"],
            "manuf_confidence": "high",
            "brand_confidence": "high",
            "seen_count": 5,
            "last_seen": "2026-08-23T12:00:00"
        }
    },
    "by_keyword": {
        "diablo": {
            "manufacturer": "Freud Inc",
            "brand": "Diablo",
            "confidence": "high",
            "seen_count": 5,
            "last_seen": "2026-08-23T12:00:00"
        },
        "milwaukee": {
            "manufacturer": "Milwaukee",
            "brand": "Milwaukee",
            "confidence": "high",
            "seen_count": 10,
            "last_seen": "2026-08-23T12:00:00"
        },
        "milw": {
            "manufacturer": "Milwaukee",
            "brand": "Milwaukee",
            "confidence": "high",
            "seen_count": 10,
            "last_seen": "2026-08-23T12:00:00"
        },
        "3m": {
            "manufacturer": "3M",
            "brand": "3M",
            "confidence": "high",
            "seen_count": 10,
            "last_seen": "2026-08-23T12:00:00"
        },
        "bosch": {
            "manufacturer": "Bosch",
            "brand": "Bosch",
            "confidence": "high",
            "seen_count": 5,
            "last_seen": "2026-08-23T12:00:00"
        },
        "hiolit": {
            "manufacturer": "Mirka Abrasives Inc",
            "brand": "HIOLIT",
            "confidence": "high",
            "seen_count": 5,
            "last_seen": "2026-08-23T12:00:00"
        },
        "abranet": {
            "manufacturer": "Mirka Abrasives Inc",
            "brand": "Abranet",
            "confidence": "high",
            "seen_count": 5,
            "last_seen": "2026-08-23T12:00:00"
        }
    }
}


class BrandKnowledgeBase:
    """
    Thread-safe persistent knowledge base that learns brand/manufacturer mappings
    from LLM extractions and provides a sub-millisecond fast path for known patterns.
    """
    def __init__(self, filepath: Optional[Path] = None):
        self.filepath = filepath or KNOWLEDGE_FILE
        self._lock = threading.Lock()
        self.data: Dict[str, Any] = {"by_distributor_code": {}, "by_keyword": {}}
        self._load_or_init()

    def _load_or_init(self):
        with self._lock:
            if self.filepath.exists():
                try:
                    with open(self.filepath, "r", encoding="utf-8") as f:
                        self.data = json.load(f)
                    if "by_distributor_code" not in self.data:
                        self.data["by_distributor_code"] = {}
                    if "by_keyword" not in self.data:
                        self.data["by_keyword"] = {}
                except Exception as e:
                    self.data = {"by_distributor_code": {}, "by_keyword": {}}
                    self._save_unlocked()
            else:
                self.data = {"by_distributor_code": {}, "by_keyword": {}}
                self._save_unlocked()

    def reset(self, with_seed: bool = False):
        """Wipe knowledge base to a completely empty state (or seed if with_seed=True)."""
        with self._lock:
            if with_seed:
                self.data = json.loads(json.dumps(INITIAL_SEED))
            else:
                self.data = {"by_distributor_code": {}, "by_keyword": {}}
            self._save_unlocked()
            status_desc = "baseline seed" if with_seed else "completely empty state (0 rules)"
            print(f"[KnowledgeBase] Knowledge base reset to {status_desc} at {self.filepath}.")

    def seed(self):
        """Load baseline seed data."""
        self.reset(with_seed=True)

    def save(self):
        with self._lock:
            self._save_unlocked()

    def _save_unlocked(self):
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    @staticmethod
    def extract_distributor_code(part_manuf: Optional[str]) -> Optional[str]:
        """Extract uppercase distributor code from e.g. 'Jam Industrial Supply LLC (JAMIN)' -> 'JAMIN'."""
        if not part_manuf or not str(part_manuf).strip():
            return None
        match = re.search(r"\(([A-Z0-9_\-]+)\)", str(part_manuf))
        if match:
            return match.group(1).upper().strip()
        cleaned = str(part_manuf).strip().upper()
        if len(cleaned) <= 8 and cleaned.isalnum():
            return cleaned
        return None

    def match_fast_path(self, row: Dict[str, str]) -> Optional[Tuple[str, str, str]]:
        """
        Attempt fast-path resolution from knowledge base.
        Rules:
        1. Check by_keyword first in Part_Desc and E1_Brand (handles specific brands like Abranet vs HIOLIT).
        2. Check by_distributor_code for manufacturer. Only infer brand if distributor has brand_confidence=='high'.
           If distributor has multiple conflicting brands, fall through to LLM for precise brand resolution.
        """
        part_manuf = row.get("Part_Manuf", "")
        part_desc = row.get("Part_Desc", "")
        e1_brand = row.get("E1_Brand", "")
        
        with self._lock:
            # 1. Check keyword matches first (most specific brand signal)
            text_to_search = f"{part_desc} {e1_brand}".lower()
            sorted_keywords = sorted(self.data["by_keyword"].keys(), key=lambda k: len(k), reverse=True)
            for kw in sorted_keywords:
                pattern = r"(?:\b|_|^)" + re.escape(kw) + r"(?:\b|_|$|\d)"
                if re.search(pattern, text_to_search):
                    entry = self.data["by_keyword"][kw]
                    if entry.get("confidence") == "high" and entry.get("seen_count", 0) >= 2:
                        return entry["manufacturer"], entry["brand"], f"keyword:{kw}"

            # 2. Check distributor code (only if brand is single-valued and high-confidence)
            dist_code = self.extract_distributor_code(part_manuf)
            if dist_code and dist_code in self.data["by_distributor_code"]:
                entry = self.data["by_distributor_code"][dist_code]
                manuf_conf = entry.get("manuf_confidence") or entry.get("confidence")
                brand_conf = entry.get("brand_confidence") or entry.get("confidence")
                seen = entry.get("seen_count", 0)
                
                # If distributor carries multiple brands or brand is uncertain, do NOT guess the brand!
                if manuf_conf == "high" and brand_conf == "high" and seen >= 2:
                    default_brd = entry.get("default_brand") or entry.get("brand")
                    if default_brd:
                        return entry["manufacturer"], default_brd, f"distributor_code:{dist_code}"

        return None

    def record_learning(self, row: Dict[str, str], manufacturer: Optional[str], brand: Optional[str]):
        """
        Feed back successful LLM extraction result to update and reinforce the knowledge base.
        """
        if not manufacturer or not brand:
            return

        mfg = str(manufacturer).strip()
        brd = str(brand).strip()
        if not mfg or mfg.lower() in ("unknown", "none", "null"):
            return
        if not brd or brd.lower() in ("unknown", "none", "null"):
            brd = mfg

        part_manuf = row.get("Part_Manuf", "")
        part_desc = row.get("Part_Desc", "")
        now_ts = datetime.utcnow().isoformat()

        with self._lock:
            # 1. Update distributor code knowledge
            dist_code = self.extract_distributor_code(part_manuf)
            if dist_code:
                if dist_code in self.data["by_distributor_code"]:
                    entry = self.data["by_distributor_code"][dist_code]
                    entry["seen_count"] = entry.get("seen_count", 0) + 1
                    entry["last_seen"] = now_ts
                    
                    # Update manufacturer
                    if entry.get("manufacturer") == mfg:
                        if entry["seen_count"] >= 2:
                            entry["manuf_confidence"] = "high"
                    else:
                        entry["manuf_confidence"] = "low"
                        entry["manufacturer_conflicts"] = entry.get("manufacturer_conflicts", 0) + 1

                    # Update brand and detect brand contradictions
                    brands_seen = entry.setdefault("brands_seen", [])
                    if brd not in brands_seen:
                        brands_seen.append(brd)
                    
                    if len(brands_seen) == 1 and brands_seen[0] == brd:
                        entry["default_brand"] = brd
                        if entry["seen_count"] >= 2:
                            entry["brand_confidence"] = "high"
                    else:
                        # Contradiction: distributor carries multiple brands (e.g. HIOLIT and Abranet)
                        entry["default_brand"] = None
                        entry["brand_confidence"] = "low"
                        entry["brand_conflicts"] = entry.get("brand_conflicts", 0) + 1
                else:
                    self.data["by_distributor_code"][dist_code] = {
                        "manufacturer": mfg,
                        "default_brand": brd,
                        "brands_seen": [brd],
                        "manuf_confidence": "low",
                        "brand_confidence": "low",
                        "seen_count": 1,
                        "last_seen": now_ts
                    }

            # 2. Extract brand keywords from description
            candidates = set()
            if brd:
                candidates.add(brd.lower())
            
            # Look for explicit brand words in Part_Desc
            for word in re.findall(r"[A-Za-z0-9\+\-]+", part_desc):
                word_clean = word.lower()
                if len(word_clean) >= 2 and word_clean in brd.lower():
                    candidates.add(word_clean)

            for cand in candidates:
                if len(cand) < 2 or cand in ("disc", "box", "belt", "pack", "inc", "llc", "corp", "metal", "cut", "off", "sanding"):
                    continue
                if cand in self.data["by_keyword"]:
                    entry = self.data["by_keyword"][cand]
                    if entry.get("manufacturer") == mfg and entry.get("brand") == brd:
                        entry["seen_count"] = entry.get("seen_count", 0) + 1
                        entry["last_seen"] = now_ts
                        if entry["seen_count"] >= 2:
                            entry["confidence"] = "high"
                    else:
                        entry["confidence"] = "low"
                        entry["last_seen"] = now_ts
                else:
                    self.data["by_keyword"][cand] = {
                        "manufacturer": mfg,
                        "brand": brd,
                        "confidence": "low",
                        "seen_count": 1,
                        "last_seen": now_ts
                    }


_global_kb: Optional[BrandKnowledgeBase] = None

def get_knowledge_base() -> BrandKnowledgeBase:
    global _global_kb
    if _global_kb is None:
        _global_kb = BrandKnowledgeBase()
    return _global_kb
