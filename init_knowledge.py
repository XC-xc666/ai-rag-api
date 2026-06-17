import os
from dotenv import load_dotenv
from app.services.loader import load_directory
from app.services.splitter import split_documents
from app.services.vectorstore import VectorStoreService

def main():
    load_dotenv()
    
    knowledge_dir = os.environ.get("KNOWLEDGE_DIR", "/app/knowledge_base")
    
    if not os.path.exists(knowledge_dir):
        print(f"知识目录不存在: {knowledge_dir}")
        return
    
    print(f"正在加载知识文档: {knowledge_dir}")
    docs = load_directory(knowledge_dir)
    
    if not docs:
        print("未找到PDF文档")
        return
    
    print(f"加载了 {len(docs)} 个文档")
    
    print("正在分割文档...")
    split_docs = split_documents(docs)
    print(f"分割为 {len(split_docs)} 个片段")
    
    print("正在入库...")
    vector_store = VectorStoreService()
    vector_store.add_documents(split_docs)
    
    print("知识库初始化完成!")

if __name__ == "__main__":
    main()
