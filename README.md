# Insight Forge: Deep Research Analyst

![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-Stateful_Agents-orange)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![pytest](https://img.shields.io/badge/testing-pytest-green)

Insight Forge is an autonomous AI Research Analyst powered by **LangGraph**. It transforms high-level topics into comprehensive, multi-perspective markdown reports with zero hallucinations. By orchestrating a Directed Acyclic Graph (DAG) of specialized agents, it efficiently builds research plans, gathers data, and synthesizes actionable recommendations.

## Features

### Multi-Agent Architecture
This application is powered by a robust LangGraph setup featuring several specialized agents:
1. **Policy Checker (MCP Client)**: Uses a local Model Context Protocol (MCP) server running via `stdio` to verify the research topic against an active, SQLite-backed policy database. If the topic is restricted (e.g., politics, adult-content), the DAG aborts immediately to ensure compliance.
2. **Supervisor Planner**: Breakdowns the user's topic into specialized subtasks.
3. **Parallel Researchers**: Three distinct agents execute concurrently using DuckDuckGo Search capabilities:
   - Web Search Agent
   - Fact Checker Agent
   - Summarizer Agent
4. **Synthesizer**: Aggregates parallel findings into a cohesive draft.
5. **Critic Reflection Loop**: Evaluates the draft for bias, missing citations, and depth. Uses a conditional edge to route back to the Synthesizer if improvements are needed (max 3 revisions).
6. **Output Formatter**: Generates the final 4-part deliverable mapped exactly to PRD requirements (`Executive Summary`, `Comprehensive Findings`, `Balanced Perspective`, `Actionable Recommendations`).

### Core Capabilities
- **Human-in-the-Loop (HITL)**: Built-in state checkpointing allows users to review, edit, or reject the AI-generated research plan before the system begins time-consuming internet searches.
- **Configurable Models**: Employs an intelligent routing system using `pydantic-settings` to toggle between frontier reasoning models (e.g., `gemini-1.5-pro`) and fast routing models (e.g., `gemini-1.5-flash`).
- **Observability**: Fully integrated with LangSmith for deep tracing and cost analytics.

---

## 🚀 Quick Start

### 1. Prerequisites
Ensure you have [uv](https://github.com/astral-sh/uv) installed, an incredibly fast Python package manager.
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone and Configure
```bash
git clone https://github.com/your-username/insight-forge.git
cd insight-forge

# Seed the local SQLite database for the MCP Policy Server
uv run python src/insight_forge/db/setup.py

# Create your local environment file
cp .env.example .env.local
```

### 3. Environment Variables
Open `.env.local` and configure your API keys. **Google Gemini is required** for the LLM nodes. LangSmith is optional but highly recommended for debugging multi-agent workflows.

```env
APP_ENV="local"
GOOGLE_API_KEY="your_google_gemini_api_key_here"

# --- Optional LangSmith Tracing ---
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT="https://api.smith.langchain.com"
LANGCHAIN_API_KEY="your_langsmith_api_key_here"
LANGCHAIN_PROJECT="Insight_Forge"

# --- Optional Model Overrides ---
LLM__REASONING_MODEL="gemini-3.1-flash-lite"
LLM__ROUTING_MODEL="gemini-3.1-flash-lite"
LLM__CRITIC_MODEL="gemini-3.1-flash-lite"
```

### 4. Run the Application
You don't need to manually create virtual environments; `uv` handles it automatically!
```bash
uv run streamlit run app.py
```

---

## 🧪 Testing Suite

Insight Forge includes a comprehensive, offline, and cost-free testing suite using `pytest` and `pytest-mock`. The tests mock out the Gemini LLM calls and DuckDuckGo search requests to ensure you can validate LangGraph routing logic without spending API credits or hitting rate limits.

To run the unit and integration tests:
```bash
uv run pytest
```

---

## 🧠 Architecture Overview

The system operates on a **7-Layer Agentic Architecture**, emphasizing separation of concerns:
1. **Infrastructure**: `uv`
2. **Observability**: LangSmith ready.
3. **Guardrails**: Model Context Protocol (MCP) + HITL.
4. **Orchestration**: LangGraph `StateGraph`.
5. **Memory**: LangGraph `MemorySaver` for thread state.
6. **Tools**: DuckDuckGo Search (`ddgs`).
7. **Inference**: Google Gemini models via `langchain-google-genai`.

## Contributing
Contributions are welcome! Please ensure you adhere to the project's agentic `.agentic/standards.md` when submitting PRs. Make sure all `pytest` checks pass before opening a pull request.
