# 飞书发布链路（发布前必读）

发布目标全部来自领域档案的 `publish` 段（见 `assets/domain-profile-template.md`）；
本文档是接入引导与链路细节、历史踩坑，不绑定具体租户——换团队只改档案。
**不接入也完全合法**：`publish: none` 或留空 = 纯本地模式，周报照常产出。

## 首次接入引导（setup，交互会话用）

用户同意接入后按序执行，每步成功再进下一步：

1. **装 CLI**：`command -v lark-cli || npm install -g @larksuite/cli`
2. **授权**：`lark-cli auth login`——设备码模式，链接任意设备浏览器可开（无头/远程机友好）；`lark-cli auth status` 确认
3. **选空间**：`lark-cli wiki +space-list` 列出可访问空间，让用户挑
4. **选/建挂载节点**：`lark-cli wiki +node-list --space <space_id>`；没有合适的用 `+node-create` 新建
5. **（可选）看板与通知群**：看板 app/table 与通知 chat_id、通知 bot env 文件——由用户从飞书后台/群设置提供，没有就留空（跳过看板/通知，只发文档）
6. **写档案**：把 space/node/env/chat 填进领域档案 `publish` 段；用户明确不接入时写 `publish: none`（注明日期），避免每期重复问
7. **试推验证**：拿本期（或上期）周报走一遍完整发布链路，成功即接入完成

## 1. 本地版与飞书版的格式分流

- **本地 md（唯一数据源）**：保留 mermaid 代码块——编辑器/GitHub Pages 原生渲染
- **飞书版**：飞书 docx **不渲染 mermaid 代码块**（显示为纯代码），导入前必须转换：

```bash
python3 scripts/md2feishu.py <src.md> <out.md> [报告日期] [状态] [标题覆盖]
```

脚本做两件事：① front matter → 「基本信息」表格；② ```mermaid``` 块 → mermaid.ink
云渲染图片 URL（`![图N](https://mermaid.ink/img/<b64>?type=png)`），飞书导入器会下载图片
并嵌入为图片块。

- **隐私取舍**：图内容（mermaid 代码）会发送到公共渲染服务 mermaid.ink——已知取舍，
  不能接受就不发布含图版或手动贴图
- **已知坑**：
  - mermaid.ink 拦 Python urllib 默认 UA（403）——脚本已带 UA 头，改脚本时别删
  - 导入偶发 "Document import failed"——重试一次即可
  - 预验证失败时脚本自动降级：保留 mermaid 代码块 + stderr 警告，不阻塞发布

## 2. 通道优先级

1. **lark-cli（首选，一条命令 = 导入 + 挂载）**：

```bash
lark-cli docs +create --doc-format markdown --content @<转换稿> \
  --title "<报告标题>" --parent-token $WIKI_NODE --as user
```

2. **MCP 链备用**：`docx_builtin_import`（useUAT）→ `wiki_v2_spaceNode_moveDocsToWiki`
   挂节点 → `wiki_v2_space_getNode`（token=obj_token, obj_type=docx）反查
   （builtin 通道对超长附录无失败记录；偶发 import failed 重试一次）
3. **REST 链兜底**：tenant token → drive upload_all → import_tasks → wiki move；
   上传限流 404 = 隔天重试、间隔 ≥4s；附录超长表用精简版附录

### lark-cli 要点

- 全局安装（如 `~/.npm-global/bin/lark-cli`），配置 `~/.lark-cli/config.json`；
  用户身份授权后令牌自动刷新（刷新窗口约 7 天）——**无头定时任务在窗口内可免浏览器**
- 彻底过期重跑 `lark-cli auth login --recommend`：设备码模式，链接任意设备浏览器可开，
  无头/远程机友好
- 高频命令：`wiki +space-list` / `drive +search --query <kw>` /
  `docs +fetch --doc <URL> --doc-format markdown` / `base +record-list --base-token <> --table-id <>`
- 兜底：`lark-cli api GET/POST <path>` 直通全部 API；`lark-cli schema <方法名>` 查参数
- 注意：写看板用户身份仍会 91403（见下）；高危写命令需 `--yes`；写操作先 `--dry-run`

## 3. 看板加行

- 用 **bot tenant token + REST** 写（用户身份写报 91403——base 权限设计如此）
- REST 写 text 类字段（标题/负责人/审核人/摘要）用**纯字符串**，不能写
  `[{"text":...}]` 数组（那是搜索返回的富文本格式，写入报 1254060 TextFieldConvFail）
- 行内容：标题 / 状态=进行中 / 链接 = 档案 `link_domain` 域名下的 wiki URL

## 4. 群通知

```bash
bash scripts/notify.sh "消息文本" [chat_id]
```

- 走档案指定的通知 bot env 文件（BOT_ID/BOT_SECRET/DEFAULT_CHAT_ID，权限 600）
- **链接域名必须匹配群所在租户**：发企业群的链接必须用企业域名，跨租户打不开——
  这条是用户实际纠正过的（2026-08-30），不要犯第二次

## 5. 凭证过期的处理顺序（无头周六跑的预期模式）

1. MCP user_access_token 过期（约 2h 有效期，定时触发时大概率已过期）→ 改走 lark-cli
   （令牌 7 天刷新窗口内可免浏览器完成导入/挂载）
2. lark-cli 令牌也过期 → 跳过飞书步骤，本地产物照常完成，发群提醒
   "需人工重授权 + 次日补挂"
3. **不要**降级用 tenant token 建文档——应用建的文档用户无法移动

## 6. 历史时间线（为什么是现在这套流程）

| 日期 | 事件 |
|---|---|
| 2026-08-24 | 完整调研实践固化为 ai-hw-weekly；crontab 周六 23:00 无头触发（--dangerously-skip-permissions 为用户在会话中明确确认，仅用于该定时任务） |
| 2026-08-29 | 用户反馈：发布版与本地版内容一致、不删减，宁长勿缺 → 完整性铁律 |
| 2026-08-30 | mermaid → mermaid.ink 图片化方案上线（用户确认隐私取舍）；教训：固定检索词组防漏发布类大事；群通知链接必须用企业域名 |
| 2026-09-06 | 个人版停写、企业版为唯一目标；lark-cli 成为首选通道（#36 实战验证） |
