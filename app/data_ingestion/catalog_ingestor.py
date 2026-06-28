"""app/data_ingestion/catalog_ingestor.py — Pipeline 1: Product Catalog."""

import pandas as pd
from database.controls.db_manager import SQLiteManager
from database.controls.vector_store_manager import ChromaDBManager


class CatalogIngestor:
    """Parses catalog.csv and writes to SQLite + ChromaDB."""

    def __init__(self, db_manager: SQLiteManager, vector_manager: ChromaDBManager):
        self.db_manager     = db_manager
        self.vector_manager = vector_manager

    def ingest(self, csv_path: str = "data/catalog.csv") -> dict:
        print("\n--- Ingesting Product Catalog ---")
        df = pd.read_csv(csv_path)

        # '-' is the CSV sentinel for "no shade" → map to Python None (SQL NULL).
        df["shade"]       = df["shade"].where(df["shade"] != "-", other=None)
        df["is_in_stock"] = (df["stock_qty"] > 0).astype(int)

        documents: list[str] = []
        metadatas: list[dict] = []
        ids:       list[str]  = []

        with self.db_manager.get_db() as conn:
            for _, row in df.iterrows():
                shade_val: str | None = row["shade"] if pd.notna(row["shade"]) else None

                # ── Relational insert ──────────────────────────────────────────
                conn.execute(
                    """INSERT OR REPLACE INTO products
                       (sku, name_th, category, shade, price_thb, stock_qty, is_in_stock)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        str(row["sku"]),
                        str(row["name_th"]),
                        str(row["category"]),
                        shade_val,
                        float(row["price_thb"]),
                        int(row["stock_qty"]),
                        int(row["is_in_stock"]),
                    ),
                )

                # ── Vector document ────────────────────────────────────────────
                shade_text = f"เฉดสี {shade_val}" if shade_val else "ไม่มีเฉดสี"
                doc_text = (
                    f"สินค้า: {row['name_th']}, "
                    f"หมวดหมู่: {row['category']}, "
                    f"{shade_text}, "
                    f"ราคา: {row['price_thb']} บาท"
                )
                documents.append(doc_text)
                metadatas.append({
                    "sku":         str(row["sku"]),
                    "category":    str(row["category"]),
                    "shade":       shade_val if shade_val else "",
                    "price":       float(row["price_thb"]),
                    "stock_qty":   int(row["stock_qty"]),
                    "is_in_stock": bool(row["is_in_stock"]),
                    "type":        "product",
                })
                ids.append(str(row["sku"]))

        # upsert is idempotent — safe to re-ingest without DuplicateIDError.
        if documents:
            self.vector_manager.catalog_collection.upsert(
                documents=documents, metadatas=metadatas, ids=ids
            )

        count = len(df)
        print(f"  ✅ Ingested {count} products.")
        return {"ingested": count, "source": csv_path}
