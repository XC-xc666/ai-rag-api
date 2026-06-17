from fastapi import APIRouter, HTTPException
from app.schemas import IngestRequest
from app.services.loader import load_pdf, load_directory
from app.services.splitter import split_documents
from app.services.vectorstore import VectorStoreService

router = APIRouter()
vector_store = VectorStoreService()


@router.post("/ingest")
async def ingest_documents(request: IngestRequest):
    try:
        if request.file_path:
            docs = load_pdf(request.file_path)
        elif request.directory:
            docs = load_directory(request.directory)
        else:
            raise HTTPException(status_code=400, detail="必须提供file_path或directory")

        if not docs:
            return {"message": "未找到可处理的文档"}

        split_docs = split_documents(docs)
        vector_store.add_documents(split_docs)

        return {
            "message": f"成功处理 {len(docs)} 个文档，分割为 {len(split_docs)} 个片段并入库"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
