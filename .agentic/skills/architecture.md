# Architecture

This document tracks the tech stack, architectural patterns, and Architectural Decision Records (ADRs).

## Tech Stack
- **Language**: Python >= 3.12
- **Environment Management**: `uv`
- **Agentic Framework**: `langgraph`

## Patterns: The 7-Layer Agentic Architecture
This project adheres to the following layered separation of concerns:
1. **Infrastructure**: Compute and deployment environment (`uv`, Docker, Cloud).
2. **Observability**: Tracing, logging, and metrics (**LangSmith** as primary for native LangGraph support; **Langfuse** as an open-source alternative).
3. **Guardrails**: Input validation, HITL logic, and security checks.
4. **Orchestration**: The DAG, workflow state management, and multi-agent routing (LangGraph).
5. **Memory**: Durable checkpointing and state persistence (PostgreSQL/Redis).
6. **Tools**: External integrations and schemas (APIs, search, scraping).
7. **Inference**: The LLM calls and reasoning logic (Small vs Frontier models).
