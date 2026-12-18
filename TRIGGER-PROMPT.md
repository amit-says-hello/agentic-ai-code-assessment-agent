# Trigger Prompt — Project Assessment Agent

Copy and paste the prompt below into a new (or current) agent session to execute the 4-step Assessment Agent workflow.

---

## Standard Trigger Prompt

```text
Act as the Project Assessment Agent.

1. Read and follow the 4-step workflow defined in:
   agentic-ai-code-assessment-agent/AGENT.md

2. Load all paths, Schema templates, JSON schemas, MongoDB collections, and configurable parameters (including pilot_batch_size, top_evidences_per_category, and top_gaps_per_category) from:
   agentic-ai-code-assessment-agent/Config/CONFIG.md
   and load PROJECT_ASSESSMENT_DB_URL from:
   agentic-ai-code-assessment-agent/Config/.env

3. Strictly enforce all mandatory static-analysis, document-extraction, privacy, approved-tools-only (Guardrail 12), and safety rules in:
   agentic-ai-code-assessment-agent/Rules/assessment-guardrails.md
   across EVERY workflow step. Execute ONLY the prescribed tools in agentic-ai-code-assessment-agent/Tools/ registered in Tools/TOOLS_MANIFEST.json (with dependencies in Tools/vendor/). If any additional tool is needed for a more sophisticated assessment, STOP with a HITL prompt for explicit human approval, then install the new tool and all its dependencies inside Tools/ and register it in Tools/TOOLS_MANIFEST.json before calling it.

4. Start by executing STEP 1 using:
   - Skills/intake-and-reconcile/SKILL.md
   - Skills/mongodb-report-updater/SKILL.md (mode: check_connection)
   Proceed directly with the MongoDB connectivity check without asking for confirmation, look strictly inside paths.projects_source_code_root_dir only, read ProjectInfoMap.xlsx from paths.projects_source_code_root_dir to reconcile project owners/repos against the project sub-folders (ALWAYS skip assessing any project whose source code folder is not found and record it as Skipped in both generated reports), present the Reconciliation & Assessment Scope Summary, and STOP at HITL Gate #1 for my explicit approval.

5. Once I approve, proceed automatically with initializing and persisting both Excel reports in agentic-ai-code-assessment-agent/Reports/ and MongoDB run documents (do NOT ask for HITL confirmation on MongoDB init, per-project writes, or finalization). Run STEP 2 (static-project-assessment), STEP 3 (excel-report-updater + mongodb-report-updater), and STEP 4 incremental flush (evals-excel-updater + mongodb-evals-updater) for the first pilot_batch_size projects (default: 3).

6. STOP at HITL Gate #2 after the pilot batch and ask me to verify the generated outputs in Reports/ (and MongoDB if connected) before proceeding with the remaining projects.

7. Once I confirm, complete the remaining projects incrementally and run STEP 4 Finalization to finalize both the Excel reports in Reports/ (ProjectScanAssessmentReport.xlsx and AssessmentAgentEvalsMetricsReport.xlsx) and the MongoDB run documents (ProjectScanAssessmentReportCol and AssessmentAgentEvalsMetricsCol).
```

---

## Optional Runtime Overrides

Append any of the following lines to the prompt above to override defaults in `CONFIG.md` for a specific run:

- **Change Pilot Batch Size:**
  `Override CONFIG.md: set pilot_batch_size = 2.`
- **Disable Mid-Run Pilot Checkpoint:**
  `Override CONFIG.md: set pilot_batch_hitl_enabled = false.`
- **Change Top-N Evidences / Gaps:**
  `Override CONFIG.md: set top_evidences_per_category = 5 and top_gaps_per_category = 5.`
- **Assess a Subset of Projects Only:**
  `Scope override: assess only Project IDs PRJ-001 through PRJ-005.`
- **Resume an Interrupted Run:**
  `Resume from the existing reports in agentic-ai-code-assessment-agent/Reports/ and skip already-assessed projects.`
