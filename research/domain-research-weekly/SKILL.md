---
name: domain-research-weekly
description: 通用领域周期调研流水线：按用户配置的领域档案（检索词、媒体源、GitHub/X/B站/任意网址 watchlist）多源检索 → 去重只写增量 → 分篇笔记 → 合并图文周报 → 发布飞书知识库+看板 → 群通知。适用于任何领域（AI硬件、具身智能、新能源、竞品、学术方向…）。Use when 用户说 周报/例行调研/追踪某领域最新进展/每周调研/digest/weekly research/帮我盯住某个领域，或要求增删调研源、新建领域档案。Not for 一次性单条检索、非周期性的普通问答。
license: MIT
metadata:
  version: "1.2"
  owner: Scc_hy
  lineage: 由 ai-hw-weekly（ai_add_everything，2026-09 固化）通用化重构而来
---

# 领域周期调研（domain-research-weekly）

目标：把"某领域本期发生了什么"做成**可追溯的图文周报**——每条结论有出处、英文保留原文与译文、去重只写增量、全部调研地址入附录。

## 领域档案（用户可配置的源列表）——每次先读这里

所有可变配置都在**项目内**的领域档案里，不在本 skill 内（skill 升级不碰用户配置）：

```
research/domains/<domain>.md     ← domain 是领域 slug，如 ai-hardware、solid-state-battery
```

运行任何步骤前：

1. 档案**存在** → 读它，一切源列表/检索词/发布目标**以档案为准**（即使与本文档示例不同）
2. 档案**不存在** → 进入交互式建档（见下），经用户确认落盘后再继续

**交互式建档**（新领域，只需一次）：

1. 问用户三件事：领域名与 slug、关注重点（什么样算信号、什么算噪音，示例（固态电池）："本期有哪些量产时间线变化、新装机公告、材料体系突破？"）、调研周期（默认每周）
2. 联网调研该领域的可靠信息源：官方博客/账号、主流媒体报道、核心开源仓库、社区（B站/Reddit/HN 等）——**每个候选源附一句话理由与可信级别**，让用户能快速取舍
3. 按模板（`assets/domain-profile-template.md`）生成档案草稿，请用户过目增删后落盘；后续只需说"加源 xxx / 删源 xxx / 把检索词换成 xxx"，直接改档案即可，下一期生效
4. 换领域示例：`固态电池` → 官方源（宁德时代/丰田 newsroom）、期刊/预印本追踪、核心仓库（开源电池仿真）、行业媒体（Battery-News 等）、X 学术账号——建档逻辑完全同 AI 硬件示例

现成完整示例见 `assets/domain-example-ai-hardware.md`（AI+硬件，源列表经长期实战验证）。

**档案核心字段**（完整模板见 `assets/domain-profile-template.md`）：

| 字段 | 作用 |
|---|---|
| `domain` / `title` | slug 与显示名 |
| `cadence` | 调研周期，默认 weekly |
| `focus_questions` | 本领域要回答的关键问题——检索围绕问题建覆盖面，而不是什么都盯 |
| `queries_fixed` | 每期必跑的兜底检索词（防主线被资本类新闻占满漏掉发布类大事） |
| `media_sources` | 媒体白名单（中/英分组，标注可信级别） |
| `github_watchlist` | repo 列表（每期对比 stars/pushed_at 基线） |
| `x_watchlist` | X 账号列表（每期对比最新推文日期） |
| `video_sources` / `extra_urls` | 视频源与任意其他网址列表（官方 newsroom、博客、周报聚合页…） |
| `publish` | 发布目标：凭证 env 文件、wiki 空间/节点、看板 app/table、通知群 chat_id；留空或 `none` = 纯本地模式（首次询问一次，拒绝后不再问） |
| `known_notes` | 口径纪律等长期备注 |

## 产出物（每期）

1. `research/notes/<domain>-<YYYY-MM>/`：本周期分篇笔记（含历史，不覆盖）
2. `research/markdown/<domain>-<YYYY-MM-DD>-w<N>.md`：周报（模板 `assets/report-template.md`）
3. `research/data/reports.json`：追加索引条目
4. 发布（档案 `publish` 已配置时）：飞书 wiki 挂载 + 看板加行 + 群通知

## 执行步骤

### 1. 定周期与已知集合（去重纪律——硬规则，省 token 也省读者时间）

- 本周期 = 最近 `cadence` 天；周报编号 N = 本年第几周；`mkdir -p` 本期 notes/repos 目录
- **先查旧，再查新**：读上期周报全文 + `grep -r` 遍历 `research/notes/` 与 `research/markdown/`，列出已记录事实与已引用 URL（上期附录就是现成清单）
- 检索只打增量：所有搜索带时间过滤（如 oneWeek）；已在已知集合里的文章/URL 直接跳过不抓全文
- X 账号与上期记录的最新推文日期比对——无新推文整个账号跳过；GitHub 项目 stars/pushed_at 与上期数字比对——无实质变化一行带过，README 无变化不重读
- 写入前自查每条候选事实："上期是否已有？"——已有→丢弃；有新进展→`[进展更新]`；全新→`[新增]`（周报事实区每条必带其一）
- 笔记不重复建：同主题后续动态追加进原笔记"更新记录"，新主题才开新文件
- 全域无实质增量（罕见）→ 输出"本期无重大增量"极简周报，**不要为凑字数重复旧闻**

