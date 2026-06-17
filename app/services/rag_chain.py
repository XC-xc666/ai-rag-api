from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from .hybrid_retriever import HybridRetriever
from langchain_core.documents import Document
from typing import List


class RAGChain:
    def __init__(self):
        self.retriever = HybridRetriever()
        self.llm = ChatOpenAI(
            model="glm-4-flash",
            temperature=0.1,
            max_tokens=1024,
        )
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的电商客服助手。请根据提供的上下文信息回答用户问题。

规则：
1. 只使用提供的上下文信息进行回答，不要编造信息
2. 如果上下文没有足够信息回答问题，明确说明"根据当前知识库，我无法回答这个问题"
3. 回答要准确、简洁，使用用户容易理解的语言，尽量使用上下文中的原话，并在句末标注引用来源编号（如 [1], [2]）。
4. 对于涉及售后服务的问题，要严格按照服务规范回答
5. 涉及时间、金额、比例时，必须原样引用，不得四舍五入或修改。

上下文：
{context}"""),
            ("human", "{question}"),
        ])

    def _ensure_docs_loaded(self):
        """确保文档已加载"""
        if len(self.retriever.docs) == 0:
            self.retriever._load_docs()

    def _format_context(self, docs: List[Document]) -> str:
        """格式化上下文"""
        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "unknown")
            content = doc.page_content[:300] if len(doc.page_content) > 300 else doc.page_content
            context_parts.append(f"【来源 {i}】{source}\n{content}")
        return "\n\n".join(context_parts)

    def query(self, question: str, top_k: int = 3) -> dict:
        """
        执行问答
        
        Args:
            question: 用户问题
            top_k: 返回结果数量
        
        Returns:
            包含答案和引用来源的字典
        """
        self._ensure_docs_loaded()
        
        retrieved_docs = self.retriever.hybrid_search(question, k=top_k)
        
        if not retrieved_docs:
            return {
                "answer": "根据当前知识库，我无法回答这个问题",
                "citations": []
            }
        
        context = self._format_context(retrieved_docs)
        chain = self.prompt | self.llm | StrOutputParser()
        answer = chain.invoke({"context": context, "question": question})
        
        citations = []
        for doc in retrieved_docs:
            citations.append({
                "source": doc.metadata.get("source", "unknown"),
                "score": doc.metadata.get("combined_score", 0.0),
                "vector_score": doc.metadata.get("vector_score", 0.0),
                "bm25_score": doc.metadata.get("bm25_score", 0.0),
                "snippet": doc.page_content[:200]
            })
        
        return {
            "answer": answer,
            "citations": citations
        }
