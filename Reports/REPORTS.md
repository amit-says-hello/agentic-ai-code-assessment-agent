# Assessment Reports (`Reports/`)

This folder stores the generated Excel assessment reports produced by the **Project Assessment Agent** (`Step 3` via `Skills/excel-report-updater/SKILL.md` and `Step 4` via `Skills/evals-excel-updater/SKILL.md`).

- Reports are created as fresh copies of the master templates in `Schema/` (`ProjectScanAssessmentReportTemplate.xlsx` and `AssessmentAgentEvalsMetricsTemplate.xlsx`), which are never modified.
- Each submitted project is written incrementally to `ProjectScanAssessmentReport.xlsx` and `AssessmentAgentEvalsMetricsReport.xlsx` immediately after its static assessment (`Step 2`) completes.
