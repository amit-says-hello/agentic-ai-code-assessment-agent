---
name: mongodb-report-updater
description: Manages MongoDB connectivity checks and incremental persistence of project scan assessment reports to the ProjectScanAssessmentReportCol collection, conforming strictly to Schema/project-scan-assessment-report.schema.json.
---

# Skill: MongoDB Assessment Report Updater (`mongodb-report-updater`)

## Purpose
Companion reporting skill for **Step 1** (connectivity check) and **Step 3** (streaming persistence) of [`AGENT.md`](../../AGENT.md). Writes each project's assessment report into the MongoDB collection **`ProjectScanAssessmentReportCol`** in lockstep with [`excel-report-updater`](../excel-report-updater/SKILL.md).

## Guardrails & Autonomous Execution
- Enforce [`Rules/assessment-guardrails.md`](../../Rules/assessment-guardrails.md) — never write raw secrets or unredacted PII into MongoDB documents.
- Read the MongoDB connection URI **only** from `PROJECT_ASSESSMENT_DB_URL` in [`Config/.env`](../../Config/.env) (never hardcode credentials in code or reports).
- Validate every document / array item against [`Schema/project-scan-assessment-report.schema.json`](../../Schema/project-scan-assessment-report.schema.json) before writing.
- **No HITL Prompts for MongoDB Operations:** Proceed automatically with `check_connection`, `init_run`, `append_project`, pilot status updates, and `finalize_run` without asking the user for confirmation.
- **Approved tools only (Guardrail 12):** Perform all MongoDB operations (`check`, `init-run`, `push-item`, `finalize-run`) exclusively via `python Tools/mongo_persister.py --env ./Config/.env ...` (which resolves `pymongo`, `jsonschema`, and `python-dotenv` from `Tools/vendor/`). Do **not** generate ad-hoc `/tmp/mongo_*.js` scripts outside `Tools/`.

---

## Document Model (Run = Array-List Document)
- **Database:** `PROJECT_ASSESSMENT_DB_NAME` from `Config/.env` (default: `ProjectAssessmentAgentDB`).
- **Collection:** `ProjectScanAssessmentReportCol` (configured in `Config/CONFIG.md`).
- **Structure:** Each assessment run is stored as **one MongoDB document** keyed by `run_id`, containing an `assessments` array where **each element is one project's scan & assessment report**.

---

## Modes of Operation

### Mode 1: `check_connection` (Invoked in Step 1 Before HITL)
1. Load `PROJECT_ASSESSMENT_DB_URL` (and `PROJECT_ASSESSMENT_DB_NAME`) from `Config/.env`.
2. Attempt a lightweight connection / `ping` (with a short timeout, e.g., 3 seconds) to the MongoDB instance using a standard driver (e.g., `pymongo` or `mongosh`).
3. **If connection succeeds:**
   - Output a clear **Success Message** to the user (e.g., `MongoDB connectivity check PASSED (DB: ProjectAssessmentAgentDB). Assessment reports and evals will be persisted to MongoDB alongside Excel.`). *(Do not echo raw password values in output.)*
   - Return `mongodb_enabled = true`.
4. **If connection fails (or driver unavailable):**
   - Output the exact **Error Message** clearly to the user (e.g., `MongoDB connectivity check FAILED: <error>. Skipping MongoDB writes for this run; Excel reporting will proceed normally.`).
   - Return `mongodb_enabled = false`. Do **not** abort the workflow.

### Mode 2: `init_run` (Run Once After Step 1 HITL Approval, if `mongodb_enabled == true`)
1. Insert a new run document into `ProjectScanAssessmentReportCol` conforming to `Schema/project-scan-assessment-report.schema.json`:
   - `run_id`, `run_started_at`, `run_completed_at: null`, `status: "initialized"`, `config_snapshot`, `summary_counts`, and `assessments: []`.
2. Optionally push initial `Not Submitted` records for non-submitted registered projects so the MongoDB run document mirrors the Excel report completely.

### Mode 3: `append_project` (Run Immediately After Each Project Completes Step 2, if `mongodb_enabled == true`)
1. Construct the project assessment item conforming to the `assessments.items` schema in `Schema/project-scan-assessment-report.schema.json` (`project_id`, `project_name_repo`, `project_owner`, `project_owner_email`, `excel_row_index`, `project_top_level_summary`, `submission_status`, `category_assessments`, `evidences_found`, `gaps_missing_aspects`, `assessed_at`).
2. Validate required fields, enum values (`Submitted` / `Not Submitted`, maturity ratings), and Top-`N` evidence/gap counts.
3. Persist incrementally using `$push` on `assessments` (and update `summary_counts.total_assessed` and `status: "in_progress"`):
   - `collection.update_one({"run_id": run_id}, {"$push": {"assessments": project_item}, "$inc": {"summary_counts.total_assessed": 1}, "$set": {"status": "in_progress"}})`
4. After the pilot batch completes (e.g., first `pilot_batch_size` projects), update `status` to `"pilot_batch_completed"` before pausing for the mid-run HITL checkpoint.

### Mode 4: `finalize_run` (Run in Step 4, if `mongodb_enabled == true`)
1. Update the run document with `status: "completed"` (or `"aborted"` if user stopped after pilot batch) and `run_completed_at: <UTC ISO-8601 timestamp>`.
2. Verify that `assessments.length` matches the number of processed entries and report the `run_id` and collection name in the final summary.
