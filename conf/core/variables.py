"""
conf/core/variables.py
Centralised config — loads from .env with sensible defaults.
"""

import os
import re
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project root = the directory that contains the top-level package (glow_beauty/)
# __file__ is  glow_beauty/conf/core/variables.py  → go up 3 levels
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# ── Regex helpers (re-used by FAQIngestor) ────────────────────────────────────
HEADER_RE    = re.compile(r"^#{1,2}\s+(.*)")
FREE_SHIP_RE = re.compile(r"ส่งฟรี[^\d]*(\d[\d,]*)\s*บาท")
COD_FEE_RE   = re.compile(r"(?:COD|เก็บเงินปลายทาง)[^\d]*(\d+)\s*บาท", re.IGNORECASE)

# ── Paths ─────────────────────────────────────────────────────────────────────
# Fall back to sensible defaults when .env is absent (e.g. during testing).
EMBEDDING_MODEL_NAME: str = os.getenv(
    "EMBEDDING_MODEL_NAME", "paraphrase-multilingual-MiniLM-L12-v2"
)
CHROMA_PERSIST_PATH: str = os.getenv(
    "CHROMA_PERSIST_PATH", str(PROJECT_ROOT / "database" / "schema" / "vector_store")
)
SQLITE_DB_PATH: str = os.getenv(
    "SQLITE_DB_PATH", str(PROJECT_ROOT / "database" / "controls" / "product.db")
)

# DDL file lives under data/
FOLDER_DDL = str(PROJECT_ROOT / "conf" / "ddl" /  "data")
