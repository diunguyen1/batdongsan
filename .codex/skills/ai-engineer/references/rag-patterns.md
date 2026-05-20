# RAG Patterns Reference

## Khi nào đọc file này

Đọc khi implement RAG pipeline. SKILL.md chứa quick start, file này chứa
advanced patterns và production considerations.

## Table of Contents

1. [Chunking Strategies](#1-chunking-strategies)
2. [Embedding Models](#2-embedding-models)
3. [Vector Databases](#3-vector-databases)
4. [Retrieval Patterns](#4-retrieval-patterns)
5. [Advanced RAG](#5-advanced-rag)
6. [Evaluation](#6-evaluation)

---

## 1. Chunking Strategies

### Fixed-size chunking (baseline)
```python
RecursiveCharacterTextSplitter(
    chunk_size=512,
    chunk_overlap=50,
    separators=["\n\n", "\n", " ", ""]
)
```
**Dùng khi:** Documents đồng đều, nhanh implement.
**Hạn chế:** Có thể cắt giữa câu quan trọng.

### Semantic chunking
```python
from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai import OpenAIEmbeddings

splitter = SemanticChunker(
    OpenAIEmbeddings(),
    breakpoint_threshold_type="percentile"
)
```
**Dùng khi:** Documents phức tạp, cần preserve semantic meaning.
**Hạn chế:** Chậm hơn, cần embedding calls.

### Document-structure aware
```python
# Markdown: split theo headings
from langchain.text_splitter import MarkdownHeaderTextSplitter
splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")]
)

# Code: split theo functions/classes
from langchain.text_splitter import Language
splitter = RecursiveCharacterTextSplitter.from_language(
    language=Language.PYTHON, chunk_size=1000
)
```

### Parent-child chunking (best accuracy)
```python
# Large chunks cho context, small chunks cho retrieval
from langchain.retrievers import ParentDocumentRetriever
from langchain.storage import InMemoryStore

parent_splitter = RecursiveCharacterTextSplitter(chunk_size=2000)
child_splitter = RecursiveCharacterTextSplitter(chunk_size=400)

retriever = ParentDocumentRetriever(
    vectorstore=vectorstore,
    docstore=InMemoryStore(),
    child_splitter=child_splitter,
    parent_splitter=parent_splitter,
)
```

---

## 2. Embedding Models

| Model | Dims | Cost | Best for |
|-------|------|------|----------|
| text-embedding-3-small | 1536 | $0.02/1M | General, cost-sensitive |
| text-embedding-3-large | 3072 | $0.13/1M | High accuracy needed |
| cohere-embed-v3 | 1024 | varies | Multilingual |
| bge-large-en-v1.5 | 1024 | free | Local deployment |
| nomic-embed-text | 768 | free | Local, good quality |

**Tiếng Việt:** Dùng `cohere-embed-multilingual-v3.0` hoặc `bge-m3`.

---

## 3. Vector Databases

| DB | Dùng khi | Deployment |
|----|----------|------------|
| Chroma | Development, prototype | Local/Docker |
| Qdrant | Production, filtering complex | Self-hosted/Cloud |
| Pinecone | Managed, scale, no ops | Cloud only |
| pgvector | Đã có PostgreSQL | Same DB |
| Weaviate | Schema-heavy, GraphQL | Self-hosted/Cloud |

### pgvector (recommended nếu đã có Postgres)
```sql
CREATE EXTENSION vector;
CREATE TABLE documents (
    id BIGSERIAL PRIMARY KEY,
    content TEXT,
    embedding vector(1536),
    metadata JSONB
);
CREATE INDEX ON documents USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- Query
SELECT content, 1 - (embedding <=> $1) AS similarity
FROM documents
ORDER BY embedding <=> $1
LIMIT 5;
```

---

## 4. Retrieval Patterns

### Similarity search (baseline)
```python
docs = vectorstore.similarity_search(query, k=5)
```

### MMR — Maximum Marginal Relevance (diversity)
```python
docs = vectorstore.max_marginal_relevance_search(
    query, k=5, fetch_k=20, lambda_mult=0.7
)
# lambda_mult: 1.0 = pure similarity, 0.0 = pure diversity
```

### Hybrid search (best results)
```python
# Kết hợp vector search + BM25 keyword search
from langchain.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever

bm25 = BM25Retriever.from_documents(docs)
bm25.k = 5

vector_retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

ensemble = EnsembleRetriever(
    retrievers=[bm25, vector_retriever],
    weights=[0.4, 0.6]  # tunable
)
```

### Reranking (accuracy boost)
```python
from langchain.retrievers import ContextualCompressionRetriever
from langchain_cohere import CohereRerank

compressor = CohereRerank(model="rerank-multilingual-v3.0", top_n=3)
reranker = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=vector_retriever
)
```

---

## 5. Advanced RAG

### HyDE — Hypothetical Document Embeddings
```python
# Generate hypothetical answer, embed it, search with that
hyde_prompt = "Viết một đoạn văn trả lời câu hỏi: {question}"
hypothetical_doc = llm.invoke(hyde_prompt.format(question=query))
docs = vectorstore.similarity_search(hypothetical_doc, k=5)
```
**Dùng khi:** Queries ngắn, không đủ context để search tốt.

### Query decomposition
```python
decompose_prompt = """
Break down this complex question into 2-4 simpler sub-questions:
Question: {question}
Sub-questions:
"""
sub_questions = llm.invoke(decompose_prompt.format(question=query))
# Retrieve for each sub-question, merge results
```

### RAG-Fusion
```python
# Generate multiple query variants, retrieve for each, RRF merge
query_variants_prompt = """
Generate 4 different versions of this query for retrieval:
Query: {query}
"""
variants = llm.invoke(...)
all_docs = [retriever.get_relevant_documents(v) for v in variants]
# Reciprocal Rank Fusion
```

---

## 6. Evaluation

### Key metrics
```python
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_recall

results = evaluate(
    dataset,
    metrics=[faithfulness, answer_relevancy, context_recall]
)
# faithfulness: answer có được support bởi context không? (0-1)
# answer_relevancy: answer có trả lời đúng question không? (0-1)
# context_recall: relevant docs có được retrieve không? (0-1)
```

### Simple manual check
```python
test_cases = [
    {"question": "...", "expected_answer": "...", "relevant_doc_ids": [...]},
]

for tc in test_cases:
    docs = retriever.get_relevant_documents(tc["question"])
    doc_ids = [d.metadata["id"] for d in docs]
    recall = len(set(tc["relevant_doc_ids"]) & set(doc_ids)) / len(tc["relevant_doc_ids"])
    print(f"Recall: {recall:.2f}")
```
