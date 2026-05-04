# Agentic Design Pattern

An prompt chaining agentic design patterns using **CrewAI** and **LangChain**.

Each pattern folder contains two subdirectories:
- `crewai/` — Implementation using CrewAI framework
- `langchain/` — Implementation using LangChain / LangGraph

## Patterns

### Foundational Patterns
| Pattern | Description |
|---|---------|-------------|
| Prompt Chaining | Sequential sub-task decomposition |

## Setup

```bash
pip install requirements.txt
export OPENAI_API_KEY="your-key-here"
```

> **Note:** These examples use `ChatOpenAI` as the default LLM. Replace with any other preferred provider (Anthropic, Google, etc.) as needed.