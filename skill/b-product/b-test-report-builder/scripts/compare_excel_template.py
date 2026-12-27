#!/usr/bin/env python3
"""Compare workbook structure, style, and validation against a reference template."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from openpyxl import load_workbook


def cell_style(cell):
    return {
        "font": [cell.font.name, cell.font.sz, cell.font.bold],
        "fill": cell.fill.fgColor.rgb,
        "align": [cell.alignment.horizontal, cell.alignment.vertical, cell.alignment.wrap_text],
        "border": [
            cell.border.left.style,
            cell.border.right.style,
            cell.border.top.style,
            cell.border.bottom.style,
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--style-rows", type=int, default=3)
    args = parser.parse_args()

    reference = load_workbook(args.reference)
    candidate = load_workbook(args.candidate)
    differences = []

    if reference.sheetnames != candidate.sheetnames:
        differences.append(
            {"type": "sheet_names", "reference": reference.sheetnames, "candidate": candidate.sheetnames}
        )

    for sheet_name in [name for name in reference.sheetnames if name in candidate.sheetnames]:
        ref_sheet = reference[sheet_name]
        cand_sheet = candidate[sheet_name]
        max_columns = max(ref_sheet.max_column, cand_sheet.max_column)

        ref_headers = [ref_sheet.cell(1, column).value for column in range(1, max_columns + 1)]
        cand_headers = [cand_sheet.cell(1, column).value for column in range(1, max_columns + 1)]
        if ref_headers != cand_headers:
            differences.append(
                {"type": "headers", "sheet": sheet_name, "reference": ref_headers, "candidate": cand_headers}
            )

        ref_merges = sorted(str(value) for value in ref_sheet.merged_cells.ranges)
        cand_merges = sorted(str(value) for value in cand_sheet.merged_cells.ranges)
        if ref_merges != cand_merges:
            differences.append(
                {"type": "merged_cells", "sheet": sheet_name, "reference": ref_merges, "candidate": cand_merges}
            )

        if ref_sheet.freeze_panes != cand_sheet.freeze_panes:
            differences.append(
                {
                    "type": "freeze_panes",
                    "sheet": sheet_name,
                    "reference": ref_sheet.freeze_panes,
                    "candidate": cand_sheet.freeze_panes,
                }
            )

        ref_widths = {
            key: round(value.width or 0, 2) for key, value in ref_sheet.column_dimensions.items()
        }
        cand_widths = {
            key: round(value.width or 0, 2) for key, value in cand_sheet.column_dimensions.items()
        }
        if ref_widths != cand_widths:
            differences.append(
                {"type": "column_widths", "sheet": sheet_name, "reference": ref_widths, "candidate": cand_widths}
            )

        ref_validations = sorted(
            (item.type, item.formula1) for item in ref_sheet.data_validations.dataValidation
        )
        cand_validations = sorted(
            (item.type, item.formula1) for item in cand_sheet.data_validations.dataValidation
        )
        if ref_validations != cand_validations:
            differences.append(
                {
                    "type": "validations",
                    "sheet": sheet_name,
                    "reference": ref_validations,
                    "candidate": cand_validations,
                }
            )

        for row in range(1, args.style_rows + 1):
            for column in range(1, max_columns + 1):
                ref_cell = ref_sheet.cell(row, column)
                cand_cell = cand_sheet.cell(row, column)
                if ref_cell.value is None and ref_cell.style_id == 0:
                    continue
                if cell_style(ref_cell) != cell_style(cand_cell):
                    differences.append(
                        {
                            "type": "cell_style",
                            "sheet": sheet_name,
                            "cell": ref_cell.coordinate,
                            "reference": cell_style(ref_cell),
                            "candidate": cell_style(cand_cell),
                        }
                    )

    result = {
        "reference": str(args.reference),
        "candidate": str(args.candidate),
        "differences": differences,
        "difference_count": len(differences),
    }
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
