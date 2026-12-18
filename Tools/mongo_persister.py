#!/usr/bin/env python3
"""Step 1, 3 & 4 Tool: MongoDB Connectivity Checker & Incremental Persister.

Reads PROJECT_ASSESSMENT_DB_URL / PROJECT_ASSESSMENT_DB_NAME from Config/.env,
validates payloads against Schema/*.schema.json using jsonschema, and persists to
ProjectScanAssessmentReportCol and AssessmentAgentEvalsMetricsCol via pymongo.
"""
import argparse
import json
import os
import sys

import _bootstrap  # noqa: F401
from dotenv import load_dotenv
import jsonschema
from pymongo import MongoClient


def get_db(env_path: str):
    load_dotenv(env_path, override=True)
    url = os.getenv("PROJECT_ASSESSMENT_DB_URL", "").strip()
    db_name = os.getenv("PROJECT_ASSESSMENT_DB_NAME", "ProjectAssessmentAgentDB").strip()
    if not url:
        raise ValueError(f"PROJECT_ASSESSMENT_DB_URL not set in {env_path}")
    client = MongoClient(url, serverSelectionTimeoutMS=3000)
    return client, client[db_name], db_name


def validate_json(payload: dict, schema_path: str | None):
    if schema_path:
        with open(schema_path, "r", encoding="utf-8") as fh:
            schema = json.load(fh)
        jsonschema.validate(instance=payload, schema=schema)


def main():
    parser = argparse.ArgumentParser(description="MongoDB Report & Evals Persister (pymongo + jsonschema)")
    parser.add_argument("--env", default="./Config/.env", help="Path to Config/.env")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="Ping local MongoDB and verify collections")

    p = sub.add_parser("init-run", help="Insert initial run document into a collection")
    p.add_argument("--collection", required=True)
    p.add_argument("--doc-json", required=True)
    p.add_argument("--schema", default=None)

    p = sub.add_parser("push-item", help="Incrementally $push a project item into assessments or project_evals")
    p.add_argument("--collection", required=True)
    p.add_argument("--run-id", required=True)
    p.add_argument("--array-field", required=True, choices=["assessments", "project_evals"])
    p.add_argument("--item-json", required=True)
    p.add_argument("--status", default="in_progress")
    p.add_argument("--inc-assessed", action="store_true")

    p = sub.add_parser("finalize-run", help="Finalize run document status, completion timestamp, and optional run_summary")
    p.add_argument("--collection", required=True)
    p.add_argument("--run-id", required=True)
    p.add_argument("--status", default="completed")
    p.add_argument("--completed-at", required=True)
    p.add_argument("--summary-json", default=None)

    args = parser.parse_args()
    try:
        client, db, db_name = get_db(args.env)
        if args.cmd == "check":
            db.command("ping")
            cols = db.list_collection_names()
            print(json.dumps({"mongodb_enabled": True, "database": db_name, "collections": cols}, indent=2))
        elif args.cmd == "init-run":
            with open(args.doc_json, "r", encoding="utf-8") as fh:
                doc = json.load(fh)
            validate_json(doc, args.schema)
            db[args.collection].insert_one(doc)
            print(json.dumps({"status": "ok", "action": "init_run", "collection": args.collection, "run_id": doc.get("run_id")}))
        elif args.cmd == "push-item":
            with open(args.item_json, "r", encoding="utf-8") as fh:
                item = json.load(fh)
            update = {"$push": {args.array_field: item}, "$set": {"status": args.status}}
            if args.inc_assessed:
                update["$inc"] = {"summary_counts.total_assessed": 1}
            res = db[args.collection].update_one({"run_id": args.run_id}, update)
            print(json.dumps({"status": "ok", "action": "push_item", "matched": res.matched_count, "modified": res.modified_count}))
        elif args.cmd == "finalize-run":
            set_fields = {"status": args.status, "run_completed_at": args.completed_at}
            if args.summary_json:
                with open(args.summary_json, "r", encoding="utf-8") as fh:
                    set_fields["run_summary"] = json.load(fh)
            res = db[args.collection].update_one({"run_id": args.run_id}, {"$set": set_fields})
            print(json.dumps({"status": "ok", "action": "finalize_run", "matched": res.matched_count, "modified": res.modified_count}))
        client.close()
    except Exception as exc:
        print(json.dumps({"mongodb_enabled": False, "error": str(exc)}, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
