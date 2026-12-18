---
name: intake-and-reconcile
description: Executes Step 1 of the Assessment Agent workflow by parsing CONFIG.md, checking MongoDB connectivity, reading ProjectInfoMap.xlsx inside projects_source_code_root_dir, reconciling mapped projects against project sub-folders, and pausing for human approval.
---

# Skill: Intake & Reconciliation (`intake-and-reconcile`)

## Purpose
Perform **Step 1** of [`AGENT.md`](../../AGENT.md): validate all inputs from [`Config/CONFIG.md`](../../Config/CONFIG.md) and [`Config/.env`](../../Config/.env), verify MongoDB connectivity, read `<projects_source_code_root_dir>/ProjectInfoMap.xlsx` (Tab: `Project Info Map`), reconcile its project-owner-to-repository mappings against the project sub-folders in `paths.projects_source_code_root_dir`, verify the output templates in `Schema/`, and present an actionable summary for **HITL Gate #1 approval** before any project scanning begins.

## Guardrails
- Enforce [`Rules/assessment-guardrails.md`](../../Rules/assessment-guardrails.md) at all times (read-only access to `ProjectInfoMap.xlsx`, `Schema/`, and project folders; strict `projects_source_code_root_dir` boundary; zero execution of project scripts; **Guardrail 12: execute only prescribed `Tools/intake_reconcile.py` and `Tools/mongo_persister.py` — HITL required for any new tool**).

## Prescribed Tool Invocation
- Run `python Tools/intake_reconcile.py --projects-root "<projects_source_code_root_dir>" --map-file "ProjectInfoMap.xlsx"` for read-only intake and reconciliation.
- Run `python Tools/mongo_persister.py --env ./Config/.env check` for Step 1 MongoDB connectivity check.

---

## Inputs
- [`Config/CONFIG.md`](../../Config/CONFIG.md) and [`Config/.env`](../../Config/.env)
- Projects source code directory (`paths.projects_source_code_root_dir`, default: `../sample-projects-for-assessment`)
- Project Info Mapping workbook (`paths.projects_source_code_root_dir / paths.project_info_map_filename`, default: `../sample-projects-for-assessment/ProjectInfoMap.xlsx`, Tab: `Project Info Map`)
- Excel templates & JSON schemas in `Schema/` (`paths.report_template_xlsx`, `paths.evals_template_xlsx`, `paths.report_json_schema`, `paths.evals_json_schema`)
- Rules directory (`paths.rules_dir`)

---

## Execution Procedure

1. **Load & Validate Configuration:**
   - Read `Config/CONFIG.md` and `Config/.env`.
   - Verify that all configured paths exist (`projects_source_code_root_dir`, `<projects_source_code_root_dir>/ProjectInfoMap.xlsx`, `report_template_xlsx`, `evals_template_xlsx`, `report_json_schema`, `evals_json_schema`, `guardrails_file`, `evidence_protocol_file`, and all four category `*-rules.md` files).
   - Read `assessment.top_evidences_per_category` (default: `3`), `assessment.top_gaps_per_category` (default: `3`), and `assessment.pilot_batch_size` (default: `3`).