### 2. 多源检索（并行 3-4 路）

- 检索词 = 档案 `queries_fixed` 全部 + 本期焦点临时词；中文源、英文源各至少 1 路
- 媒体白名单（档案 `media_sources`）优先；白名单外的高价值来源出现时，周报照录但标注口径
- **信号 vs 噪音**：只留能回答 `focus_questions` 的事实；融资/资本类除非改变格局，否则合在一段带过
- 值得深挖的文章抓全文（SPA 页面抓 .md 版）

### 3. GitHub / X / 视频 / 自定义网址巡检

- **GitHub**：`https://api.github.com/repos/<repo>` 批量查 stars/forks/pushed_at/desc，与上期比对记录增量；新项目 `git clone --depth 1` 到本期 repos 目录；发现值得长期盯的新热点 → 建议加入档案 `github_watchlist`（交互会话经用户确认；无头时标 `[待确认]`）
- **X**：逐号抓 `https://x.com/<handle>` 主页（未登录可用），提取日期+推文原文（英文附中文译文）；只记录与领域相关的；官方推文标 `[已确认·官方推文]`
- **视频/extra_urls**：按档案列表逐个巡检，记录更新与社区信号（如播放量级）

### 4. 写分篇笔记

- 每篇 `NN-<slug>.md`（NN 从 01 递增，接续上期最大编号）
- 结构：来源（URL/发布日期/访问日期/类型）→ 原文要点（英文原文+译文，中文摘录）→ 小结（我的理解）→ 与调研的关联
- **口径纪律**：官方=已确认；厂商自测/传闻=标注口径；死链如实记录并计数

### 5. 合并周报

- 结构沿用 `assets/report-template.md`
- **完整性铁律**：发布版与本地版**内容一致、不删减**——"概况清晰、总结完整"优先于"简短"，宁长勿缺（用户明确反馈过）
- 每份报告至少 2 张 mermaid 图（架构用 flowchart TD、流程用 flowchart LR），每图带文字导语
- front matter：`status: 进行中` + title/owner/updated/tags/summary（发布转换会用到）

### 6. 发布与通知（可选——不配置即纯本地模式，飞书是增强项不是依赖项）

**发布前置检查**（按序，任一不满足按右侧处置，本地周报照常产出）：

| 检查 | 交互会话 | 无头运行 |
|---|---|---|
| 档案 `publish` 段为空 | 首次询问一次"要不要接入飞书发布？"——要 → 走接入引导（`references/feishu-publishing.md` 首节）；拒绝 → 档案写 `publish: none`（注明日期），此后不再问 | 直接本地模式 |
| 档案 `publish: none` | 不问、不推，结束摘要一句"未推送飞书（已选不接入）" | 同左 |
| `lark-cli` 未安装/未授权（`lark-cli auth status`） | 引导：`npm i -g @larksuite/cli` → `lark-cli auth login`（设备码，任意设备浏览器可开） | 本地模式 + 摘要标注"需人工配置飞书后补推" |

**接入引导**（详见 `references/feishu-publishing.md` 首节）：装 lark-cli → 授权 → `wiki +space-list` 选空间 → `+node-list` 选/建挂载节点 → 空间/节点/env/chat 写进档案 `publish` 段 → 试推一期验证。

**已配置且检查通过时**：

- 飞书版先转换：`python3 scripts/md2feishu.py <src.md> <out.md> [日期] [状态] [标题]`（front matter → 基本信息表格、mermaid → 渲染图片）
- 发布链路（lark-cli 首选 → MCP 兜底 → REST 及各环节已知坑）详见 `references/feishu-publishing.md`，发布前必读
- 群通知：`bash scripts/notify.sh "消息文本" [chat_id]`（凭证走档案 `publish` 指定的 env 文件，600 权限）

**本地模式**（未配置/用户拒绝/凭证不可用）：周报与笔记照常产出落盘，结束摘要注明"未推送飞书（原因）"，本地产物不受任何影响。

群通知的消息模板见 `references/troubleshooting.md`。

### 7. 定时无头运行

- crontab 入口 `scripts/run.sh`（项目目录与调用命令可用环境变量覆盖，见脚本头部）
- 无交互：所有决策自行判断（来源可信度、取舍），存疑标 `[待核实]` 留给周内人工复核
- 发布凭证过期是**预期模式**：优先走令牌刷新窗口内的通道；全部过期 → 本地产物照常完成，结尾**明确标注需人工重授权**，不降级用 tenant token 建文档（应用建的文档用户无法移动）
- 结束时输出运行摘要（成功/跳过/需人工项）写入日志末尾

## 故障处理

症状→处置速查表（飞书令牌失效、导入失败、mermaid 降级、API 限流、死链、X 抓取失败）见 `references/troubleshooting.md`。

