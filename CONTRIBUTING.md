# 贡献指南 (CONTRIBUTING)

感谢你愿意为 scc-SKILLS 做贡献。本文件是入口摘要,完整规则以以下三份文档为准:

- [AGENTS.md](AGENTS.md) — 仓库开发规则执行摘要(仓库地图、修改流程、提交纪律)
- [docs/CONVENTIONS.md](docs/CONVENTIONS.md) — skill 编写与质量门禁的单一规范来源
- [docs/evaluation.md](docs/evaluation.md) — 评估方法与证据纪律

## 贡献类型

| 类型 | 入口 |
|---|---|
| 报告 skill 触发错误、指令缺陷、链接失效 | [Issue · Bug 报告](.github/ISSUE_TEMPLATE/bug_report.yml) |
| 提议新 skill 或行为变更 | [Issue · 功能建议](.github/ISSUE_TEMPLATE/feature_request.yml) |
| 修复 typo、死链、过期描述 | 直接提 PR,无需先开 Issue |

## 提交流程

1. **定边界**:确认目标 skill、行为变更和相邻 skill 分工;新增/删除 skill 或新增类型时同步 `README.md` 与 `README_EN.md` 索引。
2. **改内容**:保持现有命名与结构;行为或触发边界变化时递增 `metadata.version`,已有 `CHANGELOG.md` 时同步记录。
3. **补评估**:新增/大改至少覆盖核心路径、关键边界/失败路径和适用的不触发负例,写入 `evals/cases.md`。
4. **本地验证**(提交前必跑):

   ```bash
   python scripts/validate_skills.py            # 结构 lint + 内链检查
   python scripts/validate_skills.py --check-links   # 改动外链时追加
   python -m compileall -q automl/ study/ code-cleanup/ research/ prompt/ scripts/
   python scripts/run_evals.py --only <skill>   # 新 skill / 行为变更(需要 GLM_API_KEY)
   ```

5. **提交**:commit message 使用 emoji 前缀 + 中文简述(`✨` 新功能 / `🐛` 修复 / `📝` 文档 / `♻️` 重构 / `🔒` 安全),单次提交只做一件事。
6. **PR**:填写 PR 模板中的检查单;CI 全绿后由 owner 复核合入。

## 硬性纪律

- 只有实际执行且断言通过才记 `PASS`;无法运行的检查如实报告,不得写成通过。
- 禁止向仓库提交密钥、租户内部 ID 或 `competition/` 下的比赛存档。
- 审计/LLM 只提供线索,不会自动合并、拆分、下线或删除 skill;这类处置由 owner 人工复核决定。

## 行为准则

参与本仓库即表示同意遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。安全问题请走 [SECURITY.md](SECURITY.md) 的私密渠道,不要开公开 Issue。
