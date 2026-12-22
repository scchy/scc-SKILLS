<!-- 感谢贡献!请先读 CONTRIBUTING.md;本模板帮助确认质量门禁 -->

## 变更内容

<!-- 一句话说明做了什么、为什么 -->

## 影响范围

- [ ] 仅文档/typo(无行为变更)
- [ ] skill 行为或触发边界变更(已递增 `metadata.version`,已有 CHANGELOG 已同步)
- [ ] 新增 / 删除 skill(已同步 `README.md` 与 `README_EN.md` 索引)
- [ ] 仓库规范或脚本变更(已同步 `AGENTS.md` / `docs/CONVENTIONS.md` / lint 规则,保持一致)

## 验证证据

<!-- 只有实际执行且断言通过才能勾选;跑不了的项请写明原因 -->

- [ ] `python scripts/validate_skills.py` 通过(0 ERROR)
- [ ] `python -m compileall -q automl/ study/ code-cleanup/ research/ prompt/ scripts/` 通过
- [ ] 涉及外链:已跑 `python scripts/validate_skills.py --check-links`
- [ ] 新 skill / 行为变更:已跑 `python scripts/run_evals.py --only <skill>` 或已说明未运行原因
- [ ] `evals/cases.md` 已覆盖核心路径与关键边界(适用时)

## 其他

- [ ] 未包含密钥、租户内部 ID 或 `competition/` 内容
- [ ] commit message 符合 emoji 前缀 + 中文简述约定
