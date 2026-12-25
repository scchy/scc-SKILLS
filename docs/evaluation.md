# Skill 评估:四象限(2×2)框架

来源:Google Agent Skills 的评估实践([官方博客](https://cloud.google.com/blog/topics/developers-practitioners/behind-the-scenes-how-we-build-test-and-scale-google-agent-skills),2026-08)——每个 skill 用**带 skill vs 不带 skill 的 A/B 对照**证明价值,看两个维度,落成 2×2 矩阵:

- **准确率(Accuracy)**:任务完成率、回答质量(按 rubric 打分)
- **效率(Efficiency)**:token 消耗、完成时间

## 评估方法(A/B 对照)

1. 从该 skill 的 `evals/cases.md` 取用例(每 skill ≥3 个,含真实口吻的 prompt + 期望 + rubric)
   - 联网/多源型 skill:评估执行用**轻量档案(只配 2 个源 URL)**——聚焦被测行为、控制 token 与网络噪声、保证可复现;完整源列表的正误由 CI 静态审查覆盖,不在实测里跑全量
2. 同一用例跑两遍:**不带 skill** / **带 skill**;同模型、同温度,重复 ≥3 次取均值(单次结果噪声大)
3. 按 rubric 给每次运行打准确率分(0-5),记录 token 消耗与耗时
4. 计算增量:`Δ准确率 = 带 − 不带`,`Δ效率 = 不带 − 带`(token/时间越省 Δ效率越大)
5. 以两条零线落四象限,得出该 skill 的处置动作

## 四象限与处置

```
                      Δ准确率 ↑
            Q2 优化区   │   Q1 保留区(理想)
         准确率↑ 效率↓  │  准确率↑ 效率↑
 Δ效率 ←────────────────┼────────────────→ Δ效率
            Q3 淘汰区   │   Q4 危险区
         准确率↓ 效率↓  │  准确率↓ 效率↑(快而错)
                      │
```

| 象限 | 特征 | 处置 |
|---|---|---|
| **Q1 保留区** | 准确率↑ 效率↑ | 保留;其用例沉淀为回归锚点,重构后必须仍在此区 |
| **Q2 优化区** | 准确率↑ 效率↓ | 高价值任务可接受;否则瘦身——正文下沉 references、砍冗余步骤、收紧检索范围 |
| **Q3 淘汰区** | 双降 | 重写或删除——skill 在帮倒忙 |
| **Q4 危险区** | 准确率↓ 效率↑ | **最危险**:看似高效实则把 agent 带偏(漏步骤但输出更短更快);立即修复或下线 |

判定门槛建议:`Δ准确率 ≥ +0.5 分` 且 `Δ效率 ≥ −20% token` 视为显著;任一维度不显著,多轮复测后再下结论。

## 评估结果记录

评估完成后在 `evals/RESULTS.md`(各 skill 目录内)记录:日期、模型、每用例的两组得分/token/耗时、象限结论、跟进动作。周检发现降级(如 Q1→Q2)由 `metadata.owner` 跟进。

## CI 中的评估(AI 辅助静态审查)

`scripts/run_evals.py`(由 `.github/workflows/eval.yml` 驱动,手动 + 每周一自动)实现 Google 三道入库检查中的第三道——**AI 辅助审查**:把 SKILL.md 与用例集喂给 GLM(`glm-5.3-flash`,OpenAI 兼容端点),按 5 维度 rubric 打分:

`trigger_quality`(触发可靠性)/ `clarity`(指令清晰度)/ `structure`(渐进披露)/ `config_external`(配置外置)/ `case_coverage`(用例覆盖)

**门槛**:加权均分 ≥3.5 且任一维度 ≥2.0,否则 CI 失败。

**增量纪律(省 API 费用)**:skill 内容自上次静态审查后未变更(按 git 最后提交日期比对,RESULTS.md 自身的回写不算内容变更、四象限实测小节不算审查记录)则自动跳过;手动触发时可勾选 `force` 强制全量审查。

**结果去向**:每个 skill 的 `evals/RESULTS.md`(追加式历史:日期/模型/5 维得分/结论/问题与建议)。CI 跑完自动 commit 回 main(`[skip ci]` 不触发其他 workflow)并上传 Artifact 备份;本地运行直接写文件。

**与四象限的关系**:静态审查验证"skill 写得好不好";四象限 A/B 实测验证"skill 用了有没有用"——后者需要带工具的 agent 环境(联网检索、文件落盘),按上文方法在本地/agent 会话跑,结果人工回填 RESULTS.md 的实测小节。两者互补,缺一不可。

环境变量(CI 走 GitHub Secrets/Variables):`GLM_API_KEY`(必填)、`GLM_MODEL`(默认 `glm-5.3-flash`,配 repo Variable `GLM_MODEL` 可覆盖)。`GLM_BASE_URL` 按端点自动选协议并决定计费池:`https://open.bigmodel.cn/api/paas/v4`(OpenAI 协议,**API 按量余额**)或 `https://open.bigmodel.cn/api/anthropic`(Anthropic 协议,**GLM Coding Plan 套餐额度**——注意会与编程工具共享 5 小时/周/月限额;Anthropic 端点若报模型不存在,把 `GLM_MODEL` 换成 `claude-*` 映射名再试)。

## 当前库内 skill 初始评估(设计级预判,待 A/B 实测)

| skill | 预判象限 | 依据 | 风险点 | 状态 |
|---|---|---|---|---|
| study/process-study-materials | Q1 偏 Q2 | 流程化显著减少漏译/撞号/外链遗漏,产物完整可验证(准确率↑);分块子代理翻译+网页构建 token 开销不小,靠渐进披露与术语表控制(效率持平或略降) | 长文翻译 token 成本;HTML 构建一次成型率 | 待按 evals/cases.md 实测 |
| study/zpd-daily-article | Q1 偏 Q2 | 按最近发展区选题、避免重复、按检验结果调难度,并要求实际打开核对来源与三道非开放检验题(准确率↑);读记录、联网核实链接和写文章会增加 token 与耗时(效率略降) | 无记录时编造学习历史、把搜索摘要或未打开链接当已核实来源、网络受限或检索通道超时导致核实失败,或与 process-study-materials 混淆 | 待按 evals/cases.md 实测 |
| research/domain-research-weekly | Q2 | 去重纪律+固定检索词显著提升召回与信噪比、杜绝旧闻充数(准确率↑);多源巡检天然耗 token(效率↓),靠档案收敛源列表与"只打增量"缓解 | 检索轮次过多时 token 超支 | 待按 evals/cases.md 实测 |
| automl/eda-feature-scan | Q1 | 脚本化两阶段扫描防漏扫/混扫(test.csv 混入等),产物即配置可直接复用(准确率↑);token 开销与手写 EDA 相当(效率≈) | 大数据 scan 的运行时长 | 待实测 |
| automl/feature-engineer | Q1 | 泄漏安全(只在 train 上 fit)防手搓泄漏,基线特征开箱即用(准确率↑);省手写代码(效率↑) | 任务特定特征仍需手写,期望管理 | 待实测 |
| automl/review-experiment | Q1 | 结构化实验日志防重复实验、指标演化可追溯(准确率↑);记录开销极小(效率≈) | 依赖 agent 纪律性提交 review | 待实测 |
| code-cleanup/remove-deadcode | Q2 | LSP 引用验证显著降低误删率(准确率↑);五阶段+并行子代理 token 开销高(效率↓) | 无 LSP 环境降级后的误删风险 | 待实测 |
| code-cleanup/cleanup-sprint | Q2 | 清单覆盖面广防漏项、基线保护防破坏(准确率↑);全类别过一遍耗 token(效率↓) | 与 remove-deadcode 的分工混淆 | 待实测 |
| code-cleanup/code-simplification | Q1 偏 Q2 | 去过度设计显著降理解成本、防行为变更(准确率↑);五原则约束+增量验证 token 略增(效率≈) | "行为不变"的判定在缺测试仓库依赖人工 | 待实测 |
| prompt/term-prompt-optimizer | Q1 偏 Q2 | 先诊断模糊维度再给少数控制杆术语+可复制升级版,减少“差不多但不是我想要的”(准确率↑);讲解与自检会增加少量 token(效率略降) | 过触发到已具体任务,或术语变成百科罗列 | 待按 evals/cases.md 实测 |

> 预判不代替实测:全部标注"待验证",实测后回填本表并在各自 `evals/RESULTS.md` 留痕。

## evals/cases.md 模板

```markdown
# 评估用例集(<skill-name>)

## 用例 N:<一句话场景>
- prompt: <用户真实口吻的输入,含具体路径/URL/口误更佳>
- 期望:
  - <可观察的产物/行为断言>
  - ...
- 反例(出现即扣分):
  - <常见跑偏>
- rubric(0-5):
  - 5 = 全部期望满足且无反例
  - 3 = 核心产物正确但有遗漏(如漏段/未列产物路径)
  - 0 = 核心产物缺失或错误
- 记录: token / 耗时 / 次数(≥3 取均值)
```
