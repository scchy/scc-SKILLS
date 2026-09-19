# 飞书推送(可选功能)——接入引导与推送流程

默认不推送;未配置时 skill 保持纯本地,完全合法。本文档只在用户主动要求接入时使用。

## 推送什么

每批材料处理完成后:

| 产物 | 推法 |
|---|---|
| 中文译文(`02-articles/*_ZH.md`) | `lark-cli docs +create --doc-format markdown --content @<file> --title "<NN_主题>" --parent-token $WIKI_NODE --as user` 转为飞书文档挂目标节点 |
| 讲解网页(`04-web/*.html`)、论文 PDF | `lark-cli drive +upload` 作为附件上传,或在文档里附云盘链接 |
| 关系表增量行 | 追加到译文文档开头的"本批材料"一节即可,不必单独建文档 |

推送失败不阻塞本地产物:报告里标注原因,产物已在本地,随时可补推。

## 接入引导(每步成功再进下一步,交互会话用)

1. **装 CLI**:`command -v lark-cli || npm install -g @larksuite/cli`
2. **授权**:`lark-cli auth login`——设备码模式,链接任意设备浏览器可开(无头/远程机友好);`lark-cli auth status` 确认
3. **选空间与节点**:`lark-cli wiki +space-list` 列出可访问空间让用户挑 → `lark-cli wiki +node-list --space <space_id>` 选挂载节点(没有合适的用 `+node-create` 新建)
4. **写配置**:把节点信息写入 `~/.config/study-record/feishu.env`(权限 600):
   ```
   WIKI_SPACE=<space_id>
   WIKI_NODE=<挂载节点 node token>
   ```
5. **试推验证**:拿一个已有译文(或本次产物)走一遍上面的推送命令,成功即接入完成

## 日常推送与故障

- 每批结束读 `~/.config/study-record/feishu.env`,存在即推,不存在即跳过并在报告提示一次
- `auth status` 显示令牌过期 → 引导用户重跑 `lark-cli auth login`(不要静默失败也不说明)
- `docs +create` 偶发 "Document import failed" → 重试一次;再失败检查 md 里图片/表格语法
- 用户明确表示以后不用飞书 → 把配置文件删掉或改名即可回到纯本地模式
