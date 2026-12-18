---
name: project-assessment-agent
description: Orchestrates the 4-step static assessment of project submissions across Best Agentic AI, Responsible AI, Engineering Excellence, and Secured AI (OWASP Agentic Top 10 2026), with MongoDB connectivity checks, pilot-batch HITL checkpoints, incremental dual Excel + MongoDB reporting, and per-project agent evals and metrics tracking.
---

# Project Assessment Agent Workflow (`AGENT.md`)

## Overview

This workflow defines the **Assessment Agent** for evaluating all submitted codebases/projects against four assessment categories:
1. **BEST AGENTIC AI**
2. **RESPONSIBLE AI**
3. **ENGINEERING EXCELLENCE**
4. **SECURED AI** *(OWASP Top 10 for Agentic Applications 2026 — `ASI01`–`ASI10`)*

The agent operates in a **4-step modular architecture** backed by dedicated `SKILL.md` modules, centralized configuration (`Config/CONFIG.md` + `Config/.env`), templates and JSON schemas (`Schema/`), category rulebooks (`Rules/*-rules.md`), the shared output protocol (`Rules/evidence-and-gap-protocol.md`), and mandatory safety/scanning controls (`Rules/assessment-guardrails.md`).

> **Mandatory Global Rules:**
> 1. Load and strictly enforce [`Rules/assessment-guardrails.md`](Rules/assessment-guardrails.md) across **every** step of this workflow (strictly static, read-only, scoped exclusively to `paths.projects_source_code_root_dir`, and executing **only** prescribed tools in `Tools/` registered in [`Tools/TOOLS_MANIFEST.json`](Tools/TOOLS_MANIFEST.json)).
> 2. **HITL Gates:** Pause for human input at **HITL Gate #1 (Step 1 Scope Approval)**, **HITL Gate #2 (Pilot Batch Checkpoint)**, and **HITL Tool-Approval Gate (Guardrail 12 — whenever a new tool outside `Tools/` is needed; once approved, the new tool and all its dependencies must be installed into `Tools/` & `Tools/vendor/` and registered in `Tools/TOOLS_MANIFEST.json`)**. **Do NOT** prompt the user to confirm MongoDB connectivity checks, MongoDB run initialization, per-project persistence, or finalization — proceed automatically using the prescribed tools in `Tools/`.

---

## Architecture & Control Flow

```text
[TRIGGER-PROMPT.md]
        │
        ▼
┌────────────────────────────────────────────────────────────────────┐
│ STEP 1: Intake, MongoDB Connectivity Check & Reconciliation        │
│ Skills: intake-and-reconcile + mongodb-report-updater (check)      │
│ Inputs: CONFIG.md, .env, sample-projects-for-assessment/           │
│         (incl. ProjectInfoMap.xlsx), Schema/ templates             │
│ Output: High-level summary + MongoDB status (PASS / FAIL->skip)    │
└─────────────────────────────────┬──────────────────────────────────┘
                                  │
                     [ HITL GATE #1: SCOPE APPROVAL ]
                                  │
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│ Report & EVALS INITIALIZATION (Excel in Reports/ + MongoDB if UP)   │
│ Skills: excel-report-updater (init), mongodb-report-updater (init) │
│         evals-excel-updater (init),  mongodb-evals-updater (init)  │
└─────────────────────────────────┬──────────────────────────────────┘
                                  │
        ┌─────────────────────────▼─────────────────────────┐
        │   STREAMING LOOP — PILOT BATCH (first N projects, │
        │   default pilot_batch_size = 3 in CONFIG.md)      │
        │                                                   │
        │   STEP 2: Static Project Assessment               │
        │     Skill: static-project-assessment              │
        │     Rules: assessment-guardrails.md + 4 *-rules   │
        │            + evidence-and-gap-protocol.md         │
        │                        │                          │
        │                        ▼                          │
        │   STEP 3: Incremental Assessment Persistence      │
        │     Skill: excel-report-updater (upsert)          │
        │     Skill: mongodb-report-updater (append_project)*│
        │                        │                          │
        │                        ▼                          │
        │   STEP 4 (Flush): Incremental Evals & Metrics     │
        │     Skill: evals-excel-updater (flush_project)    │
        │     Skill: mongodb-evals-updater (flush_project)* │
        │                        │                          │
        │                        ▼                          │
        │   Release project raw context & continue          │
        └─────────────────────────┬─────────────────────────┘
                                  │
              [ HITL GATE #2: PILOT BATCH CHECKPOINT ]
       (Inspect first N reports & evals → Proceed or Stop/Adjust)
                                  │
                                  ▼
        ┌───────────────────────────────────────────────────┐
        │   STREAMING LOOP — REMAINING APPROVED PROJECTS    │
        │   (Same Step 2 → Step 3 → Step 4 Flush per proj)  │
        └─────────────────────────┬─────────────────────────┘
                                  │
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│ STEP 4 (Finalize): Evals & Metrics Finalization + Verification     │
│ Skills: excel-report-updater (verify)                              │
│         mongodb-report-updater (finalize_run)*                     │
│         evals-excel-updater (finalize)                             │
│         mongodb-evals-updater (finalize_run)*                      │
│ Output: Final summary + links to Reports/*.xlsx + MongoDB run_id   │
└────────────────────────────────────────────────────────────────────┘
  * MongoDB skills run only when Step 1 connectivity check succeeded.
```

