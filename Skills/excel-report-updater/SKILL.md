---
name: excel-report-updater
description: Executes Step 3 of the Assessment Agent workflow by creating a new Excel report copy from the template in Reports/, incrementally persisting each project's assessment immediately after Step 2, marking non-submissions, and verifying workbook integrity.
---

# Skill: Incremental Excel Report Updater (`excel-report-updater`)

## Purpose
Perform **Step 3** (Excel reporting) of [`AGENT.md`](../../AGENT.md): manage the output Excel workbook in `agentic-ai-code-assessment-agent/Reports/` created from [`Schema/ProjectScanAssessmentReportTemplate.xlsx`](../../Schema/ProjectScanAssessmentReportTemplate.xlsx) so that **every project's assessment is written immediately upon completion of Step 2** (streaming persistence), running in lockstep with [`mongodb-report-updater`](../mongodb-report-updater/SKILL.md) when MongoDB is connected.

## Guardrails
- Enforce [`Rules/assessment-guardrails.md`](../../Rules/assessment-guardrails.md) — **never** modify the template at `paths.report_template_xlsx` (`Schema/ProjectScanAssessmentReportTemplate.xlsx`). All writes must go exclusively to `paths.report_output_dir / paths.report_output_filename`.
- Preserve the `Project Assessment` tab, Row 1–2 title/headers, cell styling, OOXML namespaces, and text wrapping.
- **Approved tools only (Guardrail 12):** Perform all Excel `init`, `upsert`, and `verify` operations exclusively via `python Tools/excel_persister.py` (`init-report`, `upsert-report`, `verify`), which uses vendored `openpyxl` from `Tools/vendor/`.

---

## Modes of Operation

### Mode 1: `init` (Run Once After Step 1 HITL Approval)
1. Ensure `paths.report_output_dir` (`agentic-ai-code-assessment-agent/Reports/`) exists.
2. Check if the target report file already exists:
   - If `assessment.resume_if_report_exists` is `true` and the file exists, inspect which rows are already assessed and preserve them.
   - Otherwise, copy `paths.report_template_xlsx` verbatim to `paths.report_output_dir / paths.report_output_filename`.
3. Populate Columns **`A`–`D`** on the **`Project Assessment`** tab (starting at **Row 3**) from `<projects_source_code_root_dir>/ProjectInfoMap.xlsx` (`Project ID`, `Project Name/Repo`, `Project Name/Repo Owner`, `Project Name/Repo Owner Email Id`) for all mapped entries.
4. If `assessment.append_unregistered_submissions` is `true` and approved in Step 1, append any unmapped project folder found in `projects_source_code_root_dir` as a new row on the `Project Assessment` tab with available metadata (`Project ID: N/A`, `Project Name/Repo: <folder-name>`, `Owner: N/A`, `Owner Email Id: N/A`).
5. For all **missing-folder / skipped** projects from `ProjectInfoMap.xlsx` confirmed in Step 1 (no matching sub-folder in `projects_source_code_root_dir` — ALWAYS skipped from Step 2):
   - Keep `A`–`D` populated from `ProjectInfoMap.xlsx`.
   - Set `E` (`Project Top-Level Summary`) to `Skipped — Source code folder not found in projects_source_code_root_dir.`
   - Set `F`–`K` to `N/A — Skipped (source code folder not found).`

---

### Mode 2: `upsert` (Run Immediately After Each Project Completes Step 2)
Given a single **Project Assessment Payload** and target `row_index` (starting at Row 3) on the **`Project Assessment`** tab:

1. Open `Reports/<report_output_filename>` and locate `row_index` on the `Project Assessment` tab.
2. Verify `Project ID` (Column `A`) and `Project Name/Repo` (Column `B`) match the payload (fail-safe check against row misalignment).
3. Write **only** the 7 mapped assessment columns (`E`–`K`) from `CONFIG.md` (preserving `A`–`D` populated from `ProjectInfoMap.xlsx` during `init`):

   | Field | `Project Assessment` Col | Header |
   | :--- | :---: | :--- |
   | `project_top_level_summary` | `E` | `Project Top-Level Summary` |
   | `agentic_ai_assessment` | `F` | `Agentic AI Implementation` |
   | `engineering_excellence_assessment` | `G` | `Engineering Practices Implementation` |
   | `responsible_ai_assessment` | `H` | `Responsible AI Implementation` |
   | `secured_ai_assessment` | `I` | `Secured AI Implementation` |
   | `evidences_found` | `J` | `Evidences Found` |
   | `gaps_missing_aspects` | `K` | `Gaps / Missing Aspects` |

4. Enable text wrapping (`wrap_text = True`) and vertical top-alignment on updated cells so multi-line summaries, evidences, and gaps render cleanly in Excel.
5. Save atomically (write to temp file, then replace target file) to prevent corruption if interrupted.

*(Implementation rule — Mandatory: **Always use `openpyxl`** for reading, updating, styling, and saving `.xlsx` workbooks. **Do NOT** use raw `xml.etree.ElementTree` to rewrite `xl/worksheets/sheet*.xml` or `xl/styles.xml`, as `ElementTree` renames OOXML prefixes to `ns1:`/`ns2:` and strips `xmlns:x14ac`/`x16r2`/`xr`/`xr2`/`xr3` declarations required by `mc:Ignorable`, causing Microsoft Excel to report unreadable content. After saving, verify the workbook loads cleanly via `openpyxl.load_workbook()`.)*

---

### Mode 3: `verify` (Run Once After All Approved Projects Complete)
1. Re-open `Reports/<report_output_filename>` using `openpyxl.load_workbook()` and verify:
   - Valid `.xlsx` archive structure with zero mangled XML prefixes (`ns1:`/`ns2:`), all `mc:Ignorable` prefixes declared, and the `Project Assessment` tab + Row 1–2 title/headers preserved.
   - All approved submitted projects have non-empty values in all 7 agent-populated columns (`E`–`K`).
   - All missing-folder projects from `ProjectInfoMap.xlsx` are explicitly marked `Skipped — Source code folder not found in projects_source_code_root_dir.` in Column `E` (and `N/A — Skipped (source code folder not found).` in `F`–`K`).
   - Zero raw secrets/API keys accidentally written into any cell.
2. Output a final **Completion Summary Table** showing each assessed project's maturity ratings across the 4 categories and a clickable link to the generated report in `Reports/`.
