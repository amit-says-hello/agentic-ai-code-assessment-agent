#!/usr/bin/env python3
"""Step 3 & Step 4 Tool: Excel Report & Evals Persister (strictly via openpyxl).

Supports atomic writes, OOXML integrity verification, and both:
- ProjectScanAssessmentReport.xlsx (Tab: Project Assessment, Cols A-K)
- AssessmentAgentEvalsMetricsReport.xlsx (Tabs: Project Evals & Metrics Cols A-R, Run Summary)
"""
import argparse
import json
import os
import re
import shutil
import zipfile
import xml.etree.ElementTree as ET

import _bootstrap  # noqa: F401
import openpyxl
from openpyxl.styles import Alignment


WRAP_TOP = Alignment(wrap_text=True, vertical="top")


def atomic_save(wb: openpyxl.Workbook, target_path: str):
    tmp_path = target_path + ".tmp.xlsx"
    wb.save(tmp_path)
    os.replace(tmp_path, target_path)


def verify_xlsx(path: str) -> dict:
    wb = openpyxl.load_workbook(path)
    sheets = {name: {"max_row": wb[name].max_row, "max_col": wb[name].max_column} for name in wb.sheetnames}
    wb.close()
    mangled = []
    with zipfile.ZipFile(path, "r") as z:
        for name in z.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                raw = z.read(name)
                ET.fromstring(raw)
                txt = raw.decode("utf-8", "replace")
                if re.findall(r"\bns\d+:", txt):
                    mangled.append(name)
    return {"path": os.path.abspath(path), "valid": len(mangled) == 0, "mangled_xml": mangled, "sheets": sheets}


def init_report(template_path: str, output_path: str, rows_json_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    shutil.copyfile(template_path, output_path)
    with open(rows_json_path, "r", encoding="utf-8") as fh:
        rows = json.load(fh)
    wb = openpyxl.load_workbook(output_path)
    ws = wb["Project Assessment"]
    for item in rows:
        r = int(item["excel_row_index"])
        ws.cell(r, 1, item.get("project_id", ""))
        ws.cell(r, 2, item.get("project_name_repo", ""))
        ws.cell(r, 3, item.get("project_owner", ""))
        ws.cell(r, 4, item.get("project_owner_email", ""))
        if item.get("submission_status") == "Not Submitted":
            ws.cell(r, 5, item.get("skip_reason", "Skipped — Source code folder not found in projects_source_code_root_dir."))
            for col in range(6, 12):
                ws.cell(r, col, "N/A — Skipped (source code folder not found).")
        for col in range(1, 12):
            ws.cell(r, col).alignment = WRAP_TOP
    atomic_save(wb, output_path)
    print(json.dumps({"status": "ok", "action": "init_report", "verification": verify_xlsx(output_path)}, indent=2))


def upsert_report(output_path: str, payload_path: str):
    with open(payload_path, "r", encoding="utf-8") as fh:
        p = json.load(fh)
    wb = openpyxl.load_workbook(output_path)
    ws = wb["Project Assessment"]
    r = int(p["excel_row_index"])
    cols = {
        5: p.get("project_top_level_summary", ""),
        6: p.get("agentic_ai_assessment", ""),
        7: p.get("engineering_excellence_assessment", ""),
        8: p.get("responsible_ai_assessment", ""),
        9: p.get("secured_ai_assessment", ""),
        10: p.get("evidences_found", ""),
        11: p.get("gaps_missing_aspects", ""),
    }
    for col, val in cols.items():
        cell = ws.cell(r, col, val)
        cell.alignment = WRAP_TOP
    atomic_save(wb, output_path)
    print(json.dumps({"status": "ok", "action": "upsert_report", "row": r}, indent=2))


def init_evals(template_path: str, output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    shutil.copyfile(template_path, output_path)
    print(json.dumps({"status": "ok", "action": "init_evals", "verification": verify_xlsx(output_path)}, indent=2))


def flush_evals(output_path: str, payload_path: str):
    with open(payload_path, "r", encoding="utf-8") as fh:
        e = json.load(fh)
    wb = openpyxl.load_workbook(output_path)
    ws = wb["Project Evals & Metrics"]
    next_row = max(5, ws.max_row + 1)
    while next_row > 5 and all(ws.cell(next_row - 1, c).value in (None, "") for c in range(1, 19)):
        next_row -= 1
    values = [
        e.get("run_id", ""),
        e.get("project_id", ""),
        e.get("project_name_repo", ""),
        e.get("project_owner", ""),
        e.get("project_owner_email", ""),
        e.get("workflow_steps_executed", ""),
        e.get("rules_applied", ""),
        e.get("guardrails_applied", ""),
        e.get("llm_model_version", ""),
        e.get("system_prompt", ""),
        e.get("llm_response_summary", ""),
        e.get("tools_invoked", ""),
        e.get("files_scanned_skipped", ""),
        e.get("step_timings", ""),
        e.get("llm_call_timings", ""),
        e.get("total_project_assessment_time_seconds", 0),
        e.get("eval_quality_checks", ""),
        e.get("recorded_at", ""),
    ]
    for idx, val in enumerate(values, start=1):
        cell = ws.cell(next_row, idx, val)
        cell.alignment = WRAP_TOP
    atomic_save(wb, output_path)
    print(json.dumps({"status": "ok", "action": "flush_evals", "row": next_row}, indent=2))


def finalize_evals(output_path: str, summary_path: str):
    with open(summary_path, "r", encoding="utf-8") as fh:
        summary = json.load(fh)
    wb = openpyxl.load_workbook(output_path)
    ws = wb["Run Summary"]
    for row_idx_str, val in summary.items():
        r = int(row_idx_str)
        if isinstance(val, dict):
            if "value" in val:
                ws.cell(r, 2, val["value"]).alignment = WRAP_TOP
            if "notes" in val:
                ws.cell(r, 3, val["notes"]).alignment = WRAP_TOP
        else:
            ws.cell(r, 2, val).alignment = WRAP_TOP
    atomic_save(wb, output_path)
    print(json.dumps({"status": "ok", "action": "finalize_evals", "verification": verify_xlsx(output_path)}, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Step 3 & 4 Excel Persister (openpyxl)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init-report")
    p.add_argument("--template", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--rows-json", required=True)

    p = sub.add_parser("upsert-report")
    p.add_argument("--output", required=True)
    p.add_argument("--payload-json", required=True)

    p = sub.add_parser("init-evals")
    p.add_argument("--template", required=True)
    p.add_argument("--output", required=True)

    p = sub.add_parser("flush-evals")
    p.add_argument("--output", required=True)
    p.add_argument("--payload-json", required=True)

    p = sub.add_parser("finalize-evals")
    p.add_argument("--output", required=True)
    p.add_argument("--summary-json", required=True)

    p = sub.add_parser("verify")
    p.add_argument("--file", required=True)

    args = parser.parse_args()
    if args.cmd == "init-report":
        init_report(args.template, args.output, args.rows_json)
    elif args.cmd == "upsert-report":
        upsert_report(args.output, args.payload_json)
    elif args.cmd == "init-evals":
        init_evals(args.template, args.output)
    elif args.cmd == "flush-evals":
        flush_evals(args.output, args.payload_json)
    elif args.cmd == "finalize-evals":
        finalize_evals(args.output, args.summary_json)
    elif args.cmd == "verify":
        print(json.dumps(verify_xlsx(args.file), indent=2))


if __name__ == "__main__":
    main()
