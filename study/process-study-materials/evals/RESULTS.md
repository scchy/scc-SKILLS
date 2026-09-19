# 评估结果(process-study-materials)

> 静态审查由 `scripts/run_evals.py` 生成;四象限 A/B 实测按 docs/evaluation.md 在 agent 会话跑后人工回填。

## 2026-09-20 · v1.3 升级记录(迁移自上游 mirracle-lab-skills)

v1.2 于上游仓库 2026-09-19 通过 AI 辅助静态审查(加权均分 4.40,PASS,维度分 trigger_quality/clarity/structure/config_external 4.5、case_coverage 4.0)。其审查建议在本版(v1.3)全部落地:

- ✅ evals 补反例与边界用例:新增用例 4(clone 失败/私有仓库)与用例 5(非材料请求不误触发),用例 1 增超长论文/中文文章变体
- ✅ 网页"核心提示词"由一句口语化长句改写为 8 条结构化生成规格(可逐条验收),并与原 bullet 合并去重
- ✅ description 补英文触发词("add this paper to my study materials")并加否定边界(闲聊/写代码/单条检索不触发)
- ✅ SKILL.md 命名规范处明确"同一批关联材料共享 NN"规则(原仅 references/naming.md 有)

待办:对本版重跑 `scripts/run_evals.py` 静态审查;四象限 A/B 实测后回填本文件。
