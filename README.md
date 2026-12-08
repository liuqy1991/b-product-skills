# B 端需求、原型与测试 Skill 套件

这是一套面向 B 端产品工作的中文 Skill 集合，覆盖从业务需求梳理、需求文档编写、验收设计、原型生成，到测试执行与报告交付的完整链路。

## 包含的 Skill

| Skill | 作用 |
|---|---|
| `b-brd-builder` | 面向中大型项目编写《业务需求说明（BRD）》，只讲业务、流程、角色和对象，不写具体软件功能 |
| `b-fcl-builder` | 基于 BRD 拆分《功能清单》，落到模块、页面、功能点，形成稳定的功能点编号 |
| `b-prd-builder` | 基于 BRD、功能清单、原型等编写《功能需求说明（PRD）》，细化页面、交互、字段、规则和数据元素 |
| `b-liteprd-builder` | 面向小型新项目或原系统功能优化，直接产出一份轻量功能需求文档，替代重流程 |
| `b-atc-builder` | 在已认可 PRD 基础上，生成《验收标准与测试用例（AC/测试）》，作为测试和验收依据 |
| `b-test-report-builder` | 执行功能测试、采集截图、反写测试结果，并生成 UAT/SIT/复测/阶段性验收报告 |
| `b-req-review` | 在交付期对 BRD、功能清单、PRD 做跨文档一致性与完整性审查 |
| `b-req-change` | 执行需求文档修改、调整和收尾，保证 BRD/功能清单/PRD 的一致性 |
| `b-doc-change` | 需求变更的流程编排入口，帮助用户判断从“想清楚、对照文档、生成草稿、写入文档”哪一步开始 |
| `b-proto-gen` | 根据需求文档新建原型、整体重构或整页重新生成，支持单文件 HTML 和三栏原型项目 |
| `b-proto-review` | 审查原型是否与需求、交互规范一致，是否缺少状态、字段、权限和异常场景 |
| `b-proto-sync` | 已有原型需要局部同步调整时使用，只改差异部分，不整体重做 |
| `b-competitive-analysis` | 生成深度战略级竞品分析报告，覆盖行业、产品、能力、场景、财务、团队和技术栈等维度 |

## Skill 总蓝图

![B 端 Skill 总蓝图](./docs/skill-blueprint.svg)

下面是便于搜索和复制的文字版：

```text
【可选需求输入】

b-competitive-analysis ──┬─> b-brd-builder（市场/业务背景）
                         ├─> b-fcl-builder（功能对标）
                         └─> b-prd-builder（产品定位/功能决策）

【中大型项目需求主线】

b-brd-builder ─> b-fcl-builder ─> b-prd-builder ─> b-atc-builder
                                                   │
                                                   ├─> b-proto-gen ─> b-proto-review ─> b-proto-sync
                                                   │                                      │
                                                   │                                      ▼
                                                   │                            实际开发系统/程序
                                                   │                                      │
                                                   └────────────> b-test-report-builder <─┘

【小型项目 / 功能优化轻量线】

b-liteprd-builder ─> b-proto-gen ─> b-proto-review ─> b-proto-sync
                  ─> 实际开发系统/程序 ─> b-test-report-builder

【变更与审查】

b-req-review ─发现问题─> b-doc-change ─> b-req-change ─> b-req-review
b-req-change ─修改文档─> b-brd-builder / b-fcl-builder / b-prd-builder

【关键说明】

- b-atc-builder 产出的 AC/测试，是 b-proto-review 的验收走查依据，也是 b-test-report-builder 的测试依据。
- 原型不是测试执行对象；实际开发系统/程序才是 b-test-report-builder 的测试对象。
```

这张图表达的是“推荐流向”，不是强制流水线。简单需求可以跳过 `b-brd-builder` / `b-fcl-builder` / `b-prd-builder` 的重流程，直接走 `b-liteprd-builder`。

