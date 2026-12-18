---
name: evidence-and-gap-protocol
description: Shared Evidence and Gap Capture Protocol applied uniformly across all assessment category rulebooks (Best Agentic AI, Responsible AI, Engineering Excellence, and Secured AI) to standardize maturity ratings, top-N evidence citations, and top-N gap reporting.
---

# Shared Evidence & Gap Capture Protocol (`evidence-and-gap-protocol.md`)

> **DRY Standard:** This single protocol governs the output format for all four assessment category rulebooks ([`best-agentic-ai-rules.md`](best-agentic-ai-rules.md), [`responsible-ai-rules.md`](responsible-ai-rules.md), [`engineering-excellence-rules.md`](engineering-excellence-rules.md), and [`secured-ai-rules.md`](secured-ai-rules.md)).

## Required Outputs per Category

When applying any category rulebook to a project submission, produce the following three elements—respecting `top_evidences_per_category` and `top_gaps_per_category` from [`Config/CONFIG.md`](../Config/CONFIG.md) (default: **Top 3** each):

1. **Overall Category Assessment:**
   - **Maturity Level:** One of `Strong`, `Moderate`, `Emerging`, or `Not Evidenced` (calibrated fairly for a project prototype moving toward a 30/60/90-day enterprise pilot).
   - **Qualitative Summary:** Concise 2–4 sentence synthesis of the project's strengths and readiness in this category.

2. **Top `N` Evidences Found** (`N = top_evidences_per_category`, default `3`):
   - Cite the `N` strongest, concrete, verifiable proofs observed during the static scan.
   - Each item must map to a specific criterion from the category rulebook and cite exact verified relative file paths, modules, configs, test suites, or artifacts (per [`assessment-guardrails.md`](assessment-guardrails.md), Guardrail 7).

3. **Top `N` Gaps / Missing Aspects** (`N = top_gaps_per_category`, default `3`):
   - Identify the `N` most impactful missing capabilities, unsubstantiated claims, or pilot-readiness weaknesses observed against the category rulebook.
   - Phrase each gap objectively and constructively for judges and stakeholders; never echo raw secrets or PII (per [`assessment-guardrails.md`](assessment-guardrails.md), Guardrail 8).
