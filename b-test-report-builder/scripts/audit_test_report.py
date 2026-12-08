#!/usr/bin/env python3
"""Audit case IDs, screenshots, and optional DOCX evidence for a test report."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

try:
    from PIL import Image, ImageStat
except ImportError:  # pragma: no cover - optional dependency
    Image = None
    ImageStat = None


ID_RE = re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+){2,}\b")


def norm(value: object) -> str:
    return re.sub(r"\s+", "", str(value or "")).lower()


def choose_column(headers: dict[int, str], candidates: tuple[str, ...]) -> int | None:
    normalized = {index: norm(value) for index, value in headers.items()}
    for candidate in candidates:
        key = norm(candidate)
        for index, value in normalized.items():
            if value == key:
                return index
    for candidate in candidates:
        key = norm(candidate)
        for index, value in normalized.items():
            if key in value:
                return index
    return None


def read_cases(path: Path) -> list[dict[str, object]]:
    workbook = load_workbook(path, data_only=True, read_only=True)
    sheet = workbook["验收标准"] if "验收标准" in workbook.sheetnames else workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = {index: str(value or "") for index, value in enumerate(rows[0], start=1)}
    id_col = choose_column(headers, ("用例编号", "测试编号", "编号", "id"))
    status_col = choose_column(headers, ("执行状态", "测试状态", "状态", "status"))
    result_col = choose_column(headers, ("测试结果", "实际结果", "执行结果", "结果"))
    process_evidence_col = choose_column(headers, ("操作过程证据", "过程证据"))
    result_evidence_col = choose_column(headers, ("执行结果证据", "结果证据"))
    evidence_col = choose_column(headers, ("证据文件", "证据"))
    comments_col = choose_column(headers, ("comments", "备注"))
    if id_col is None:
        raise ValueError("Cannot identify the test ID column in the workbook.")

    records: list[dict[str, object]] = []
    for row_number, row in enumerate(rows[1:], start=2):
        raw_id = str(row[id_col - 1] or "").strip()
        match = ID_RE.search(raw_id)
        test_id = match.group(0) if match else raw_id
        if not test_id:
            continue
        comments = str(row[comments_col - 1] or "").strip() if comments_col else ""

        def extract_label(label: str) -> str:
            match = re.search(rf"{label}[：:]\s*([^；;\n]+)", comments)
            return match.group(1).strip() if match else ""

        records.append(
            {
                "row": row_number,
                "test_id": test_id,
                "status": str(row[status_col - 1] or "").strip() if status_col else "",
                "actual_result": str(row[result_col - 1] or "").strip() if result_col else "",
                "process_evidence": str(row[process_evidence_col - 1] or "").strip() if process_evidence_col else "",
                "result_evidence": str(row[result_evidence_col - 1] or "").strip() if result_evidence_col else "",
                "evidence": str(row[evidence_col - 1] or "").strip() if evidence_col else "",
                "comments": comments,
            }
        )
        if not records[-1]["process_evidence"]:
            records[-1]["process_evidence"] = extract_label("操作过程证据")
        if not records[-1]["result_evidence"]:
            records[-1]["result_evidence"] = extract_label("执行结果证据")
        if not records[-1]["evidence"]:
            records[-1]["evidence"] = extract_label("执行截图")
    return records


def resolve_evidence_path(value: str, workbook_dir: Path, shot_dirs: list[Path]) -> Path | None:
    if not value:
        return None
    candidate = Path(value)
    if candidate.is_absolute():
        return candidate if candidate.exists() else None
    candidates = [workbook_dir / candidate]
    candidates.extend(shot_dir / candidate for shot_dir in shot_dirs)
    return next((path for path in candidates if path.exists()), None)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect_image(path: Path) -> dict[str, object]:
    data = {"path": str(path), "bytes": path.stat().st_size, "sha256": sha256(path)}
    if Image is None:
        return data
    with Image.open(path) as source:
        image = source.convert("L")
        data["width"], data["height"] = source.size
        if ImageStat is not None:
            histogram = image.histogram()
            total = sum(histogram)
            white_ratio = sum(histogram[246:]) / total if total else 1.0
            data["near_white_ratio"] = round(white_ratio, 5)
    return data


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--shots", required=True, type=Path, nargs="+")
    parser.add_argument("--docx", type=Path)
    parser.add_argument("--requirements", type=Path)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--require-visual-review", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    records = read_cases(args.cases)
    ids = [str(record["test_id"]) for record in records]
    duplicate_ids = sorted(test_id for test_id, count in Counter(ids).items() if count > 1)
    images = [path for shots_dir in args.shots for path in shots_dir.rglob("*")]
    images = [path for path in images if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
    by_stem: dict[str, list[Path]] = {}
    for image in images:
        by_stem.setdefault(image.stem, []).append(image)

    errors: list[str] = []
    warnings: list[str] = []
    evidence: dict[str, dict[str, object]] = {}
    hash_owners: dict[str, list[str]] = {}

    if duplicate_ids:
        errors.append(f"Duplicate test IDs: {duplicate_ids}")

    for record in records:
        test_id = str(record["test_id"])
        for field in ("process_evidence", "result_evidence", "evidence"):
            value = str(record.get(field, "") or "").strip()
            if value and resolve_evidence_path(value, args.cases.parent, args.shots) is None:
                errors.append(f"{test_id}: {field} file not found: {value}")
        matches = by_stem.get(test_id, [])
        if not matches:
            errors.append(f"{test_id}: missing screenshot with matching filename")
            continue
        preferred = next(
            (
                path
                for shots_dir in args.shots
                for path in matches
                if path.parent == shots_dir
            ),
            matches[0],
        )
        image_info = inspect_image(preferred)
        image_info["alternatives"] = [str(path) for path in matches if path != preferred]
        evidence[test_id] = image_info
        hash_owners.setdefault(str(image_info["sha256"]), []).append(test_id)
        if int(image_info.get("bytes", 0)) < 5_000:
            warnings.append(f"{test_id}: screenshot is smaller than 5KB")
        if int(image_info.get("width", 0)) < 800 or int(image_info.get("height", 0)) < 500:
            warnings.append(f"{test_id}: screenshot dimensions look too small")
        if float(image_info.get("near_white_ratio", 0.0)) > 0.985:
            warnings.append(f"{test_id}: screenshot is mostly white; verify it is not loading/blank")

    requirement_rules = {}
    if args.requirements:
        requirement_rules = json.loads(args.requirements.read_text(encoding="utf-8"))
    for test_id, rule in requirement_rules.items():
        record = next((item for item in records if item["test_id"] == test_id), None)
        if record is None:
            warnings.append(f"Evidence requirement references unknown test ID: {test_id}")
            continue
        if rule.get("requires_process") or rule.get("requires_dialog"):
            if not record.get("process_evidence"):
                errors.append(f"{test_id}: required operation/dialog evidence is missing")
        if rule.get("requires_result"):
            if not record.get("result_evidence"):
                errors.append(f"{test_id}: required execution result evidence is missing")

    if args.require_visual_review:
        review_data = json.loads(args.review.read_text(encoding="utf-8")) if args.review else {}
        reviewed = review_data.get("reviewed", review_data)
        for record in records:
            test_id = str(record["test_id"])
            item = reviewed.get(test_id, {})
            passed = item.get("visual_reviewed") if isinstance(item, dict) else item
            if passed is not True:
                errors.append(f"{test_id}: screenshot visual review is not recorded")

    for digest, owners in hash_owners.items():
        if len(owners) > 1:
            warnings.append(f"Identical screenshot used by multiple cases: {owners}")

    docx_result: dict[str, object] = {}
    if args.docx and args.docx.exists():
        try:
            with zipfile.ZipFile(args.docx) as archive:
                bad = archive.testzip()
                if bad:
                    errors.append(f"DOCX ZIP member failed CRC: {bad}")
                media = {
                    hashlib.sha256(archive.read(name)).hexdigest(): name
                    for name in archive.namelist()
                    if name.startswith("word/media/")
                }
            missing_embedded = [
                test_id
                for test_id, info in evidence.items()
                if str(info["sha256"]) not in media
            ]
            docx_result = {
                "path": str(args.docx),
                "media_count": len(media),
                "missing_embedded_evidence": missing_embedded,
            }
            if missing_embedded:
                warnings.append(
                    "DOCX may have re-encoded these screenshots; visually verify them: "
                    f"{missing_embedded}"
                )
        except Exception as exc:
            errors.append(f"DOCX inspection failed: {exc}")

    result = {
        "cases_file": str(args.cases),
        "shots_dir": [str(path) for path in args.shots],
        "case_count": len(records),
        "screenshot_count": len(images),
        "duplicate_ids": duplicate_ids,
        "errors": errors,
        "warnings": warnings,
        "evidence": evidence,
        "docx": docx_result,
    }
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
