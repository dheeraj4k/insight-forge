---
name: tool-governance-expert
description: Use when defining tool schemas, API integrations, or safety guardrails for agents.
version: 1.0.0
triggers: ["tool", "API", "schema", "permissions", "security", "PII", "human-in-the-loop"]
---

# Tool Execution & Safety Governance

## Zero-Trust Policy
- **Input Validation:** Treat every tool output as untrusted. Validate against strict schemas.
- **Least Privilege:** Tools must only have access to the specific resources required for the task.
- **Human-in-the-Loop (HITL):** Mandatory for any "destructive" action (Delete, Spend, Send Email).

## Implementation Rules
- **Guardrails:** Implement PII redaction and policy enforcement at the input/output boundary.
- **Idempotency:** Ensure tool calls (especially writes) are idempotent to handle retries safely.
- **Circuit Breakers:** Implement circuit breakers for external API dependencies to prevent cascading failures.

## Prohibited Patterns
- Hardcoded API keys in prompts.
- Tools that can execute arbitrary code without a sandbox.