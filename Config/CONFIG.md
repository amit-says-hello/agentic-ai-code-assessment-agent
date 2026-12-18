---
name: project-assessment-config
description: Centralized configuration for the Project Assessment Agent, defining input artifact paths, Schema templates and JSON schemas, MongoDB collections, pilot batch HITL controls, configurable evidence/gap counts, rulebook bindings, and Excel column mappings.
---

# Assessment Agent Configuration (`CONFIG.md`)

> Update values in this file to customize the assessment scope, pilot batch size, top-N evidence/gap counts, MongoDB collections, or file paths before running [`AGENT.md`](../AGENT.md). All paths below are relative to `agentic-ai-code-assessment-agent/` so the framework is portable across workspaces.

---

## 1. Input, Schema & Output Paths

```yaml
paths:
  # External project inputs (relative to agentic-ai-code-assessment-agent/)
  workspace_root: ".."
  projects_source_code_root_dir: "../sample-projects-for-assessment"
  project_info_map_filename: "ProjectInfoMap.xlsx"   # Located inside projects_source_code_root_dir (Tab: Project Info Map)

  # Framework internal directories
  agent_root_dir: "."
  config_dir: "./Config"
  env_file: "./Config/.env"
  rules_dir: "./Rules"
  guardrails_file: "./Rules/assessment-guardrails.md"
  evidence_protocol_file: "./Rules/evidence-and-gap-protocol.md"
  skills_dir: "./Skills"
  tools_dir: "./Tools"
  tools_manifest: "./Tools/TOOLS_MANIFEST.json"
  tools_vendor_dir: "./Tools/vendor"

  # Templates & JSON Schemas (Schema sub-folder)
  schema_dir: "./Schema"
  report_template_xlsx: "./Schema/ProjectScanAssessmentReportTemplate.xlsx"
  report_json_schema: "./Schema/project-scan-assessment-report.schema.json"
  evals_template_xlsx: "./Schema/AssessmentAgentEvalsMetricsTemplate.xlsx"
  evals_json_schema: "./Schema/assessment-agent-evals-metrics.schema.json"

  # Output Reports (Reports sub-folder)
  report_output_dir: "./Reports"
  report_output_filename: "ProjectScanAssessmentReport.xlsx"
  evals_output_filename: "AssessmentAgentEvalsMetricsReport.xlsx"
```

---

## 2. Assessment & Execution Parameters

```yaml
assessment:
  # Configurable number of top evidences and top gaps per assessment category
  top_evidences_per_category: 3
  top_gaps_per_category: 3

  # Configurable pilot batch before mid-run HITL review
  pilot_batch_size: 3
  pilot_batch_hitl_enabled: true

  # Execution & workflow controls
  hitl_approval_required: true
  write_mode: "incremental_per_project"               # Writes assessment + evals immediately after each project
  resume_if_report_exists: true                       # Skips projects already populated in the output report
  static_analysis_only: true                          # Never execute project code/scripts (enforced by assessment-guardrails.md)
  strict_projects_source_code_root_dir_only: true     # Only scan inside paths.projects_source_code_root_dir; if absent there, mark Not Submitted
  strict_approved_tools_only: true                    # MUST execute only tools registered in Tools/TOOLS_MANIFEST.json (Guardrail 12)
  tool_approval_hitl_enabled: true                    # MUST break with HITL before onboarding/calling any new tool into Tools/

  # Maturity rating scale used in Columns F, G, H, I
  maturity_scale:
    - "Strong"
    - "Moderate"
    - "Emerging"
    - "Not Evidenced"

  # Edge-case handling during reconciliation
  append_unregistered_submissions: true               # Append unregistered project folders found in projects_source_code_root_dir if approved in Step 1
  skip_missing_source_folders: true                   # ALWAYS skip assessing any ProjectInfoMap.xlsx entry whose source folder is missing (never clone/search elsewhere)
  missing_source_folder_label: "Skipped — Source code folder not found in projects_source_code_root_dir."
```

---

## 3. MongoDB Configuration

