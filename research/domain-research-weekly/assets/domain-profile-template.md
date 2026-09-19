# 领域档案模板（domain profile）

复制本模板到 `research/domains/<domain>.md`，填完后即可运行周期调研。
交互式建档时：先问用户领域/关注重点/周期，联网调研候选源并附理由，生成草稿请用户确认增删。

---

```markdown
# 领域档案：<显示名>

- domain: <slug>            # 如 ai-hardware，用于目录名与文件名前缀
- title: <显示名>            # 如 AI+硬件
- cadence: weekly           # weekly | biweekly | daily
- created: <YYYY-MM-DD>
- updated: <YYYY-MM-DD>

## focus_questions（本领域要回答的关键问题）

检索围绕这些问题建覆盖面；不能回答任何一条的动态默认是噪音。

1. <问题 1，如：端侧模型在消费硬件上的落地进度？>
2. <问题 2，如：有哪些新开源项目值得跟进？>

## queries_fixed（每期必跑的兜底检索词）

主线检索词之外**必须**再跑一轮这组通用词，防主线被资本/八卦类新闻占满时漏掉发布类大事。

- <中文词，如：具身智能 发布>
- <英文词，如：AI hardware launch open source>

## media_sources（媒体白名单）

### 中文（可信级别：官媒=高，行业媒体=中）
- <源名>：<一句话说明关注点>

### 英文
- <源名>：<一句话说明关注点>

## github_watchlist（每期对比 stars/pushed_at 基线）

- <org/repo>：<一句话理由>

## x_watchlist（每期对比最新推文日期）

- @<handle>：<一句话理由>

## video_sources / extra_urls（任意其他网址列表）

- <URL 或 UP 主>：<类型与关注点>

## publish（发布目标；留空或 none = 纯本地模式）

> 未配置时交互会话会询问一次是否接入；拒绝则把本段改为 `publish: none（<日期> 用户选择不接入）`，之后不再问。
> 接入引导见 skill 的 `references/feishu-publishing.md` 首节。

- env_file: <凭证文件路径，600 权限，含 BOT_ID/BOT_SECRET/DEFAULT_CHAT_ID 等>
- wiki_space: <space_id>
- wiki_node: <挂载节点 token，如"01-进行中">
- board_app: <base app token>  /  board_table: <table id>
- notify_chat: <chat_id>
- link_domain: <文档链接必须使用的域名，如 https://<tenant>.feishu.cn>

## known_notes（长期备注）

- <口径纪律、历史教训等>
```

---

**维护规则**：
- 用户说"加/删源、换检索词、改发布目标"→ 直接编辑本档案，下一期生效，不需要动 skill
- 每期发现值得长期盯的新热点 → 加进对应 watchlist（交互会话先经用户确认；无头时在周报标 `[待确认]`，下周人工确认）
- 上期基线数据（stars 数、最新推文日期）不记在档案里，以各期周报/笔记为准
