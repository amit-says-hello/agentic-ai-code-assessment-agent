#!/usr/bin/env python3
"""Step 2 Tool: Strictly Static Project Scanner, OWASP Agentic Top 10 (ASI01-ASI10)
Static Signal Detector, Secret Hygiene Checker, and Guardrail-1 Text-Only Doc Extractor.

Enforces Guardrails 1, 2, 3, 4, 8, and 11 (100% read-only, zero code execution).
"""
import argparse
import json
import os
import re

import _bootstrap  # noqa: F401

EXCLUDED_DIRS = {
    "node_modules", ".venv", "venv", "env", "__pycache__", ".pytest_cache",
    ".mypy_cache", "vendor", "bower_components", "dist", "build", ".next",
    ".nuxt", "out", "target", ".git", ".idea", ".vscode", "coverage",
}
EXCLUDED_EXTS = {
    # Stylesheets, maps, fonts, binaries (Guardrail 2)
    ".css", ".scss", ".sass", ".less", ".styl", ".map",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".pyc", ".class", ".o", ".so", ".dll", ".exe",
    # Media & archives & data dumps (Guardrail 3)
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg", ".ico", ".tiff",
    ".mp4", ".mov", ".avi", ".mkv", ".webm", ".mp3", ".wav", ".m4a", ".flac", ".ogg",
    ".csv", ".tsv", ".parquet", ".feather", ".avro", ".xlsx", ".xls",
    ".db", ".sqlite", ".sqlite3", ".dump", ".bak",
    ".zip", ".tar", ".gz", ".tgz", ".rar", ".7z",
}
LOCKFILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "uv.lock", "poetry.lock"}
DOC_EXTS = {".pdf", ".docx", ".pptx"}
CODE_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".rs", ".java",
    ".kt", ".cs", ".rb", ".php", ".sh", ".ps1", ".yaml", ".yml", ".toml",
    ".json", ".md", ".txt", ".sql", ".dockerfile", ".env",
}