---

## Workflow Steps

### Step 1 — Intake, MongoDB Connectivity Check, Reconciliation & HITL Gate #1
- **Skills Invoked:**
  - [`Skills/intake-and-reconcile/SKILL.md`](Skills/intake-and-reconcile/SKILL.md)
  - [`Skills/mongodb-report-updater/SKILL.md`](Skills/mongodb-report-updater/SKILL.md) (`mode: check_connection`)
- **Objective:**
  1. Read [`Config/CONFIG.md`](Config/CONFIG.md) and [`Config/.env`](Config/.env). Verify all input paths, `Schema/` templates, JSON schemas, and `Rules/` files.
  2. **Check MongoDB Connectivity** using `PROJECT_ASSESSMENT_DB_URL`:
     - If **connected**, output a clear **success message** (`mongodb_enabled = true`).
     - If **unreachable**, output the **error message** clearly and set `mongodb_enabled = false` so MongoDB writes are skipped gracefully while Excel reporting proceeds.
  3. Read `<projects_source_code_root_dir>/ProjectInfoMap.xlsx` (Tab: `Project Info Map`, Row 2 headers `A`–`D`: `Project ID`, `Project Name/Repo`, `Project Name/Repo Owner`, `Project Name/Repo Owner Email Id`, data starting Row 3) and reconcile its entries against the project sub-folders inside `paths.projects_source_code_root_dir` (`../sample-projects-for-assessment`). Any entry in `ProjectInfoMap.xlsx` whose source code folder is not found inside `paths.projects_source_code_root_dir` is **ALWAYS skipped** from Step 2 assessment and recorded as `Skipped — Source code folder not found` in both generated reports (and MongoDB if connected).
  4. Present the **Reconciliation & Assessment Scope Summary** (including `pilot_batch_size`, `top_evidences_per_category`, `top_gaps_per_category`, MongoDB status, and any anomalies) and **STOP for HITL Gate #1 approval**.

---

### Step 2 — Per-Project Static Assessment (Streaming Loop)
- **Skill Invoked:** [`Skills/static-project-assessment/SKILL.md`](Skills/static-project-assessment/SKILL.md)
- **Objective:**
  - Assess **one project at a time** strictly under [`Rules/assessment-guardrails.md`](Rules/assessment-guardrails.md).
  - Evaluate against all four category rulebooks and [`Rules/evidence-and-gap-protocol.md`](Rules/evidence-and-gap-protocol.md):
    - [`Rules/best-agentic-ai-rules.md`](Rules/best-agentic-ai-rules.md)
    - [`Rules/responsible-ai-rules.md`](Rules/responsible-ai-rules.md)
    - [`Rules/engineering-excellence-rules.md`](Rules/engineering-excellence-rules.md)
    - [`Rules/secured-ai-rules.md`](Rules/secured-ai-rules.md) *(mandatory OWASP Top 10 for Agentic Applications 2026 — `ASI01`–`ASI10`)*
  - Produce both:
    1. **Project Assessment Payload** (for Step 3)
    2. **Project Evals & Metrics Telemetry Payload** (`project_id`, `project_name_repo`, `project_owner`, `project_owner_email`, workflow steps executed, rules & guardrails applied, LLM model & version, redacted system prompt & response summary, MCP/tools invoked, files scanned/skipped, per-step elapsed timings, per-LLM-service-call elapsed timings, `total_project_assessment_time_seconds`, and quality checks — for Step 4 incremental flush).

