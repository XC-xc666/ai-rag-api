# 企业知识库RAG问答系统

基于LangChain框架的电商客服知识库问答系统，支持文档解析、混合检索、智能问答和可追溯验证。

## 🎯 项目定位

面向电商客服场景的企业知识库RAG问答系统，提供精准的售后服务规范查询能力。

## ✨ 功能特点

- 📄 **文档解析**：支持PDF文档自动加载、语义切分
- 🔍 **混合检索**：向量检索 + BM25关键词检索，提升召回准确率
- 💬 **智能问答**：基于GLM-4-Flash的高质量问答
- 📚 **来源追溯**：返回引用来源，支持答案可验证
- 🚀 **一键部署**：Docker Compose快速启动
- 💻 **可视化UI**：Streamlit聊天界面，支持连续对话

## 🏗️ 架构设计

```
PDF/Docx → Loader → Splitter → Embedder → VectorStore(ChromaDB)
                                              ↓
                                        Retriever(向量+BM25)
                                              ↓
                                    Prompt约束 → LLM(GLM-4) → citations
```

### 技术栈

| 分类 | 技术 | 版本 |
|------|------|------|
| 框架 | LangChain | >=0.2 |
| API | FastAPI | >=0.115.0 |
| UI | Streamlit | >=1.32.0 |
| 向量存储 | ChromaDB | >=0.4.22 |
| 关键词检索 | rank_bm25 | >=0.2.2 |
| LLM | GLM-4-Flash | API |
| 部署 | Docker Compose | >=2.0 |

## 🚀 快速启动

### 环境要求

- Windows 10/11 + Docker Desktop
- 智谱GLM-4-Flash API Key

### 启动命令

```bash
# 1. 进入项目目录
cd ai-rag-api

# 2. 启动服务
docker compose up -d

# 3. 查看服务状态
docker compose ps
```

### 服务访问

| 服务 | 地址 |
|------|------|
| 前端聊天 | http://localhost:8501 |
| API文档 | http://localhost:8000/docs |

### 停止服务

```bash
docker compose down
```

## 📡 API接口

### 问答接口

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "消费者申请换货后，商家多久内必须处理?",
    "top_k": 3
  }'
```

**响应示例**：

```json
{
  "answer": "商家需要在消费者申请换货后，在平台要求的时间内处理...[3]",
  "citations": [
    {
      "source": "商家售后服务管理规范.pdf",
      "score": 0.4,
      "vector_score": 0.0,
      "bm25_score": 1.0,
      "snippet": "..."
    }
  ]
}
```

### 文档入库接口

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "/app/knowledge_base/商家售后服务管理规范.pdf"
  }'
```

## 🔍 混合检索机制

### 检索策略

本系统采用**混合检索**策略：

```
用户问题
    ↓
向量检索(top-k) ──┐
                  ├──→ 合并去重 → 加权排序 → 最终结果
BM25检索(top-k) ──┘
```

### 权重配置

| 检索方式 | 默认权重 | 说明 |
|---------|---------|------|
| 向量检索 | 0.6 | 基于语义相似度，理解问题意图 |
| BM25检索 | 0.4 | 基于关键词匹配，精确查询 |

### 检索流程

1. **向量检索**：使用ChromaDB + all-MiniLM-L6-v2模型进行语义匹配
2. **BM25检索**：使用rank_bm25进行关键词匹配，支持中文二元分词
3. **结果合并**：去除重复文档，合并不同检索方式的得分
4. **加权排序**：按权重计算综合分数，返回Top-K结果

## 📁 项目结构

```
ai-rag-api/
├── app/                    # FastAPI应用
│   ├── main.py             # 主应用入口
│   ├── schemas.py          # 数据模型定义
│   ├── routes/             # API路由
│   │   ├── ingest.py       # 文档入库接口
│   │   └── query.py        # 问答查询接口
│   └── services/           # 业务服务
│       ├── loader.py       # 文档加载服务
│       ├── splitter.py     # 文本切分服务
│       ├── hybrid_retriever.py  # 混合检索服务
│       ├── vectorstore.py  # 向量存储服务
│       └── rag_chain.py    # RAG问答链
├── ui/                     # Streamlit前端
│   └── app.py              # 聊天界面
├── knowledge_base/         # 知识库文档
│   └── 商家售后服务管理规范.pdf
├── chroma_db/              # 向量数据库（运行时生成）
├── docker-compose.yml      # Docker Compose配置
├── Dockerfile              # API服务镜像
├── Dockerfile.ui           # UI服务镜像
├── requirements.txt        # Python依赖
├── .env                    # 环境变量
└── init_knowledge.py       # 知识库初始化脚本
```

## 🛠️ 开发指南

### 本地开发

```bash
# 1. 创建虚拟环境
python -m venv .venv
source .venv/Scripts/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 设置环境变量
cp .env.example .env
# 编辑 .env 配置API Key

# 4. 启动API服务（开发模式）
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 5. 启动UI服务（另一个终端）
streamlit run ui/app.py
```

### 修改代码后重新部署

```bash
# 修改API代码
docker compose up -d --build api

# 修改UI代码
docker compose up -d --build ui

# 添加新文档
docker exec rag-api python init_knowledge.py
```

## 📦 Docker Compose配置

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./chroma_db:/app/chroma_db
      - ../knowledge_base:/app/knowledge_base
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OPENAI_BASE_URL=${OPENAI_BASE_URL}

  ui:
    build:
      context: .
      dockerfile: Dockerfile.ui
    ports:
      - "8501:8501"
```

## 🔧 配置说明

### 环境变量

```env
# .env 文件配置
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
CHROMA_PATH=./chroma_db
KNOWLEDGE_DIR=/app/knowledge_base
```

### 文本切分策略

```python
# app/services/splitter.py
chunk_size = 1200      # 基于文档平均长度(1153.57字)
chunk_overlap = 200    # 防止关键信息丢失
separators = ["\n\n", "\n", "。", "！", "？"]  # 中文分隔符
```

## 🧪 测试验证

### 测试问答

```bash
# 测试API
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "什么是售后服务?"}'
```

### 验证指标

- ✅ 服务启动成功
- ✅ 知识库初始化完成
- ✅ 问答接口返回正确答案
- ✅ 引用来源正确返回

## 📝 设计决策

1. **chunk策略**：使用1200字符作为chunk_size，基于文档平均长度统计，确保语义完整性
2. **citations强制回传**：所有回答必须返回引用来源，实现可追溯性
3. **抗幻觉设计**：Prompt约束"只在context里回答；没有足够信息就说不知道"
4. **混合检索**：结合向量和BM25检索，兼顾语义理解和关键词匹配


**项目状态**: ✅ 可运行 | **最后更新**: 2026-06-17
