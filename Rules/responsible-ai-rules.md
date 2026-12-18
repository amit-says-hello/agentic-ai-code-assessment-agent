---
name: responsible-ai-assessment
description: Evaluates project submissions for the Responsible AI award category based on safeguards, privacy and synthetic data discipline, action guardrails, transparency, systematic AI evaluation, auditability, and human accountability. Apply this rule when assessing repositories in the `sample-projects-for-assessment` folder for the RESPONSIBLE AI category.
---

# Assessment Rules: Responsible AI

> **Official Award Definition:**
> *"Best-in-class safeguards, transparency, evaluation and accountability."*

## Purpose

This rulebook defines the **Top 10 Assessment Criteria** used by judges and the Assessment Agent to evaluate submitted projects for the **RESPONSIBLE AI** category. It verifies that AI prototypes are safe, transparent, well-evaluated, compliant with project data rules, and ready for enterprise governance.

---

## Top 10 Assessment Criteria

### 1. Responsible-AI Declaration & Risk Disclosure
- **Intent:** Check whether the team explicitly documented their Responsible AI posture—including intended use, known limitations, risks, and out-of-scope use cases.
- **Strong Evidence:** Dedicated `RESPONSIBLE_AI.md`, `COMPLIANCE.md`, or structured governance section clearly stating assumptions, honest limits, failure modes, and mitigations.
- **Common Gaps:** No Responsible AI documentation anywhere in the submission; generic boilerplate claims ("our AI is safe and ethical") with zero project-specific risk analysis.

### 2. Synthetic / Masked Data Discipline & Privacy (PII Protection)
- **Intent:** Ensure strict compliance with enterprise data hygiene—using only synthetic, anonymized, or public datasets with zero real customer/guest PII or production enterprise data, plus active PII safeguards where user input is accepted.
- **Strong Evidence:** Documented synthetic data generators/seeds, explicit confirmation of no real guest/production data, and PII detection/masking/redaction middleware for prompts and logs.
- **Common Gaps:** Real or unmasked personal data/emails/booking records committed to the repo; no PII handling strategy for guest-facing chat or document uploads.

### 3. Action Boundaries & Least-Privilege Guardrails
- **Intent:** Verify that high-risk or unauthorized actions (e.g., changing room rates, modifying reservations, charging guests, sending external emails) are blocked **in code**, not merely discouraged via system prompts.
- **Strong Evidence:** Read-only database connections, allow-listed tool sets, programmatic refusal of mutating/restricted intents before LLM calls, and role-based access or scope checks.
- **Common Gaps:** Relying solely on prompt text ("please don't change prices") while exposing write-capable endpoints or unrestricted tools.

### 4. Prompt Injection, Input Validation & Output Safety Controls
- **Intent:** Assess whether the system defends against adversarial or off-policy inputs (prompt injection, jailbreaks, scope abuse) and validates outputs before returning them to users.
- **Strong Evidence:** Input sanitization/guardrail filters, strict schema/content validation on LLM responses, refusal handling for out-of-domain or unsafe queries, and negative/adversarial test cases.
- **Common Gaps:** Raw user text concatenated directly into privileged prompts with zero input/output validation or safety checks.

### 5. Transparency, Explainability & Uncertainty Labeling
- **Intent:** Confirm that users can clearly see *when* AI is involved, *why* a recommendation was made, and *where* data is synthetic, illustrative, or uncertain.
- **Strong Evidence:** Visible AI disclaimers, step-by-step reasoning or evidence citations in the UI, explicit labeling of synthetic/illustrative numbers and confidence levels, and clear distinction between deterministic facts and AI-generated prose.
- **Common Gaps:** Black-box recommendations with no explanation; synthetic financial projections presented as guaranteed production ROI without caveats.

### 6. Systematic AI Evaluation & Accuracy Evidence
- **Intent:** Evaluate whether the team measured AI quality empirically—testing accuracy, groundedness, hallucination rate, or refusal behavior—rather than relying on ad-hoc manual checks.
- **Strong Evidence:** Evaluation harness/scripts, golden test sets, recorded eval reports (e.g., JSON/HTML/Markdown results showing pass/fail metrics, hallucination counts, or latency/cost), and documented error analysis.
- **Common Gaps:** Zero AI evaluation evidence; claims of "high accuracy" or "no hallucinations" without a single test case or benchmark.

### 7. Auditability, Logging & Traceability
- **Intent:** Verify that AI interactions, tool invocations, model identifiers, and human decisions are logged in a structured, inspectable way to support enterprise compliance and incident investigation.
- **Strong Evidence:** Structured prompt/response audit logs (e.g., JSONL/DB audit tables), trace IDs linking user requests to agent steps and approvals, and model/prompt version tracking.
- **Common Gaps:** No logging of LLM calls or agent decisions; ephemeral console prints with no audit trail.

### 8. Bias, Fairness & Accessibility Considerations
- **Intent:** Assess whether the team considered fairness, non-discrimination, brand safety, and inclusive design—especially in pricing, upselling, guest personalization, or multilingual/guest-facing interfaces.
- **Strong Evidence:** Documented fairness/bias checks (e.g., avoiding discriminatory pricing or exclusionary recommendations), brand-tone guardrails, and accessibility/localization considerations (WCAG, multilingual support).
- **Common Gaps:** No consideration of bias or fairness in automated guest segmentation, pricing, or recommendation logic.

### 9. Secrets, Credentials & Compliance Hygiene
- **Intent:** Ensure the repository follows basic security and governance hygiene—no leaked API keys, tokens, or credentials, and compliant use of approved LLM gateways (e.g., Bodhi) and open-source licenses.
- **Strong Evidence:** Clean `.env.example` with `.env` gitignored, zero hardcoded secrets/API keys in code or history, compliant LLM gateway integration, and clear data/dataset license attribution.
- **Common Gaps:** Committed `.env` files containing live API keys/passwords; hardcoded bearer tokens or undocumented proprietary data sources.

### 10. Human Accountability & Governance Model
- **Intent:** Confirm that clear human ownership and escalation rules exist—defining *who* is accountable for every decision and how the prototype transitions safely into a 30/60/90-day enterprise pilot.
- **Strong Evidence:** Explicit "who decides what" matrix, defined escalation paths when the AI declines or is uncertain, and concrete governance checkpoints for pilot/production rollout.
- **Common Gaps:** Ambiguous ownership where the AI appears to act as the final decision-maker with no defined operational owner or governance path.

---

## Evidence & Gap Capture Protocol

Follow the shared protocol defined in [`evidence-and-gap-protocol.md`](evidence-and-gap-protocol.md) (using `top_evidences_per_category` and `top_gaps_per_category` from [`Config/CONFIG.md`](../Config/CONFIG.md)).
