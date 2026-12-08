#!/usr/bin/env python3
"""Create a page-level B-end test case workbook matching the reference layout."""

from __future__ import annotations

import argparse
import json
import re
from collections import OrderedDict
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation


CASE_HEADERS = [
    "序号\nNo.",
    "测试用例 ID\nTest Case ID",
    "页面\nPage",
    "功能点\nFeature points",
    "预期结果\nExpected result",
    "推荐用户\nRecommended users",
    "UAT测试时间\nUAT Test Time Date",
    "UAT测试人员\nTest Owner",
    "UAT 测试角色\nUAT Test Role",
    "状态\nStatus",
    "签核截止日期\nSign-off Due Date",
    "签核\nSign-off",
    "备注\nComments",
    "测试结果\nTest Results",
]

MODULE_FILLS = ["EAF2F8", "FFF2CC", "E2F0D9", "EDF3EC", "D9EAF7", "FCE4D6"]
THIN = Side(style="thin", color="D9E2F3")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
LABEL_FILL = PatternFill("solid", fgColor="DDEBF7")
FONT = "微软雅黑"
STATUS_VALUES = ["待执行", "通过", "不通过", "阻塞"]


def extract_route(page: str) -> str:
    match = re.search(r"[（(]([^（）()]*(?:/[^（）()]*)?)[）)]", page)
    return match.group(1).strip() if match else ""


def style_header_row(sheet, row: int, *, start_col=1, end_col=None, height=None):
    end_col = end_col or sheet.max_column
    for column in range(start_col, end_col + 1):
        cell = sheet.cell(row, column)
        cell.fill = HEADER_FILL
        cell.font = Font(name=FONT, size=9, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    if height:
        sheet.row_dimensions[row].height = height


def set_merged_title(sheet, row: int, title: str, last_column: int, size: int):
    sheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=last_column)
    cell = sheet.cell(row, 1, title)
    cell.font = Font(name=FONT, size=size, bold=True, color="1F4E78")
    sheet.row_dimensions[row].height = 24


def add_status_validations(sheet, last_row: int):
    status = DataValidation(type="list", formula1='"待执行,通过,不通过,阻塞"', allow_blank=True)
    results = DataValidation(type="list", formula1='"待执行,通过,不通过,阻塞"', allow_blank=True)
    signoff = DataValidation(type="list", formula1='"未签核,已签核"', allow_blank=True)
    sheet.add_data_validation(status)
    sheet.add_data_validation(results)
    sheet.add_data_validation(signoff)
    status.add(f"J2:J{max(last_row, 2)}")
    results.add(f"N2:N{max(last_row, 2)}")
    signoff.add(f"L2:L{max(last_row, 2)}")

    green = PatternFill("solid", fgColor="C6EFCE")
    red = PatternFill("solid", fgColor="FFC7CE")
    sheet.conditional_formatting.add(f"J2:J{last_row}", CellIsRule(operator="equal", formula=['"通过"'], fill=green))
    sheet.conditional_formatting.add(f"J2:J{last_row}", CellIsRule(operator="equal", formula=['"不通过"'], fill=red))
    sheet.conditional_formatting.add(f"N2:N{last_row}", CellIsRule(operator="equal", formula=['"通过"'], fill=green))
    sheet.conditional_formatting.add(f"N2:N{last_row}", CellIsRule(operator="equal", formula=['"不通过"'], fill=red))


