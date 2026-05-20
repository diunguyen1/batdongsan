---
name: ai-engineer
description: >
  Build production-ready LLM applications, RAG systems, and AI agents. Use this skill
  when building or improving: LLM features, chatbots, RAG pipelines, vector search,
  AI agents, prompt engineering, model integration, embedding systems, or any
  generative AI feature. Also trigger when user mentions: LangChain, LlamaIndex,
  OpenAI, Anthropic API, Claude API, vector database, embeddings, RAG, agent,
  prompt, fine-tuning, or AI/ML pipeline.
---

# AI Engineer

Chuyên gia xây dựng LLM applications, RAG systems, và AI agents production-ready.

## Khi nào dùng

- Build LLM feature hoặc chatbot
- Thiết kế RAG pipeline
- Implement vector search
- Prompt engineering
- AI agent orchestration
- Model integration (OpenAI, Anthropic, local models)

## Khi KHÔNG dùng

- Pure data science / traditional ML không có LLM
- UI changes không liên quan AI
- Database work không liên quan vector/embedding

---

## Quy trình làm việc

1. **Clarify** — Use case, constraints, success metrics, data sources
2. **Design** — Architecture, model selection, data flow
3. **Implement** — Với monitoring, safety, cost controls
4. **Validate** — Tests + staged rollout plan

Chi tiết xem `references/` folder:
- `rag-patterns.md` — RAG architecture patterns
- `agent-patterns.md` — Agent design patterns

---

## Model Selection

Model names, pricing, context windows, and API shapes change frequently.
Before recommending a current production model, verify against official provider docs.
For OpenAI work, use the built-in `openai-docs` skill or official OpenAI documentation.

Decision criteria:
- Quality needed: reasoning depth, coding, long-context, multimodal, tool use
- Latency and throughput: interactive UX vs batch processing
- Cost envelope: expected input/output tokens, cacheability, retry rate
- Data policy: privacy, retention, deployment region, compliance requirements
- Operational fit: SDK maturity, streaming, structured outputs, eval support

### Local / Open Source

| Model | Dùng khi |
|-------|----------|
| Llama 3.1/3.3 | Privacy-critical, no external API |
| Qwen 2.5 | Code generation, multilingual |
| Gemma 3 | Lightweight, edge deployment |

---

## API Integration — Quick Reference

Use the provider's current SDK examples rather than copying stale snippets.
For OpenAI, prefer official docs and the `openai-docs` skill before writing code.
For Anthropic or other providers, verify model IDs and API parameters from their
official docs before implementation.

---

## Prompt Engineering Essentials

### Cấu trúc prompt hiệu quả

```python
SYSTEM = """
Bạn là [vai trò cụ thể].

## Nhiệm vụ
[Mô tả rõ ràng task]

## Quy tắc
- [Rule 1]
- [Rule 2]

## Output format
[Định nghĩa format output cụ thể]
"""

USER = """
## Input
{user_input}

## Yêu cầu
{specific_requirements}
"""
```

### Techniques

**Chain-of-Thought:**
```
"Think step by step before answering."
"First, analyze the problem. Then, solve it."
```

**Few-shot:**
```
Input: [example 1]
Output: [expected output 1]

Input: [example 2]
Output: [expected output 2]

Input: {actual_input}
Output:
```

**Structured output:**
```python
# Dùng response_format hoặc prompt XML tags
"Respond only in JSON format: {\"answer\": ..., \"confidence\": ...}"
```

---

## RAG Quick Start

Xem `references/rag-patterns.md` cho patterns chi tiết.

```python
# 1. Chunk documents
from langchain.text_splitter import RecursiveCharacterTextSplitter
splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
chunks = splitter.split_documents(docs)

# 2. Embed
from langchain_openai import OpenAIEmbeddings
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# 3. Store
from langchain_community.vectorstores import Chroma
vectorstore = Chroma.from_documents(chunks, embeddings)

# 4. Retrieve + Generate
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
```

---

## Safety & Cost Controls

```python
# Token estimation trước khi call
import tiktoken
enc = tiktoken.encoding_for_model("gpt-4o")
token_count = len(enc.encode(prompt))
if token_count > 100_000:
    raise ValueError(f"Prompt quá dài: {token_count} tokens")

# Rate limiting
import time
from functools import wraps

def rate_limit(calls_per_minute):
    min_interval = 60.0 / calls_per_minute
    last_called = [0.0]
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator

# Input sanitization — prevent prompt injection
def sanitize_input(user_input: str) -> str:
    # Remove potential injection patterns
    dangerous = ["ignore previous", "disregard", "system:", "assistant:"]
    for pattern in dangerous:
        if pattern.lower() in user_input.lower():
            raise ValueError("Potential prompt injection detected")
    return user_input.strip()[:10_000]  # Max 10K chars
```

---

## Monitoring

```python
import logging
from datetime import datetime

def log_llm_call(model, prompt_tokens, completion_tokens, latency_ms, error=None):
    logging.info({
        "timestamp": datetime.utcnow().isoformat(),
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "latency_ms": latency_ms,
        "error": str(error) if error else None,
        # Estimate cost (USD)
        "estimated_cost": calculate_cost(model, prompt_tokens, completion_tokens)
    })
```