Connection URI and credentials are stored in [`Config/.env`](.env) under `PROJECT_ASSESSMENT_DB_URL`, `PROJECT_ASSESSMENT_DB_NAME` (`ProjectAssessmentAgentDB`), `PROJECT_ASSESSMENT_DB_USER`, and `PROJECT_ASSESSMENT_DB_PASSWORD`.

```yaml
mongodb:
  env_url_var: "PROJECT_ASSESSMENT_DB_URL"
  env_db_name_var: "PROJECT_ASSESSMENT_DB_NAME"
  assessment_report_collection: "ProjectScanAssessmentReportCol"
  evals_metrics_collection: "AssessmentAgentEvalsMetricsCol"
  check_connectivity_in_step1: true
  skip_on_connection_failure: true     # Output error and continue with Excel-only reporting
  auto_proceed_without_hitl: true      # Never prompt for HITL approval on MongoDB check/init/persist/finalize operations
  document_model: "one_document_per_run_with_array"
```

---

## 4. Assessment Categories & Rulebook Bindings

| Category Key | Assessment Category | Rulebook File | Target Excel Column (`Project Assessment` Tab) |
| :--- | :--- | :--- | :---: |
| `agentic_ai` | **BEST AGENTIC AI** | `Rules/best-agentic-ai-rules.md` | `F` (`Agentic AI Implementation`) |
| `engineering_excellence` | **ENGINEERING EXCELLENCE** | `Rules/engineering-excellence-rules.md` | `G` (`Engineering Practices Implementation`) |
| `responsible_ai` | **RESPONSIBLE AI** | `Rules/responsible-ai-rules.md` | `H` (`Responsible AI Implementation`) |
| `secured_ai` | **SECURED AI** (OWASP Agentic Top 10 — 2026) | `Rules/secured-ai-rules.md` | `I` (`Secured AI Implementation`) |

---

## 5. Project Info Mapping & Excel Template Column Mapping

### Input Mapping Workbook: `<projects_source_code_root_dir>/ProjectInfoMap.xlsx`
Located in the folder pointed to by `paths.projects_source_code_root_dir` (`../sample-projects-for-assessment/ProjectInfoMap.xlsx`), containing a single tab named **`Project Info Map`** with the title on **Row 1**, headers on **Row 2**, and project owner/repository mappings starting on **Row 3**:
- `A`: `Project ID`
- `B`: `Project Name/Repo` (repository URL or name)
- `C`: `Project Name/Repo Owner`
- `D`: `Project Name/Repo Owner Email Id`

The Assessment Agent reads `ProjectInfoMap.xlsx` (read-only) in Step 1, reconciles each row against the project sub-folders inside `paths.projects_source_code_root_dir` (matching extracted repo names such as `<repo>`, `<repo>-main`, `<repo>-master`), and populates these metadata fields into both generated reports (`ProjectScanAssessmentReport.xlsx` Columns `A`–`D` and `AssessmentAgentEvalsMetricsReport.xlsx` Columns `B`–`E`) as well as MongoDB.

### Output Report Template: `Schema/ProjectScanAssessmentReportTemplate.xlsx`
Contains a single tab named **`Project Assessment`** with the title on **Row 1**, headers on **Row 2**, and generated project rows starting on **Row 3**:

#### Tab: `Project Assessment`
- **Metadata Columns (`A`–`D`, populated from `ProjectInfoMap.xlsx` during `init`):**
  - `A`: `Project ID`
  - `B`: `Project Name/Repo`
  - `C`: `Project Name/Repo Owner`
  - `D`: `Project Name/Repo Owner Email Id`
- **Assessment Columns (`E`–`K`, populated per project during `upsert`):**
  - `E`: `Project Top-Level Summary`
  - `F`: `Agentic AI Implementation`
  - `G`: `Engineering Practices Implementation`
  - `H`: `Responsible AI Implementation`
  - `I`: `Secured AI Implementation`
  - `J`: `Evidences Found` (Top `N` evidences per category)
  - `K`: `Gaps / Missing Aspects` (Top `N` gaps per category)
