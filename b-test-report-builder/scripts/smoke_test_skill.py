#!/usr/bin/env python3
"""Run deterministic end-to-end checks for the draft skill."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document


SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
FIXTURES = SKILL / "evals" / "fixtures"


def run(*args):
    result = subprocess.run(
        [sys.executable, *map(str, args)],
        cwd=SCRIPTS,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
        raise RuntimeError(f"Command failed: {args}")
    return result.stdout


def expect_failure(*args):
    result = subprocess.run(
        [sys.executable, *map(str, args)],
        cwd=SCRIPTS,
        text=True,
        capture_output=True,
    )
    if result.returncode == 0:
        raise AssertionError(f"Command unexpectedly succeeded: {args}")
    return result.stdout + result.stderr


def make_image(path: Path, label: str):
    image = Image.new("RGB", (1200, 700), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((30, 30, 1170, 670), outline="#1F4E78", width=4)
    draw.text((80, 280), label, fill="#1F4E78", font=ImageFont.load_default(size=40))
    image.save(path)


def main():
    with tempfile.TemporaryDirectory(prefix="test-report-skill-") as temp_name:
        temp = Path(temp_name)
        shots = temp / "shots"
        shots.mkdir()
        excel = temp / "test-cases.xlsx"
        state = temp / "workflow-state.json"
        report = temp / "test-report.docx"
        template = temp / "report-shell.docx"
        consistency = temp / "consistency.json"
        audit = temp / "audit.json"
        scope_check = temp / "scope-check.json"

        run(
            SCRIPTS / "create_test_case_workbook.py",
            "--output",
            excel,
            "--project",
            "多端系统样例",
            "--version",
            "V0.1",
            "--date",
            "2026-12-01",
            "--baseline",
            "PRD V1.0 / 实际程序",
            "--test-url",
            "https://example.test/app",
            "--scope-json",
            FIXTURES / "page-level-scope.json",
            "--cases-json",
            FIXTURES / "page-level-cases.json",
        )
        run(SCRIPTS / "workflow_state.py", "--state", state, "init", "--project", "多端系统样例")
        run(SCRIPTS / "workflow_state.py", "--state", state, "set-excel", "--excel", excel)
        blocked = expect_failure(
            SCRIPTS / "workflow_state.py",
            "--state",
            state,
            "assert-word-allowed",
        )
        assert "WORD_GENERATION_BLOCKED" in blocked
        run(
            SCRIPTS / "workflow_state.py",
            "--state",
            state,
            "approve-excel",
            "--approved-by",
            "测试负责人",
        )
        run(
            SCRIPTS / "workflow_state.py",
            "--state",
            state,
            "record-risk",
            "--test-id",
            "DEMO_04_02_01",
            "--action",
            "删除专用测试数据",
            "--approved-by",
            "测试负责人",
            "--source",
            "用户同意仅在新建测试数据上执行删除",
        )

        make_image(shots / "DEMO_01_01_01.png", "Login result")
        make_image(shots / "DEMO_04_02_01.png", "Packaging result")
        make_image(shots / "DEMO_04_02_01_dialog.png", "Delete confirmation")
        make_image(shots / "DEMO_04_02_01_result.png", "Deleted successfully")
        make_image(shots / "DEMO_04_03_01.png", "Import blocked")
        make_image(shots / "DEMO_04_03_01_dialog.png", "Import dialog")

        shell = Document()
        shell.add_paragraph("测试报告模板封面")
        shell.save(template)

        run(
            SCRIPTS / "writeback_test_results.py",
            "--excel",
            excel,
            "--results",
            FIXTURES / "sample-results.json",
            "--state",
            state,
        )
        run(SCRIPTS / "workflow_state.py", "--state", state, "assert-word-allowed")
        run(
            SCRIPTS / "build_report_from_excel.py",
            "--excel",
            excel,
            "--state",
            state,
            "--shots",
            shots,
            "--template",
            template,
            "--output",
            report,
            "--project",
            "多端系统样例",
            "--test-url",
            "https://example.test/app",
        )
        run(
            SCRIPTS / "validate_excel_docx_consistency.py",
            "--excel",
            excel,
            "--docx",
            report,
            "--output",
            consistency,
        )
        run(
            SCRIPTS / "audit_test_report.py",
            "--cases",
            excel,
            "--shots",
            shots,
            "--docx",
            report,
            "--requirements",
            FIXTURES / "evidence-requirements.json",
            "--review",
            FIXTURES / "evidence-review.json",
            "--require-visual-review",
            "--output",
            audit,
        )
        run(
            SCRIPTS / "validate_page_scope.py",
            "--scope",
            FIXTURES / "page-level-scope.json",
            "--cases-json",
            FIXTURES / "page-level-cases.json",
            "--output",
            scope_check,
        )
        contact_dir = temp / "contact"
        run(
            SCRIPTS / "create_evidence_contact_sheet.py",
            "--cases",
            excel,
            "--shots",
            shots,
            "--output-dir",
            contact_dir,
        )
        run(
            SCRIPTS / "compare_excel_template.py",
            "--reference",
            SKILL / "assets" / "test-case-workbook-template.xlsx",
            "--candidate",
            SKILL / "assets" / "test-case-workbook-template.xlsx",
            "--output",
            temp / "template-diff.json",
        )

        consistency_data = json.loads(consistency.read_text(encoding="utf-8"))
        audit_data = json.loads(audit.read_text(encoding="utf-8"))
        scope_data = json.loads(scope_check.read_text(encoding="utf-8"))
        assert not consistency_data["errors"]
        assert not audit_data["errors"]
        assert not scope_data["errors"]
        assert report.exists() and report.stat().st_size > 0
        template_diff = json.loads((temp / "template-diff.json").read_text(encoding="utf-8"))
        assert template_diff["difference_count"] == 0
        print(
            json.dumps(
                {
                    "ok": True,
                    "docx": str(report),
                    "consistency_errors": 0,
                    "audit_errors": 0,
                    "scope_errors": 0,
                },
                ensure_ascii=False,
            )
        )


if __name__ == "__main__":
    main()
