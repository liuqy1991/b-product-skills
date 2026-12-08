# 评估与回归

## 确定性回归

先运行：

```bash
python scripts/smoke_test_skill.py
```

该测试会验证：

- Excel 标准生成。
- Excel 未确认时 Word 生成被阻止。
- 用户确认状态。
- 高风险授权记录。
- 测试结果反写 Excel。
- Word 从最终 Excel 生成。
- Excel/Word 一致性。
- 弹窗与结果双证据要求。
- 人工视觉审核记录。
- 页面功能覆盖。
- 截图缩略图生成。
- Excel 模板结构回归工具。

## 技能行为评估

`evals.json` 中的提示词交给独立执行者运行，覆盖：

- 有 PRD 和无 PRD 两种输入。
- 单登录端和多登录端系统。
- Excel 未确认时不得提前生成 Word。
- 普通用户不填写结构化配置。
- 截图过程与结果证据。
- 高风险操作授权。

正式版 1.0.2 先以确定性端到端回归作为发布门禁；需要比较模型执行效果时，再使用 skill-creator 的 with-skill / baseline 流程进行评估。