def build_comments(case: dict, baseline: str) -> str:
    priority_text = str(case.get("priority", "中")).strip()
    if priority_text not in {"高", "中", "低"}:
        priority_text = "中"
    priority_marker = {"高": "🔴", "中": "🟡", "低": "🟢"}[priority_text]
    parts = [
        f"优先级：{priority_text}（{priority_marker}）",
        f"路由：{case.get('route') or extract_route(str(case.get('page', ''))) or '全局'}",
        f"依据：{baseline}",
    ]
    if case.get("portal"):
        parts.append(f"登录端：{case['portal']}")
    if case.get("role"):
        parts.append(f"测试角色：{case['role']}")
    if case.get("data_scope"):
        parts.append(f"数据范围：{case['data_scope']}")
    if case.get("process_evidence"):
        parts.append(f"操作过程证据：{case['process_evidence']}")
    if case.get("result_evidence"):
        parts.append(f"执行结果证据：{case['result_evidence']}")
    if case.get("evidence"):
        parts.append(f"执行截图：{case['evidence']}")
    if case.get("comments"):
        parts.append(str(case["comments"]))
    return "；".join(parts)


def create_main_sheet(workbook, cases, baseline):
    sheet = workbook.active
    sheet.title = "验收标准"
    sheet.append(CASE_HEADERS)
    style_header_row(sheet, 1, height=48)
    sheet.freeze_panes = "A2"

    current_module = None
    fill_index = -1
    for index, case in enumerate(cases, start=1):
        module = str(case.get("module", ""))
        if module != current_module:
            current_module = module
            fill_index += 1
        fill = PatternFill("solid", fgColor=MODULE_FILLS[fill_index % len(MODULE_FILLS)])
        values = [
            index,
            case.get("test_id", ""),
            case.get("page", ""),
            case.get("feature", ""),
            case.get("expected", ""),
            case.get("recommended_users", ""),
            case.get("uat_time", ""),
            case.get("test_owner", ""),
            case.get("test_role", "业务UAT"),
            case.get("status", "待执行"),
            case.get("signoff_due_date", ""),
            case.get("signoff", "未签核"),
            build_comments(case, baseline),
            case.get("actual_result", ""),
        ]
        sheet.append(values)
        row = sheet.max_row
        sheet.row_dimensions[row].height = 46.5
        for column in range(1, len(CASE_HEADERS) + 1):
            cell = sheet.cell(row, column)
            cell.font = Font(name=FONT, size=10, color="000000")
            cell.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if column in {1, 2, 10, 12} else None)
            cell.border = BORDER
            if column <= 4:
                cell.fill = fill
        sheet.cell(row, 4).font = Font(name=FONT, size=10, bold=True, color="9C0006")

    last_row = max(sheet.max_row, 2)
    sheet.auto_filter.ref = f"A1:N{last_row}"
    add_status_validations(sheet, last_row)
    widths = {
        "A": 7,
        "B": 18,
        "C": 24,
        "D": 34,
        "E": 83,
        "F": 28,
        "G": 16,
        "H": 14,
        "I": 18,
        "J": 12,
        "K": 18,
        "L": 12,
        "M": 35,
        "N": 14,
    }
    for column, width in widths.items():
        sheet.column_dimensions[column].width = width
    sheet.print_title_rows = "1:1"
    sheet.sheet_view.showGridLines = False
    return sheet


