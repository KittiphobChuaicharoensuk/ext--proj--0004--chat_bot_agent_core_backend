"""app/data_ingestion/faq_ingestor.py — Pipeline 2: Knowledge Base."""

import re
from pathlib import Path
from database.controls.vector_store_manager import ChromaDBManager


class FAQIngestor:
    """Parses faq.md and loads chunks into ChromaDB."""

    def __init__(self, vector_manager: ChromaDBManager):
        self.vector_manager = vector_manager
        self._HEADER_RE    = re.compile(r"^#{1,2}\s+(.*)")
        self._FREE_SHIP_RE = re.compile(r"ส่งฟรี[^\d]*(\d[\d,]*)\s*บาท")
        self._COD_FEE_RE   = re.compile(
            r"(?:COD|เก็บเงินปลายทาง)[^\d]*(\d+)\s*บาท", re.IGNORECASE
        )

    def _extract_shipping_rules(self, text: str) -> dict:
        """Regex-extract free-shipping threshold and COD fee from FAQ text."""
        free_shipping = 590.0   # fallback
        cod_fee       = 20.0    # fallback

        m = self._FREE_SHIP_RE.search(text)
        if m:
            free_shipping = float(m.group(1).replace(",", ""))

        m = self._COD_FEE_RE.search(text)
        if m:
            cod_fee = float(m.group(1))

        return {"free_shipping_threshold": free_shipping, "cod_fee": cod_fee}

    def ingest(self, md_path: str = "data/faq.md") -> dict:
        print("\n--- Ingesting Knowledge Base (FAQ) ---")
        content = Path(md_path).read_text(encoding="utf-8")
        rules   = self._extract_shipping_rules(content)

        chunks: list[dict] = []
        current_header = "ข้อมูลทั่วไป"
        current_lines:  list[str] = []

        for line in content.splitlines():
            m = self._HEADER_RE.match(line.strip())
            if m:
                if current_lines:
                    body = "\n".join(current_lines).strip()
                    if body:
                        chunks.append({"header": current_header, "text": body})
                current_header = m.group(1).strip()
                current_lines  = [line]
            elif line.strip():
                current_lines.append(line)

        if current_lines:
            body = "\n".join(current_lines).strip()
            if body:
                chunks.append({"header": current_header, "text": body})

        documents: list[str] = []
        metadatas: list[dict] = []
        ids:       list[str]  = []

        for i, chunk in enumerate(chunks):
            full_text = f"[หัวข้อ: {chunk['header']}] {chunk['text']}"
            documents.append(full_text)
            metadatas.append({"topic": chunk["header"], "type": "faq", **rules})
            ids.append(f"faq_chunk_{i}")

        if documents:
            self.vector_manager.faq_collection.upsert(
                documents=documents, metadatas=metadatas, ids=ids
            )

        count = len(chunks)
        print(f"  ✅ Ingested {count} FAQ chunks.")
        return {"ingested": count, "source": md_path, "rules_extracted": rules}
