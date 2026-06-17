from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from typing import List


def split_documents(docs: List[Document]) -> List[Document]:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200,
        length_function=len,
        is_separator_regex=False,
        separators=[
            "\n\n",
            "\n",
            "。",
            "！",
            "？",
            "；",
            "，",
            "、",
            " ",
            "",
        ],
    )
    return text_splitter.split_documents(docs)

"""
    切分策略决策依据（优化）：
    1. 经 analyzer.py 分析，当前测试文档平均每块字符数为 1153.57 字。
    2. 设定 chunk_size=1200，确保绝大多数语义单元（如一个完整的条款说明）能被完整包裹在一个 chunk 内，不被切断。
    3. 设定 chunk_overlap=200，防止在两块交接处丢失关键信息（如条款的前因后果）。
    4. Separator 优先使用换行符和句号，符合中文文档阅读习惯。
"""