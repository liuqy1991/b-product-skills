# b-product-skills

个人 skill 分类仓库，分两个类别：

- `product-skills/`：B 端产品经理系列
- `others/`：其他技能

## product-skills：B 端产品经理系列

面向 B 端产品工作，覆盖从业务需求梳理、需求文档编写、验收设计、原型生成，到测试执行与报告交付的完整链路。完整流程与使用场景见 `product-skills/README.md`。

| Skill | 做什么 |
|---|---|
| `b-brd-builder` | 面向中大型项目编写《业务需求说明（BRD）》，只讲业务、流程、角色和对象，不写具体软件功能 |
| `b-fcl-builder` | 基于 BRD 拆分《功能清单》，落到模块、页面、功能点，形成稳定的功能点编号 |
| `b-prd-builder` | 基于 BRD、功能清单、原型等编写《功能需求说明（PRD）》，细化页面、交互、字段、规则和数据元素 |
| `b-liteprd-builder` | 面向小型新项目或原系统功能优化，直接产出一份轻量功能需求文档，替代重流程 |
| `b-atc-builder` | 在已认可 PRD 基础上生成《验收标准与测试用例（AC/测试）》，作为测试和验收依据 |
| `b-test-report-builder` | 执行功能测试、采集截图、反写测试结果，并生成 UAT/SIT/复测/阶段性验收报告 |
| `b-req-review` | 在交付期对 BRD、功能清单、PRD 做跨文档一致性与完整性审查 |
| `b-req-change` | 执行需求文档修改、调整和收尾，保证 BRD/功能清单/PRD 的一致性 |
| `b-doc-change` | 需求变更的流程编排入口，帮助判断从「想清楚、对照文档、生成草稿、写入文档」哪一步开始 |
| `b-proto-gen` | 根据需求文档新建原型、整体重构或整页重新生成，支持单文件 HTML 和三栏原型项目 |
| `b-proto-review` | 审查原型是否与需求、交互规范一致，是否缺少状态、字段、权限和异常场景 |
| `b-proto-sync` | 已有原型需要局部同步调整时使用，只改差异部分，不整体重做 |
| `b-competitive-analysis` | 生成深度战略级竞品分析报告，覆盖行业、产品、能力、场景、财务、团队和技术栈等维度 |

## others：其他技能

| Skill | 做什么 |
|---|---|
| `tutorial-chapter-coach` | 学习教练，先带读者用一屏看懂本章要做什么、为什么学、最后产出什么，再一步步引导学习和动手操作；默认只给精简内容，需要细节时再展开 |

## 平台兼容

每个 skill 的入口都是各自目录里的 `SKILL.md`，采用通用写法，不绑定某个平台：

| 平台 | 使用方式 |
|---|---|
| Codex | 原生支持，把 skill 文件夹放进 Codex 的 skills 目录 |
| Claude Code / Claude Desktop | 基本兼容，放进 `~/.claude/skills/` |
| 其他支持 SKILL.md 的 Agent | 用导入功能导入对应 skill 文件夹 |
| 不支持 SKILL.md 的平台 | 把 `SKILL.md` 全文作为提示词或指令使用 |

- 正文不写平台专属命令，引用文件都用相对路径，换平台不需要改正文。
- `others/tutorial-chapter-coach/agents/openai.yaml` 是 Codex 的可选增强，其他平台会自动忽略，不影响使用。

## 安装

先克隆仓库：

    git clone git@github.com:liuqy1991/b-product-skills.git

`product-skills/` 和 `others/` 只是 GitHub 上的分类目录；安装到某个平台时，要把具体的 skill 文件夹平铺到该平台的 skills 目录，不要保留分类层。

| 平台 | 安装方式 |
|---|---|
| Codex | 复制到 `~/.codex/skills/<skill>/`，或见下方 skill-installer 命令 |
| Claude Code / Claude Desktop | 复制到 `~/.claude/skills/<skill>/` |
| 其他支持 SKILL.md 的 Agent | 用导入功能导入具体 skill 文件夹 |
| 不支持 SKILL.md 的平台 | 打开对应 `SKILL.md`，把全文作为提示词或指令使用 |

Codex 批量安装示例：

    cd ~/.codex/skills/.system/skill-installer
    python3 scripts/install-skill-from-github.py \
      --repo liuqy1991/b-product-skills \
      --path product-skills/b-brd-builder others/tutorial-chapter-coach

Claude 手动复制示例：

    cp -R product-skills/b-brd-builder ~/.claude/skills/

各平台的具体目录或导入入口如有差异，以对应平台官方文档为准。
