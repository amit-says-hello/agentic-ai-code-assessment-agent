---
name: secured-ai-assessment
description: Evaluates project submissions for the Secured AI assessment dimension against the OWASP Top 10 for Agentic Applications (2026) — ASI01 through ASI10 — covering goal hijack defense, tool misuse controls, least-privilege identity, agentic supply chain security, code execution sandboxing, memory/context integrity, inter-agent authentication, cascading failure containment, human-agent trust safeguards, and rogue agent governance. Apply this rule whenever assessing repositories in `projects_source_code_root_dir` for the SECURED AI dimension.
---

# Assessment Rules: Secured AI (OWASP Top 10 for Agentic Applications — 2026)

> **Official Security Baseline:**
> *"Defending autonomous and orchestrated AI agents against goal hijacking, tool exploitation, privilege abuse, supply-chain compromise, and runaway execution — grounded in the [OWASP Top 10 for Agentic Applications (2026)](https://genai.owasp.org/top-10-for-agentic-applications-2026/)."*

## Purpose

This rulebook defines the **Top 10 Assessment Criteria (ASI01–ASI10)** used by reviewers and the Assessment Agent to evaluate submitted codebases for the **SECURED AI** dimension (`Secured AI Implementation`). Every submitted codebase is **always** assessed against all ten OWASP Agentic Applications 2026 vulnerability classes to verify whether security controls are engineered in code rather than assumed or deferred.

---

## Top 10 Assessment Criteria (OWASP Agentic Top 10 — 2026)

### 1. ASI01 — Agent Goal Hijack Defense
- **Intent:** Verify that the agent's system objectives, planning logic, and control flow cannot be overridden or redirected by untrusted user inputs, retrieved documents, or indirect prompt injections.
- **Strong Evidence:** Strict separation between system/developer instructions and untrusted data (e.g., structured delimiters, untrusted-data tagging, immutable system prompts), deterministic plan/state-machine boundaries that the LLM cannot rewrite mid-flight, and input/output validation or prompt-injection detection filters.
- **Common Gaps:** Raw user input, web scrapes, or external document text concatenated directly into system prompts; unconstrained agent loops that let untrusted tool outputs alter high-level goals or workflow routing.

### 2. ASI02 — Tool Misuse & Exploitation Controls
- **Intent:** Confirm that agent-invocable tools, plugins, APIs, and CLI wrappers enforce strict parameter validation, narrow scopes, and safe execution boundaries so compromised reasoning cannot trigger destructive or unauthorized actions.
- **Strong Evidence:** Strictly typed tool schemas (Pydantic/JSON Schema) with allowlists, path/URL/SQL parameterization, read-only vs. write tool segregation, rate/cost limits, and explicit confirmation gates before state-mutating or outbound-egress tool calls.
- **Common Gaps:** Broad "god tools" (e.g., unrestricted SQL execution, arbitrary HTTP fetch/SSRF, raw filesystem write/delete without path confinement); passing unvalidated LLM-generated strings directly into queries, commands, or API payloads.

### 3. ASI03 — Identity & Privilege Abuse Prevention
- **Intent:** Assess whether agents operate under least-privilege, scoped identities rather than inheriting excessive ambient credentials, shared admin keys, or unattenuated user tokens.
- **Strong Evidence:** Scoped, short-lived delegation tokens bounded to the intersection of user permissions and required agent scopes (`user ∩ agent scopes`), per-tool least-privilege credentials, RBAC/ABAC checks enforced server-side before tool execution, and zero hardcoded secrets or overly broad service-account keys in source code.
- **Common Gaps:** Hardcoded admin API keys or static root database credentials shared across all users and agents; no per-user authorization checks when an agent accesses downstream data or triggers actions on a user's behalf.

### 4. ASI04 — Agentic Supply Chain Security
- **Intent:** Evaluate how the codebase vets, pins, and isolates third-party agentic dependencies—including external MCP servers, plugins, agent frameworks, prompt/skill templates, and model endpoints.
- **Strong Evidence:** Pinned dependency versions (`requirements.txt`, `package-lock.json`, `poetry.lock`, `uv.lock`), allowlisted/verified MCP server and tool registries, integrity/signature checks or vetted internal wrappers for external prompts/skills, and documented SBOM/dependency-scanning configs (e.g., Dependabot, `pip-audit`, `npm audit`, Trivy).
- **Common Gaps:** Unpinned floating dependencies (`latest` / unversioned imports), dynamically loading remote prompts, skills, or MCP servers from unverified URLs without allowlisting or integrity verification.

### 5. ASI05 — Unexpected Code Execution (RCE) Prevention
- **Intent:** Check whether any dynamic code generation, script execution, template rendering, or shell invocation is strictly sandboxed or eliminated to prevent host or internal-network compromise.
- **Strong Evidence:** Absence of unsafe dynamic execution primitives (`eval`, `exec`, `subprocess(..., shell=True)`, `os.system`, unsafe YAML/pickle deserialization); or, where code execution is a core feature, isolated ephemeral sandboxes (containers/micro-VMs with read-only rootfs, no privileged flags, strict resource/time caps, and blocked network egress).
- **Common Gaps:** Direct `eval()`/`exec()` or `subprocess` shell calls on LLM-generated code/arguments running directly on the host; unsafe deserialization (`pickle.loads`, `yaml.load` without `SafeLoader`) of model or external artifacts.

