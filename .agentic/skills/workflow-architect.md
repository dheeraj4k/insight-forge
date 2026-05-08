---
name: workflow-orchestrator
description: Use for designing agentic workflows, DAGs, state management, and multi-agent hierarchies.
version: 1.0.0
triggers: ["LangGraph", "workflow", "DAG", "stateful", "supervisor", "multi-agent"]
dependencies: ["/.agentic/skills/architecture.md"]
---

# Agentic Workflow & Orchestration

## Core Principles
- **Layered Separation:** Ensure logic fits into the 7-layer architecture (Inference, Tools, Memory, Orchestration, Guardrails, Observability, Infrastructure).
- **Durable State:** All state must be external and checkpointed (PostgreSQL/Redis). Never rely on in-prompt memory for long-running tasks.
- **Pattern Validation:**
    - Use **Planner → Actor → Validator** for complex reasoning.
    - Use **Hierarchical Supervision** for task decomposition.
    - Implement **Hard Limits** on loops to prevent infinite execution.

## Verification Checklist
- Nodes must receive `state`, return a dictionary updating the `state`, and be pure functions or classes where possible.
- Use explicit `END` nodes for termination.
- **Model Context Protocol (MCP)**: For decoupled knowledge retrieval or tool execution (like policy databases), use MCP via stdio subprocesses. LangGraph nodes can act as MCP clients, querying the MCP server and updating the state before routing.
- [ ] Is the state persistent and resumable?
- [ ] Does the workflow have an explicit exit condition?
- [ ] Are branching paths handled via conditional edges?