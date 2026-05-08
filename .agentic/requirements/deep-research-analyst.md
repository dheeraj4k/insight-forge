# Business Requirement: Autonomous Deep Research & Report Generation

## 1. Vision & Problem Statement
**Stakeholder:** Solo Founder / Knowledge Worker
**The Problem:** Manual research takes 4–12+ hours per report. Information overload leads to missed insights and lack of structure.
**The Goal:** An "AI Research Analyst" that delivers a polished, multi-perspective report from a single high-level topic with minimal intervention.

## 2. Core Deliverables
The system must produce a Markdown-formatted report containing:
- **Executive Summary:** High-level "Bottom Line Up Front" (BLUF).
- **Comprehensive Findings:** Evidence-backed insights with citations.
- **Balanced Perspective:** Both Pros/Cons and identification of "Information Gaps."
- **Actionable Recommendations:** Strategic "Next Steps" for the user.

## 3. User Parameters (Input)
- **Topic:** (e.g., "Market for Solar in Bengaluru")
- **Depth:** (Basic, Deep Dive, Comprehensive)
- **Target Audience:** (Investor, Internal Team, Technical)
- **Focus Areas:** (Optional specific sub-topics)

## 4. Business Success Criteria
- **Accuracy:** Zero hallucinations; every claim must be mapped to a source.
- **Efficiency:** End-to-end report generation in under 15 minutes.
- **Usability:** Human-in-the-Loop (HITL) checkpoints for "Plan Approval" so the user doesn't waste tokens on the wrong path.

## 5. Non-Technical Constraints
- The tone should be professional and analytical.
- Sources must be diverse (Global tech news + local Indian context where applicable).