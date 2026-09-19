# 领域档案示例：AI+硬件（ai-hardware）

本示例由 ai-hw-weekly（2026-08~09 实战固化）迁移而来，源列表经过多期验证。
在 ai_add_everything 项目中使用时，可原样落到 `research/domains/ai-hardware.md`。

---

```markdown
# 领域档案：AI+硬件

- domain: ai-hardware
- title: AI+硬件
- cadence: weekly
- created: 2026-08-24
- updated: 2026-09-06

## focus_questions

1. 端侧模型在消费级硬件（眼镜/机器人/嵌入式）上的落地进度与新发布？
2. 具身智能/人形机器人的技术进展与开源生态？
3. 有哪些新开源项目值得跟进（可落地的小项目）？

## queries_fixed（每期必跑，防漏大事件）

- Hugging Face robot
- 具身智能 发布
- AI 硬件 发布 开源
- 人形机器人 新品

> 教训（2026-08-30）：主线被资本新闻占满时，Microduck 这类发布会被漏掉——这组通用词必须跑。

## media_sources

### 中文（官媒=高可信）
- 南方日报 / 广州日报：政策与产业链动向
- 证券时报 / 财联社 / 21财经：资本与发布快讯

### 英文
- Omdia / TrendForce：供应链与出货量数据
- Reuters / Axios / FT / SCMP / TechCrunch：国际发布与融资

## github_watchlist

- openclaw/openclaw · ggml-org/llama.cpp · 78/xiaozhi-esp32：端侧运行时/设备生态
- NVIDIA/Isaac-GR00T · NVIDIA/DreamDojo：机器人训练栈
- cactus-compute/cactus · OpenMind/OM1 · Bellman281/esp32-tinyLLM：端侧推理新锐
- huangjunsen0406/py-xiaozhi：小智生态逆向/扩展
- huggingface/lerobot · pollen-robotics/microduck · pollen-robotics/reachy2：开源机器人平台

## x_watchlist

- @Figure_robot @UnitreeRobotics @NVIDIARobotics：整机厂官方（发布=已确认）
- @deepseek_ai @OpenAI @AnthropicAI：模型侧动态
- @karpathy @huggingface @remicadene：一线研究者信号
- （@NVIDIAEmbedded 已停用，勿用）

## video_sources / extra_urls

- 虾哥（牛逼的小虾米）B站主页：中文社区生态流量观察（播放量级）

## publish

- env_file: ~/.config/aix/enterprise.env        # ENT_NODE_01~05 / ENT_BASE_APP / ENT_TABLE_ID
- notify_env: ~/.config/aix/notify-bot.env      # notify.sh 专用通知 bot（600 权限）
- wiki_space: 7677477747396021547               # 企业「AI+X团队调研中心」
- wiki_node: $ENT_NODE_01                       # 01-进行中
- board_app: $ENT_BASE_APP / board_table: $ENT_TABLE_ID
- notify_chat: oc_737bfd99eba01dbedf1bd5349d04a4f5   # AI+X调研群(New)
- link_domain: https://xcnk0utx8if7.feishu.cn   # 企业域名；群发链接绝不能用个人版域名

## known_notes

- 个人版 wiki（2026-08-30 前存量）停写、历史保留；新周报只挂企业版
- 周六 23:00 crontab 无头触发；凭证过期处理见 skill「定时无头运行」
```

---

## 迁移说明（相对原 ai-hw-weekly 的变化）

- 固定资产 ID（wiki/看板/群/域名）从 SKILL.md 挪进本档案的 `publish` 段——换团队/换租户只改档案
- WATCHLIST、固定检索词、媒体白名单原样保留
- 原第 8/8.5/9/10 节的发布链路与坑 → `references/feishu-publishing.md`
- 原 `md2feishu.py` / `notify.sh` / `run.sh` → `scripts/`
