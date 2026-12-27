#!/usr/bin/env python3
"""Write execution results and evidence indexes back into the approved Excel."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

from workflow_state import file_hash, load as load_state, now, save as save_state


VALID_STATUS = {"待执行", "通过", "不通过", "阻塞"}


def norm(value: object) -> str:
    return "".join(str(value or "").split()).lower()


def find_column(headers: dict[int, str], names: tuple[str, ...]) -> int:
    for name in names:
        key = norm(name)
        for index, value in headers.items():
            if norm(value) == key:
                return index
    for name in names:
        key = norm(name)
        for index, value in headers.items():
            if key in norm(value):
                return index
    raise ValueError(f"Cannot find column among: {names}")


def merge_comment(existing: str, updates: dict[str, str]) -> str:
    text = existing or ""
    for label, value in updates.items():
        if not value:
            continue
        import re

        text = re.sub(rf"{label}[：:]\s*[^；;\n]*", "", text)
        text = text.strip("；; ")
        if text:
            text += "；"
        text += f"{label}：{value}"
    return text


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--excel", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--state", type=Path)
    parser.add_argument("--backup-dir", type=Path)
    args = parser.parse_args()

    excel_path = args.excel.resolve()
    if not excel_path.exists():
        parser.error(f"Excel file not found: {excel_path}")

    if args.state and args.state.exists():
        state = load_state(args.state)
        if not state.get("excel_approved"):
            parser.error("Excel has not been approved. Word/report workflow must stop.")
        if Path(state.get("excel_path") or "").resolve() != excel_path:
            parser.error("Excel path does not match workflow state.")

    payload = json.loads(args.results.read_text(encoding="utf-8"))
    results = payload.get("results", payload) if isinstance(payload, dict) else payload
    if not isinstance(results, list):
        parser.error("Results JSON must be a list or contain a results list.")

    backup_dir = args.backup_dir or excel_path.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"{excel_path.stem}_before_writeback_{stamp}{excel_path.suffix}"
    shutil.copy2(excel_path, backup_path)

    workbook = load_workbook(excel_path)
    sheet = workbook["验收标准"] if "验收标准" in workbook.sheetnames else workbook.active
    headers = {column: sheet.cell(1, column).value for column in range(1, sheet.max_column + 1)}
    id_col = find_column(headers, ("测试用例ID", "用例编号", "测试编号", "id"))
    status_col = find_column(headers, ("状态Status", "执行状态", "状态"))
    result_col = find_column(headers, ("测试结果TestResults", "测试结果", "实际结果"))
    comments_col = find_column(headers, ("备注Comments", "Comments", "备注"))
    time_col = find_column(headers, ("UAT测试时间",))
    owner_col = find_column(headers, ("UAT测试人员",))
    role_col = find_column(headers, ("UAT测试角色",))
    signoff_col = find_column(headers, ("签核Sign-off", "Sign-off"))

    row_by_id = {
        str(sheet.cell(row, id_col).value or "").strip(): row
        for row in range(2, sheet.max_row + 1)
        if str(sheet.cell(row, id_col).value or "").strip()
    }

    errors = []
    updated = 0
    for item in results:
        test_id = str(item.get("test_id", "")).strip()
        status = str(item.get("status", "")).strip()
        if not test_id or test_id not in row_by_id:
            errors.append(f"Unknown test_id: {test_id}")
            continue
        if status not in VALID_STATUS:
            errors.append(f"{test_id}: invalid status {status!r}")
            continue
        row = row_by_id[test_id]
        sheet.cell(row, status_col).value = status
        sheet.cell(row, result_col).value = item.get("actual_result", item.get("test_result", ""))
        if item.get("test_time"):
            sheet.cell(row, time_col).value = item["test_time"]
        if item.get("test_owner"):
            sheet.cell(row, owner_col).value = item["test_owner"]
        if item.get("test_role"):
            sheet.cell(row, role_col).value = item["test_role"]
        if item.get("signoff"):
            sheet.cell(row, signoff_col).value = item["signoff"]
        comment = sheet.cell(row, comments_col).value or ""
        sheet.cell(row, comments_col).value = merge_comment(
            str(comment),
            {
                "操作过程证据": str(item.get("process_evidence", "")),
                "执行结果证据": str(item.get("result_evidence", "")),
                "执行截图": str(item.get("evidence", "")),
            },
        )
        updated += 1

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        parser.error("Writeback aborted because one or more results were invalid.")

    workbook.save(excel_path)

    if args.state:
        state = load_state(args.state)
        state["excel_sha256"] = file_hash(excel_path)
        state["stage"] = "result_writeback"
        state["updated_at"] = now()
        save_state(args.state, state)

    print(json.dumps({"updated": updated, "backup": str(backup_path), "excel": str(excel_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