def create_summary_sheet(workbook, cases, case_sheet_max_row, test_date, test_url):
    sheet = workbook.create_sheet("执行汇总")
    set_merged_title(sheet, 1, "模块测试执行汇总", 3, 16)
    sheet.append([])
    sheet.append(["统计项", "数量", "说明"])
    style_header_row(sheet, 3)
    last_row = max(case_sheet_max_row, 2)
    rows = [
        ["用例总数", f"=COUNTA(验收标准!B2:B{last_row})", "验收标准全部用例"],
        ["通过", f'=COUNTIF(验收标准!J2:J{last_row},"通过")', "实际执行并满足预期"],
        ["不通过", f'=COUNTIF(验收标准!J2:J{last_row},"不通过")', "实际执行未满足预期"],
        ["阻塞", f'=COUNTIF(验收标准!J2:J{last_row},"阻塞")', "缺少账号、数据、授权或执行条件"],
        ["待执行", f'=COUNTIF(验收标准!J2:J{last_row},"待执行")', "尚待执行"],
        ["执行日期", test_date, "测试环境实际执行"],
        ["测试环境", test_url, "测试地址"],
    ]
    for row in rows:
        sheet.append(row)
    for row in sheet.iter_rows(min_row=4, max_row=sheet.max_row, min_col=1, max_col=3):
        for cell in row:
            cell.font = Font(name=FONT, size=10)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = Border(bottom=THIN)

    start = sheet.max_row + 2
    set_merged_title(sheet, start, "未通过/阻塞/待执行明细", 3, 12)
    header_row = start + 1
    sheet.cell(header_row, 1, "用例ID")
    sheet.cell(header_row, 2, "状态")
    sheet.cell(header_row, 3, "实际结果")
    style_header_row(sheet, header_row)
    for case in cases:
        if case.get("status", "待执行") != "通过":
            sheet.append([case.get("test_id", ""), case.get("status", "待执行"), case.get("actual_result", "")])
            row = sheet.max_row
            sheet.row_dimensions[row].height = 32
            for cell in sheet[row]:
                cell.font = Font(name=FONT, size=10)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = BORDER

    for column, width in {"A": 24, "B": 18, "C": 90}.items():
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A4"
    sheet.sheet_view.showGridLines = False


def page_identity(page: str) -> str:
    return re.sub(r"[（(].*?[）)]", "", page).strip() or page


def validate_scope(cases, pages, portals=None):
    if not pages and not portals:
        return
    scope_names = {page_identity(str(item.get("page", ""))) for item in pages}
    scope_routes = {str(item.get("route", "")).strip() for item in pages if item.get("route")}
    portal_names = {str(item.get("name", "")).strip() for item in (portals or []) if item.get("name")}
    unknown = []
    for case in cases:
        name = page_identity(str(case.get("page", "")))
        route = str(case.get("route", "") or extract_route(str(case.get("page", "")))).strip()
        if name not in scope_names and (not route or route not in scope_routes):
            unknown.append(f"{case.get('test_id', '')}: {case.get('page', '')}")
        portal = str(case.get("portal", "")).strip()
        if portal and portal_names and portal not in portal_names:
            unknown.append(f"{case.get('test_id', '')}: unknown portal {portal}")
    if unknown:
        raise ValueError("Cases reference pages outside scope-json: " + "; ".join(unknown))


