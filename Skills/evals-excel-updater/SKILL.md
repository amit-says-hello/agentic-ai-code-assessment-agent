---
name: evals-excel-updater
description: Manages the Agent Evals & Key Metrics Excel report in Reports/ created from Schema/AssessmentAgentEvalsMetricsTemplate.xlsx, flushing per-project eval telemetry incrementally after each project and finalizing the Run Summary in Step 4.
---

# Skill: Agent Evals & Metrics Excel Updater (`evals-excel-updater`)

## Purpose
Manages the structured Excel evals and telemetry workbook for **Step 4** (and incremental per-project flushing during the Step 2→3→4 streaming loop) of [`AGENT.md`](../../AGENT.md). Creates a fresh report from [`Schema/AssessmentAgentEvalsMetricsTemplate.xlsx`](../../Schema/AssessmentAgentEvalsMetricsTemplate.xlsx) in `agentic-ai-code-assessment-agent/Reports/` and flushes each project's agent evals and key metrics immediately after that project is assessed to keep context usage bounded.

## Guardrails
- Enforce [`Rules/assessment-guardrails.md`](../../Rules/assessment-guardrails.md) — **never** modify the template in `Schema/`.
- Redact any secrets or raw PII before writing `System Prompt` or `LLM Response Summary` fields (Guardrail 8).
- **Approved tools only (Guardrail 12):** Perform all Excel `init`, `flush_project`, and `finalize` operations exclusively via `python Tools/excel_persister.py` (`init-evals`, `flush-evals`, `finalize-evals`, `verify`), which uses vendored `openpyxl` from `Tools/vendor/`.

---

## Workbook Structure
Defined by `Schema/AssessmentAgentEvalsMetricsTemplate.xlsx`:
- **Tab 1 — `Project Evals & Metrics`** (Row 4 headers, data appended starting Row 5 — flushed after each project):
  1. `Run ID` (`A`)
  2. `Project ID` (`B`)
  3. `Project Name/Repo` (`C`)
  4. `Project Name/Repo Owner` (`D`)
  5. `Project Name/Repo Owner Email Id` (`E`)
  6. `Workflow Steps Executed` (`F`)
  7. `Rules Applied` (`G` — exact `Rules/*.md` files applied)
  8. `Guardrails Applied & Compliance` (`H` — `assessment-guardrails.md` compliance status, static-only verified, skipped restricted files)
  9. `LLM Model & Version` (`I`)
  10. `System Prompt (Fed to LLM)` (`J` — concise system prompt / instruction frame fed to the LLM)
  11. `LLM Response Summary` (`K` — structured assessment output summary returned by the LLM)
  12. `MCP / Tools Invoked` (`L` — tools/MCPs invoked and call counts)
  13. `Files Scanned / Skipped` (`M`)
  14. `Step Timings (sec)` (`N` — elapsed time per workflow step, e.g., `Step 2 Scan: 8.4s | Step 2 Assess: 12.1s | Step 3 Excel+Mongo: 1.2s | Step 4 Flush: 0.6s`)
  15. `LLM Call Timings (sec)` (`O` — elapsed time per LLM service call + cumulative LLM latency, e.g., `Call #1: 4.2s; Call #2: 7.9s | Total LLM: 12.1s`)
  16. `Total Project Assessment Time (sec)` (`P`)
  17. `Eval Quality Checks` (`Q` — Evidence Grounded?, Top-N Met?, Schema Valid?, No Secrets Leaked?)
  18. `Recorded At (UTC)` (`R`)
- **Tab 2 — `Run Summary`** (Finalized in Step 4):
  - Aggregate run metadata, model/version, total projects planned/assessed/skipped, pilot batch size, MongoDB status, overall guardrail compliance %, total tool invocations, total LLM calls & cumulative LLM latency, average time per project & step breakdown, and total run duration.

---

## Modes of Operation

### Mode 1: `init` (Run Once After Step 1 HITL Approval)
1. Copy `paths.evals_template_xlsx` (`Schema/AssessmentAgentEvalsMetricsTemplate.xlsx`) to `paths.report_output_dir / paths.evals_output_filename` (`Reports/AssessmentAgentEvalsMetricsReport.xlsx`).
2. Never overwrite an existing report if `assessment.resume_if_report_exists` is `true`; instead, detect the next available row on `Project Evals & Metrics`.
3. For any project listed in `ProjectInfoMap.xlsx` whose source code folder was **not found** in `projects_source_code_root_dir` (and therefore **skipped**): append a clearly marked skipped row on `Project Evals & Metrics` with `A` (`Run ID`), `B`–`E` from `ProjectInfoMap.xlsx`, `F` (`Workflow Steps Executed`) = `Step 1 (Intake & Reconcile) — Skipped (source code folder not found)`, `M` (`Files Scanned / Skipped`) = `0 / 0`, `P` (`Total Project Assessment Time (sec)`) = `0`, `Q` (`Eval Quality Checks`) = `Skipped — Source code folder not found`, and `R` (`Recorded At (UTC)`).

### Mode 2: `flush_project` (Run Immediately After Each Project Completes Step 2 & Step 3)
1. Append a single row to the `Project Evals & Metrics` tab with all 18 columns populated for the just-completed project — filling Columns `B`–`E` (`Project ID`, `Project Name/Repo`, `Project Name/Repo Owner`, `Project Name/Repo Owner Email Id`) directly from `<projects_source_code_root_dir>/ProjectInfoMap.xlsx` metadata resolved in Step 1, alongside per-step elapsed timings, per-LLM-service-call elapsed timings, and `Total Project Assessment Time (sec)`.
2. Apply text wrapping and top vertical alignment using **`openpyxl`**; save atomically. **Do NOT** use raw `xml.etree.ElementTree` to rewrite `xl/worksheets/sheet*.xml` or `xl/styles.xml` (it strips `mc:Ignorable` namespace declarations and corrupts Excel workbooks).
3. Release the project's prompt/response telemetry from working memory before proceeding to the next project.

### Mode 3: `finalize` (Run in Step 4 After All Approved Projects Complete)
1. Compute aggregate run metrics from the flushed rows on `Project Evals & Metrics` (including total LLM calls, cumulative LLM latency, and average per-project/per-step duration).
2. Populate Column `B` (`Value`) on the `Run Summary` tab (Rows 5–17), explicitly including the skipped count and the list of skipped `Project ID` / `Project Name/Repo` entries (missing source code folders) in Row 10 (`Total Projects Planned / Assessed / Skipped`) and its Notes cell (`C10`).
3. Verify workbook integrity by loading `Reports/AssessmentAgentEvalsMetricsReport.xlsx` cleanly with `openpyxl.load_workbook()` (confirming zero mangled `ns\d+:` XML prefixes and all `mc:Ignorable` namespaces intact) and return the clickable file path.
