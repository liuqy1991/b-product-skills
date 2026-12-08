# b-test-report-builder

这是从实际功能测试和验收报告整理过程中提炼的正式通用技能，现已按两阶段组织：

1. 生成标准化测试用例 Excel。
2. 用户确认 Excel 后执行测试。
3. 把状态、结果和证据反写 Excel。
4. 根据最终 Excel 生成 Word 报告。

技能会先梳理整个系统的登录端、模块、角色和数据范围，再把每条测试场景映射到正确的登录入口和账号。

## 文件

- `SKILL.md`：主工作流。
- `references/`：系统结构、账号采集、数据契约、截图质量、浏览器补测和报告版式。
- `references/two-stage-workflow.md`：Excel 门禁、执行反写和 Word 生成状态机。
- `scripts/create_test_case_workbook.py`：生成标准测试用例 Excel。
- `scripts/workflow_state.py`：Excel 确认、结果反写、Word 生成门禁和高风险授权状态。
- `scripts/writeback_test_results.py`：把执行结果和证据索引反写 Excel。
- `scripts/build_report_from_excel.py`：从最终 Excel 生成 Word 报告。
- `scripts/validate_excel_docx_consistency.py`：核对 Excel 与 Word 的用例状态、结果和统计。
- `scripts/validate_page_scope.py`：检查页面—功能树覆盖和孤立用例。
- `scripts/audit_test_report.py`：检查用例编号、截图映射和 DOCX 内嵌图片。
- `scripts/create_evidence_contact_sheet.py`：生成人工视觉审核缩略图。
- `scripts/compare_excel_template.py`：比较模板结构、样式和验证规则。
- `scripts/recalc_excel_windows.ps1`：Windows Excel 环境下重算工作簿公式。
- `scripts/smoke_test_skill.py`：端到端回归 Excel 门禁、反写、Word、证据和一致性。
- `assets/test-case-workbook-template.xlsx`：复刻初始 V2.9 页面级 UAT 表的五 Sheet、十四列空白模板。
- `evals/evals.json`：后续验证技能的九组提示词。
- `evals/fixtures/`：页面树和页面级用例样例，可用来验证生成器。
- `evals/README.md`：确定性回归与正式技能评估说明。

## 使用

```bash
python scripts/audit_test_report.py \
  --cases acceptance.xlsx \
  --shots current-retest old-screenshots \
  --docx report.docx
```

生成页面级测试标准：

```bash
python scripts/create_test_case_workbook.py \
  --output test-cases.xlsx \
  --project "项目名称" \
  --version "V1.0" \
  --scope-json page-scope.json \
  --cases-json cases.json
```

## 依赖

- Python 3
- `openpyxl`
- `Pillow`
- 可用的 DOCX 生成与渲染环境
- 公式重算可使用 LibreOffice 或 Windows 版 Excel

## 测试准备

- 测试网站网址
- 每个测试账号的用户名、密码和所属登录端

角色、数据范围、操作权限等信息不强制用户提供，可以结合实际程序识别；用户知道时再补充。账号密码不写入报告。删除、批量删除、清空、权限变更和覆盖导入等高风险操作必须先询问用户，优先在手工新建的专用测试数据上执行。

不要要求普通用户填写 JSON/YAML。通过自然语言询问网址和测试账号，每个账号只需要用户名、密码和登录端；角色和数据范围可在实际系统中识别，用户知道时再补充。

## 版本状态

当前是正式版 1.0.2。建议在一个项目中完整跑一次“系统结构梳理 → Excel 标准 → 用户确认 → 按登录端和角色执行 → 结果反写 → Word 报告”。已有 AC/VS 时直接作为功能测试输入并保留映射。后续可根据真实项目反馈继续迭代：

- 哪些步骤因项目模板不同需要参数化。
- 浏览器补测中反复出现的定位和数据准备问题。
- 审计脚本是否误报或漏报。

再根据反馈进入 skill-creator 的正式评估与迭代。