def create_scope_sheet(
    workbook,
    cases,
    baseline,
    test_url,
    scope_pages=None,
    excluded_pages=None,
    portals=None,
):
    sheet = workbook.create_sheet("页面范围")
    set_merged_title(sheet, 1, "页面范围与文档口径", 3, 16)
    metadata = [
        ("业务基线", baseline),
        ("测试环境", test_url),
        ("页面结构", "以实际程序的侧边栏、顶部页签、路由、按钮、弹窗和状态为准"),
        ("操作依据", "PRD、操作手册、实际程序、会议记录及逐操作截图（原型仅作参考）"),
        ("文档颗粒度", "按页面和核心业务功能验收，不展开技术实现细节"),
    ]
    row = 3
    for label, value in metadata:
        sheet.cell(row, 1, label)
        sheet.cell(row, 1).font = Font(name=FONT, size=10, bold=True, color="1F4E78")
        sheet.cell(row, 1).fill = LABEL_FILL
        sheet.cell(row, 1).alignment = Alignment(vertical="top", wrap_text=True)
        sheet.merge_cells(start_row=row, start_column=2, end_row=row, end_column=3)
        sheet.cell(row, 2, value).font = Font(name=FONT, size=10)
        sheet.cell(row, 2).alignment = Alignment(vertical="top", wrap_text=True)
        sheet.row_dimensions[row].height = 30
        row += 1

    row += 1
    if portals:
        set_merged_title(sheet, row, "登录端与系统入口", 3, 12)
        row += 1
        for portal in portals:
            sheet.cell(row, 1, portal.get("name", ""))
            sheet.cell(row, 2, portal.get("url", ""))
            login_method = portal.get("login_method", "")
            roles = "、".join(portal.get("roles", []))
            detail = "；".join(part for part in [login_method, f"角色：{roles}" if roles else ""] if part)
            sheet.cell(row, 3, detail)
            for cell in sheet[row]:
                cell.font = Font(name=FONT, size=10)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
            sheet.row_dimensions[row].height = 30
            row += 1
        row += 1

    set_merged_title(sheet, row, "本版页面", 3, 12)
    row += 1
    pages: OrderedDict[str, dict] = OrderedDict()
    if scope_pages:
        for item in scope_pages:
            page_name = page_identity(str(item.get("page", "")))
            pages[page_name] = {
                "route": str(item.get("route", "")),
                "features": list(item.get("features", [])),
            }
    else:
        for case in cases:
            page = str(case.get("page", ""))
            route = str(case.get("route", "") or extract_route(page))
            page_name = page_identity(page)
            entry = pages.setdefault(page_name, {"route": route, "features": []})
            feature = str(case.get("feature", "")).strip()
            if feature and feature not in entry["features"]:
                entry["features"].append(feature)
    for page_name, info in pages.items():
        sheet.cell(row, 1, page_name).font = Font(name=FONT, size=10)
        sheet.cell(row, 2, info["route"]).font = Font(name=FONT, size=10)
        sheet.cell(row, 3, "、".join(info["features"])).font = Font(name=FONT, size=10)
        for cell in sheet[row]:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        sheet.row_dimensions[row].height = 30
        row += 1

    row += 1
    set_merged_title(sheet, row, "未纳入本版", 3, 12)
    row += 1
    if excluded_pages:
        for item in excluded_pages:
            sheet.cell(row, 1, item.get("page", ""))
            sheet.cell(row, 2, item.get("entry", ""))
            sheet.cell(row, 3, item.get("reason", ""))
            for cell in sheet[row]:
                cell.font = Font(name=FONT, size=10)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
            row += 1
    else:
        sheet.cell(row, 1, "待补充")
        sheet.cell(row, 2, "由项目确认")
        sheet.cell(row, 3, "未出现在实际程序、PRD或本期验收范围的功能在此记录")
        for cell in sheet[row]:
            cell.font = Font(name=FONT, size=10)
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    for column, width in {"A": 22, "B": 30, "C": 80}.items():
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A3"
    sheet.sheet_view.showGridLines = False