原型通过审查或同步后，进入实际开发；`b-test-report-builder` 的测试对象是**实际开发系统/程序**，原型只作为预期结果和交互参考，不直接作为测试执行对象。

## 当前 Skill 完成后的建议下一步

| 当前 Skill | 完成后的建议 |
|---|---|
| `b-brd-builder` | 输出 BRD 后，进入 `b-fcl-builder` 拆功能清单 |
| `b-fcl-builder` | 输出功能清单后，进入 `b-prd-builder` 写 PRD |
| `b-prd-builder` | 规则复杂或需要验收把关时，进入 `b-atc-builder`；否则可直接进入 `b-proto-gen` |
| `b-liteprd-builder` | 输出轻量需求文档后，进入 `b-proto-gen`；实际开发完成后，再进入 `b-test-report-builder` |
| `b-atc-builder` | 输出 AC/测试后，可进入 `b-proto-gen`，也可作为 `b-proto-review` 和 `b-test-report-builder` 的输入 |
| `b-proto-gen` | 生成原型后，进入 `b-proto-review` |
| `b-proto-review` | 有问题进入 `b-proto-sync`；通过后进入实际开发，待实际系统可运行后再使用 `b-test-report-builder` |
| `b-proto-sync` | 同步完成并复核后进入实际开发；待实际系统可运行后再使用 `b-test-report-builder` |
| `b-test-report-builder` | 基于实际开发系统/程序执行测试，输出测试用例 Excel、截图和 Word 验收报告，交付结束 |
| `b-req-review` | 有问题转 `b-doc-change` / `b-req-change`；无问题则继续交付 |
| `b-doc-change` | 明确变更范围后，转入 `b-req-change` 执行修改 |
| `b-req-change` | 修改完成后，回到 `b-req-review` 复查，或继续下游原型/测试流程 |
| `b-competitive-analysis` | 输出竞品分析报告后，可作为 `b-brd-builder`（市场/业务背景）、`b-fcl-builder`（功能对标）或 `b-prd-builder`（产品定位/功能决策）的输入；只做独立报告时也可直接结束 |

## 各 Skill 的输入与输出

| Skill | 主要输入 | 主要输出 |
|---|---|---|
| `b-brd-builder` | 网址、截图、文档、交流内容、项目素材 | BRD |
| `b-fcl-builder` | BRD、现状系统信息、用户确认 | 功能清单 |
| `b-prd-builder` | BRD、功能清单、原型、对话、附件 | PRD |
| `b-liteprd-builder` | 用户描述、资料、交互确认 | 轻量功能需求文档 |
| `b-atc-builder` | 已认可 PRD、功能清单 | AC/测试文档 |
| `b-test-report-builder` | PRD、AC/测试、实际开发系统/程序、账号环境（原型仅作预期/交互参考） | 测试用例 Excel、截图、Word 报告 |
| `b-req-review` | BRD、功能清单、PRD | 审查报告与问题清单 |
| `b-req-change` | 已确认的变更要点、现有文档 | 修改后的 BRD/功能清单/PRD |
| `b-doc-change` | 用户的修改诉求 | 变更意图、对照结论、变更草稿，并转入 `b-req-change` |
| `b-proto-gen` | 需求文档、原型风格与交互规范 | 单文件 HTML 原型或三栏原型项目 |
| `b-proto-review` | 原型、需求文档、UI&交互规范 | 原型审查报告 |
| `b-proto-sync` | 已存在原型、差异清单 | 调整后的原型和同步后的页面说明 |
| `b-competitive-analysis` | 行业、产品类型、目标客群、目标公司与竞品 | 战略级竞品分析报告（可作为 BRD/功能清单/PRD 输入） |

## 不同场景下的使用方式

### 1. 中大型新项目，从零梳理需求

建议按顺序使用：

```text
b-brd-builder → b-fcl-builder → b-prd-builder → b-atc-builder → b-proto-gen → b-proto-review → b-proto-sync → b-test-report-builder
```