### 6. ASI06 — Memory & Context Poisoning Defenses
- **Intent:** Verify that short-term conversation state, long-term memory stores, RAG vector databases, and rolling summaries are protected against persistent malicious injection and cross-tenant data contamination.
- **Strong Evidence:** Treating retrieved memory/RAG chunks as untrusted data, input sanitization and provenance tagging before persisting to memory/vector stores, strict tenant/session isolation (`tenant_id`/`user_id` filtering on every retrieval query), and TTL/integrity checks on stored context.
- **Common Gaps:** Unfiltered writes of raw external outputs or user prompts directly into shared long-term memory or vector indices; missing tenant/user scoping in RAG queries enabling cross-user memory poisoning or leakage.

### 7. ASI07 — Secure Inter-Agent Communication
- **Intent:** Assess whether multi-agent handoffs, message buses, and agent-to-agent protocols authenticate peers, protect message integrity/confidentiality, and validate schemas across trust boundaries.
- **Strong Evidence:** Authenticated and encrypted inter-agent channels (TLS/mTLS, signed tokens/HMACs, or typed in-process state graphs with strict schema validation), explicit sender/receiver role verification, and rejection of malformed or unauthorized agent messages. *(For single-agent architectures, note single-agent scope and verify internal module/tool boundary validation.)*
- **Common Gaps:** Unauthenticated HTTP/queue endpoints between agents accepting arbitrary JSON payloads; blind trust of peer agent outputs without schema validation or privilege boundary checks.

### 8. ASI08 — Cascading Failure Containment
- **Intent:** Confirm that localized faults—hallucinations, poisoned tool responses, retries, or agent loops—are bounded by deterministic circuit breakers so they cannot amplify into systemic outages or runaway spend.
- **Strong Evidence:** Hard `max_iterations` / recursion depth caps, token and cost budgets, tool call rate limits, circuit breakers/timeouts on downstream dependencies, idempotency keys on state-changing operations, and graceful fallback/quarantine paths on repeated errors.
- **Common Gaps:** Unbounded agent loops (`while True` with no step cap), missing HTTP/LLM timeouts, unthrottled retry storms, or chained multi-agent triggers with no blast-radius or quota controls.

### 9. ASI09 — Human-Agent Trust Exploitation Safeguards
- **Intent:** Evaluate whether human-in-the-loop (HITL) interfaces and agent outputs resist social engineering, automation bias, and rubber-stamp approvals by surfacing clear provenance, diffs, and risk context.
- **Strong Evidence:** High-impact or irreversible actions require explicit HITL approval showing exact parameters, diffs/previews, source citations/provenance, and clear risk indicators; agent persona/identity is transparently disclosed as AI; approval fatigue is minimized by gating only genuinely sensitive actions.
- **Common Gaps:** Opaque one-click "Approve" prompts that hide underlying tool calls/payloads; deceptive or overly authoritative agent phrasing without provenance; auto-approving destructive actions or overwhelming users with noisy approval dialogs.

### 10. ASI10 — Rogue Agent Governance & Containment
- **Intent:** Verify that deployed agents have enforceable operational boundaries, behavioral monitoring, audit trails, and kill-switch/revocation controls to detect and halt drifted or misaligned autonomous behavior.
- **Strong Evidence:** Structured, tamper-evident audit logging of every agent decision, tool call, and policy check; explicit kill-switch, feature flag, or identity-revocation mechanism; egress allowlists and action-policy enforcement layers; and documented ownership/escalation hooks for anomalous behavior.
- **Common Gaps:** Unmonitored autonomous execution with no audit trail of tool invocations or decisions; no runtime policy enforcement, kill-switch, or mechanism to revoke an agent's credentials/capabilities if it drifts.

---

## Calibration Guidance
- **Strong:** Concrete, code-enforced security controls addressing the majority of applicable OWASP ASI01–ASI10 risks (e.g., strict tool schemas, least-privilege auth, no unsafe RCE primitives, bounded loops, HITL diffs, audit logs, and pinned dependencies).
- **Moderate:** Solid baseline security hygiene (e.g., env-based secrets, typed schemas, bounded steps, basic validation) with clear, actionable gaps on deeper agentic risks (e.g., indirect prompt injection defense, memory/RAG scoping, supply-chain pinning, or kill-switch/monitoring).
- **Emerging:** Minimal or ad-hoc security controls (e.g., `.env.example` or conceptual security notes in docs) while leaving critical OWASP ASI01–ASI10 surfaces unprotected in code.
- **Not Evidenced:** No observable agentic security controls in code or docs, or severe unmitigated exposures (e.g., committed secrets, unsafe `eval`/`shell=True` on LLM output, or unrestricted destructive tools).

---

## Evidence & Gap Capture Protocol

Follow the shared protocol defined in [`evidence-and-gap-protocol.md`](evidence-and-gap-protocol.md) (using `top_evidences_per_category` and `top_gaps_per_category` from [`Config/CONFIG.md`](../Config/CONFIG.md)), mapping every evidence and gap item explicitly to its OWASP Agentic ID (`ASI01`–`ASI10`).
