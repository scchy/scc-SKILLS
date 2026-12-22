# AGENTS.md — 本仓库开发规则

本仓库是个人 Agent Skill 集 + 本地比赛存档。先读 [docs/CONVENTIONS.md](docs/CONVENTIONS.md)(编写与质量门禁的单一规范来源)和 [docs/evaluation.md](docs/evaluation.md)(评估方法);本文件只保留执行摘要。改动任何 skill 前,必须读完对应 `SKILL.md`、`evals/cases.md` 及更深层 `AGENTS.md`。

## 仓库地图

- skill:`automl/`(AutoML 与深度学习训练)、`study/`(学习材料)、`code-cleanup/`(清理/优化)、`research/`(周期调研)、`prompt/`(Prompt 优化);每个 `<类型>/<skill-name>/` 含 `SKILL.md`、必需 `evals/`,以及可选 `CHANGELOG.md`、`references/`、`scripts/`、`assets/`。
- 仓库工具:`scripts/validate_skills.py`(lint/链接)、`scripts/run_evals.py`(AI 辅助静态审查)、`scripts/install_skills.sh`(用户一键安装器),不是 skill。
- 文档:`docs/CONVENTIONS.md`、`docs/evaluation.md`;根 `references/` 是调研笔记,不是 skill。
- `agents-md-templates/`:供复制到其他项目的 AGENTS.md 模板(`BASE_AGENTS.md` 通用工程纪律、`ANA_AGENTS.md` 数据分析规范、`WRITE_AGENTS.md` 写作与审稿规范),不是 skill。
- 社区文件:`README_EN.md`(英文索引,与 README 同步维护)、`CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`SECURITY.md`;`.github/ISSUE_TEMPLATE/` 与 `PULL_REQUEST_TEMPLATE.md` 为贡献模板。
- CI:`.github/workflows/ci.yml` 负责确定性检查,`eval.yml` 负责 AI 辅助静态审查。
- `competition/`:gitignore 本地比赛存档,**永不入库**,结构与链接检查均跳过。

## 修改流程

1. **先定边界**:确认目标 skill、行为变更和相邻 skill 分工;新增/删除 skill 或新增类型时同步 README 索引。若同时修改规范,确保规范、lint 和本文件一致。
2. **再改内容**:保持现有命名与结构;触发边界、流程、失败降级和完成校验要可执行。行为或触发边界变化时递增 `metadata.version`,同步用例;已有 `CHANGELOG.md` 时同步记录使用者可见变化。
3. **补评估**:新增/大改至少覆盖核心路径、关键边界/失败路径和适用的不触发负例;反例与 rubric 必须可观察、可判定。
4. **分层验证**:先跑确定性门禁,再跑 AI 静态审查;需要证明实际价值时按 docs/evaluation.md 做带/不带 skill 的 A/B 实测。静态通过不等于实测有效。
5. **复核产物**:检查最终 diff 和运行生成物;只清理本次产生且不需要的文件,不碰无关改动。

## 高频硬约束

### Skill 与 frontmatter

- `name` 与目录名一致,使用小写字母/数字/连字符;`description` ≤1024 字符,写清“做什么 + 何时触发 + 必要时何时不触发”,不要塞路径和命令等实现细节。
- `metadata.owner` 必填(缺失为 CI ERROR);`metadata.version` 建议语义化,行为变更必须递增;已有 `CHANGELOG.md` 时同步更新,未建则不必仅为记录 git 已有历史而补建。
- `SKILL.md` 正文 <500 行,>300 行会 WARN;主文件只留流程和决策,细节下沉 `references/`/`assets/`,相对链接必须存在。故障陷阱放 `references/gotchas.md` 并从正文链接,不放根级 `gotchas.md`。
- 路径、源列表、发布目标和凭证外置到运行项目配置或环境变量;禁止密钥、租户内部 ID。可选集成未配置即跳过,不阻断核心产物。
- 带脚本的 skill 同时写本地与 ADK 沙箱调用;沙箱数据 I/O 使用 `/work` 下绝对路径,不能假设 skill 文件直接在沙箱文件系统中。

### 脚本与副作用

- 根 `scripts/` 纯标准库并兼容 Python 3.8;skill 脚本只用目标沙箱已预装依赖。`.sh` 通过 `bash -n` 且有可执行位,续行管道符放行尾;`.py` 通过编译检查。
- agent 调用的脚本 stdout 只输出紧凑 JSON,日志走 stderr;失败非零退出并输出错误 JSON。可选非核心产物缺依赖可 warning 跳过,核心依赖缺失要明确失败。
- 删除、批量改写、建 Issue、发布等副作用必须显式开启,可行时提供 dry-run。审计/LLM 只提供线索,不得自动合并、拆分、下线或删除 skill。

### 评估与证据

- 每个 skill 必须有 `evals/cases.md`(≥3 个真实用例 + 反例 + 可判定 rubric)。fixture 中的示例 `SKILL.md` 先保存为非 `.md` 文件,避免被全库 lint 发现。
- 只有实际执行且断言通过才记 `PASS`;缺凭证、未运行、跳过或只完成静态审查都不能记为实测通过。
- AI 静态审查验证“写得好不好”,A/B 实测验证“用了有没有用”,两者不能互相替代;结果追加到 `<skill>/evals/RESULTS.md`。
- 采用审查建议后重跑评估;CI 自动回写带 `[skip ci]`,不要手动去掉。

## 本地命令

```bash
# 每次提交前必跑;涉及外链时追加 --check-links
python scripts/validate_skills.py
python scripts/validate_skills.py --check-links
python -m compileall -q automl/ study/ code-cleanup/ research/ prompt/ scripts/

# 新 skill / 行为变更另跑;需要 GLM_API_KEY,端点和模型由环境变量配置
python scripts/run_evals.py --only <skill>
```

外链必须真实可访问;占位符写成 `https://x.com/<handle>`。`google.com` 及其子域不发起可达性请求,但仍须人工确认引用内容。无法运行某项检查时如实报告,不得把跳过写成通过。

## 提交纪律

- commit message 使用 emoji 前缀 + 中文简述(✨/🐛/📝/♻️/🔒);不主动 commit 或 push,除非用户要求。
- 比赛 prompt、agent 配置、实验记录等只放 `competition/`,不得提交入库。