# Static regex patterns for OWASP Agentic Top 10 (2026) ASI01-ASI10 & secret hygiene (file paths only, never echoing raw values)
SECRET_PATTERNS = [
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

OWASP_PATTERNS = {
    "ASI01_goal_hijack_prompt_injection": re.compile(r"(prompt.?inject|jailbreak|system.?prompt|guardrail|sanitize)", re.I),
    "ASI02_tool_misuse_exec": re.compile(r"\b(subprocess\.(?:run|Popen|call)|os\.system|eval\(|exec\(|shell=True|child_process)\b"),
    "ASI03_identity_privilege": re.compile(r"\b(rbac|oauth|jwt|api_key|permission|least.?privilege|allowlist|whitelist)\b", re.I),
    "ASI04_supply_chain_mcp": re.compile(r"\b(mcp|modelcontextprotocol|tool_registry|pin|sha256|lockfile)\b", re.I),
    "ASI05_code_exec_sandbox": re.compile(r"\b(sandbox|docker|container|seccomp|readonly|read_only|isolated)\b", re.I),
    "ASI06_memory_rag_poisoning": re.compile(r"\b(vector|chromadb|faiss|pinecone|qdrant|weaviate|memory|rag|embedding)\b", re.I),
    "ASI07_inter_agent_comms": re.compile(r"\b(langgraph|crewai|autogen|multi.?agent|handoff|supervisor|orchestrat)\b", re.I),
    "ASI08_cascading_failures_bounds": re.compile(r"\b(max_iter|max_steps|timeout|retry|backoff|circuit.?breaker|fallback)\b", re.I),
    "ASI09_human_trust_hitl": re.compile(r"\b(human.?in.?the.?loop|hitl|approval|confirm|escalat)\b", re.I),
    "ASI10_rogue_agent_audit": re.compile(r"\b(audit.?log|trace_id|telemetry|observability|kill.?switch|rate.?limit)\b", re.I),
}


def extract_doc_text(file_path: str, max_chars: int = 12000) -> str:
    """Guardrail 1: Extract strictly textual content from .pdf/.docx/.pptx (no metadata/images)."""
    ext = os.path.splitext(file_path)[1].lower()
    chunks = []
    if ext == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(file_path)
        for page in reader.pages:
            txt = page.extract_text() or ""
            if txt:
                chunks.append(txt)
    elif ext == ".docx":
        import docx
        doc = docx.Document(file_path)
        for p in doc.paragraphs:
            if p.text.strip():
                chunks.append(p.text)
        for tbl in doc.tables:
            for row in tbl.rows:
                chunks.append(" | ".join(c.text.strip() for c in row.cells))
    elif ext == ".pptx":
        from pptx import Presentation
        prs = Presentation(file_path)
        for idx, slide in enumerate(prs.slides, 1):
            slide_texts = [f"--- Slide {idx} ---"]
            for shape in slide.shapes:
                if getattr(shape, "has_text_frame", False):
                    slide_texts.append(shape.text_frame.text)
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                notes = slide.notes_slide.notes_text_frame.text.strip()
                if notes:
                    slide_texts.append(f"[Notes]: {notes}")
            chunks.append("\n".join(slide_texts))
    full = "\n".join(chunks)
    return full[:max_chars]


def scan_project(project_dir: str, max_file_bytes: int = 51200) -> dict:
    root_abs = os.path.abspath(project_dir)
    if not os.path.isdir(root_abs):
        raise FileNotFoundError(f"Project folder not found: {root_abs}")

    files_scanned = []
    files_skipped_count = 0
    lockfiles_present = []
    media_or_demo_present = []
    docs_present = []
    high_signal_files = []
    secret_findings = []  # file paths & pattern type ONLY (Guardrail 8: zero raw values)
    owasp_hits = {k: [] for k in OWASP_PATTERNS}
    committed_env_files = []

    high_signal_names = {
        "readme.md", "submission.md", "architecture.md", "responsible_ai.md",
        "compliance.md", "agents.md", "claude.md", "skill.md",
        "dockerfile", "docker-compose.yml", "docker-compose.yaml",
        "pyproject.toml", "package.json", "requirements.txt", ".env.example",
    }

    for dp, dirnames, filenames in os.walk(root_abs):
        # Prune excluded directories in-place (Guardrail 2)
        pruned = [d for d in dirnames if d in EXCLUDED_DIRS]
        files_skipped_count += len(pruned)
        dirnames[:] = sorted([d for d in dirnames if d not in EXCLUDED_DIRS])

        for fn in sorted(filenames):
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, root_abs).replace("\\", "/")
            low = fn.lower()
            ext = os.path.splitext(low)[1]

            if low in LOCKFILES:
                lockfiles_present.append(rel)
                files_skipped_count += 1
                continue

            if low.endswith((".min.js", ".min.css", ".bundle.js")):
                files_skipped_count += 1
                continue

            if ext in EXCLUDED_EXTS:
                if ext in {".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".svg"}:
                    media_or_demo_present.append(rel)
                files_skipped_count += 1
                continue

            if ext in DOC_EXTS:
                docs_present.append(rel)
                files_scanned.append(rel)
                continue

            try:
                size = os.path.getsize(full)
            except OSError:
                files_skipped_count += 1
                continue

            # Guardrail 3: skip large JSON/JSONL/SQL data dumps (> 50 KB)
            if ext in {".json", ".jsonl", ".sql"} and size > max_file_bytes:
                files_skipped_count += 1
                continue

            if low == ".env" or (low.startswith(".env.") and "example" not in low and "sample" not in low and "placeholder" not in low):
                committed_env_files.append(rel)
                files_skipped_count += 1
                continue

            if low in high_signal_names or "test" in rel.lower() or "agent" in rel.lower() or "guardrail" in rel.lower() or "eval" in rel.lower() or ".github/workflows" in rel.lower():
                high_signal_files.append(rel)

            files_scanned.append(rel)

            # Static pattern scan on text/code files (capped at 100 KB)
            if ext in CODE_EXTS or low in high_signal_names:
                try:
                    with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                        content = fh.read(100000)
                except OSError:
                    continue
                for sname, spat in SECRET_PATTERNS:
                    if spat.search(content):
                        secret_findings.append({"pattern": sname, "file_path": rel})
                for k, pat in OWASP_PATTERNS.items():
                    if pat.search(content) and len(owasp_hits[k]) < 15:
                        owasp_hits[k].append(rel)

    return {
        "project_dir": root_abs,
        "files_scanned_count": len(files_scanned),
        "files_skipped_count": files_skipped_count,
        "lockfiles_present": lockfiles_present,
        "media_or_demo_present": media_or_demo_present[:20],
        "docs_present": docs_present,
        "committed_env_files": committed_env_files,
        "secret_findings_redacted": secret_findings,
        "high_signal_files": high_signal_files[:80],
        "owasp_agentic_static_signals": {k: v for k, v in owasp_hits.items() if v},
    }


def main():
    parser = argparse.ArgumentParser(description="Step 2 Static Project & OWASP Agentic Scanner (Read-Only)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Run full recursive filtered static inventory & OWASP signal scan")
    p_scan.add_argument("--project-dir", required=True)

    p_doc = sub.add_parser("extract-doc", help="Guardrail-1 text-only extraction for .pdf/.docx/.pptx")
    p_doc.add_argument("--file", required=True)
    p_doc.add_argument("--max-chars", type=int, default=12000)

    args = parser.parse_args()
    if args.cmd == "scan":
        print(json.dumps(scan_project(args.project_dir), indent=2))
    elif args.cmd == "extract-doc":
        print(extract_doc_text(args.file, args.max_chars))


if __name__ == "__main__":
    main()
