# 双证据与视觉审核清单

## 证据要求文件

`requirements.json` 按 Test Case ID 标记证据要求：

```json
{
  "TEST_04_02_02": {
    "requires_dialog": true,
    "requires_result": true
  },
  "TEST_04_01_01": {
    "requires_dialog": false,
    "requires_result": true
  }
}
```

规则：

- `requires_dialog: true` 表示必须有操作过程/弹窗证据。
- `requires_result: true` 表示必须有执行结果证据。
- 没有弹窗的普通页面可只要求结果证据。

## 人工视觉审核

`review.json`：

```json
{
  "reviewed": {
    "TEST_04_02_02": {
      "visual_reviewed": true,
      "notes": "编辑弹窗和删除确认均清晰"
    }
  }
}
```

运行审计时加入：

```bash
python scripts/audit_test_report.py \
  --cases test-cases.xlsx \
  --shots screenshots \
  --docx report.docx \
  --requirements requirements.json \
  --review review.json \
  --require-visual-review
```

自动审核负责文件存在、编号、尺寸、空白、重复和 DOCX 内嵌检查；人工视觉审核负责判断截图是否真的是对应操作。
