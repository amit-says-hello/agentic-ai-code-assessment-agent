# Prescribed Assessment Agent Tools (`Tools/`)

This directory is the **sole authorized location** for executable tools and their Python dependencies (`Tools/vendor/`) used by the **Project Assessment Agent** (enforced by **Guardrail 12** in [`Rules/assessment-guardrails.md`](../Rules/assessment-guardrails.md)).

## Approved Tools Registry ([`TOOLS_MANIFEST.json`](TOOLS_MANIFEST.json))

| Tool ID | Script | Workflow Steps | Purpose | Dependencies (`Tools/vendor/`) |
| :--- | :--- | :---: | :--- | :--- |
| `intake_reconcile` | [`intake_reconcile.py`](intake_reconcile.py) | Step 1 | Reads `ProjectInfoMap.xlsx` and reconciles mapped repos against project sub-folders | `openpyxl` |
| `static_scanner` | [`static_scanner.py`](static_scanner.py) | Step 2 | Recursive filtered static inventory, OWASP Agentic Top 10 (`ASI01`–`ASI10`) signal scan, redacted secret check, and Guardrail-1 text-only `.pdf`/`.docx`/`.pptx` extraction | `pypdf`, `python-docx`, `python-pptx` |
| `excel_persister` | [`excel_persister.py`](excel_persister.py) | Step 3 & 4 | Atomic `openpyxl` init, per-project upsert (`E`–`K`), evals flush (`A`–`R`), `Run Summary` finalization, and OOXML verification | `openpyxl` |
| `mongo_persister` | [`mongo_persister.py`](mongo_persister.py) | Step 1, 3 & 4 | MongoDB connectivity check, `jsonschema` validation, and incremental persistence via `pymongo` | `pymongo`, `jsonschema`, `python-dotenv` |

## Installing / Refreshing Vendored Dependencies

All Python dependencies are vendored directly into `Tools/vendor/` (automatically loaded via `_bootstrap.py`):
```bash
python -m pip install --target Tools/vendor -r Tools/requirements.txt
```

## HITL Protocol for Onboarding a New Tool (Guardrail 12)

If a more sophisticated assessment requires a tool not listed in `Tools/TOOLS_MANIFEST.json`:
1. **STOP immediately** and present a **HITL Tool-Approval Request** detailing the new tool name, rationale, required dependencies, and confirmation that it operates strictly statically (read-only).
2. **Wait for explicit human approval.**
3. Once approved, place the new tool inside `Tools/`, download all of its dependencies into `Tools/vendor/` (and pin them in `Tools/requirements.txt`), and register the tool in `Tools/TOOLS_MANIFEST.json` before invoking it.
