# 文档中心

本仓库文档采用 **GitHub 原生 Markdown**,不使用 docsify 等运行时文档站。以下是文档索引和方案调研结论。

## 索引

| 文档 | 内容 | 读者 |
|---|---|---|
| [CONVENTIONS.md](CONVENTIONS.md) | Skill 编写与仓库规范(单一规范来源) | 新增/修改 skill 前必读 |
| [evaluation.md](evaluation.md) | 评估框架:确定性门禁、AI 静态审查、A/B 实测 | 需要证明 skill 实际价值时 |
| [../AGENTS.md](../AGENTS.md) | 仓库开发规则执行摘要 | 所有贡献者 |
| [../agents-md-templates/](../agents-md-templates/) | 可复制到其他项目的 AGENTS.md 模板 | 任何项目的使用者 |

## 文档方案调研结论(2026-12)

高 star 项目的文档方案分两派:

- **大型/多版本项目**用静态文档站:[Docusaurus](https://github.com/facebook/docusaurus)(Meta,功能最全,支持版本化与 i18n)、[VitePress](https://github.com/vuejs/vitepress)(Vite 生态,冷启动与构建快)、[Material for MkDocs](https://github.com/squidfunk/mkdocs-material)(Python 栈,内置搜索体验好)。参考 [2026 文档平台对比](https://www.mintlify.com/library/best-documentation-platforms-for-open-source-projects)。
- **同规模的 skill/配置类仓库**(如 anthropics/skills、各类 awesome list)直接用 GitHub 原生 Markdown:README 即着陆页,`docs/` 放深度文档。零构建、零部署、PR 内可评审,链接由 CI 检查防腐化。

本仓库当前选择后者:

- skill 内容本身就在各自目录的 `SKILL.md`/`references/` 里,文档站只会多一层同步成本;
- 质量信号(CI badge、评估结果)在 GitHub 页面上原生可见,无需外迁;
- 无独立域名与多语言站点需求。

**迁移触发条件**(满足其一再考虑文档站,首选 VitePress 或 MkDocs Material,不用 docsify——其运行时渲染不利于 SEO 且生态活跃度落后于前两者):

1. skill 数量超过约 50,README 索引不再可扫读;
2. 需要跨版本文档(如 skill 规范 v1/v2 并存);
3. 需要全文搜索或面向非 GitHub 用户发布。
