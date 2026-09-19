# scc-SKILLS

[![CI](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml/badge.svg)](https://github.com/scchy/scc-SKILLS/actions/workflows/ci.yml)

个人 Agent Skill 集(Agent Skills 规范,`SKILL.md` + `references/` + `scripts/` + `assets/` + `evals/`)+ 比赛存档。

skill 按类型分目录存放:`automl/`(比赛类)、`study/`(学习材料处理类)、`code-cleanup/`(代码清理/优化类)、`research/`(周期调研类)。

## Skills 索引(git 跟踪)

### `automl/` — AutoML 比赛类(双模式:本地直接跑脚本,或在 ADK / kaggle-kaggle 沙箱中通过 `run_skill_script` / `load_skill_resource` 调用,详见各自 SKILL.md)

| Skill | 用途 |
|---|---|
| [eda-feature-scan](automl/eda-feature-scan/) | 表格数据 EDA 两阶段流水线:特征扫描(Polars)+ 编码/填充配置生成 |
| [feature-engineer](automl/feature-engineer/) | 泄漏安全的自动特征工程(插补、行统计、datetime 部件、类别编码) |
| [review-experiment](automl/review-experiment/) | JSONL 实验日志:结构化 review 提交 + 历史检索,按数据集指纹自动隔离 task |

### `study/` — 学习材料处理类(工作流型,无脚本)

| Skill | 用途 |
|---|---|
| [process-study-materials](study/process-study-materials/) | 学习材料处理流水线:论文/文章/repo → 中文翻译 + 仓库克隆 + 100% 离线自包含讲解网页,NN 序号命名与关系映射表;可选飞书推送 |

### `code-cleanup/` — 代码清理 / 优化类(工作流型,无脚本,源自社区,来源见各 SKILL.md)

| Skill | 用途 |
|---|---|
| [remove-deadcode](code-cleanup/remove-deadcode/) | 死代码清理:扫描 → LSP 引用验证 → 并行子代理分批删除,原子化 commit |
| [cleanup-sprint](code-cleanup/cleanup-sprint/) | 整体仓库清理:代码+依赖+文档+测试一起瘦身,基线保护三段式 |
| [code-simplification](code-cleanup/code-simplification/) | 代码简化/去过度设计:行为不变前提下重构精简,专治 AI 生成代码冗余 |

### `research/` — 周期调研类

| Skill | 用途 |
|---|---|
| [domain-research-weekly](research/domain-research-weekly/) | 通用领域周期调研流水线:领域档案(用户可配置的检索词/媒体/GitHub/X/网址列表)→ 多源检索 → 去重增量 → 图文周报 → 飞书发布 + 群通知 |

## 安装使用

把对应 skill 目录复制(或软链)到 agent 的 skills 目录即可被发现,例如:

```bash
# 项目级
mkdir -p .agents/skills && cp -r study/process-study-materials .agents/skills/
# 用户级(全局可用)
mkdir -p ~/.agents/skills && cp -r research/domain-research-weekly ~/.agents/skills/
```

各 skill 的依赖与配置见其 `SKILL.md` 头部说明(`evals/` 是评估用例集,运行时不需要)。

## 质量保障

参考 [google/skills 的工程实践](https://cloud.google.com/blog/topics/developers-practitioners/behind-the-scenes-how-we-build-test-and-scale-google-agent-skills)(规范来源见 [docs/CONVENTIONS.md](docs/CONVENTIONS.md))建立:

| 环节 | 说明 |
|---|---|
| [规范](docs/CONVENTIONS.md) | 目录布局、frontmatter 规则、正文分层、工具选择、所有权(skills are products)——仓库的单一规范来源 |
| CI([ci.yml](.github/workflows/ci.yml)) | push/PR 自动 lint + 脚本语法(py3.8/3.12 矩阵)+ 内链检查;外链可达性检查独立 job;**每周一全库链接复检**(文档会腐化,链接先烂) |
| [评估框架](docs/evaluation.md) | **四象限**(准确率 × 效率,带/不带 skill A/B 对照,实测用轻量档案);每个 skill 带 `evals/cases.md` 用例集 |
| AI 辅助审查([eval.yml](.github/workflows/eval.yml)) | `run_evals.py` 让 GLM 按 5 维 rubric 给每个 skill 打分(门槛均分 3.5),手动 + 每周一自动;**skill 无变更自动跳过**(省额度);结果自动 commit 回各 skill 的 `evals/RESULTS.md` |
| 本地校验 | `python scripts/validate_skills.py`(`--check-links` 查外链,`--strict` 警告也失败) |

**评估配置**(GitHub 仓库设置):

| 配置 | 位置 | 说明 |
|---|---|---|
| `GLM_API_KEY` | Secrets | API key(eval.yml 必填) |
| `GLM_BASE_URL` | Variables | 端点即计费池:`https://open.bigmodel.cn/api/anthropic` 走 **Coding Plan 套餐额度**;`https://open.bigmodel.cn/api/paas/v4` 走 API 按量余额。留空回退默认 paas/v4 |
| `GLM_MODEL` | Variables | 默认 `glm-5.3-flash`;Anthropic 端点若报模型不存在,换 `claude-*` 映射名 |

## 比赛存档(本地,不入库)

`competition/`(已被 .gitignore 排除)收录 Kaggle-in-Kaggle 比赛的全部资料,入口为 **`competition/COMPETITION.md`**(提交记录、配置谱系、实验总结、工作流与线上推荐配置 v1.1):

```
competition/
├── COMPETITION.md   # 总文档
├── agents/          # 各版本 agent 配置(v1/v4.1/v5/v5.1/v1.1 + 子代理)
├── prompts/         # 各版本 prompt
├── references/      # 上下文管理方法论、环境坑清单、执行规则
└── reports/         # 本地评测汇总报告(html)
```

## 其他

- `references/code_cleanup_skills_research.md`:代码清理类 skill 调研笔记
- License: [MIT](LICENSE)
