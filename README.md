# scc-SKILLS

[![CI](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml/badge.svg)](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml)
[![Skill Evals](https://github.com/scchy/scc-SKILLS/actions/workflows/eval.yml/badge.svg)](https://github.com/scchy/scc-SKILLS/actions/workflows/eval.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](#本地命令)

> 可发现、可复用、可验证的个人 Agent Skill 集:覆盖 AutoML、PyTorch 训练提速、学习材料处理、代码清理/重构与周期调研。

**中文** | [English](README_EN.md)

本仓同时保存 skill 及其评估用例,并通过确定性 CI、AI 辅助静态审查和 A/B 实测框架维护质量。当前通过**目录复制或软链**安装,不依赖插件市场或额外服务;`competition/` 仅为本地比赛存档,不入库。

两类读者:

- **想使用 skill**:直接看[快速使用](#快速使用)和 [Skills 索引](#skills-索引)。
- **想新增或修改 skill**:先读 [AGENTS.md](AGENTS.md)、[编写规范](docs/CONVENTIONS.md)和[评估框架](docs/evaluation.md),再看[开发与治理](#开发与治理)。

## 目录

- [快速使用](#快速使用)
- [Skills 索引](#skills-索引)
- [项目级 AGENTS.md 模板](#项目级-agentsmd-模板)
- [Skill 形态与目录](#skill-形态与目录)
- [开发与治理](#开发与治理)
- [本地比赛存档](#本地比赛存档)
- [社区](#社区)
- [来源与许可](#来源与许可)

## 快速使用

### 1. 安装单个 skill

在本仓库根目录执行,按需替换 skill 路径:

```bash
# 项目级:只对当前项目的 agent 生效
mkdir -p .agents/skills
cp -R automl/fast-dl-training .agents/skills/

# 用户级:对本机项目生效
mkdir -p ~/.agents/skills
cp -R code-cleanup/code-simplification ~/.agents/skills/
```

也可用软链避免副本陈旧,例如 `ln -s "$PWD/automl/fast-dl-training" ~/.agents/skills/`。安装后按宿主客户端要求 reload 或新建会话,让它重新发现 skill。

### 2. 用自然语言触发

```text
用 fast-dl-training 诊断当前 PyTorch 训练为什么 epoch 这么慢,先测基线,不要直接开 CUDA Graphs。
用 eda-feature-scan 扫描 /work/train.csv 的特征分布并生成预处理配置。
用 code-refactor-simplifier 收敛这个模块的双轨框架迁移,公开 API 不能变。
```

也可以直接说“整理学习材料”“清理死代码”“生成本周领域调研”等;具体触发与否定边界见各 skill 的 `description`。`evals/` 只用于评估,不是运行时依赖。

## Skills 索引

### `automl/` — AutoML 与深度学习训练

| Skill | 用途 | 典型触发 |
|---|---|---|
| [eda-feature-scan](automl/eda-feature-scan/) | 表格数据 EDA 两阶段扫描,生成编码、填充和标准化配置 | EDA、特征分布、特征扫描 |
| [feature-engineer](automl/feature-engineer/) | 泄漏安全的基础特征工程:插补、行统计、datetime 部件、类别编码 | 特征工程、生成特征、缺失值处理 |
| [fast-dl-training](automl/fast-dl-training/) | PyTorch 新训练代码性能设计,以及已有慢训练的测量、瓶颈诊断和等价提速 | 训练提速、epoch 慢、GPU 利用率低、DataLoader、torch.compile |
| [review-experiment](automl/review-experiment/) | 按数据集指纹隔离的 JSONL 实验日志,支持结构化提交和历史检索 | 记录实验、实验复盘、查询历史 |

其中 `eda-feature-scan`、`feature-engineer`、`review-experiment` 是脚本型 skill,支持本地与 ADK 沙箱双模式;`fast-dl-training` 是无脚本的方法论 skill。

### `study/` — 学习材料处理

| Skill | 用途 | 典型触发 |
|---|---|---|
| [process-study-materials](study/process-study-materials/) | 论文/文章/repo → 中文翻译、仓库克隆、离线讲解网页和关系映射;可选飞书推送 | 整理学习资料、翻译论文、生成讲解网页、组会材料 |

### `code-cleanup/` — 代码清理与重构

| Skill | 用途 | 典型触发 |
|---|---|---|
| [remove-deadcode](code-cleanup/remove-deadcode/) | 扫描与 LSP 引用验证后分批删除死代码,防止误删动态入口 | 删除死代码、未使用函数/export/文件 |
| [cleanup-sprint](code-cleanup/cleanup-sprint/) | 代码、依赖、文档和测试的全仓卫生清理,带基线保护 | 仓库大扫除、技术债清理、code hygiene |
| [code-simplification](code-cleanup/code-simplification/) | 局部、行为不变的可读性简化和去过度设计 | 简化这段代码、降低嵌套、去 AI 冗余 |
| [code-refactor-simplifier](code-cleanup/code-refactor-simplifier/) | 跨模块结构/框架重构,处理架构解耦、双轨迁移和 wrapper 冗余 | 架构重构、框架迁移、God class、双轨收敛 |

### `research/` — 周期调研

| Skill | 用途 | 典型触发 |
|---|---|---|
| [domain-research-weekly](research/domain-research-weekly/) | 按领域档案多源检索、去重增量、生成图文周报,可选飞书发布与通知 | 领域周报、每周调研、追踪最新进展、管理调研源 |

## 项目级 AGENTS.md 模板

`agents-md-templates/` 保存可整体复制到其他项目的常驻规范模板(不是 skill):

| 模板 | 内容 | 适用项目 |
|---|---|---|
| [BASE_AGENTS.md](agents-md-templates/BASE_AGENTS.md) | 项目宪法:工程核心准则、反缝合怪纪律、目录卫生、Commit 规范、任务路由表 | 任意编码项目的根 `AGENTS.md` |
| [ANA_AGENTS.md](agents-md-templates/ANA_AGENTS.md) | 数据与业务分析规范:ANA Struct 五章报告结构、数据门禁、执行工作流 | 数据分析/实验归因项目 |

用法:复制目标文件到项目根目录并重命名为 `AGENTS.md`,按项目实际情况删改任务路由表与目录约定。

## Skill 形态与目录

每个 `<类型>/<skill-name>/` 都是一个独立 skill:

- `SKILL.md` 放触发元数据、主流程和决策点;详细文档放 `references/`,模板放 `assets/`,故障陷阱统一放 `references/gotchas.md` 并从正文链接。
- 工作流型 skill 不携带脚本;脚本型 skill 提供本地直接执行与 ADK 沙箱调用说明,数据 I/O 使用 `/work` 下绝对路径。
- `evals/cases.md` 是合入必需的评估用例集;`evals/RESULTS.md` 保存静态审查或实测历史。
- `CHANGELOG.md` 可选,只记录面向使用者的行为、触发、兼容性和迁移变化;存在时必须与 `metadata.version` 同步,不复制 git 提交日志。
- 完整目录、frontmatter、配置外置、脚本输出和副作用规则见[编写规范](docs/CONVENTIONS.md)。

## 开发与治理

新增或修改 skill 时:

1. 先读目标 `SKILL.md`、`evals/cases.md` 和相邻 skill,明确触发分工;行为或触发边界变化时递增版本。
2. 新 skill 必须有 `name`、`description`、`metadata.owner`,建议带语义化 `metadata.version`;description 写清做什么、何时触发和必要的否定边界。
3. 补充至少 3 个真实评估用例及可判定 rubric;新增、删除或改变分类时同步本 README 索引。
4. 先跑确定性检查;新 skill/行为变更再运行针对性 AI 静态审查。无法运行或未运行的检查不得写成通过。

本地命令:

```bash
# 每次提交前必跑;需要把 WARN 也视为失败时追加 --strict
python scripts/validate_skills.py
python -m compileall -q automl/ study/ code-cleanup/ research/ scripts/

# 改动外链时追加
python scripts/validate_skills.py --check-links

# 新 skill / 行为变更;需要 GLM_API_KEY
python scripts/run_evals.py --only <skill>
```

质量保障分层:

| 层级 | 说明 |
|---|---|
| [确定性 CI](.github/workflows/ci.yml) | push/PR 执行结构 lint、内链与脚本语法检查(Python 3.8/3.12);外链独立检查,每周全库复检 |
| [AI 辅助静态审查](.github/workflows/eval.yml) | 手动 + 每周运行,按 5 维 rubric 评估写作质量;均分 ≥3.5 且单维 ≥2.0,无变更可增量跳过 |
| [A/B 实测](docs/evaluation.md) | 同用例比较带/不带 skill 的准确率、token 和耗时,结果写入 `evals/RESULTS.md`;静态审查不能替代实测 |
| 语义审计 | 触发探针和重叠分析只提供线索;合并、拆分、下线或删除由 owner/人工复核决定 |

AI 审查配置:`GLM_API_KEY` 必填;`GLM_BASE_URL`、`GLM_MODEL` 可通过环境变量或 GitHub Variables 覆盖。端点、计费池和增量规则见[评估框架](docs/evaluation.md)。

## 本地比赛存档

`competition/` 已被 `.gitignore` 排除,保存比赛 prompt、agent 配置、实验记录和报告;结构与链接检查跳过,**不得提交入库**。本地入口为 `competition/COMPETITION.md`。

## 社区

- 贡献流程与检查单见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- 参与讨论与协作请遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
- 安全相关问题请按 [SECURITY.md](SECURITY.md) 报告,不要公开披露。

## 来源与许可

- 社区引入 skill 的来源见各 `SKILL.md`;代码清理类调研笔记见 [references/code_cleanup_skills_research.md](references/code_cleanup_skills_research.md)。
- 工程实践参考 [Google Agent Skills](https://cloud.google.com/blog/topics/developers-practitioners/behind-the-scenes-how-we-build-test-and-scale-google-agent-skills) 与 [Agent Skills 开放规范](https://agentskills.io/specification)。
- 仓库许可:[MIT](LICENSE)。
