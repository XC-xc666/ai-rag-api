from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
import os
from typing import List


def load_pdf(file_path: str) -> List[Document]:
    loader = PyPDFLoader(file_path)
    docs = loader.load()
    for doc in docs:
        doc.metadata["source"] = os.path.basename(file_path)
    return docs


def load_directory(directory: str) -> List[Document]:
    all_docs = []
    for filename in os.listdir(directory):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(directory, filename)
            docs = load_pdf(file_path)
            all_docs.extend(docs)
    return all_docs
