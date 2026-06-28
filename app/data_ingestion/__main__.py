"""
Glow Beauty Shop — Data Ingestion Pipeline Entry Point
=======================================================
Run from the project root with:  python -m glow_beauty
"""

from database.controls.db_manager import SQLiteManager
from database.controls.vector_store_manager import ChromaDBManager
from app.data_ingestion.catalog_ingestor import CatalogIngestor
from app.data_ingestion.faq_ingestor import FAQIngestor
from app.data_ingestion.conversation_ingestor import ConversationIngestor


class IngestionOrchestrator:
    """Wires managers and ingestors together to run the full pipeline."""

    def __init__(self):
        self.db_manager     = SQLiteManager()
        self.vector_manager = ChromaDBManager()

        self.catalog_ingestor = CatalogIngestor(self.db_manager, self.vector_manager)
        self.faq_ingestor     = FAQIngestor(self.vector_manager)
        self.convo_ingestor   = ConversationIngestor(self.vector_manager)

    def run_all(
        self,
        catalog_path:       str = "data/catalog.csv",
        faq_path:           str = "data/faq.md",
        conversations_path: str = "data/conversations.json",
    ) -> dict:
        return {
            "catalog":       self.catalog_ingestor.ingest(catalog_path),
            "faq":           self.faq_ingestor.ingest(faq_path),
            "conversations": self.convo_ingestor.ingest(conversations_path),
        }


if __name__ == "__main__":
    orchestrator = IngestionOrchestrator()
    results = orchestrator.run_all()
    print("\n✅ Data Ingestion Pipeline Completed Successfully!")
    for key, val in results.items():
        print(f"  {key}: {val}")
