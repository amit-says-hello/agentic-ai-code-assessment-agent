---
name: mongodb-evals-updater
description: Incrementally flushes per-project agent evals and key metrics and finalizes the run summary into the MongoDB collection AssessmentAgentEvalsMetricsCol, conforming strictly to Schema/assessment-agent-evals-metrics.schema.json.
---

# Skill: MongoDB Agent Evals & Metrics Updater (`mongodb-evals-updater`)

## Purpose
Companion MongoDB persistence skill for **Step 4** (and per-project incremental flushing) of [`AGENT.md`](../../AGENT.md). Writes the exact same per-project agent evals, rules/guardrails applied, prompts/responses, model version, and MCP/tool metrics into MongoDB collection **`AssessmentAgentEvalsMetricsCol`** in lockstep with [`evals-excel-updater`](../evals-excel-updater/SKILL.md).

## Guardrails & Autonomous Execution
- Enforce [`Rules/assessment-guardrails.md`](../../Rules/assessment-guardrails.md) — redact any secrets or PII from `system_prompt` and `llm_response` before persistence.
- Read `PROJECT_ASSESSMENT_DB_URL` and `PROJECT_ASSESSMENT_DB_NAME` exclusively from [`Config/.env`](../../Config/.env).
- Validate every document and array item against [`Schema/assessment-agent-evals-metrics.schema.json`](../../Schema/assessment-agent-evals-metrics.schema.json).
- If Step 1's connectivity check returned `mongodb_enabled == false`, **skip cleanly without error**.
- **No HITL Prompts for MongoDB Operations:** Proceed automatically with `init_run`, `flush_project`, pilot status updates, and `finalize_run` without asking the user for confirmation.
- **Approved tools only (Guardrail 12):** Perform all MongoDB operations (`init-run`, `push-item`, `finalize-run`) exclusively via `python Tools/mongo_persister.py --env ./Config/.env ...` (which resolves `pymongo`, `jsonschema`, and `python-dotenv` from `Tools/vendor/`). Do **not** generate ad-hoc `/tmp/mongo_evals_*.js` scripts outside `Tools/`.

---

## Document Model (Run = Array-List Document)
- **Database:** `PROJECT_ASSESSMENT_DB_NAME` from `Config/.env` (default: `ProjectAssessmentAgentDB`).
- **Collection:** `AssessmentAgentEvalsMetricsCol` (configured in `Config/CONFIG.md`).
- **Structure:** One document per assessment run keyed by the same `run_id` as `ProjectScanAssessmentReportCol`, containing `run_summary` and an incrementally populated `project_evals` array where each item captures one project's agent evals and execution telemetry.

---

## Modes of Operation

### Mode 1: `init_run` (Run Once After Step 1 HITL Approval, if `mongodb_enabled == true`)
1. Insert a new run document into `AssessmentAgentEvalsMetricsCol` with `run_id`, `run_started_at`, `run_completed_at: null`, `status: "initialized"`, `llm_model`, `llm_model_version`, `run_summary: {}`, and `project_evals: []`.

### Mode 2: `flush_project` (Run Immediately After Each Project Completes Step 2 & Step 3, if `mongodb_enabled == true`)
1. Build the `project_evals` item conforming to `Schema/assessment-agent-evals-metrics.schema.json` (capturing `project_id`, `project_name_repo`, `project_owner`, `project_owner_email`, `workflow_steps_executed`, `rules_applied`, `guardrails_applied`, `llm_model`, `llm_model_version`, `system_prompt`, `llm_response`, `tools_invoked`, `files_scanned_count`, `files_skipped_count`, `step_timings`, `llm_call_timings`, `total_llm_elapsed_seconds`, `total_project_assessment_time_seconds`, `eval_checks`, `recorded_at`).
2. Persist immediately via `$push` into `project_evals` so context stays small:
   - `collection.update_one({"run_id": run_id}, {"$push": {"project_evals": project_eval_item}, "$set": {"status": "in_progress"}})`
3. After the pilot batch completes, update `status` to `"pilot_batch_completed"` prior to the mid-run HITL checkpoint.

### Mode 3: `finalize_run` (Run in Step 4, if `mongodb_enabled == true`)
1. Compute `run_summary` (total projects planned/assessed/skipped, overall guardrail compliance %, total tool invocations, total LLM calls, cumulative LLM latency, average project duration, total duration, Excel report path).
2. Update the run document with `run_summary`, `status: "completed"` (or `"aborted"`), and `run_completed_at: <UTC ISO-8601 timestamp>`.
3. Confirm document integrity and report the `run_id` and collection name in the final summary.
