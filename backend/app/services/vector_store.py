import chromadb
from langchain_community.vectorstores import Chroma
from app.core.config import settings
from typing import List, Dict, Any

class DummyEmbeddings:
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [[0.0] * 768 for _ in texts]
    def embed_query(self, text: str) -> List[float]:
        return [0.0] * 768

class VectorStoreService:
    def __init__(self):
        # Use PersistentClient so chat embeddings survive server restarts
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        try:
            from langchain_huggingface import HuggingFaceEmbeddings
            self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
            # Quick test to see if it loads successfully
            self.embeddings.embed_query("test")
        except Exception as e:
            print(f"Warning: HuggingFace embeddings failed. Falling back to DummyEmbeddings. Error: {e}")
            self.embeddings = DummyEmbeddings()
        
    def add_documents(self, collection_name: str, texts: List[str], metadatas: List[Dict[str, Any]]):
        # LangChain wrapper around Chroma
        db = Chroma.from_texts(
            texts=texts,
            embedding=self.embeddings,
            metadatas=metadatas,
            collection_name=collection_name,
            client=self.chroma_client
        )
        return db

    def search(self, collection_name: str, query: str, top_k: int = 5, filter: dict = None):
        db = Chroma(
            client=self.chroma_client,
            collection_name=collection_name,
            embedding_function=self.embeddings
        )
        results = db.similarity_search(query, k=top_k, filter=filter)
        return [doc.page_content for doc in results]

vector_store = VectorStoreService()
