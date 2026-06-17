from fastapi import FastAPI
from app.routes import ingest, query

app = FastAPI(
    title="电商客服RAG问答系统",
    description="基于LangChain和Chroma的企业知识库问答API",
    version="1.0.0",
)

app.include_router(ingest.router, tags=["ingest"])
app.include_router(query.router, tags=["query"])


@app.get("/")
async def root():
    return {"message": "电商客服RAG问答系统 API"}
