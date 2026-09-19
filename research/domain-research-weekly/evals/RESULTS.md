# 评估结果（domain-research-weekly）

> 静态审查由 `scripts/run_evals.py` 生成；四象限 A/B 实测按 docs/evaluation.md 在 agent 会话跑后人工回填。

## 2026-09-20 · v1.2 升级记录(移植自上游 mirracle-lab-skills)

v1.1 于上游仓库 2026-09-19 通过 AI 辅助静态审查(加权均分 4.40,PASS)。其审查建议在本版(v1.2)落地:

- ✅ description 末尾补否定边界:"Not for 一次性单条检索、非周期性的普通问答"
- ✅ 通知模板与故障速查表下沉到 `references/troubleshooting.md`,正文各留一行指路
- ✅ 用例 2 补 GitHub watchlist 基线比对断言
- ✅ 新增用例 5:无头运行 + 凭证过期降级
- ✅ 交互式建档处补 focus_questions 具体示例(固态电池)

待办:对本版重跑 `scripts/run_evals.py` 静态审查;四象限 A/B 实测后回填本文件。

## 2026-09-19 · AI 辅助静态审查（CI） · model=glm-5.3-flash · ✅ PASS

| 维度 | 得分 |
| --- | --- |
| trigger_quality | 4.5 |
| clarity | 4.5 |
| structure | 4.0 |
| config_external | 5.0 |
| case_coverage | 4.0 |
| **加权均分** | **4.40**（门槛 3.5，任一维度 <2.0 即 FAIL） |

**问题**:
- trigger_quality: description 较长且偏向功能罗列，'帮我盯住某个领域'等口语触发与'增删调研源/新建档案'混合，边界（如'帮我搜一下XX'单次查询是否触发）未界定
- clarity: 个别段落信息密度过高（如步骤1去重纪律一节堆叠 7 条规则），少量'铁律/必带/硬规则'式强制语气，可用示例替代部分规则
- structure: 正文仍内联了通知模板、发布前置检查表、故障速查表等操作细节，可下沉到 references 以进一步精简主线
- case_coverage: 缺少 X/GitHub 巡检与基线比对的专项用例、无头运行（凭证过期降级）用例，以及'全域无增量'极简周报的边界用例
**建议**:
- 在 description 末尾补一句否定边界，如 'Not for 一次性单条检索/非周期性问答'，减少误触发
- 把通知模板与故障速查表移入 references/feishu-publishing.md 或新建 references/troubleshooting.md，正文各留一行指路
- 为用例 2 补充一个 GitHub watchlist 基线比对断言（stars/pushed_at 无变化时仅一行带过），覆盖步骤 3 的核心纪律
- 新增无头运行用例：模拟 user_access_token 过期，验证本地产物完整且结尾标注需人工重授权
- 在交互式建档处给一个 focus_questions 的具体示例（如固态电池:'本期有哪些量产时间线变化？'），示例胜过抽象描述
**四象限预判修正**: 确认四象限预判中'配置外置/可维护性'为优势象限，但建议把 evaluation.md 中'触发可靠性'一档从高分预判下调半档：description 未排除单次检索类请求，A/B 对照时大概率出现误触发样本，建议先按 suggestion 1 修正再入库。
