---
name: best-agentic-ai-assessment
description: Evaluates project submissions for the Best Agentic AI award category based on autonomous or orchestrated AI agent architecture, tool use, human-in-the-loop control, grounding, and demonstrable end-to-end enterprise workflow value. Apply this rule when assessing repositories in the `sample-projects-for-assessment` folder for the BEST AGENTIC AI category.
---

# Assessment Rules: Best Agentic AI

> **Official Award Definition:**
> *"Most compelling use of autonomous or orchestrated AI agents with human control."*

## Purpose

This rulebook defines the **Top 10 Assessment Criteria** used by judges and the Assessment Agent to evaluate submitted projects for the **BEST AGENTIC AI** category. It distinguishes genuine, production-minded agentic systems from simple single-shot LLM wrappers.

---

## Top 10 Assessment Criteria

### 1. True Agentic Architecture vs. Simple Prompt Wrapper
- **Intent:** Verify that the solution implements genuine agentic behavior—such as planning, iterative reasoning, state transitions, tool selection, or reflection—rather than a single linear prompt-in/text-out LLM API call.
- **Strong Evidence:** Explicit agent loop or graph (e.g., LangGraph, CrewAI, AutoGen, custom planner-executor loop, ReAct loop), multi-step reasoning trace, or dynamic branching based on intermediate observations.
- **Common Gaps:** Hard-coded single LLM call behind a chat box; "agent" label used only in slides/UI without corresponding agentic control flow in code.

### 2. Multi-Agent Orchestration & Role Specialization
- **Intent:** Assess whether complex workflows are decomposed into well-defined agent roles (e.g., planner, retriever, domain specialist, verifier, cross-domain coordinator) with clear delegation or handoff patterns.
- **Strong Evidence:** Distinct agent modules/classes with separate system prompts, tools, and responsibilities; supervisor/router or event-driven coordination across agents; cross-domain agent collaboration (e.g., Customer Support, Inventory Management, Pricing, etc).
- **Common Gaps:** Monolithic single prompt attempting every role; multiple agents described in architecture diagrams that do not actually exist in the codebase.

### 3. Structured Tool Use & Function Calling
- **Intent:** Evaluate how agents interact with external systems, APIs, databases, or domain calculators through typed, well-defined tools rather than unstructured text parsing.
- **Strong Evidence:** Formal tool schemas (JSON Schema, Pydantic, MCP servers/tools, OpenAPI tool bindings), dynamic tool selection by the LLM, and clean separation between tool execution and LLM reasoning.
- **Common Gaps:** Hard-coded data injected statically into prompts with no agent-driven tool invocation; fragile regex parsing of free-form LLM output to simulate tool calls.

### 4. Human-in-the-Loop (HITL) Control & Approval Gates
- **Intent:** Confirm that humans remain in command of high-impact business decisions, with explicit approval, rejection, editing, or escalation checkpoints built into the agentic workflow.
- **Strong Evidence:** Draft-and-approve workflows (e.g., approve/skip agenda items, edit-before-send briefs, explicit confirmation dialogs), confidence-based escalation to humans, and code-enforced boundaries on autonomous actions.
- **Common Gaps:** Fully autonomous actions with no review step; HITL mentioned only conceptually in documentation without UI or backend enforcement.

### 5. State, Memory & Context Management
- **Intent:** Assess how the agent maintains continuity across steps, turns, or sessions and retrieves relevant domain context without exceeding context limits or losing track of goals.
- **Strong Evidence:** Persistent or structured session state, shared blackboard/workflow state across agents, RAG/vector or SQL-backed retrieval grounded in domain schemas, and context window hygiene.
- **Common Gaps:** Stateless one-off calls with no memory of prior turns or intermediate steps; dumping entire raw datasets into the prompt.

### 6. Grounding, Verification & Anti-Hallucination Loops
- **Intent:** Evaluate whether the agentic system actively verifies its own outputs against authoritative data or deterministic rules before presenting results to the user.
- **Strong Evidence:** Critic/verifier agent or deterministic post-generation checks (e.g., exact numeric verification against tool outputs, schema validation, automatic retry/rewrite on failure, inline source citations).
- **Common Gaps:** Unverified LLM prose presented directly to users; fabricated metrics, hotel codes, or recommendations with no grounding check.

### 7. Deterministic Fallbacks & Failure Recovery
- **Intent:** Check how gracefully the agent handles real-world LLM unreliability—timeouts, rate limits, invalid JSON, tool errors, or runaway loops.
- **Strong Evidence:** Bounded `max_iterations`/step budgets, structured retry with backoff, rule-based/template fallback when the LLM fails, and an offline/mock execution mode for reliable demos and testing.
- **Common Gaps:** Unbounded loops; unhandled exceptions when an LLM returns malformed JSON; complete app crash when the LLM gateway is unreachable.

### 8. Prompt, Skill & Agent Contract Modularity
- **Intent:** Assess whether agent instructions, skills, and contracts are cleanly externalized, readable, and maintainable rather than buried inside application code.
- **Strong Evidence:** Dedicated prompt templates/files, `AGENTS.md` / `SKILL.md` / tool contracts, structured output schemas, and versioned configurations.
- **Common Gaps:** Massive hardcoded prompt strings scattered across route handlers or UI files; undocumented prompt logic.

### 9. Enterprise Cross-Domain Agentic Value
- **Intent:** Verify that agency is applied to a genuinely valuable enterprise/e-commerce problem spanning one or more business domains (e.g., Customer Experience & Support, Catalog & Merchandising, Pricing & Promotions, Order Fulfillment & Logistics, Inventory & Supply Chain, Payments/Fraud, or Cross-Domain workflows) where an agentic approach meaningfully outperforms static automation.
- **Strong Evidence:** Clear mapping to real enterprise/e-commerce personas, workflows, and domain terminology (including cross-domain handoffs) with a compelling justification for why autonomous reasoning or multi-step orchestration is needed.
- **Common Gaps:** Generic chatbot with minimal domain adaptation; problem easily solved by a static SQL query, rule engine, or dashboard with no real need for an agent.

### 10. Demonstrable End-to-End Agent Execution
- **Intent:** Confirm that the agentic system actually runs end-to-end and produces verifiable execution artifacts rather than remaining a slideware concept.
- **Strong Evidence:** Runnable code with sample traces/logs, recorded demo video showing real agent steps/tool calls, automated agent behavior tests, or reproducible mock/live transcripts.
- **Common Gaps:** Stubbed agent functions returning hardcoded strings without disclosure; missing demo or inability to trace how the agent actually executes.

---

## Evidence & Gap Capture Protocol

Follow the shared protocol defined in [`evidence-and-gap-protocol.md`](evidence-and-gap-protocol.md) (using `top_evidences_per_category` and `top_gaps_per_category` from [`Config/CONFIG.md`](../Config/CONFIG.md)).
