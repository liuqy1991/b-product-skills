#!/usr/bin/env python3
"""Validate page/function scope coverage for the test workbook."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook


def clean_page(value: str) -> str:
    return re.sub(r"[（(].*?[）)]", "", value or "").strip()


def read_excel_cases(path: Path):
    workbook = load_workbook(path, data_only=True, read_only=True)
    sheet = workbook["验收标准"] if "验收标准" in workbook.sheetnames else workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    headers = [str(value or "") for value in rows[0]]
    id_index = next((index for index, value in enumerate(headers) if "id" in value.lower() or "用例编号" in value), 1)
    page_index = next((index for index, value in enumerate(headers) if "页面" in value.lower() or "page" in value.lower()), 2)
    feature_index = next((index for index, value in enumerate(headers) if "功能点" in value or "feature" in value.lower()), 3)
    return [
        {
            "test_id": str(row[id_index] or "").strip(),
            "page": str(row[page_index] or "").strip(),
            "feature": str(row[feature_index] or "").strip(),
        }
        for row in rows[1:]
        if row and any(row)
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", required=True, type=Path)
    parser.add_argument("--excel", type=Path)
    parser.add_argument("--cases-json", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    scope = json.loads(args.scope.read_text(encoding="utf-8"))
    pages = scope.get("pages", [])
    portals = scope.get("portals", [])
    if args.excel:
        cases = read_excel_cases(args.excel)
    elif args.cases_json:
        payload = json.loads(args.cases_json.read_text(encoding="utf-8"))
        cases = payload.get("cases", payload) if isinstance(payload, dict) else payload
    else:
        parser.error("Provide --excel or --cases-json")

    errors = []
    warnings = []
    page_names = [str(page.get("page", "")).strip() for page in pages]
    routes = [str(page.get("route", "")).strip() for page in pages if page.get("route")]
    for name, count in Counter(page_names).items():
        if count > 1:
            errors.append(f"Duplicate page name: {name}")
    for route, count in Counter(routes).items():
        if count > 1:
            errors.append(f"Duplicate route: {route}")

    portal_names = {str(portal.get("name", "")).strip() for portal in portals}
    page_by_name = {clean_page(name): page for name, page in zip(page_names, pages)}
    page_by_route = {str(page.get("route", "")).strip(): page for page in pages if page.get("route")}
    used_pages = Counter()
    used_features = Counter()

    for case in cases:
        test_id = str(case.get("test_id", "")).strip()
        page_name = clean_page(str(case.get("page", "")))
        route_match = re.search(r"[（(]([^（）()]*(?:/[^（）()]*)?)[）)]", str(case.get("page", "")))
        route = str(case.get("route", "") or (route_match.group(1) if route_match else "")).strip()
        page = page_by_name.get(page_name) or page_by_route.get(route)
        if page is None:
            errors.append(f"{test_id}: page outside scope: {case.get('page')}")
            continue
        used_pages[clean_page(str(page.get("page", "")))] += 1
        feature = str(case.get("feature", "")).strip()
        allowed_features = [str(value).strip() for value in page.get("features", [])]
        if feature and not any(feature == allowed or feature in allowed or allowed in feature for allowed in allowed_features):
            errors.append(f"{test_id}: feature not declared in page scope: {feature}")
        else:
            used_features[(clean_page(str(page.get("page", ""))), feature)] += 1
        portal = str(case.get("portal", "")).strip()
        if portal and portal_names and portal not in portal_names:
            errors.append(f"{test_id}: unknown login portal: {portal}")

    for page in pages:
        name = str(page.get("page", "")).strip()
        if used_pages[clean_page(name)] == 0:
            warnings.append(f"Page has no test case: {name}")
        for feature in page.get("features", []):
            if used_features[(clean_page(name), str(feature).strip())] == 0:
                warnings.append(f"Feature has no exact test case: {name} / {feature}")

    result = {
        "scope": str(args.scope),
        "case_count": len(cases),
        "page_count": len(pages),
        "portal_count": len(portals),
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
