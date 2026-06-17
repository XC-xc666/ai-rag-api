import os
from langchain_community.document_loaders import PyMuPDFLoader

def analyze_document(file_path: str):
    """
    分析 PDF 文档的段落长度分布
    """
    if not os.path.exists(file_path):
        print(f"错误：文件不存在 {file_path}")
        return

    print(f"正在分析文件: {file_path}")
    loader = PyMuPDFLoader(file_path)
    docs = loader.load()
    
    # 计算每一页（或每一个原生段落）的长度
    lengths = [len(doc.page_content) for doc in docs]
    
    if not lengths:
        print("文档为空，无法分析。")
        return

    avg_len = sum(lengths) / len(lengths)
    
    print("\n====== 文档分析报告 ======")
    print(f"文档总块数: {len(docs)}")
    print(f"平均每块字符数: {avg_len:.2f}")
    print(f"最大块字符数: {max(lengths)}")
    print(f"最小块字符数: {min(lengths)}")
    
    # 统计有多少块超过了 1000 字符
    over_limit = [l for l in lengths if l > 1000]
    print(f"超过 1000 字符的块数: {len(over_limit)}")
    print("=========================\n")

if __name__ == "__main__":
    # TODO: 这里替换成你自己电脑上的一个 PDF 文件路径
    # 注意 Windows 路径要用双反斜杠 \\
    test_file = "C:\\Users\\86137\\Desktop\\auto RAG\\knowledge_base\\商家售后服务管理规范.pdf" 
    analyze_document(test_file)