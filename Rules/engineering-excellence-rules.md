---
name: engineering-excellence-assessment
description: Evaluates project submissions for the Engineering Excellence award category based on system architecture, code quality, automated testing, local operability, containerization and CI/CD readiness, API and data design, resilience, scalability, AI-assisted engineering fluency, and path to production. Apply this rule when assessing repositories in the `sample-projects-for-assessment` folder for the ENGINEERING EXCELLENCE category.
---

# Assessment Rules: Engineering Excellence

> **Official Award Definition:**
> *"Demonstrates robust design, quality, operability and scalability."*

## Purpose

This rulebook defines the **Top 10 Assessment Criteria** used by judges and the Assessment Agent to evaluate submitted projects for the **ENGINEERING EXCELLENCE** category. It assesses whether a project prototype is engineered with the rigor, cleanliness, testability, and operational readiness required to evolve into a production enterprise pilot.

---

## Top 10 Assessment Criteria

### 1. System Architecture & Modularity
- **Intent:** Assess the clarity and soundness of the system design—clean boundaries between presentation, API/orchestration, business logic, AI layer, and persistence.
- **Strong Evidence:** Clear architecture documentation/diagrams (`ARCHITECTURE.md`, PlantUML/Mermaid/PNG diagrams), well-organized folder/package structure, decoupled services/modules, and explicit interface boundaries.
- **Common Gaps:** Spaghetti single-file scripts mixing UI, business logic, prompts, and DB queries; architecture diagrams that contradict the actual codebase.

### 2. Code Quality, Maintainability & Standards
- **Intent:** Evaluate readability, consistency, type safety, and adherence to modern software engineering standards.
- **Strong Evidence:** Strong typing (TypeScript configs, Python type hints/Pydantic models), linting and formatting configurations (ESLint, Prettier, Ruff, Flake8), clean naming, minimal duplication, and absence of dead/generated clutter committed to git.
- **Common Gaps:** Untyped, copy-pasted, or poorly structured code; committed `node_modules`/build artifacts or unresolved syntax/lint issues.

### 3. Automated Testing & Verification Coverage
- **Intent:** Verify that the team invested in automated verification rather than relying solely on manual clicking during demos.
- **Strong Evidence:** Meaningful automated test suites (`pytest`, `vitest`, `jest`, `playwright`, contract tests) covering core business logic, API endpoints, and edge cases, with clear instructions to run them.
- **Common Gaps:** Zero automated tests; empty placeholder test files or tests that only assert trivial constants.

### 4. Reproducible Setup & Local Operability
- **Intent:** Assess how easily another engineer or judge can clone, configure, seed, and run the application locally without guesswork.
- **Strong Evidence:** Comprehensive `README.md` / runbook, pinned dependencies or lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `uv.lock`, `requirements.txt`), `.env.example`, deterministic seed/setup scripts, and one-command startup.
- **Common Gaps:** Missing or outdated setup instructions; unpinned dependencies; undocumented environment variables or manual DB steps required to start the app.

### 5. Containerization, Packaging & CI/CD Readiness
- **Intent:** Check for repeatable build, packaging, and deployment primitives that move the prototype beyond "works on my laptop."
- **Strong Evidence:** Valid `Dockerfile`(s), `docker-compose.yml` orchestrating multi-service stacks, `.dockerignore`, deployment scripts (e.g., EC2/systemd/nginx/IaC), or CI/CD pipeline configs (`.gitlab-ci.yml`, GitHub Actions).
- **Common Gaps:** No containerization or packaging; hardcoded local file paths (`C:\Users\...` or `/Users/...`) preventing portable execution.

### 6. API Design, Data Modeling & Contracts
- **Intent:** Evaluate the rigor of service interfaces, data schemas, and inter-component contracts.
- **Strong Evidence:** Formal API specifications (OpenAPI/Swagger YAML, GraphQL schemas, typed RPC/MCP contracts), clean relational/NoSQL schemas with migrations or seed scripts, and strict request/response validation.
- **Common Gaps:** Ad-hoc untyped JSON endpoints; inconsistent naming or missing schema definitions for persisted data.

### 7. Resilience, Error Handling & Observability
- **Intent:** Assess whether the system behaves predictably under failure and exposes operational visibility.
- **Strong Evidence:** Structured exception handling and meaningful HTTP/error responses, timeouts and retries on external calls, health-check endpoints (`/health`, `/ready`), structured logging, and metrics/telemetry hooks.
- **Common Gaps:** Bare `except: pass` or unhandled promise rejections; silent failures; no health checks or diagnostic logging.

### 8. Scalability & Enterprise Tech-Stack Alignment
- **Intent:** Evaluate whether the design can scale beyond a project demo and aligns pragmatically with enterprise engineering patterns.
- **Strong Evidence:** Stateless API/service design, asynchronous processing or caching where appropriate, cost/token awareness for LLM calls, and realistic integration boundaries with enterprise systems and approved cloud/LLM gateways.
- **Common Gaps:** In-memory global state blocking horizontal scaling; unbounded synchronous LLM calls on every page load; impractical tech choices with no enterprise integration path.

### 9. AI-Assisted Engineering Fluency (Spec-Driven Dev & AI Coding Tools)
- **Intent:** Recognize disciplined use of modern AI-assisted engineering workflows promoted by enterprise AI projects.
- **Strong Evidence:** Structured specs/BRDs driving implementation, AI coding agent hooks/prompts (e.g., `.slingshot/`, Copilot instructions), `AGENTS.md`/`CLAUDE.md`/coding guidelines, or reproducible build/evaluation automation.
- **Common Gaps:** Unreviewed AI-generated code dumps with hallucinated imports, unused files, or conflicting conventions.

### 10. Completeness & Path to Production (30/60/90-Day Readiness)
- **Intent:** Verify that the application delivers a cohesive, working end-to-end solution paired with a credible roadmap toward a 30/60/90-day enterprise or e-commerce production rollout.
- **Strong Evidence:** Functional end-to-end flow across UI/API, business logic, and data/integration layers; clear separation of mocked vs. live enterprise/e-commerce integrations (e.g., catalog, cart/checkout, OMS, CRM, payment, or ERP systems); walkthrough/verification artifacts; and a realistic 30/60/90-day hardening and productionization plan (SLAs, observability, rollout stages).
- **Common Gaps:** Disconnected UI mockups with no working backend; missing walkthrough or verification artifacts; no articulation of how to transition from initial implementation or synthetic data to live enterprise/e-commerce production traffic.

---

## Evidence & Gap Capture Protocol

Follow the shared protocol defined in [`evidence-and-gap-protocol.md`](evidence-and-gap-protocol.md) (using `top_evidences_per_category` and `top_gaps_per_category` from [`Config/CONFIG.md`](../Config/CONFIG.md)).
