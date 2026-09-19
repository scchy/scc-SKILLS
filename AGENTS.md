# AGENTS.md — 本仓库开发规则

本仓库是个人 Agent Skill 集 + 比赛存档(Agent Skills 规范)。改动任何 skill 前,先读完对应 `SKILL.md` 与 `evals/cases.md`;完整规范见 [docs/CONVENTIONS.md](docs/CONVENTIONS.md)(单一规范来源,CI 强制其中可机检部分)。

## 仓库结构

- skill 按类型分目录:`automl/`(AutoML 比赛类)、`study/`(学习材料处理类)、`code-cleanup/`(代码清理/优化类)、`research/`(周期调研类);`<类型>/<skill-name>/` 内含 `SKILL.md`(必需)、`references/`(参考文档)、`scripts/`(可执行脚本)、`assets/`(模板/示例)、`evals/`(评估用例集,必需)
- `scripts/` — 仓库级工具(`validate_skills.py` lint/链接检查、`run_evals.py` AI 辅助审查),不是 skill
- `docs/` — `CONVENTIONS.md`(规范)、`evaluation.md`(四象限评估框架)
- `references/` — 仓库级调研笔记,不是 skill
- `competition/` — 比赛存档,**gitignore 本地保留,永不入库**(结构与链接校验均跳过它)
- `.github/workflows/ci.yml` — lint + 脚本编译(py3.8/3.12 矩阵)+ 外链检查,每周一全库复检;`eval.yml` — AI 辅助静态审查(手动 + 每周一)

## Skill 编写规则

1. **frontmatter 硬约束**(CI 强制):`name` / `description` 非空;`name` 与 skill 目录名一致(ADK 加载依赖);`description` ≤1024 字符、写清"做什么 + 何时触发"(中英触发词,必要时补否定边界)——它是唯一的触发依据,别把路径等实现细节塞进去
2. **ownership 与版本**:`metadata.owner` 必填(skills are products,上游接口变了 owner 要回来改);`metadata.version` 语义化,行为变更时递增
3. **目录约定**:参考文档放 `references/`,脚本放 `scripts/`,模板放 `assets/`,评估用例放 `evals/`(≥3 用例 + rubric,合入必须带)——ADK 只认 `references/` / `assets/` / `scripts/`。SKILL.md 内的相对链接必须真实存在(CI 校验)
4. **正文纪律**:SKILL.md 是 prompt 不是文档,<500 行(CI 强制);只放流程与决策点,细节下沉 `references/`/`assets/`;祈使句,规则不明显时解释"为什么",示例胜过规则
5. **可变量外置**:路径、源列表、发布目标、凭证等用户/环境配置一律放运行项目配置文件或环境变量(如 `~/.config/study-record/`),skill 内只写解析顺序与默认值;禁止写入密钥、租户内部 ID
6. **可选能力不设默认依赖**:外部集成(如飞书推送)必须是"未配置即跳过"的增强项,核心产物不依赖它
7. **双模式**(带脚本的 skill):SKILL.md 需同时给出「本地直接跑」与「ADK 沙箱 `run_skill_script` / `load_skill_resource`」两种调用方式;沙箱段落必须强调:skill 文件不在沙箱文件系统上、脚本在临时目录执行、数据 I/O 传 `/work` 下绝对路径。工作流型 skill(无脚本)不需要双模式章节

## 脚本规则

1. **Python 3.8 兼容**:仓库级脚本(`scripts/` 下)纯标准库,类型标注依赖 `from __future__ import annotations`,不用 3.9+ 语法(CI 矩阵守这条线);skill 脚本只用目标沙箱已预装的库
2. **输出协议**(agent 可解析):stdout 只打紧凑 JSON 结果,日志/警告走 stderr;失败非零退出并打 `{"status": "error", ...}`
3. **防御性可选依赖**:非关键产物(如 Excel 导出)缺库时 warning 跳过,不许整体崩溃
4. **bash 脚本**:可执行位 + `bash -n` 通过且兼容 runner 的 bash 5.2——**续行管道符放行尾,不放行首**(本机 bash 5.1 容忍行首 `|`,5.2 不容忍,本地通过不代表 CI 通过);凭证一律走环境变量/外部 env 文件

## 评估(evals)

- 每个 skill 必带 `evals/cases.md`(≥3 真实用例 + 反例 + 可判定 rubric,模板见 docs/evaluation.md)
- **AI 辅助静态审查**:`scripts/run_evals.py`(GLM 按 5 维 rubric 打分,门槛均分 3.5)。本地运行需 `GLM_API_KEY` / `GLM_BASE_URL` / `GLM_MODEL`;CI 由 `eval.yml` 触发,skill 无变更自动跳过,结果自动 commit 回 `<skill>/evals/RESULTS.md`(带 `[skip ci]`,不要手动去掉)
- **四象限 A/B 实测**:按 docs/evaluation.md 在 agent 会话跑(联网型 skill 用轻量档案,只配 2 个源),结果人工回填 RESULTS.md
- 采纳审查建议后,改动会触发下次评估重新打分(增量跳过逻辑按 git 提交日期判断)

## 链接纪律

- 所有外链必须真实可访问,禁止凭记忆写 URL;模板占位符用 `<...>` 标记(如 `https://x.com/<handle>`),检查器自动跳过;指向本仓库自身的 GitHub 链接自动跳过(私有仓库匿名访问必 404)

## 提交流程

1. 提交前本地必过:`python scripts/validate_skills.py`(改动涉及外链时加 `--check-links`)和 `python -m compileall -q automl/ study/ code-cleanup/ research/ scripts/`;新 skill / 行为变更另跑 `python scripts/run_evals.py --only <skill>`(需 GLM_API_KEY)
2. commit message:emoji 前缀 + 中文简述(参照 git log 风格:✨/🐛/📝/♻️/🔒);不主动 push 除非用户要求
3. 比赛相关内容(prompt、agent 配置、实验记录)一律放 `competition/`,不得提交入库
