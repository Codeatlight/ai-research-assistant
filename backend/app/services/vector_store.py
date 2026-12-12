import logging
from typing import Any, Dict, List

import chromadb
from langchain_community.vectorstores import Chroma

from app.core.config import settings

logger = logging.getLogger(__name__)


class MiniLMEmbeddings:
    """all-MiniLM-L6-v2 run through ONNX Runtime (bundled with ChromaDB).

    Same model as the sentence-transformers version, without PyTorch, so it
    fits in the memory of a free hosting tier. The model (~80 MB) is
    downloaded on first use.
    """

    def __init__(self):
        from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
        self.model = ONNXMiniLM_L6_V2()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [[float(x) for x in vector] for vector in self.model(texts)]

    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]


class DummyEmbeddings:
    """Last resort so uploads still work; retrieval is meaningless with it."""

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [[0.0] * 384 for _ in texts]

    def embed_query(self, text: str) -> List[float]:
        return [0.0] * 384


class VectorStoreService:
    def __init__(self):
        # PersistentClient so chat embeddings survive server restarts
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        try:
            self.embeddings = MiniLMEmbeddings()
            self.embeddings.embed_query("test")
            self.kind = "minilm"
            logger.info("Embeddings: all-MiniLM-L6-v2 (ONNX)")
        except Exception as e:
            logger.error("Embeddings failed to load, chat retrieval will fall back to the paper's opening text: %s", e)
            self.embeddings = DummyEmbeddings()
            self.kind = "dummy"

    def collection(self, name: str) -> str:
        # Separate collections per embedding model, so vectors of different
        # models (or placeholder vectors) are never mixed in one search.
        return f"{name}_{self.kind}"

    def add_documents(self, collection_name: str, texts: List[str], metadatas: List[Dict[str, Any]]):
        return Chroma.from_texts(
            texts=texts,
            embedding=self.embeddings,
            metadatas=metadatas,
            collection_name=self.collection(collection_name),
            client=self.chroma_client,
        )

    def search(self, collection_name: str, query: str, top_k: int = 5, filter: dict = None):
        if self.kind == "dummy":
            return []  # caller falls back to the paper's own text
        db = Chroma(
            client=self.chroma_client,
            collection_name=self.collection(collection_name),
            embedding_function=self.embeddings,
        )
        results = db.similarity_search(query, k=top_k, filter=filter)
        return [doc.page_content for doc in results]


vector_store = VectorStoreService()
