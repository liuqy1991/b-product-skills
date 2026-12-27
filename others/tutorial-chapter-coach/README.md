# tutorial-chapter-coach（教程类章节学习教练）

一个帮你「更快看懂教程章节」的学习教练。它不写新教程、也不出题，只做一件事：先用一屏让你看懂本章要做什么、为什么学、最后产出什么，再一步步带你学习和动手操作；默认精简，需要细节时再展开。

## 什么时候用

- 拿到一章教程，不知道从哪看起
- 想先了解全貌，再决定要不要细读
- 学到一半卡住，想问「这段在讲什么 / 为什么」
- 想动手操作，希望有人一步步带着做
- 想把章节和实际项目阶段、业务价值对应起来

## 怎么带你学

1. 先给「一屏价值卡」：本章做啥、在项目里的位置、为什么学、最终产出、学习路线、必懂术语、现在做哪一步。
2. 一次只推进一步，你说「继续」再往下走。
3. 遇到多条路线先让你选，再只讲你选的那条。
4. 你问一个小问题，只答那个点，不重发整章。
5. 默认精简，你说「展开细节」才给完整版；默认不出题。

## 几个特点

- 先价值后细节，先结果后过程。
- 面向不懂技术的读者，用大白话，术语按需解释。
- 不编造：以你给的章节原文、文件或链接为准，原文没说的会写「原文未说明」。

## 目录结构

    tutorial-chapter-coach/
    ├── SKILL.md        # 完整行为说明
    ├── references/     # 参考文件（按需放置）
    └── agents/
        └── openai.yaml # Codex 可选子代理预设

## 平台支持

本 skill 采用通用的 SKILL.md 格式，正文不依赖任何平台专属功能：

| 平台 | 支持情况 |
|---|---|
| Codex | 原生支持 |
| Claude Code / Claude Desktop | 基本兼容，放进 ~/.claude/skills/ |
| 其他支持 SKILL.md 的 Agent | 可导入本文件夹使用 |
| 不支持 SKILL.md 的平台 | 把 SKILL.md 全文作为提示词或指令使用 |

说明：agents/openai.yaml 是 Codex 的可选增强，其他平台会自动忽略，不影响使用。具体安装路径如与各平台最新版本有差异，以对应平台官方文档为准。

## 安装

Codex 用 skill-installer：

    cd ~/.codex/skills/.system/skill-installer
    python3 scripts/install-skill-from-github.py --repo liuqy1991/b-product-skills --path others/tutorial-chapter-coach

Claude Code / Claude Desktop 手动方式：

    cp -R tutorial-chapter-coach ~/.claude/skills/

其他平台：把整个 tutorial-chapter-coach 文件夹导入其 skills 目录即可。
