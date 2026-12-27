#!/usr/bin/env python3
"""Validate that the Word report reflects the final Excel."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from docx import Document

from audit_test_report import read_cases


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--excel", required=True, type=Path)
    parser.add_argument("--docx", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    cases = read_cases(args.excel)
    counts = Counter(str(case.get("status") or "待执行") for case in cases)
    document = Document(args.docx)
    paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs]
    all_text = "\n".join(paragraphs)
    all_text += "\n" + "\n".join(
        cell.text for table in document.tables for row in table.rows for cell in row.cells
    )

    errors = []
    warnings = []
    if len(document.inline_shapes) == 0:
        warnings.append("DOCX contains no inline images.")

    for case in cases:
        test_id = str(case.get("test_id", ""))
        matches = [index for index, text in enumerate(paragraphs) if test_id in text]
        if not matches:
            errors.append(f"{test_id}: case heading not found in DOCX")
            continue
        start = matches[0]
        section = "\n".join(paragraphs[start : start + 12])
        status = str(case.get("status") or "待执行")
        actual = str(case.get("actual_result") or "").strip()
        if status not in section:
            errors.append(f"{test_id}: status {status!r} not found near case heading")
        if actual and actual not in section:
            errors.append(f"{test_id}: actual result text not found near case heading")

    expected_summary = (
        f"用例总数：{len(cases)}；通过：{counts['通过']}；不通过：{counts['不通过']}；"
        f"阻塞：{counts['阻塞']}；待执行：{counts['待执行']}。"
    )
    if expected_summary not in all_text:
        errors.append("Summary counts in DOCX do not match final Excel")

    result = {
        "excel": str(args.excel),
        "docx": str(args.docx),
        "case_count": len(cases),
        "status_counts": dict(counts),
        "inline_images": len(document.inline_shapes),
        "errors": errors,
        "warnings": warnings,
    }
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
