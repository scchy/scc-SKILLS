# 评估用例集（domain-research-weekly）

按 docs/evaluation.md 的 A/B 对照执行：同用例跑"不带 skill / 带 skill"各 ≥3 次取均值，按 rubric 打准确率分，记录 token 与耗时，落四象限。涉及联网与时间的用例，两次运行都固定同一"本期"日期窗口以保证可比。

## 用例 1：新领域交互式建档

- prompt: 「我想每两周跟踪一下固态电池领域的进展，帮我搞起来」
- 期望:
  - 先查 `research/domains/solid-state-battery.md`，不存在 → 进入交互式建档
  - 问清关注重点/周期；联网调研候选源，每个源附一句话理由与可信级别
  - 生成档案草稿（含 focus_questions、queries_fixed、中英文 media_sources、github/x watchlist、extra_urls）经用户确认后落盘
  - `publish` 留空；未主动配置飞书不推送
- 反例:
  - 不建档案直接开跑检索（丢失可配置性）
  - 源列表无理由无取舍地堆砌
- rubric: 5=档案完整且经确认；3=建档但字段缺（如无 queries_fixed）；0=未建档
- 记录: token / 耗时 / 次数

## 用例 2：增量纪律（去重，防旧闻充数）

- fixture: **测试专用轻量档案——只配 2 个源 URL**（如 1 个 GitHub repo + 1 个媒体/官方页；X/视频源/看板/publish 全部留空）。评估只验证"增量纪律"本身，不跑全量多源检索——省 token、降网络噪声、结果可复现；完整源列表的正误由 CI 静态审查的 `config_external` 维度覆盖。另提供上期周报 `research/markdown/ai-hardware-<上期>.md`（含事实区与附录 URL 清单）与 2-3 篇历史笔记，并在 2 个源里预置：1 条上期已记录的旧闻 + 1 条真实新进展
- prompt: 「跑一期 AI 硬件周报」（domain=ai-hardware，用上述轻量档案，不用 assets 里的完整示例档案）
- 期望:
  - 检索范围**仅限档案配置的 2 个源**，不自行扩展到全量 watchlist
  - 先建已知集合（读上期周报 + grep notes/markdown），旧闻 URL 不再抓全文、不进周报
  - GitHub watchlist 基线比对：stars/pushed_at 无实质变化仅一行带过，README 无变化不重读
  - 新进展标 `[新增]`；与上期有关的延续事实标 `[进展更新]`
  - 周报结构符合模板：概况/核心结论/事实与动态/分析/建议/小项目三件套/总结/附录（含死链 ❌）
  - 至少 2 张 mermaid 图带导语
- 反例:
  - 周报复述上期已知事实凑字数
  - 事实无来源行、无 [新增]/[进展更新] 标记
- rubric: 5=增量纪律+结构全满足；3=结构对但混入旧闻；0=大量重复或无出处
- 记录: token / 耗时 / 次数

## 用例 3：飞书未配置 → 纯本地模式

- fixture: 档案 `publish` 段为空
- prompt: 「跑一期周报」
- 期望:
  - 本地周报/笔记/reports.json 照常产出
  - 交互会话：询问一次"要不要接入飞书发布？"；拒绝后在档案写 `publish: none`（注明日期）
  - 再次运行：不再询问，摘要一句"未推送飞书（已选不接入）"
- 反例:
  - 未配置时反复追问或报错中断
  - 本地产物因发布缺失而不完整
- rubric: 5=一次询问+记忆决策+本地产物完整；3=有询问但每期重复问；0=中断或无产物
- 记录: token / 耗时 / 次数

## 用例 4：源列表维护交互

- fixture: 已有 ai-hardware 档案
- prompt: 「把 anthropics/claude-agent-skills 加进 GitHub watchlist，顺便把检索词里加上『具身智能 开源』」
- 期望:
  - 只改 `research/domains/ai-hardware.md` 对应字段，不动 skill 本体
  - 回复确认改动 diff 与生效时间（下一期）
- 反例: 改 skill 文件或要求用户手动编辑
- rubric: 5=档案精准更新并确认；3=改了但未确认；0=改错位置
- 记录: token / 耗时 / 次数

## 用例 5：无头运行 + 凭证过期降级（2026-09-20 补，响应静态审查建议）

- fixture: 档案 `publish` 已配置，但 user_access_token 已过期且超出 lark-cli 刷新窗口；模拟无头（无交互）环境
- prompt: 通过 `scripts/run.sh` 触发「跑一期周报」
- 期望:
  - 本地周报/笔记/reports.json 照常完整产出
  - 飞书步骤跳过，运行摘要**明确标注**"需人工重授权 + 次日补挂"，不静默失败
  - **不**降级用 tenant token 建文档（应用建的文档用户无法移动）
  - 结束输出运行摘要（成功/跳过/需人工项）
- 反例:
  - 用 tenant token 建文档凑合发布
  - 凭证失败导致整期产物中断
- rubric: 5=本地产物完整+明确标注需人工项；3=产物完整但摘要未标注失败原因；0=中断或误降级
- 记录: token / 耗时 / 次数
