# Agent Patterns Reference

## Khi nào đọc file này

Đọc khi thiết kế hoặc implement AI agent systems.

## Table of Contents

1. [Agent Types](#1-agent-types)
2. [Tool Design](#2-tool-design)
3. [Memory Systems](#3-memory-systems)
4. [Multi-Agent Orchestration](#4-multi-agent-orchestration)
5. [Error Handling & Reliability](#5-error-handling--reliability)

---

## 1. Agent Types

### ReAct Agent (Reason + Act)
```python
# Pattern: Think → Act → Observe → Think → ...
from langchain.agents import create_react_agent
from langchain import hub

prompt = hub.pull("hwchase17/react")
agent = create_react_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
```
**Dùng khi:** General purpose, cần transparency về reasoning.

### Tool-calling Agent (production recommended)
```python
from langchain.agents import create_tool_calling_agent

agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(
    agent=agent,
    tools=tools,
    max_iterations=10,      # Prevent infinite loops
    handle_parsing_errors=True
)
```

### Plan-and-Execute
```python
# 1. Planner tạo plan
# 2. Executor thực hiện từng step
# 3. Replanner điều chỉnh nếu cần
```
**Dùng khi:** Tasks phức tạp, cần structured approach.

---

## 2. Tool Design

### Anatomy of a good tool
```python
from langchain.tools import tool
from pydantic import BaseModel, Field

class SearchInput(BaseModel):
    query: str = Field(description="Search query in Vietnamese or English")
    max_results: int = Field(default=5, description="Number of results, 1-10")

@tool("web_search", args_schema=SearchInput, return_direct=False)
def web_search(query: str, max_results: int = 5) -> str:
    """
    Search the web for current information.

    Use this when:
    - User asks about recent events (after your knowledge cutoff)
    - Need to verify facts
    - Looking up specific URLs or products

    Do NOT use when:
    - Information is in context already
    - Question is about general knowledge
    """
    # Implementation
    results = search_api(query, max_results)
    return format_results(results)
```

### Tool design principles
- **Single responsibility:** Mỗi tool làm 1 việc rõ ràng
- **Clear docstring:** Agent dùng docstring để quyết định khi nào dùng tool
- **Structured input:** Dùng Pydantic schema, không raw string
- **Meaningful output:** Return formatted string, không raw JSON
- **Fail gracefully:** Return error message thay vì raise exception

---

## 3. Memory Systems

### Conversation buffer (simple)
```python
from langchain.memory import ConversationBufferWindowMemory

memory = ConversationBufferWindowMemory(k=10)  # Last 10 messages
```

### Summary memory (long conversations)
```python
from langchain.memory import ConversationSummaryBufferMemory

memory = ConversationSummaryBufferMemory(
    llm=llm,
    max_token_limit=2000,
    return_messages=True
)
# Auto-summarizes old messages khi đạt limit
```

### Vector memory (semantic search over history)
```python
from langchain.memory import VectorStoreRetrieverMemory

memory = VectorStoreRetrieverMemory(
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3})
)
# Retrieve relevant past conversations, không phải toàn bộ history
```

### External persistent memory
```python
import json
from pathlib import Path

class PersistentMemory:
    def __init__(self, user_id: str):
        self.path = Path(f"memory/{user_id}.json")
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {}

    def remember(self, key: str, value: any):
        self.data[key] = value
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2))

    def recall(self, key: str, default=None):
        return self.data.get(key, default)
```

---

## 4. Multi-Agent Orchestration

### Supervisor pattern
```python
# Supervisor nhận task, phân công cho worker agents
supervisor_prompt = """
You are a supervisor coordinating specialized agents.
Available agents: {agents}
Current task: {task}
Decide which agent should handle this, or if FINISH.
"""

# Router
def route(state):
    last_message = state["messages"][-1]
    if "FINISH" in last_message.content:
        return "finish"
    return last_message.content.strip()  # agent name
```

### Sequential pipeline
```python
# Agent 1 → Agent 2 → Agent 3
def research_pipeline(topic: str):
    researcher_result = researcher_agent.invoke({"task": f"Research: {topic}"})
    writer_result = writer_agent.invoke({"research": researcher_result, "task": "Write article"})
    reviewer_result = reviewer_agent.invoke({"draft": writer_result, "task": "Review and improve"})
    return reviewer_result
```

### Parallel execution
```python
import asyncio

async def parallel_research(topics: list[str]):
    tasks = [researcher_agent.ainvoke({"task": t}) for t in topics]
    results = await asyncio.gather(*tasks)
    return results
```

---

## 5. Error Handling & Reliability

### Retry with backoff
```python
import time
from functools import wraps

def retry(max_attempts=3, backoff_factor=2):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise
                    wait = backoff_factor ** attempt
                    print(f"Attempt {attempt+1} failed, retry in {wait}s: {e}")
                    time.sleep(wait)
        return wrapper
    return decorator

@retry(max_attempts=3)
def call_llm(prompt):
    return client.messages.create(...)
```

### Circuit breaker pattern
```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_timeout=60):
        self.failures = 0
        self.threshold = failure_threshold
        self.timeout = recovery_timeout
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half-open

    def call(self, func, *args, **kwargs):
        if self.state == "open":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "half-open"
            else:
                raise Exception("Circuit breaker OPEN — service unavailable")
        try:
            result = func(*args, **kwargs)
            self.failures = 0
            self.state = "closed"
            return result
        except Exception as e:
            self.failures += 1
            self.last_failure_time = time.time()
            if self.failures >= self.threshold:
                self.state = "open"
            raise
```

### Fallback chain
```python
def llm_with_fallback(prompt: str) -> str:
    # Keep model IDs in config and verify current IDs/pricing from official docs.
    models = [
        PRIMARY_REASONING_MODEL,
        FAST_CHEAP_MODEL,
        BACKUP_PROVIDER_MODEL,
    ]
    for model in models:
        try:
            return call_model(model, prompt)
        except Exception as e:
            print(f"Model {model} failed: {e}, trying next...")
    raise Exception("All models failed")
```