---

### Step 3 — Incremental Assessment Reporting (Excel + MongoDB)
- **Skills Invoked:**
  - [`Skills/excel-report-updater/SKILL.md`](Skills/excel-report-updater/SKILL.md) (`init`, `upsert`, `verify`)
  - [`Skills/mongodb-report-updater/SKILL.md`](Skills/mongodb-report-updater/SKILL.md) (`init_run`, `append_project`, `finalize_run`)
- **Objective:**
  - **Init:** Create `Reports/ProjectScanAssessmentReport.xlsx` from `Schema/ProjectScanAssessmentReportTemplate.xlsx`, populate Columns `A`–`D` from `ProjectInfoMap.xlsx` starting Row 3, explicitly mark any missing-folder projects as `Skipped — Source code folder not found` in Columns `E`–`K`, and append any approved unmapped folders. If `mongodb_enabled == true`, insert the initial run document into collection **`ProjectScanAssessmentReportCol`** conforming to `Schema/project-scan-assessment-report.schema.json` (including skipped records).
  - **Incremental Write (after each project):** Immediately upsert Columns `E`–`K` on the `Project Assessment` tab in Excel AND `$push` the project item into the run document's `assessments` array in MongoDB (if connected).

---

### Mid-Run HITL Gate #2 — Pilot Batch Checkpoint
- Controlled by `assessment.pilot_batch_size` (default: **`3`**) and `assessment.pilot_batch_hitl_enabled` (`true`) in `Config/CONFIG.md`.
- Immediately after completing Step 2 + Step 3 + Step 4 Flush for the first `pilot_batch_size` projects:
  - **STOP and prompt the human reviewer** with links to the partially populated Excel reports in `Reports/` (and MongoDB `run_id` if connected), asking whether everything looks right to **proceed with the remaining projects** or stop/adjust.

---

### Step 4 — Agent Evals & Key Metrics (Incremental Flush + Finalization in Excel & MongoDB)
- **Skills Invoked:**
  - [`Skills/evals-excel-updater/SKILL.md`](Skills/evals-excel-updater/SKILL.md) (`init`, `flush_project`, `finalize`)
  - [`Skills/mongodb-evals-updater/SKILL.md`](Skills/mongodb-evals-updater/SKILL.md) (`init_run`, `flush_project`, `finalize_run`)
- **Objective:**
  - **Init:** Create `Reports/AssessmentAgentEvalsMetricsReport.xlsx` from `Schema/AssessmentAgentEvalsMetricsTemplate.xlsx` and log a skipped row on `Project Evals & Metrics` for any `ProjectInfoMap.xlsx` entry whose source code folder was not found. If `mongodb_enabled == true`, initialize the run document in collection **`AssessmentAgentEvalsMetricsCol`** conforming to `Schema/assessment-agent-evals-metrics.schema.json`.
  - **Incremental Flush (after each project):** Flush that project's 18-column evals & metrics row to `Project Evals & Metrics` in Excel (filling Columns `B`–`E` from `ProjectInfoMap.xlsx`) and `$push` the item into `project_evals` in MongoDB (if connected), then release the project's raw context before moving to the next project.
  - **Finalize (after all approved projects complete):** Populate the `Run Summary` tab in `AssessmentAgentEvalsMetricsReport.xlsx`, finalize both MongoDB run documents (`status: "completed"`), verify both Excel workbooks in `Reports/`, and present the final completion summary to the user.
