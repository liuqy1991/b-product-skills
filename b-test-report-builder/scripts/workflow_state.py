#!/usr/bin/env python3
"""Maintain the Excel approval and report-generation workflow state."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


STAGES = [
    "system_mapping",
    "excel_draft",
    "excel_waiting_approval",
    "excel_approved",
    "executing",
    "result_writeback",
    "report_generating",
    "completed",
]


def now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def file_hash(path: Path | None) -> str | None:
    if path is None or not path.exists():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load(path: Path) -> dict:
    if not path.exists():
        return {
            "version": 1,
            "project": "",
            "stage": "system_mapping",
            "excel_path": None,
            "excel_sha256": None,
            "excel_standard_sha256": None,
            "excel_approved": False,
            "approved_by": None,
            "approved_at": None,
            "high_risk_authorizations": [],
            "deliverables": {},
            "created_at": now(),
            "updated_at": now(),
        }
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    state["updated_at"] = now()
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, path)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True, type=Path)
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init")
    init.add_argument("--project", required=True)

    set_excel = sub.add_parser("set-excel")
    set_excel.add_argument("--excel", required=True, type=Path)

    approve = sub.add_parser("approve-excel")
    approve.add_argument("--approved-by", required=True)
    approve.add_argument("--excel", type=Path)

    stage = sub.add_parser("set-stage")
    stage.add_argument("stage", choices=STAGES)

    risk = sub.add_parser("record-risk")
    risk.add_argument("--test-id", required=True)
    risk.add_argument("--action", required=True)
    risk.add_argument("--approved-by", required=True)
    risk.add_argument("--source", required=True)
    risk.add_argument("--data-strategy", default="专用测试数据")

    sub.add_parser("assert-word-allowed")

    deliver = sub.add_parser("record-deliverable")
    deliver.add_argument("--kind", required=True, choices=["excel", "word", "screenshots"])
    deliver.add_argument("--path", required=True, type=Path)

    args = parser.parse_args()
    state = load(args.state)

    if args.command == "init":
        state["project"] = args.project
        state["stage"] = "system_mapping"
    elif args.command == "set-excel":
        excel = args.excel.resolve()
        if not excel.exists():
            parser.error(f"Excel file not found: {excel}")
        previous_hash = state.get("excel_sha256")
        current_hash = file_hash(excel)
        state["excel_path"] = str(excel)
        state["excel_sha256"] = current_hash
        if previous_hash != current_hash:
            state["excel_approved"] = False
            state["approved_by"] = None
            state["approved_at"] = None
            state["excel_standard_sha256"] = None
        state["stage"] = "excel_waiting_approval"
    elif args.command == "approve-excel":
        excel = (args.excel or Path(state.get("excel_path") or "")).resolve()
        if not excel.exists():
            parser.error(f"Excel file not found: {excel}")
        current_hash = file_hash(excel)
        if state.get("excel_sha256") != current_hash:
            parser.error("Excel hash differs from the recorded standard. Run set-excel again before approval.")
        state["excel_path"] = str(excel)
        state["excel_approved"] = True
        state["excel_standard_sha256"] = current_hash
        state["approved_by"] = args.approved_by
        state["approved_at"] = now()
        state["stage"] = "excel_approved"
    elif args.command == "set-stage":
        state["stage"] = args.stage
    elif args.command == "record-risk":
        state.setdefault("high_risk_authorizations", []).append(
            {
                "test_id": args.test_id,
                "action": args.action,
                "approved_by": args.approved_by,
                "source": args.source,
                "data_strategy": args.data_strategy,
                "approved_at": now(),
            }
        )
    elif args.command == "assert-word-allowed":
        excel_path = Path(state.get("excel_path") or "")
        current_hash = file_hash(excel_path) if excel_path else None
        allowed = (
            state.get("excel_approved") is True
            and state.get("stage") in {"result_writeback", "report_generating"}
            and state.get("excel_standard_sha256") is not None
            and current_hash is not None
        )
        if not allowed:
            print("WORD_GENERATION_BLOCKED")
            print(json.dumps(state, ensure_ascii=False, indent=2))
            return 1
        print("WORD_GENERATION_ALLOWED")
    elif args.command == "record-deliverable":
        target = args.path.resolve()
        state.setdefault("deliverables", {})[args.kind] = {
            "path": str(target),
            "sha256": file_hash(target) if target.is_file() else None,
            "recorded_at": now(),
        }

    save(args.state, state)
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