def create_instruction_sheet(workbook, project, version, test_date, cases):
    sheet = workbook.create_sheet("填写说明")
    page_count = len({str(case.get("page", "")) for case in cases})
    module_count = len({str(case.get("module", "")) for case in cases if case.get("module")})
    sheet.merge_cells("A1:B1")
    sheet["A1"] = f"{project}｜模块测试（验收标准与执行结果）"
    sheet["A1"].font = Font(name=FONT, size=17, bold=True, color="1F4E78")
    sheet.merge_cells("A2:B2")
    sheet["A2"] = f"{version}｜{test_date}｜页面级 UAT"
    sheet["A2"].font = Font(name=FONT, size=10, color="666666")
    rows = [
        ("用例数量", f"共 {len(cases)} 条，覆盖 {module_count} 个业务模块、{page_count} 个页面/入口。"),
        ("执行方式", "按测试用例 ID 顺序执行，也可按页面筛选执行；每条用例至少记录 Status 和测试结果。"),
        ("状态取值", "待执行、通过、不通过、阻塞。失败项必须在 Comments 中记录实际结果、环境和复现步骤。"),
        ("测试角色", "按项目实际角色填写；建议覆盖管理员、业务用户、审批人和关键外部角色。"),
        ("登录端与角色", "多登录端系统必须为每条用例确认入口端、角色、操作权限和数据范围。"),
        ("数据准备", "至少准备正常、边界、异常、权限和审批状态测试数据。"),
        ("通过标准", "高优先级用例全部通过；中低优先级未通过项有明确责任人和计划；无阻断级业务问题。"),
        ("证据要求", "有弹窗的操作同时记录弹窗/确认截图与执行结果截图；路径可写入 Comments 或测试结果。"),
        ("高风险操作", "删除、批量删除、清空、权限变更、覆盖导入等操作先询问用户，优先使用专用测试数据。"),
        ("文档定位", "本表用于页面级业务 UAT，不展开数据库字段、后台任务和内部实现细节。"),
        ("结构要求", "页面和功能点必须与实际程序导航或已确认 PRD 的页面—功能结构一致。"),
        ("Excel 确认状态", "待用户确认。用户明确确认该 Excel 后，才可执行正式测试和生成 Word 报告。"),
        ("结果反写", "测试完成后先更新 Status、测试结果和备注中的证据索引，再从最终 Excel 生成 Word。"),
    ]
    for row, (label, value) in enumerate(rows, start=4):
        sheet.cell(row, 1, label)
        sheet.cell(row, 2, value)
        sheet.cell(row, 1).font = Font(name=FONT, size=10, bold=True, color="1F4E78")
        sheet.cell(row, 1).fill = LABEL_FILL
        sheet.cell(row, 1).alignment = Alignment(vertical="top", wrap_text=True)
        sheet.cell(row, 2).font = Font(name=FONT, size=10)
        sheet.cell(row, 2).alignment = Alignment(vertical="top", wrap_text=True)
        sheet.cell(row, 1).border = BORDER
        sheet.cell(row, 2).border = BORDER
        sheet.row_dimensions[row].height = 38
    sheet.column_dimensions["A"].width = 21
    sheet.column_dimensions["B"].width = 95
    sheet.freeze_panes = "A3"
    sheet.sheet_view.showGridLines = False


def create_change_sheet(workbook, version, test_date, baseline):
    sheet = workbook.create_sheet("变更记录")
    sheet.append(["文档版本", "日期", "依据", "变更内容"])
    sheet.append([version, test_date, baseline, "初版：按页面—核心功能点结构建立测试用例与执行记录。"])
    style_header_row(sheet, 1)
    for cell in sheet[2]:
        cell.font = Font(name=FONT, size=10)
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        cell.border = BORDER
    sheet.row_dimensions[2].height = 33
    sheet.column_dimensions["A"].width = 14
    sheet.column_dimensions["B"].width = 14
    sheet.column_dimensions["C"].width = 50
    sheet.column_dimensions["D"].width = 92
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:D{sheet.max_row}"
    sheet.sheet_view.showGridLines = False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--project", required=True)
    parser.add_argument("--version", default="V1.0")
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--baseline", default="PRD/功能清单/实际程序")
    parser.add_argument("--test-url", default="")
    parser.add_argument("--cases-json", type=Path)
    parser.add_argument("--scope-json", type=Path)
    args = parser.parse_args()

    cases = []
    if args.cases_json:
        payload = json.loads(args.cases_json.read_text(encoding="utf-8"))
        cases = payload.get("cases", payload) if isinstance(payload, dict) else payload
    scope_payload = {}
    if args.scope_json:
        scope_payload = json.loads(args.scope_json.read_text(encoding="utf-8"))
    scope_pages = scope_payload.get("pages", [])
    scope_portals = scope_payload.get("portals", [])
    excluded_pages = scope_payload.get("excluded", [])
    validate_scope(cases, scope_pages, scope_portals)

    workbook = Workbook()
    case_sheet = create_main_sheet(workbook, cases, args.baseline)
    create_summary_sheet(workbook, cases, case_sheet.max_row, args.date, args.test_url)
    create_scope_sheet(
        workbook,
        cases,
        args.baseline,
        args.test_url,
        scope_pages,
        excluded_pages,
        scope_portals,
    )
    create_instruction_sheet(workbook, args.project, args.version, args.date, cases)
    create_change_sheet(workbook, args.version, args.date, args.baseline)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(args.output)
    print(args.output)


if __name__ == "__main__":
    main()
