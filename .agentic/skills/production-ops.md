---
name: production-ops-specialist
description: Use for implementing logging, tracing, cost optimization, and CI/CD for agents.
version: 1.0.0
triggers: ["observability", "tracing", "OpenTelemetry", "cost", "tokens", "evaluation", "latency"]
---

# Observability & Production Readiness

## Non-Functional Requirements (NFRs)
- **Tracing:** Use **LangSmith** as the primary platform for debugging and tracing LangGraph executions (it offers a generous free tier and native integration). For an open-source/self-hostable alternative, use **Langfuse**. Ensure OpenTelemetry compatibility for broader metrics.
- **Cost Controls:** Implement model routing (Small models for routing/summary, Frontier models for reasoning). Set token budgets.
- **Fault Tolerance:** Use exponential backoff for retries and fallback to cheaper models on failure.

## Metrics to Monitor
1. **Success Rate:** Percentage of workflows reaching a successful exit condition.
2. **Cost per Workflow:** Track token usage across multi-step plans.
3. **Agent Drift:** Monitor for unexpected behavior changes during model updates.

## Deployment
- Externalize all prompts and configurations from the code.
- Every workflow must pass an E2E simulation of failure modes before deployment.