"""database/vector_store_manager.py — ChromaDB manager."""

import chromadb
from chromadb.utils import embedding_functions

from conf.core.variables import EMBEDDING_MODEL_NAME, CHROMA_PERSIST_PATH


class ChromaDBManager:
    """Manages ChromaDB client, embedding function, and vector collections."""

    def __init__(
        self,
        persist_path: str = CHROMA_PERSIST_PATH,
        model_name: str   = EMBEDDING_MODEL_NAME,
    ):
        # Attach a multilingual SentenceTransformer to every collection so that
        # ChromaDB calls it automatically on every add/upsert/query — no manual
        # .encode() needed at call sites.
        self._st_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=model_name
        )

        # PersistentClient keeps vectors on disk across process restarts.
        self._chroma = chromadb.PersistentClient(path=persist_path)

        self.catalog_collection = self._chroma.get_or_create_collection(
            name="product_catalog",
            embedding_function=self._st_ef,
            metadata={"hnsw:space": "cosine"},
        )
        self.faq_collection = self._chroma.get_or_create_collection(
            name="knowledge_base",
            embedding_function=self._st_ef,
            metadata={"hnsw:space": "cosine"},
        )
        self.convo_collection = self._chroma.get_or_create_collection(
            name="historical_intents",
            embedding_function=self._st_ef,
            metadata={"hnsw:space": "cosine"},
        )
