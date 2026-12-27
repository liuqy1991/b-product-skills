#!/usr/bin/env python3
"""Build a screenshot-backed Word test report from the final Excel."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from audit_test_report import read_cases, resolve_evidence_path
from workflow_state import file_hash, load as load_state, now, save as save_state


STATUS_COLORS = {
    "通过": RGBColor(0x00, 0x80, 0x00),
    "不通过": RGBColor(0xC0, 0x00, 0x00),
    "阻塞": RGBColor(0xBF, 0x8F, 0x00),
    "待执行": RGBColor(0x66, 0x66, 0x66),
}


def set_font(run, size=10, bold=False, color=None):
    run.font.name = "微软雅黑"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "微软雅黑")
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def set_cell(cell, text, *, bold=False, color=None, size=9, align=None):
    cell.text = ""
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    paragraph = cell.paragraphs[0]
    paragraph.alignment = align or WD_ALIGN_PARAGRAPH.LEFT
    set_font(paragraph.add_run(str(text or "")), size=size, bold=bold, color=color)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_table(document, headers, rows, widths):
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    for index, value in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.width = Inches(widths[index])
        shade(cell, "1F4E78")
        set_cell(cell, value, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), align=WD_ALIGN_PARAGRAPH.CENTER)
    for values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cells[index].width = Inches(widths[index])
            set_cell(cells[index], value)
    return table


def extract_comment(comments: str, label: str) -> str:
    match = re.search(rf"{label}[：:]\s*([^；;\n]+)", comments or "")
    return match.group(1).strip() if match else ""


def ensure_word_allowed(state_path: Path, excel_path: Path):
    state = load_state(state_path)
    if not state.get("excel_approved"):
        raise RuntimeError("Excel is not approved; Word generation is blocked.")
    if state.get("stage") not in {"result_writeback", "report_generating"}:
        raise RuntimeError("Results must be written back to Excel before Word generation.")
    if Path(state.get("excel_path") or "").resolve() != excel_path.resolve():
        raise RuntimeError("State file points to a different Excel.")
    if state.get("excel_sha256") != file_hash(excel_path):
        raise RuntimeError("Excel changed after result writeback; update workflow state first.")
    state["stage"] = "report_generating"
    state["updated_at"] = now()
    save_state(state_path, state)
    return state


def add_picture(document, path: Path, caption: str):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(path), width=Inches(6.3))
    caption_p = document.add_paragraph()
    caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(caption_p.add_run(caption), size=8.5, color=RGBColor(0x66, 0x66, 0x66))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--excel", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--state", required=True, type=Path)
    parser.add_argument("--shots", type=Path, nargs="+", default=[])
    parser.add_argument("--template", type=Path)
    parser.add_argument("--project", default="测试项目")
    parser.add_argument("--version", default="V1.0")
    parser.add_argument("--test-url", default="")
    args = parser.parse_args()

    excel_path = args.excel.resolve()
    ensure_word_allowed(args.state, excel_path)
    cases = read_cases(excel_path)
    if not cases:
        raise RuntimeError("No cases found in Excel.")

    counts = Counter([str(case.get("status") or "待执行") for case in cases])
    if args.template:
        if not args.template.exists():
            raise RuntimeError(f"Template not found: {args.template}")
        document = Document(args.template)
        document.add_page_break()
    else:
        document = Document()
    section = document.sections[0]
    section.start_type = WD_SECTION.NEW_PAGE
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(title.add_run(f"{args.project}测试报告"), size=22, bold=True)
    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(subtitle.add_run(f"{args.version}｜{now()[:10]}"), size=10, color=RGBColor(0x66, 0x66, 0x66))

    document.add_heading("测试执行汇总", level=1)
    summary = (
        f"用例总数：{len(cases)}；通过：{counts['通过']}；不通过：{counts['不通过']}；"
        f"阻塞：{counts['阻塞']}；待执行：{counts['待执行']}。"
    )
    set_font(document.add_paragraph().add_run(summary), size=10.5, bold=True)
    if args.test_url:
        set_font(document.add_paragraph().add_run(f"测试地址：{args.test_url}"), size=9.5)
    set_font(
        document.add_paragraph().add_run(f"数据依据：{excel_path.name}（SHA256 {file_hash(excel_path)[:16]}…）"),
        size=8.5,
        color=RGBColor(0x66, 0x66, 0x66),
    )

    summary_rows = [
        ["通过", counts["通过"]],
        ["不通过", counts["不通过"]],
        ["阻塞", counts["阻塞"]],
        ["待执行", counts["待执行"]],
    ]
    add_table(document, ["状态 Status", "数量"], summary_rows, [3.0, 1.2])

    grouped = OrderedDict()
    for case in cases:
        page = str(case.get("page", "") or "其他")
        grouped.setdefault(re.sub(r"[（(].*?[）)]", "", page).strip() or page, []).append(case)

    document.add_page_break()
    document.add_heading("测试过程与用例执行清单", level=1)
    for page_name, page_cases in grouped.items():
        document.add_heading(page_name, level=2)
        for case in page_cases:
            test_id = str(case.get("test_id", ""))
            document.add_heading(f"{test_id}｜{case.get('page', '')}", level=3)
            comments = str(case.get("comments", ""))
            meta = []
            for label in ("登录端", "测试角色", "数据范围", "路由"):
                value = extract_comment(comments, label)
                if value:
                    meta.append(f"{label}：{value}")
            if meta:
                set_font(document.add_paragraph().add_run("；".join(meta)), size=9)
            status = str(case.get("status") or "待执行")
            result = document.add_paragraph()
            set_font(result.add_run("实际结果："), size=10, bold=True)
            set_font(result.add_run(f"{status}｜{case.get('actual_result', '')}"), size=10, bold=True, color=STATUS_COLORS.get(status))

            process_value = str(case.get("process_evidence") or "")
            result_value = str(case.get("result_evidence") or "")
            evidence_value = str(case.get("evidence") or "")
            shown = set()
            for value, label in (
                (process_value, "操作过程"),
                (result_value, "执行结果"),
                (evidence_value, "执行截图"),
            ):
                if not value:
                    continue
                for part in re.split(r"[,，\n]", value):
                    image_path = resolve_evidence_path(part.strip(), excel_path.parent, args.shots)
                    if image_path and image_path not in shown:
                        add_picture(document, image_path, f"{test_id}｜{label}｜{image_path.name}")
                        shown.add(image_path)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    document.core_properties.title = f"{args.project}测试报告"
    document.core_properties.subject = "由最终测试 Excel 生成的执行过程与截图报告"
    document.core_properties.author = "测试组"
    document.save(args.output)
    print(json.dumps(
        {"output": str(args.output), "cases": len(cases), "counts": dict(counts)},
        ensure_ascii=False,
    ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
