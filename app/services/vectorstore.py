from .hybrid_retriever import HybridRetriever
from langchain_core.documents import Document
from typing import List


class VectorStoreService:
    def __init__(self):
        self.retriever = HybridRetriever()

    @property
    def docs(self):
        return self.retriever.docs

    def add_documents(self, docs: List[Document]):
        self.retriever.add_documents(docs)

    def similarity_search(self, query: str, k: int = 3) -> List[Document]:
        return self.retriever.hybrid_search(query, k=k)

    def get_retriever(self, k: int = 3):
        return self.retriever.hybrid_search

    def delete_collection(self):
        self.retriever.delete_collection()