2. **Check MongoDB Connectivity (Before HITL Gate #1 — No Prompt):**
   - Proceed directly with invoking [`Skills/mongodb-report-updater/SKILL.md`](../mongodb-report-updater/SKILL.md) in `check_connection` mode using `PROJECT_ASSESSMENT_DB_URL` from `Config/.env` — **do not** pause to ask the user for permission before checking connectivity.
   - **If connectivity succeeds:** Display a clear **success message** and set `mongodb_enabled = true`.
   - **If connectivity fails:** Display the **error message** clearly to the user, set `mongodb_enabled = false`, and note that MongoDB writes in Step 3 & Step 4 will be skipped while Excel reporting proceeds.

3. **Read Project Info Mapping Workbook (`ProjectInfoMap.xlsx`):**
   - Open `<projects_source_code_root_dir>/ProjectInfoMap.xlsx` read-only and read the **`Project Info Map`** tab.
   - Verify headers on **Row 2**:
     - `A`: `Project ID`
     - `B`: `Project Name/Repo`
     - `C`: `Project Name/Repo Owner`
     - `D`: `Project Name/Repo Owner Email Id`
   - Read all mapped project entries starting on **Row 3**.

4. **Inventory Submitted Project Folders (Strictly Inside `projects_source_code_root_dir` Only):**
   - List top-level **sub-folders** strictly inside `paths.projects_source_code_root_dir` (ignoring files such as `ProjectInfoMap.xlsx` and hidden OS files like `.DS_Store`).
   - **Never** search parent or sibling workspace folders outside `paths.projects_source_code_root_dir` and **never** clone remote repo URLs. Any project listed in `ProjectInfoMap.xlsx` without a matching sub-folder inside `paths.projects_source_code_root_dir` must **ALWAYS be skipped from Step 2 assessment** and recorded as **`Skipped — Source code folder not found`** in the generated reports (Guardrail 11).

5. **Verify Output Report Templates (`Schema/`):**
   - Verify `report_template_xlsx` (`Schema/ProjectScanAssessmentReportTemplate.xlsx`) has the **`Project Assessment`** tab with Row 2 headers `A`–`K` (`Project ID`, `Project Name/Repo`, `Project Name/Repo Owner`, `Project Name/Repo Owner Email Id`, `Project Top-Level Summary`, `Agentic AI Implementation`, `Engineering Practices Implementation`, `Responsible AI Implementation`, `Secured AI Implementation`, `Evidences Found`, `Gaps / Missing Aspects`).
   - Verify `evals_template_xlsx` (`Schema/AssessmentAgentEvalsMetricsTemplate.xlsx`) has `Project Evals & Metrics` (Row 4 headers `A`–`R`) and `Run Summary` tabs intact.

6. **Reconcile `ProjectInfoMap.xlsx` Entries vs. Project Folders:**
   - Match each sub-folder in `projects_source_code_root_dir` to its corresponding row in `ProjectInfoMap.xlsx` by extracting the repository name from `Project Name/Repo` (stripping URL prefix and trailing `.git`) and matching case-insensitively against sub-folder names (handling branch suffixes like `<repo>-main`, `<repo>-master`, or minor punctuation/spacing variations).
   - Assign each reconciled entry its target `row_index` (starting at Row 3) on the generated `ProjectScanAssessmentReport.xlsx` (`Project Assessment` tab).
   - Identify:
     - **Matched Submitted Projects** (entry in `ProjectInfoMap.xlsx` + matching sub-folder in `projects_source_code_root_dir`)
     - **Mapped Projects Missing Source Folder (ALWAYS Skipped):** Entry in `ProjectInfoMap.xlsx` with no matching sub-folder inside `projects_source_code_root_dir` — exclude from the Step 2 assessment queue and explicitly log as `Skipped — Source code folder not found` in both generated reports.
     - **Unmapped Project Folders** (sub-folder present in `projects_source_code_root_dir` with no matching row in `ProjectInfoMap.xlsx` — flag for HITL confirmation if `append_unregistered_submissions` is `true`)

7. **Present HITL Summary & Pause:**
   - Output a clean, concise reconciliation report showing:
     - Active configuration (`pilot_batch_size`, `top_evidences_per_category`, `top_gaps_per_category`, `ProjectInfoMap.xlsx` path, output Excel report & evals paths in `Reports/`, rules loaded)
     - **MongoDB connectivity status** (Success message or Error message noting MongoDB writes will be skipped)
     - Summary counts (Total Mapped in `ProjectInfoMap.xlsx`, Matched Submitted, Not Submitted, Unmapped Extra Folders)
     - Full list of projects queued for Step 2 assessment (highlighting which `pilot_batch_size` projects will run first before HITL Gate #2) with their `Project ID`, `Project Name/Repo`, `Owner`, `Owner Email Id`, matched folder path, and target Excel row on `Project Assessment`
     - Any anomalies requiring human confirmation
   - **Explicitly ask the user to approve proceeding to Step 2 or specify any adjustments.** Do **not** begin Step 2 until approval is granted.

---

## Output Contract
A structured human-readable **Intake & Reconciliation Summary** plus an internal ordered queue of approved `(row_index, project_id, project_name_repo, project_owner, project_owner_email, project_folder_path)` items sourced from `ProjectInfoMap.xlsx` and ready for Step 2, Step 3, and Step 4.
