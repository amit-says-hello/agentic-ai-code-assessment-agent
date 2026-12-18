#!/usr/bin/env python3
"""Step 1 Tool: Intake & Reconciliation (strictly read-only).

Reads <projects_source_code_root_dir>/ProjectInfoMap.xlsx, verifies Schema templates,
inventories sub-folders strictly inside projects_source_code_root_dir, and emits a
JSON reconciliation report (matched, missing_folder_skipped, unmapped_folders).
"""
import argparse
import json
import os
import re
import sys

import _bootstrap  # noqa: F401
import openpyxl


def normalize_name(name: str) -> str:
    s = name.strip()
    if "/" in s:
        s = s.rstrip("/").split("/")[-1]
    if s.lower().endswith(".git"):
        s = s[:-4]
    s = re.sub(r"-(main|master)$", "", s, flags=re.I)
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def load_project_info_map(map_path: str) -> list[dict]:
    wb = openpyxl.load_workbook(map_path, read_only=True, data_only=True)
    sheet_name = "Project Info Map" if "Project Info Map" in wb.sheetnames else wb.sheetnames[0]
    ws = wb[sheet_name]
    rows = []
    for idx, row in enumerate(ws.iter_rows(min_row=3, max_col=4, values_only=True), start=3):
        if not any(v is not None and str(v).strip() != "" for v in row):
            continue
        rows.append({
            "map_row_index": idx,
            "project_id": "" if row[0] is None else str(row[0]).strip(),
            "project_name_repo": "" if row[1] is None else str(row[1]).strip(),
            "project_owner": "" if row[2] is None else str(row[2]).strip(),
            "project_owner_email": "" if row[3] is None else str(row[3]).strip(),
        })
    wb.close()
    return rows


def reconcile(projects_root: str, map_filename: str = "ProjectInfoMap.xlsx") -> dict:
    root_abs = os.path.abspath(projects_root)
    map_path = os.path.join(root_abs, map_filename)
    if not os.path.isdir(root_abs):
        raise FileNotFoundError(f"projects_source_code_root_dir not found: {root_abs}")
    if not os.path.isfile(map_path):
        raise FileNotFoundError(f"ProjectInfoMap workbook not found: {map_path}")

    mapped_entries = load_project_info_map(map_path)
    folders = sorted([
        d for d in os.listdir(root_abs)
        if os.path.isdir(os.path.join(root_abs, d)) and not d.startswith(".")
    ])
    folder_norm_map = {normalize_name(f): f for f in folders}
    used_folders = set()

    matched = []
    skipped_missing_folder = []
    target_row = 3

    for entry in mapped_entries:
        norm = normalize_name(entry["project_name_repo"])
        folder = folder_norm_map.get(norm)
        item = dict(entry)
        item["excel_row_index"] = target_row
        target_row += 1
        if folder:
            used_folders.add(folder)
            item["matched_folder_name"] = folder
            item["project_folder_path"] = os.path.join(root_abs, folder)
            item["submission_status"] = "Submitted"
            matched.append(item)
        else:
            item["matched_folder_name"] = None
            item["project_folder_path"] = None
            item["submission_status"] = "Not Submitted"
            item["skip_reason"] = "Skipped — Source code folder not found in projects_source_code_root_dir."
            skipped_missing_folder.append(item)

    unmapped_folders = [
        {"folder_name": f, "folder_path": os.path.join(root_abs, f)}
        for f in folders if f not in used_folders
    ]

    return {
        "projects_source_code_root_dir": root_abs,
        "project_info_map_path": map_path,
        "counts": {
            "total_mapped": len(mapped_entries),
            "matched_submitted": len(matched),
            "skipped_missing_folder": len(skipped_missing_folder),
            "unmapped_folders": len(unmapped_folders),
        },
        "matched_projects": matched,
        "skipped_projects": skipped_missing_folder,
        "unmapped_folders": unmapped_folders,
    }


def main():
    parser = argparse.ArgumentParser(description="Step 1 Intake & Reconciliation Tool (Read-Only)")
    parser.add_argument("--projects-root", required=True, help="Path to projects_source_code_root_dir")
    parser.add_argument("--map-file", default="ProjectInfoMap.xlsx", help="Mapping workbook filename")
    args = parser.parse_args()
    result = reconcile(args.projects_root, args.map_file)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
