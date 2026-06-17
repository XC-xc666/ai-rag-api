from fastapi import APIRouter
from app.schemas import QueryRequest, QueryResponse, Citation
from app.services.rag_chain import RAGChain

router = APIRouter()
rag_chain = RAGChain()


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    result = rag_chain.query(request.question, request.top_k or 3)
    
    citations = [
        Citation(
            source=c["source"],
            score=c["score"],
            snippet=c["snippet"]
        ) for c in result["citations"]
    ]
    
    return QueryResponse(
        answer=result["answer"],
        citations=citations
    )
