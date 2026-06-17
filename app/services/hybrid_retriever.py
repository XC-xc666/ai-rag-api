import chromadb
from chromadb.config import Settings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from typing import List, Tuple
import os
import pickle
import re


class HybridRetriever:
    def __init__(self):
        self.docs = []
        self.bm25 = None
        self.collection_name = "ecommerce_knowledge"
        self.persist_path = os.environ.get("CHROMA_PATH", "./chroma_db")
        self.chroma_client = None
        self._initialize()

    def _initialize(self):
        try:
            self.chroma_client = chromadb.PersistentClient(
                path=self.persist_path,
                settings=Settings(
                    anonymized_telemetry=False,
                    is_persistent=True,
                ),
            )
            self._load_docs()
        except Exception as e:
            print(f"初始化向量存储失败: {e}")
            self.chroma_client = None

    def _tokenize(self, text: str) -> List[str]:
        """中文分词：支持二元分词"""
        words = []
        text = re.sub(r'[^\w\s\u4e00-\u9fa5]', ' ', text)
        tokens = text.split()
        for token in tokens:
            if len(token) > 0:
                words.append(token)
                if len(token) > 1 and '\u4e00' <= token[0] <= '\u9fa5':
                    for i in range(len(token) - 1):
                        words.append(token[i:i+2])
        return words

    def _save_docs(self):
        """保存文档到磁盘"""
        os.makedirs(self.persist_path, exist_ok=True)
        with open(os.path.join(self.persist_path, "docs.pkl"), "wb") as f:
            pickle.dump(self.docs, f)

    def _load_docs(self):
        """从磁盘加载文档"""
        docs_path = os.path.join(self.persist_path, "docs.pkl")
        if os.path.exists(docs_path):
            with open(docs_path, "rb") as f:
                self.docs = pickle.load(f)
            if self.docs:
                tokenized_corpus = [self._tokenize(doc.page_content) for doc in self.docs]
                self.bm25 = BM25Okapi(tokenized_corpus)

    def add_documents(self, docs: List[Document]):
        """添加文档到向量存储和BM25索引"""
        self.docs.extend(docs)
        self._save_docs()
        
        if self.docs:
            tokenized_corpus = [self._tokenize(doc.page_content) for doc in self.docs]
            self.bm25 = BM25Okapi(tokenized_corpus)
        
        if self.chroma_client:
            db = Chroma(
                client=self.chroma_client,
                collection_name=self.collection_name,
            )
            db.add_documents(docs)

    def _vector_search(self, query: str, k: int = 5) -> List[Tuple[Document, float]]:
        """向量检索"""
        if not self.chroma_client:
            return []
        
        try:
            db = Chroma(
                client=self.chroma_client,
                collection_name=self.collection_name,
            )
            results = db.similarity_search_with_score(query, k=k)
            return [(doc, float(score)) for doc, score in results]
        except Exception as e:
            print(f"向量检索失败: {e}")
            return []

    def _bm25_search(self, query: str, k: int = 5) -> List[Tuple[Document, float]]:
        """BM25关键词检索"""
        if not self.bm25 or not self.docs:
            return []
        
        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)
        
        results = []
        for idx in scores.argsort()[-k:][::-1]:
            if scores[idx] > 0:
                doc = self.docs[idx]
                doc.metadata["score"] = float(scores[idx])
                results.append((doc, float(scores[idx])))
        
        return results

    def hybrid_search(self, query: str, k: int = 3, vector_weight: float = 0.6, bm25_weight: float = 0.4) -> List[Document]:
        """
        混合检索：向量检索 + BM25检索 -> 合并去重 -> 加权排序
        
        Args:
            query: 查询问题
            k: 返回结果数量
            vector_weight: 向量检索权重（默认0.6）
            bm25_weight: BM25检索权重（默认0.4）
        
        Returns:
            合并去重后的文档列表
        """
        vector_results = self._vector_search(query, k=k)
        bm25_results = self._bm25_search(query, k=k)
        
        print(f"向量检索结果数: {len(vector_results)}")
        print(f"BM25检索结果数: {len(bm25_results)}")
        
        merged_scores = {}
        
        max_vector_score = max([score for _, score in vector_results], default=1.0)
        max_bm25_score = max([score for _, score in bm25_results], default=1.0)
        
        for doc, score in vector_results:
            doc_id = id(doc)
            normalized_score = score / max_vector_score if max_vector_score > 0 else 0
            if doc_id not in merged_scores:
                merged_scores[doc_id] = {
                    'doc': doc,
                    'vector_score': normalized_score,
                    'bm25_score': 0.0
                }
            else:
                merged_scores[doc_id]['vector_score'] = normalized_score
        
        for doc, score in bm25_results:
            doc_id = id(doc)
            normalized_score = score / max_bm25_score if max_bm25_score > 0 else 0
            if doc_id not in merged_scores:
                merged_scores[doc_id] = {
                    'doc': doc,
                    'vector_score': 0.0,
                    'bm25_score': normalized_score
                }
            else:
                merged_scores[doc_id]['bm25_score'] = normalized_score
        
        final_results = []
        for doc_id, scores in merged_scores.items():
            combined_score = (
                vector_weight * scores['vector_score'] + 
                bm25_weight * scores['bm25_score']
            )
            scores['doc'].metadata['combined_score'] = combined_score
            scores['doc'].metadata['vector_score'] = scores['vector_score']
            scores['doc'].metadata['bm25_score'] = scores['bm25_score']
            final_results.append((scores['doc'], combined_score))
        
        final_results.sort(key=lambda x: x[1], reverse=True)
        
        print(f"合并后结果数: {len(final_results)}")
        
        return [doc for doc, score in final_results[:k]]

    def similarity_search(self, query: str, k: int = 3) -> List[Document]:
        """兼容旧接口：默认使用混合检索"""
        return self.hybrid_search(query, k=k)

    def delete_collection(self):
        """删除所有集合"""
        if self.chroma_client:
            try:
                self.chroma_client.delete_collection(self.collection_name)
            except:
                pass
        self.docs = []
        self.bm25 = None
        docs_path = os.path.join(self.persist_path, "docs.pkl")
        if os.path.exists(docs_path):
            os.remove(docs_path)


from rank_bm25 import BM25Okapi