先用 `b-brd-builder` 把业务讲清楚，再用 `b-fcl-builder` 拆功能清单，接着用 `b-prd-builder` 写详细 PRD。规则复杂或需要验收把关的功能，使用 `b-atc-builder` 生成 AC/测试；然后进入原型生成、审查和局部同步，原型确认后进入实际开发，待实际系统可运行后再用 `b-test-report-builder` 执行功能测试并出报告。

### 2. 小型新项目或原系统小功能优化

不要走重流程，直接使用：

```text
b-liteprd-builder → b-proto-gen → b-proto-review → b-proto-sync → b-test-report-builder
```

`b-liteprd-builder` 会通过引导式沟通直接产出一份轻量功能需求文档，再按需生成原型；原型确认并完成实际开发后，再使用 `b-test-report-builder` 执行功能测试。

### 3. 需求文档已经存在，需要修改

先使用 `b-doc-change` 判断从哪一步开始，再进入 `b-req-change` 执行修改。不要直接默认三份文档都要改。

### 4. 交付前做需求文档审查

使用 `b-req-review`，它会派独立子 Agent 做两轮审查。审查发现的问题通过 `b-doc-change` / `b-req-change` 处理。

### 5. 已有原型，只需要改个别页面

使用 `b-proto-sync`，不要用 `b-proto-gen` 整体重做。它会先确认范围、依据和差异，再修改并同步页面说明。

### 6. 已有原型，需要质量审查

使用 `b-proto-review`。如果存在 AC/测试文档，会自动挂载验收走查维度。

### 7. 需要竞品分析或行业格局判断

使用 `b-competitive-analysis`。它会先确认行业、产品类型、目标客群和分析重点，再派多个子 Agent 并行收集、核实、评审，最后输出报告。

竞品分析也可以作为需求输入：

- 新产品/新系统立项：`b-competitive-analysis → b-brd-builder → b-fcl-builder → b-prd-builder`
- 原系统功能优化：`b-competitive-analysis → b-liteprd-builder`
- 已有 BRD/功能清单，只做功能对标：`b-competitive-analysis → b-fcl-builder` 或 `b-competitive-analysis → b-prd-builder`

## 使用方式

将需要的 skill 目录复制到你的 Codex skills 目录，或按你使用的 Agent 平台说明安装。每个 skill 的入口为目录内的 `SKILL.md`。

## 依赖说明

- **核心链路已自包含**：上述 13 个 `b-*` skill 都在本仓库中，可以独立使用。
- **可选工具 `archify`**：用于架构图、工作流图、时序图、数据流图和生命周期图。它是独立开源项目，MIT License，仓库地址：[archify](https://github.com/tt-a1i/archify)。不安装也不影响核心流程，可使用 Mermaid 或自由布局图形替代。
- **可选本地 skill**：正文中保留了 `grill-me`、`to-prd`、`grill-with-docs` 作为可选调用；若已安装可直接调用，未安装则使用本套件内置方法，不影响核心流程。它们来自 Matt Pocock 的 skills 仓库：[mattpocock/skills](https://github.com/mattpocock/skills)

| 可选 Skill | 来源 | 安装示例 |
|---|---|---|
| `grill-me` | [mattpocock/skills](https://github.com/mattpocock/skills) | `npx skills add mattpocock/skills@grill-me` |
| `to-prd` | [mattpocock/skills](https://github.com/mattpocock/skills) | `npx skills add mattpocock/skills@to-prd` |
| `grill-with-docs` | [mattpocock/skills](https://github.com/mattpocock/skills) | `npx skills add mattpocock/skills@grill-with-docs` |
- **原型部署**：`b-proto-gen` 产出纯静态项目，可部署到任意静态托管，无需额外安装部署工具。

## 许可证

本仓库自有内容使用 [MIT License](./LICENSE)。`b-proto-gen` 内置的部分前端第三方库，请见 [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)。
