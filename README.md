# Project Assessment Agent

A modular, rule-driven, human-in-the-loop (HITL) static assessment framework for evaluating project codebases across **Best Agentic AI**, **Responsible AI**, **Engineering Excellence**, and **Secured AI** (OWASP Top 10 for Agentic Applications 2026)—with incremental dual **Excel + MongoDB** persistence and built-in agent evals & latency telemetry.

---

## Key Capabilities

- **4-Step Streaming Workflow:** Reads `ProjectInfoMap.xlsx` inside `projects_source_code_root_dir`, reconciles mapped projects against submitted project folders, scans each codebase recursively, persists results immediately per project into both Excel reports and MongoDB, and flushes agent evals & timings to keep context usage flat.
- **Dual HITL Governance:** Pauses at **HITL Gate #1** (scope & config approval) and **HITL Gate #2** (pilot batch checkpoint after the first `pilot_batch_size` projects, default `3`).
- **Strictly Static & Guardrailed:** Enforces 12 mandatory guardrails—zero code execution, text-only document extraction, prompt-injection quarantine, secrets redaction, strict `projects_source_code_root_dir` boundary, and strict approved-tools-only execution (`Tools/` + HITL gate for any new tool).
- **Dual Persistence with Graceful Degradation:** Writes to Excel templates in `Reports/` and MongoDB (`ProjectAssessmentAgentDB`). If MongoDB is unreachable in Step 1, the agent reports the error and continues seamlessly with Excel-only output.
- **Portable & Reusable:** Uses relative paths and generic schemas so the framework can be dropped into any workspace.

---

## Architecture & End-to-End Workflow

The diagram below illustrates the agent's end-to-end orchestration pipeline—from prompt invocation and scope reconciliation through incremental per-project static analysis, dual persistence, and final run verification.

![High-Level Architecture & Workflow Diagram](Assets/architecture-workflow.png)

*\*MongoDB skills execute only when Step 1's connectivity check succeeds (`mongodb_enabled = true`).*

### How the Workflow Operates

1. **Trigger & Step 1 — Intake, Connectivity & Reconciliation:**
   A run begins when the operator launches an agent session with [`TRIGGER-PROMPT.md`](TRIGGER-PROMPT.md). The agent loads configuration and paths from [`Config/CONFIG.md`](Config/CONFIG.md) and `Config/.env`, pings MongoDB via `mongodb-report-updater (check_connection)` to determine whether dual persistence is active (`mongodb_enabled`), and runs `intake-and-reconcile` to match entries in `ProjectInfoMap.xlsx` against actual folders in `projects_source_code_root_dir` (flagging non-submissions or unmapped directories).

2. **HITL Gate #1 — Scope & Configuration Approval:**
   Before any repository is scanned, the workflow pauses for human review. Reviewers can inspect the reconciled project list, MongoDB connectivity status, and run settings (`pilot_batch_size`, Top-`N` evidence/gap counts). Choosing **Adjust** loops back to Step 1; choosing **Approved** proceeds to report initialization.

3. **Report & Evals Initialization:**
   The agent initializes fresh runtime workbooks in `Reports/` from the read-only templates in `Schema/`—[`ProjectScanAssessmentReport.xlsx`](Reports/REPORTS.md) and [`AssessmentAgentEvalsMetricsReport.xlsx`](Reports/REPORTS.md)—and, when MongoDB is connected, creates the corresponding run documents (`init_run`) tied together by a shared `run_id`.

4. **Streaming Per-Project Loop (Steps 2, 3, and 4 Flush):**
   Rather than holding multiple repositories in memory at once, the agent processes **one approved project at a time**:
   - **Step 2 — Static Project Assessment:** `static-project-assessment` performs a recursive, read-only scan governed by `assessment-guardrails.md`, all four category rulebooks (*Best Agentic AI*, *Responsible AI*, *Engineering Excellence*, and *Secured AI* — mandatory OWASP Top 10 for Agentic Applications 2026 `ASI01`–`ASI10`), and the shared `evidence-and-gap-protocol.md`.
   - **Step 3 — Persist Assessment:** Results are immediately written to Columns `E`–`K` in Excel (`excel-report-updater`) and appended to the MongoDB run document (`mongodb-report-updater`).
   - **Step 4 (Flush) — Persist Evals & Timings:** Agent telemetry—workflow steps, guardrails applied, tool/LLM invocations, and per-step/per-LLM latencies—is flushed immediately to both Excel and MongoDB.
   - **Release Raw Project Context:** Once persisted, raw file contents are dropped from working context, preventing context-window bloat and enabling clean resumability across large cohorts.

