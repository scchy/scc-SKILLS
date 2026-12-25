# 兜底联网脚本用法（websearch.py）

`scripts/websearch.py` **只在兜底场景使用**：宿主没有原生检索/网页读取工具、原生工具持续报错不可用，或在只能调用 `run_skill_script` 的 ADK 沙箱里执行。宿主有 WebSearch、FetchURL 或等价原生工具时，直接调原生工具，不要先跑本脚本。

## 定位与能力边界

- **纯标准库可跑，无第三方硬依赖**：`ddgs` 仅在运行解释器已安装时自动用于增强网页搜索；没装时自动回退到标准库解析的 Bing RSS。支持 Python 3.8+，不写死任何本机解释器路径。
- **内置的是通用通道，不是平台爬虫**：脚本不直连 B 站搜索 API 或 X API（前者易触发 412 风控，后者需 Bearer 凭证且常受网络限制）。B 站 / X 定向查找用 `--site` 走网页检索索引并严格过滤站外域名，或者回到宿主原生工具。
- **输出契约**：stdout 只输出单行紧凑 JSON；成功 `"status": "ok"`（含 `"engine"`、`"count"`），失败 `"status": "error"`、`"error"` 且退出码非零。非零退出或 `"error"` 一律按未取到结果处理；出现 `"warning"` 字段时先读提示（如回退到了 Bing、时间窗未严格过滤）再判断是否采信。日志走 stderr，代理走环境变量 `HTTP_PROXY` / `HTTPS_PROXY`。

## 三种模式与参数

| 参数 | 适用模式 | 说明 |
|---|---|---|
| `--mode` | 全部（必填） | `search`（网页检索）、`papers`（学术文献检索）、`fetch`（抓网页正文） |
| `--query` | `search` / `papers` | 检索关键词（必填，非空） |
| `--site` | `search` | 逗号分隔的限定域名（如 `bilibili.com` 或 `x.com,twitter.com`）。对每个域生成 `site:域名 关键词` 检索，并**严格按域名白名单过滤结果**；若搜完站外过滤后为 0 条（常见于部分引擎忽略 `site:` 语法），返回非零退出码和 `status: "error"`，此时改用宿主原生检索工具 |
| `--n` | `search` / `papers` | 返回条数 1–50（默认 `search` 8 条、`papers` 5 条） |
| `--freshness` | `search` / `papers` | 时间窗：`d` 1 天、`w` 7 天、`m` 30 天、`y` 365 天（前沿主题建议 `y`） |
| `--engine` | `search` | `auto`（默认：有 `ddgs` 用 `ddgs`，失败回退 Bing RSS）/ `ddgs` / `bing` |
| `--source` | `papers` | `auto`（默认：Crossref 失败回退 arXiv）/ `crossref` / `arxiv` |
| `--url` | `fetch` | 要打开的 `http(s)` 地址（必填） |
| `--max-chars` | `fetch` | 返回正文最大字符数（默认 6000，范围 1–50000） |

补充说明：

- **`papers` 通道**：Crossref 覆盖全学科正式出版物，返回 DOI 链接、标题、作者列表、发表日期（精确到年/月/日视元数据而定）、期刊/会议名和部分摘要；arXiv 返回预印本标题、链接、作者、发布日期和摘要。`--freshness` 对这两个源都按真实日期过滤。拿到结果后仍需 `--mode fetch` 或原生工具打开链接核对正文（DOI 跳转后的落地页、出版社全文页或 arXiv `/abs/` 页）。
- **`fetch` 通道**：自动解压 gzip/deflate 响应、按响应头或 `<meta charset>` 解码，剥离脚本/样式并按段落换行，同时返回 `meta_description`（如有，对应 B 站视频简介或文章摘要）和 `meta_published_time`（如有）。遇到 PDF/二进制等非网页 Content-Type、或正文抽取不足 80 字符（登录墙、纯 JS 空壳页）时报错退出。**`meta_description` 只是简介，不能替代正文核对**；若 `truncated: true` 且引用点靠后，可调大 `--max-chars` 重新抓取。
- **B 站 / X 平台纪律**（与 `SKILL.md` 一致）：B 站视频标题和简介不等于视频里的论述；X 的 `snippet` 只是搜索索引片段，不等于完整推文。这两类链接即使用脚本或原生工具返回了搜索结果，也必须实际打开读到对应正文才可作为已核实来源引用。

## 本地直接运行（兜底场景）

`<skill_dir>` 为本 skill 目录，`python3` 可换为任意 Python 3.8+ 解释器：

```bash
python3 <skill_dir>/scripts/websearch.py --mode search --query "关键词" --n 8 --freshness y
python3 <skill_dir>/scripts/websearch.py --mode search --query "关键词" --site bilibili.com
python3 <skill_dir>/scripts/websearch.py --mode search --query "Vygotsky" --site x.com,twitter.com
python3 <skill_dir>/scripts/websearch.py --mode papers --query "zone of proximal development" --n 5 --freshness y
python3 <skill_dir>/scripts/websearch.py --mode fetch --url "https://arxiv.org/abs/1706.03762" --max-chars 6000
```

## ADK 沙箱调用（skill 文件不在沙箱文件系统）

不要在沙箱里执行 `python3 skills/...`；用 `run_skill_script` 传命名参数（键名为去掉 `--` 的参数名），读取模板用 `load_skill_resource`：

```python
run_skill_script(
    skill_name="zpd-daily-article",
    file_path="scripts/websearch.py",
    args={"mode": "papers", "query": "zone of proximal development", "freshness": "y", "n": "5"},
)
run_skill_script(
    skill_name="zpd-daily-article",
    file_path="scripts/websearch.py",
    args={"mode": "fetch", "url": "https://arxiv.org/abs/1706.03762", "max_chars": "6000"},
)
load_skill_resource(
    skill_name="zpd-daily-article",
    file_path="references/article-template.md",
)
```

脚本在临时目录执行，学习记录与文章落盘等持久数据 I/O 必须使用 `/work` 下绝对路径。沙箱若限制外网出口（请求报错或返回 `status: "error"`），回到宿主原生联网工具；原生工具同样不可用时，按 `SKILL.md`「核实失败时」规则缩减无法核实的内容并在文末如实说明。
