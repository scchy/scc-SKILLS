# Skill 编写与仓库规范(CONVENTIONS)

本规范参考三方来源并结合本仓库实践制定:

- **Google Agent Skills 工程实践**([Behind the scenes: How we build, test, and scale Google Agent Skills](https://cloud.google.com/blog/topics/developers-practitioners/behind-the-scenes-how-we-build-test-and-scale-google-agent-skills),2026-08):标准布局、入库自动检查(lint + 链接检查)、持续评估(提交时 + 每周)、严格 ownership
- **[Agent Skills 开放规范](https://agentskills.io/specification)**:frontmatter 字段与约束、渐进披露分层
- **Anthropic skill 编写最佳实践**:description 触发优先、示例胜过规则

> 本文档是 skill 编写、目录、脚本和质量门禁的单一规范来源;`AGENTS.md` 只保留执行摘要。评估执行细则见 [docs/evaluation.md](evaluation.md),CI 强制执行其中可机检的部分。

## 1. 质量模型与门禁分层

不同检查回答不同问题,不得互相替代:

| 层级 | 工具/时机 | 回答的问题 | 结论用途 |
|---|---|---|---|
| **P0 确定性门禁** | `validate_skills.py`、脚本编译、链接检查;push/PR/每周 | 结构、语法和链接是否合规 | ERROR 阻断;WARN 明示技术债,`--strict` 可提升为失败 |
| **AI 辅助静态审查** | `run_evals.py`;手动/每周 | 触发描述、指令、结构、配置和用例是否写得好 | 独立质量门;不能证明运行时有效 |
| **A/B 实测** | 带工具的 agent 会话;按 `evals/cases.md` | 带 skill 是否比不带更准确、更高效 | 判断实际价值、回归和优化方向 |
| **语义审计** | 人工触发;触发探针、相似 skill 冲突扫描 | 是否可能误触发、重叠、需要拆分或合并 | 只提供线索,不进入 P0 阻断路径 |

统一遵守以下证据纪律:

- 只有实际执行且断言通过才记 `PASS`;缺凭证、未运行、增量跳过、无网络或仅完成静态检查均不得记为实测通过。
- 报告分别写明**观察事实、推断、人工决定**;没有 A/B 或使用数据时,只能得出“静态合规/审查通过”,不能得出“实测有效”。
- LLM 不得仅凭探针或相似度分数自动合并、拆分、下线或删除 skill;这些动作必须由 owner/人工复核原文与实际用例后决定。
- 自动审查可以追加结果,不得自动改写 skill 以消除自身告警。创建 Issue、发布、推送等外部副作用必须显式开启,默认关闭。

## 2. 目录布局

skill 按类型分目录,`<类型>/<skill-name>/` 即一个 skill(`name` 与最内层目录名一致);类型目录现有 `automl/`(AutoML 与深度学习训练)、`study/`(学习材料处理类)、`code-cleanup/`(代码清理/优化类)、`research/`(周期调研类)、`prompt/`(Prompt 优化类),新增类型需同步 README 分类表。skill 内部只允许以下条目(agentskills.io 惯例 + 本仓库扩展 `evals/` 与可选 `CHANGELOG.md`):

```
<类型>/<skill-name>/
├── SKILL.md          # 必须:元数据 + 流程指令
├── CHANGELOG.md      # 可选:面向使用者的版本变化、兼容性与迁移说明
├── references/       # 可选:按需加载的详细文档;故障陷阱统一放 references/gotchas.md
├── scripts/          # 可选:可执行脚本(自包含、错误信息友好、依赖明示)
├── assets/           # 可选:模板/示例等静态资源
└── evals/            # 必须:评估用例集 cases.md(见 docs/evaluation.md)
```

- 一个目录只放一个 skill,不嵌套其他 `SKILL.md`;非常规条目会触发 WARN。
- `SKILL.md` 的相对链接必须真实存在;`references/`、`assets/` 中不再使用的文件及时删除,避免死内容。
- ownership 由 `metadata.owner` 承担,不另设 `OWNERS`。变更史默认使用 git;只有需要向使用者说明行为、触发、兼容性或迁移影响时才维护可选 `CHANGELOG.md`,不复制逐提交日志。
- `CHANGELOG.md` 一旦存在,必须与 `metadata.version` 同步更新,按倒序记录版本和日期;纯 typo、内部重构等无使用者影响的变化可合并简述。
- `references/gotchas.md` 按“现象 → 原因 → 排查 → 回退/防护”组织,并必须从 `SKILL.md` 链接;不要在 skill 根目录另放 `gotchas.md`。
- 仓库根下非 skill 条目:`scripts/`(仓库级工具)、`docs/`(规范与评估框架)、`references/`(仓库级调研笔记)、`agents-md-templates/`(供复制到其他项目的 AGENTS.md 模板)、社区文件(`README_EN.md`、`CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`SECURITY.md`、`.github/ISSUE_TEMPLATE/`、`PULL_REQUEST_TEMPLATE.md`)、`competition/`(本地比赛存档,**永不入库**)。

## 3. Frontmatter

| 字段 | 要求 | CI |
|---|---|---|
| `name` | 必须;= skill 目录名;`^[a-z0-9]+(-[a-z0-9]+)*$`;≤64 字符 | ERROR |
| `description` | 必须;≤1024 字符;写清“做什么 + 何时触发 + 必要时何时不触发” | 缺失/超长 ERROR,<30 字符 WARN |
| `license` | 可选;本仓库统一 MIT | — |
| `compatibility` | 可选;≤500 字符;仅在有真实环境依赖时写 | >500 为 ERROR |
| `metadata.version` | 建议;语义化,行为或触发边界变更时递增;评估记录同时写版本或 commit | — |
| `metadata.owner` | 必须;长期维护责任人,上游接口、依赖或规范变化后负责回访 | 缺失 ERROR |
| 其他 | 不得写入密钥、租户内部 ID 等环境相关值 | — |

`description` 是路由契约,不是功能宣传,也不是实现文档:

1. 先写用户可见的能力和产物,再写正触发场景;按目标用户语言补充中英触发词,不机械堆近义词。
2. 与相邻 skill 易混淆时补否定边界和分流对象,例如“一次性检索不触发”“纯简化转交 code-simplification”。
3. 不写本地路径、内部命令、评分规则等实现细节;这些信息放正文或 references。
4. 新增/大改时用 `evals/cases.md` 的正例、近邻负例检查是否过触发或漏触发,而不是只看字数。

## 4. 正文(SKILL.md body)

- **少于 500 行**;>300 行会 WARN,提示应下沉细节。
- **只放稳定决策逻辑**:适用前置条件、输入/输出、主流程、分支决策、失败降级、完成校验。长链路、命令大全、模板放 `references/`/`assets/`,引用保持一层深。
- **写成可执行指令**:使用祈使句;规则不明显时解释为什么;优先给具体示例和反例,避免重复堆砌 MUST/NEVER。
- **明确完成条件**:说明要生成/修改什么、如何验证、最终向用户报告哪些路径或失败项;不要只描述原则。
- **可变量外置**:路径、源列表、发布目标、凭证等放运行项目配置或环境变量(如 `~/.config/study-record/`),skill 内只写解析顺序、默认值和缺失时的行为。
- **可选能力不设默认依赖**:外部集成(如飞书推送)未配置即跳过,核心产物不依赖它;不得因可选推送失败宣告核心任务失败。
- **双模式**(带脚本的 skill):同时给出“本地直接跑”与“ADK 沙箱 `run_skill_script` / `load_skill_resource`”调用方式;沙箱段落强调 skill 文件不在沙箱文件系统、脚本在临时目录执行、数据 I/O 传 `/work` 下绝对路径。无脚本的工作流型 skill 不需要此章节。

## 5. 工具选择原则

优先级:**宿主原生工具 / MCP > CLI > 裸 API/REST**。优先复用已有认证、权限与治理能力;裸 REST 只作兜底并记录已知坑。skill 中写明通道优先级、能力缺失时的降级路径,不得为了绕过权限而切换通道。

## 6. 链接纪律

- 所有外链必须真实可访问;改动外链时运行 `python scripts/validate_skills.py --check-links`,每周全库复检防止链接腐化。
- 模板占位符 URL 用 `<...>` 标记(如 `https://x.com/<handle>`),检查器自动跳过;指向本仓库自身的 GitHub 链接也跳过。
- `google.com` 及其子域按仓库约定跳过可达性检查,不发起网络请求;豁免只减少网络噪声,仍须人工保证链接内容与引用语义正确。
- 产物类要求(如讲解网页)保持零运行时外链、离线自包含。

## 7. 脚本(scripts/)

- 自包含或明示依赖;校验输入并给出可操作的错误信息;边界情况优雅处理。
- 仓库级脚本(`scripts/` 下)纯标准库、Python 3.8 兼容;skill 脚本只用目标沙箱已预装的库,不得默认新增依赖。
- `.sh` 需可执行位并通过 `bash -n`;续行管道符放行尾不放行首,兼容 CI runner 的 bash 5.2。`.py` 通过 `py_compile`。
- agent 调用的脚本 stdout 只打紧凑 JSON,日志/警告走 stderr;失败非零退出并输出 `{"status":"error",...}`。非关键可选产物缺依赖时 warning 跳过,核心依赖缺失则明确失败。
- 删除、批量改写、建 Issue、发布等副作用使用显式参数或配置门控;可行时提供 dry-run。审计/评估脚本默认只读业务内容,报告正常产出与质量判定分别表达。

## 8. 评估与测试夹具

- 每个 skill 必带 `evals/cases.md`,至少 3 个真实用例,并包含可观察期望、出现即扣分的反例、0/3/5 可判定 rubric;核心路径之外,按能力补边界、失败路径和不触发负例。
- 期望必须能由产物、工具调用或最终行为验证,避免“回答很好”“足够智能”等主观断言。联网型 skill 的 A/B 实测使用轻量档案(只配 2 个源)控制噪声。
- 触发探针和语义重叠扫描只作为补充线索;记录 skill 版本或 commit,不能把一次探针命中当成稳定路由证明。
- 夹具中的示例 `SKILL.md` 必须先用非 `.md` 名称保存(如 `good-skill.SKILL.md.txt`),setup 时再复制到临时工作区并恢复真名,避免被全库发现与嵌套 skill 校验误判。
- 静态审查和 A/B 结果写入 `evals/RESULTS.md`;跳过与失败均保留真实状态。详细方法见 [docs/evaluation.md](evaluation.md)。

## 9. 周期审计与处置

每周复检或新增/大改 skill 时,先收集确定性证据,再补充 AI/人工判断。统一使用以下处置标签:

| 标签 | 证据 | 动作 |
|---|---|---|
| `fix` | ERROR、缺评估、已执行回归失败、链接/脚本失效 | owner 修复并重跑对应门禁;优先处理真实反馈密集项 |
| `compress` | 正文 >300 行、规则重复、死内容、触发描述冗长但无语义增益 | 下沉细节、去重、收紧 description,再跑回归 |
| `keep` | 当前检查通过且无需处置 | 保持并持续观察;不等于已经证明实际价值 |
| `split` / `merge` | 多个真实用例暴露职责混杂或触发冲突,且人工复核原文确认 | 先写迁移与归属,再调整 description、用例、README 和引用 |
| `deprecate` | 已有承接方、维护/使用证据支持下线,且人工确认 | 公告替代方案,保留必要迁移期后再删除并撤索引 |

不得仅凭单次 LLM 分数、静态 `keep` 或没有遥测支撑的“零触发”自动下线。没有足够证据时保留现状并记录待补证据,不强行给出 split/merge/deprecate 结论。

## 10. 合入流程

1. 改动前读完目标 `SKILL.md`、`evals/cases.md` 和更深层 `AGENTS.md`;新增 skill 同步 README 索引。
2. 本地运行 `python scripts/validate_skills.py`(涉及外链加 `--check-links`)和 `python -m compileall -q automl/ study/ code-cleanup/ research/ prompt/ scripts/`;新 skill/行为变更另跑 `python scripts/run_evals.py --only <skill>`。
3. 按变更范围更新 `evals/cases.md`,需要时完成 A/B 实测并回填 `RESULTS.md`;无法运行时明确记录未运行原因。
4. 提交后由 CI 执行 lint、脚本语法和链接检查;owner 跟进每周质量复检与退化。
5. 不主动 push;比赛相关内容只放本地 `competition/`,不得提交入库。