5. **HITL Gate #2 — Pilot Batch Checkpoint:**
   After completing the first `N` projects (default `pilot_batch_size = 3`), the loop pauses once so the reviewer can inspect the partially populated workbooks in `Reports/` and MongoDB records. From here, the reviewer can either **Proceed** to iterate through the remaining projects or **Stop / Abort** cleanly into finalization.

6. **Step 4 — Finalization & Verification:**
   Once all approved projects finish (or after an early stop at Gate #2), the agent verifies the Excel assessment workbook (`verify`), computes aggregate run metrics on the `Run Summary` tab (`finalize Run Summary`), marks both MongoDB run documents complete (`finalize_run`), and outputs a completion summary with links to `Reports/*.xlsx` and the MongoDB `run_id`.

> For full technical specifications, schema contracts, guardrails, and extensibility guidelines, see [`ARCHITECTURE.md`](ARCHITECTURE.md).

---

## Framework Set-up

Follow the steps below to set up the **CodeAssessmentAgent.AI** framework on your local machine.

### 1. Prerequisites
- **Python 3.10+** (`python` or `python3` with `pip`)
- **Git**
- **MongoDB (Optional):** Local MongoDB running on `localhost:27017` if you want dual Excel + MongoDB persistence. *(If MongoDB is unavailable, the agent reports the connection failure in Step 1 and seamlessly continues with Excel-only reporting.)*

### 2. Recommended Workspace Layout
Clone both repositories as sibling folders under a common workspace directory (so default relative paths in [`Config/CONFIG.md`](Config/CONFIG.md) work out of the box):

```text
CodeAssessmentAgent.AI/
├── agentic-ai-code-assessment-agent/   # This repository (AGENT.md, Config/, Rules/, Schema/, Skills/, Tools/)
└── sample-projects-for-assessment/     # Companion sample dataset (ProjectInfoMap.xlsx + project source code folders)
```

### 3. Install Prescribed Tool Dependencies (`Tools/vendor/`)
Because `Tools/vendor/` contains OS-specific compiled wheels and is excluded from Git, run the following command from inside `agentic-ai-code-assessment-agent/` to recreate `Tools/vendor/` cleanly for your OS:

```bash
python -m pip install --target Tools/vendor -r Tools/requirements.txt
```

This installs all pinned dependencies (`openpyxl`, `pymongo`, `jsonschema`, `python-dotenv`, `pypdf`, `python-docx`, `python-pptx`) strictly inside `Tools/vendor/`, which all prescribed tools (`Tools/intake_reconcile.py`, `Tools/static_scanner.py`, `Tools/excel_persister.py`, `Tools/mongo_persister.py`) load automatically under **Guardrail 12**.

### 4. Configure Local Environment & Framework Settings
1. **Create `Config/.env`:** Copy [`Config/placeholder.env`](Config/placeholder.env) to `Config/.env` (gitignored) and populate your local MongoDB settings:
   ```dotenv
   PROJECT_ASSESSMENT_DB_NAME=ProjectAssessmentAgentDB
   PROJECT_ASSESSMENT_DB_USER=
   PROJECT_ASSESSMENT_DB_PASSWORD=
   PROJECT_ASSESSMENT_DB_URL=mongodb://localhost:27017/ProjectAssessmentAgentDB
   ```
   *(Leave `USER` and `PASSWORD` empty for an unauthenticated local MongoDB instance, or supply credentials if MongoDB authorization is enabled.)*
2. **Review [`Config/CONFIG.md`](Config/CONFIG.md):** Verify `paths.projects_source_code_root_dir` (`"../sample-projects-for-assessment"`), `paths.project_info_map_filename` (`"ProjectInfoMap.xlsx"`), `pilot_batch_size` (default: `3`), `top_evidences_per_category` (default: `3`), and `top_gaps_per_category` (default: `3`).

### 5. Prepare `ProjectInfoMap.xlsx` & Project Folders
- Place each codebase sub-folder directly inside `../sample-projects-for-assessment/` (or clone [`sample-projects-for-assessment`](https://github.com/amit-says-hello/sample-projects-for-assessment) as a sibling folder).
- Register each project on the **`Project Info Map`** tab of `ProjectInfoMap.xlsx` (Row 2 headers, data starting **Row 3**): `A` (`Project ID`), `B` (`Project Name/Repo`), `C` (`Project Name/Repo Owner`), `D` (`Project Name/Repo Owner Email Id`).
- Any project listed in `ProjectInfoMap.xlsx` whose source code folder is missing is automatically skipped from scanning and logged as `Skipped — Source code folder not found` on both generated reports.

### 6. Smoke-Test the Prescribed Tools (Optional)
```bash
# Verify Step 1 intake & reconciliation (read-only)
python Tools/intake_reconcile.py --projects-root ../sample-projects-for-assessment

# Verify local MongoDB connectivity (optional)
python Tools/mongo_persister.py --env ./Config/.env check
```

---

## Quick Start

1. **Configure Inputs:** Review [`Config/CONFIG.md`](Config/CONFIG.md) (paths, `pilot_batch_size`, `top_evidences_per_category`, `top_gaps_per_category`), then copy [`Config/placeholder.env`](Config/placeholder.env) to `Config/.env` and populate your local MongoDB URI/credentials.
2. **Prepare Source Folders & `ProjectInfoMap.xlsx`:** Place project codebases and the `ProjectInfoMap.xlsx` mapping workbook (`Project Info Map` tab with `Project ID`, `Project Name/Repo`, `Project Name/Repo Owner`, `Project Name/Repo Owner Email Id` starting Row 3) inside `../sample-projects-for-assessment` (or your configured `projects_source_code_root_dir`). To try the agent immediately with a ready-made dataset, clone the companion sample repository [`sample-projects-for-assessment`](https://github.com/amit-says-hello/sample-projects-for-assessment) into the sibling directory `../sample-projects-for-assessment`. Keep the templates in `Schema/` clean—the agent populates both generated reports in `Reports/` automatically from `ProjectInfoMap.xlsx`.
3. **Launch the Agent:** Open a fresh agent session and paste the standard prompt from [`TRIGGER-PROMPT.md`](TRIGGER-PROMPT.md).
4. **Review Outputs:** Inspect the generated Excel reports in [`Reports/`](Reports/REPORTS.md) (`ProjectScanAssessmentReport.xlsx` and `AssessmentAgentEvalsMetricsReport.xlsx`) and MongoDB collections (`ProjectScanAssessmentReportCol` & `AssessmentAgentEvalsMetricsCol` if connected).

---

## Framework Map & Deep-Dive Links

### Core Orchestration & Documentation
| Artifact | Description |
| :--- | :--- |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Full architecture specification, Mermaid workflow diagram, data contracts, and extensibility handoff guide |
| [`ARCHITECTURE.pdf`](ARCHITECTURE.pdf) | Shareable, print-ready PDF version of the architecture guide |
| [`AGENT.md`](AGENT.md) | Master 4-step workflow definition invoked at runtime |
| [`TRIGGER-PROMPT.md`](TRIGGER-PROMPT.md) | Ready-to-use trigger prompt and optional runtime override examples |

### Configuration
| Artifact | Description |
| :--- | :--- |
| [`Config/CONFIG.md`](Config/CONFIG.md) | Centralized input/output paths, pilot batch & Top-`N` settings, MongoDB collections, and Excel column mappings |
| [`Config/placeholder.env`](Config/placeholder.env) | Tracked environment template with emptied values — copy to `Config/.env` for local setup |
| `Config/.env` | Local MongoDB credentials & URI (gitignored via [`.gitignore`](.gitignore)) |

### Rules & Guardrails
| Artifact | Description |
| :--- | :--- |
| [`Rules/assessment-guardrails.md`](Rules/assessment-guardrails.md) | 12 mandatory static-analysis, privacy, injection-defense, context-budget, scope, and approved-tools guardrails |
| [`Rules/evidence-and-gap-protocol.md`](Rules/evidence-and-gap-protocol.md) | Shared DRY output protocol (Maturity Rating + Top-`N` Evidences + Top-`N` Gaps) |
| [`Rules/best-agentic-ai-rules.md`](Rules/best-agentic-ai-rules.md) | Top 10 assessment criteria for **BEST AGENTIC AI** |
| [`Rules/responsible-ai-rules.md`](Rules/responsible-ai-rules.md) | Top 10 assessment criteria for **RESPONSIBLE AI** |
| [`Rules/engineering-excellence-rules.md`](Rules/engineering-excellence-rules.md) | Top 10 assessment criteria for **ENGINEERING EXCELLENCE** |
| [`Rules/secured-ai-rules.md`](Rules/secured-ai-rules.md) | Top 10 assessment criteria for **SECURED AI** based on the [OWASP Top 10 for Agentic Applications (2026)](https://genai.owasp.org/top-10-for-agentic-applications-2026/) (`ASI01`–`ASI10`) |

### Skills (Workflow Modules)
| Step | Skill | Purpose |
| :---: | :--- | :--- |
| Step 1 | [`Skills/intake-and-reconcile/SKILL.md`](Skills/intake-and-reconcile/SKILL.md) | Config check, MongoDB ping, project reconciliation, HITL Gate #1 |
| Step 2 | [`Skills/static-project-assessment/SKILL.md`](Skills/static-project-assessment/SKILL.md) | Full recursive static scan, 4-category evaluation (incl. OWASP Agentic Top 10 2026), and telemetry capture |
| Step 3 | [`Skills/excel-report-updater/SKILL.md`](Skills/excel-report-updater/SKILL.md) | Incremental per-project Excel report generation & verification |
| Step 1 & 3 | [`Skills/mongodb-report-updater/SKILL.md`](Skills/mongodb-report-updater/SKILL.md) | MongoDB connectivity check & incremental persistence to `ProjectScanAssessmentReportCol` |
| Step 4 | [`Skills/evals-excel-updater/SKILL.md`](Skills/evals-excel-updater/SKILL.md) | Incremental per-project evals/timings flush & `Run Summary` finalization in Excel |
| Step 4 | [`Skills/mongodb-evals-updater/SKILL.md`](Skills/mongodb-evals-updater/SKILL.md) | Incremental evals/timings flush & run closure in `AssessmentAgentEvalsMetricsCol` |
| Mid-Run | [`AGENT.md`](AGENT.md) *(Orchestrator)* | **HITL Gate #2 (Pilot Batch Checkpoint):** Pauses after the first `pilot_batch_size` projects (default `3`) complete Steps 2–4 flush so reviewers can inspect `Reports/` & MongoDB before proceeding |

### Prescribed Tools (`Tools/`)
| Artifact | Description |
| :--- | :--- |
| [`Tools/TOOLS.md`](Tools/TOOLS.md) | Usage guide and HITL onboarding protocol for prescribed tools |
| [`Tools/TOOLS_MANIFEST.json`](Tools/TOOLS_MANIFEST.json) | Machine-readable allowlist of approved tools (enforced by Guardrail 12) |
| [`Tools/intake_reconcile.py`](Tools/intake_reconcile.py) | Step 1 read-only `ProjectInfoMap.xlsx` intake & folder reconciliation |
| [`Tools/static_scanner.py`](Tools/static_scanner.py) | Step 2 recursive static inventory, OWASP `ASI01`–`ASI10` signal scan, secret check & text-only doc extraction |
| [`Tools/excel_persister.py`](Tools/excel_persister.py) | Step 3 & 4 atomic `openpyxl` report/evals writer and OOXML verifier |
| [`Tools/mongo_persister.py`](Tools/mongo_persister.py) | Step 1, 3 & 4 `pymongo` + `jsonschema` MongoDB persistence tool |
| [`Tools/requirements.txt`](Tools/requirements.txt) | Pinned dependencies vendored into `Tools/vendor/` |

### Schemas, Templates & Outputs
| Artifact | Description |
| :--- | :--- |
| [`Schema/ProjectScanAssessmentReportTemplate.xlsx`](Schema/ProjectScanAssessmentReportTemplate.xlsx) | Master Excel report template (`Project Assessment` tab, Columns `A`–`K`) |
| [`Schema/AssessmentAgentEvalsMetricsTemplate.xlsx`](Schema/AssessmentAgentEvalsMetricsTemplate.xlsx) | Agent Evals & Key Metrics Excel template (`Project Evals & Metrics` + `Run Summary`) |
| [`Schema/project-scan-assessment-report.schema.json`](Schema/project-scan-assessment-report.schema.json) | JSON Schema for MongoDB `ProjectScanAssessmentReportCol` |
| [`Schema/assessment-agent-evals-metrics.schema.json`](Schema/assessment-agent-evals-metrics.schema.json) | JSON Schema for MongoDB `AssessmentAgentEvalsMetricsCol` |
| [`Reports/REPORTS.md`](Reports/REPORTS.md) | Output directory where runtime Excel assessment and eval reports are written |

---

## Production Hardening & Roadmap (Taking It One Step Further)

If you scale **CodeAssessmentAgent.AI** from a local/team framework into a multi-user or CI/CD enterprise service, two natural next steps are:

1. **Wrap `Tools/` as an MCP Server & Disable Raw Shell Access:** Turns Guardrail 12 from a prompt-level guardrail into a hard architectural boundary—the agent literally cannot invoke anything outside your registered tools.
2. **Hash-Pin Dependencies (`pip --require-hashes`):** Adds full supply-chain integrity verification for `Tools/requirements.txt` and `Tools/TOOLS_MANIFEST.json`.

---

## Security Note Before Committing to Git

Ensure the following entries remain in `.gitignore` before pushing to a shared repository:
```gitignore
Config/.env
Reports/*.xlsx
Tools/vendor/
__pycache__/
```
