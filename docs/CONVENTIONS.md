# Skill 编写与仓库规范(CONVENTIONS)

本规范参考三方来源并结合本仓库实践制定:

- **Google Agent Skills 工程实践**([Behind the scenes: How we build, test, and scale Google Agent Skills](https://cloud.google.com/blog/topics/developers-practitioners/behind-the-scenes-how-we-build-test-and-scale-google-agent-skills),2026-08):标准布局、入库自动检查(lint + 链接检查)、持续评估(提交时 + 每周)、严格 ownership
- **[Agent Skills 开放规范](https://agentskills.io/specification)**:frontmatter 字段与约束、渐进披露分层
- **Anthropic skill 编写最佳实践**:description 触发优先、示例胜过规则

> 本文档是仓库的单一规范来源;CI(`.github/workflows/ci.yml` + `scripts/validate_skills.py`)强制执行其中可机检的部分。

## 1. 目录布局

skill 按类型分目录,`<类型>/<skill-name>/` 即一个 skill(`name` 与最内层目录名一致);类型目录现有 `automl/`(AutoML 比赛类)、`study/`(学习材料处理类)、`code-cleanup/`(代码清理/优化类)、`research/`(周期调研类),新增类型需同步 README 分类表。skill 内部只允许以下条目(agentskills.io 惯例 + 本仓库扩展 `evals/`):

```
<类型>/<skill-name>/
├── SKILL.md          # 必须:元数据 + 流程指令
├── references/       # 可选:按需加载的详细文档(发布链路、命名规则…)
├── scripts/          # 可选:可执行脚本(自包含、错误信息友好、依赖明示)
├── assets/           # 可选:模板/示例等静态资源
└── evals/            # 必须:评估用例集 cases.md(见 docs/evaluation.md)
```

仓库根下非 skill 条目:`scripts/`(仓库级工具:`validate_skills.py`、`run_evals.py`)、`docs/`(本规范与评估框架)、`references/`(仓库级调研笔记,非 skill)、`competition/`(比赛存档,gitignore 本地保留,**永不入库**)。

## 2. Frontmatter(CI 强制)

| 字段 | 要求 | CI |
|---|---|---|
| `name` | 必须;= skill 目录名;`^[a-z0-9]+(-[a-z0-9]+)*$`;≤64 字符 | ERROR |
| `description` | 必须;≤1024 字符;写清"做什么 + 何时触发",含中英触发词,必要时补否定边界 | ERROR;缺失/超长 ERROR,<30 字符 WARN(触发可靠性不足) |
| `license` | 可选;本仓库统一 MIT | — |
| `compatibility` | 可选;≤500 字符;仅在有真实环境依赖时写 | >500 为 ERROR |
| `metadata.version` | 建议;语义化,行为变更时递增 | — |
| `metadata.owner` | 必须;长期维护责任人("skills are products, not snippets"——上游接口变了 owner 要回来改) | 缺失 WARN |
| 其他 | 不得写入密钥、租户内部 ID 等环境相关值(放运行项目配置/env 文件) | — |

## 3. 正文(SKILL.md body)

- **<500 行**(agentskills.io 上限;>300 行 WARN——提示该下沉了)
- **渐进披露**:主文件只放流程与决策点;细节(长链路、命令大全、模板)下沉 `references/`/`assets/`,引用保持一层深
- **写法**:祈使句;规则不明显时解释"为什么"(模型对有理由的规则遵循更好);示例胜过规则;避免堆砌 MUST/NEVER
- **可变量外置**:路径、源列表、发布目标、凭证等用户/环境相关配置一律放运行项目的配置文件或环境变量(如领域档案、`~/.config/study-record/`),skill 内只写解析顺序与默认值
- **可选能力不设默认依赖**:外部集成(如飞书推送)必须是"未配置即跳过"的增强项,核心产物不依赖它
- **双模式**(带脚本的 skill):需同时给出「本地直接跑」与「ADK 沙箱 `run_skill_script` / `load_skill_resource`」两种调用方式;沙箱段落必须强调 skill 文件不在沙箱文件系统上、脚本在临时目录执行、数据 I/O 传 `/work` 下绝对路径。工作流型 skill(无脚本)不需要双模式章节

## 4. 工具选择原则(参考 Google)

优先级:**宿主原生工具 / MCP > CLI > 裸 API/REST**。理由:MCP/CLI 通常内建认证、权限与治理;裸 REST 只作兜底并记录已知坑。skill 中写明通道优先级与降级路径。

## 5. 链接纪律

- 所有外链必须真实可访问(CI 链接检查;每周一全库复检防烂链——文档会腐化,链接先烂)
- 模板中的占位符 URL 用 `<...>` 标记(如 `https://x.com/<handle>`),CI 自动跳过
- 产物类要求(如讲解网页)保持零运行时外链、离线自包含

## 6. 脚本(scripts/)

- 自包含或明示依赖;友好的错误信息;边界情况优雅处理(agentskills.io 建议)
- 仓库级脚本(`scripts/` 下)纯标准库、Python 3.8 兼容;skill 脚本只用目标沙箱已预装的库
- `.sh` 需可执行位并通过 `bash -n`(续行管道符放行尾不放行首——bash 5.2 不容忍行首 `|`);`.py` 通过 `py_compile`(CI 强制)
- 凭证一律从环境变量/外部 env 文件读取,路径可覆盖;agent 可解析的脚本 stdout 只打紧凑 JSON,日志走 stderr

## 7. 合入流程

1. 本地 `python3 scripts/validate_skills.py` 全绿(无 ERROR;改动涉及外链时加 `--check-links`)
2. 每个 skill 必须带 `evals/cases.md`(≥3 个真实用例 + 评分 rubric,见 docs/evaluation.md);新 skill 合入同样
3. 提交 PR(或直接 push main);CI 自动跑 lint + 脚本语法 + 外链检查
4. 合入后 skill 进入每周质量复检(链接腐化 + 评估回归由 owner 跟进)
