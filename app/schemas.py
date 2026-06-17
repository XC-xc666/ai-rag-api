from pydantic import BaseModel
from typing import Optional, List


class IngestRequest(BaseModel):
    file_path: Optional[str] = None
    directory: Optional[str] = None


class QueryRequest(BaseModel):
    question: str
    top_k: Optional[int] = 3
    session_id: Optional[str] = None


class Citation(BaseModel):
    source: str
    score: float
    snippet: str


class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
