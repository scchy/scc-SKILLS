# 求职 / 找工作类 Skill 调研

> 调研日期：2026-08-19
> 主题：社区中用于求职（简历、面试、职位搜索、公司调研）的 Agent Skill 现状

## 总览

求职方向的 skill 生态活跃，中文圈有不少针对国内求职环境的项目。按求职流程分五类：

1. **简历优化** — 数量最多，主流是"JD 定向优化 + 成就叙事改写"
2. **面试准备** — JD 匹配分析、预测面试题、模拟拷打
3. **职位搜索 / 投递自动化** — 较少，多为商业产品
4. **公司调研** — 面试前尽调目标公司
5. **集合 / 导航** — skill 收集仓库与指南

---

## 一、简历优化类

| Skill | 来源 | 特点 |
|---|---|---|
| resume-optimizer | [wyh0626/resume-optimizer](https://github.com/wyh0626/resume-optimizer)（[阮一峰周刊推荐](https://github.com/ruanyf/weekly/issues/9640)） | 中文。AI 扮演严格简历审计官，"所以呢？"拷问法逐条审查，把职责描述改成成就描述（STAR/CAR 法则）。五步流程：初筛定论 → 逐项审查 → 修改蓝图 → 完整改写 → 行动清单 |
| resume-ats-linkedin-optimizer | [artificialguybr/resume-ats-linkedin-optimizer](https://github.com/artificialguybr/resume-ats-linkedin-optimizer) | 英文。针对 ATS 系统（Workday、Greenhouse）解析优化；覆盖简历构建、JD 定向裁剪、LinkedIn 主页优化 |
| ats-resume-agent | [NullSpace-BitCradle/ats-resume-agent](https://github.com/NullSpace-BitCradle/ats-resume-agent) | **Zero fabrication**：简历每句话必须能溯源到真实经历文档，防止 AI 瞎编；输出 LaTeX PDF |
| ResumeSkills | [Paramchoudhary/ResumeSkills](https://github.com/Paramchoudhary/ResumeSkills) | skill 合集仓库，含 resume-ats-optimizer、interview-prep-generator 等多个子 skill |
| resume-assistant-skill | [Y1fe1-Yang/resume-assistant-skill](https://github.com/Y1fe1-Yang/resume-assistant-skill) | 中文"智能简历助手"，多代理设计：故事挖掘代理（引导式对话挖出被忽略的经历）+ 能力提升代理（技能差距分析） |

## 二、面试准备类

| Skill | 来源 | 特点 |
|---|---|---|
| interview-master-skill | [chen3tu/interview-master-skill](https://github.com/chen3tu/interview-master-skill) | 中文。全流程面试准备与求职决策系统，基于真实背景和目标岗位定制，不是通用模板 |
| jobsfindCN | [arkrolin/jobsfindCN](https://github.com/arkrolin/jobsfindCN) | **专为国内求职环境设计**：算法 + 八股文 + 模拟面试拷打；覆盖 Java 后端、AI 算法、Agent 开发、Go、C++、前端；依赖 WebSearch 抓真题，PDF 解析用 Doc2X/PyMuPDF |
| interview-coach-skill | [wksudud/interview-coach-skill](https://github.com/wksudud/interview-coach-skill) | 中文。一站式：简历准备 → 面试演练 → 投递记录；双形态（纯静态 Web 应用 + Claude Code/Codex skill 套件） |
| jd-interview-prep | [LobeHub](https://lobehub.com/skills/openclaw-skills-jd-interview-prep) | 上传 JD + 简历，输出匹配度评分、优势/短板清单、预测 15 道面试题（分类划分） |
| interview-preparation | [mcpmarket](https://mcpmarket.com/tools/skills/interview-preparation-career-coaching) | STAR 框架、技术面试准备、薪资谈判话术 |

## 三、职位搜索 / 投递自动化类

| Skill | 来源 | 特点 |
|---|---|---|
| LoopCV Claude Skill | [loopcv.pro](https://www.loopcv.pro/zh/claude-skill-for-job-hunting/) | 覆盖整个工作流：搜索 5 万+职位、按职位/地点/薪资筛选、自动投递；商业产品形态 |
| get-job.skill | [SkillsLLM](https://skillsllm.com/skill/get-job-skill) | 按真实面试轮次逐条 bullet 准备：预判面试官对每条简历内容的二三层追问，准备兜底回答 |

## 四、公司调研类

| Skill | 来源 | 特点 |
|---|---|---|
| yuge-overseas-sales-research | [xxyshawn-creator/yuge-overseas-sales-research](https://github.com/xxyshawn-creator/yuge-overseas-sales-research) | 海外销售向，30 分钟产出"五看六定"公司调研报告，可用于面试前尽调目标公司 |

## 五、集合 / 导航类

| 资源 | 来源 | 说明 |
|---|---|---|
| meeting-skills | L-SssA/meeting-skills（2026-12 复查已 404，删除或转私有，仅存档） | 面试相关 skill 收集仓库，含工程技术岗简历优化助手 |
| 求职者 skill 指南 | [claudecodehq 博客](https://www.claudecodehq.com/blog/claude-skills-job-seekers) | 介绍简历、求职信、面试准备三个 skill 的用法 |

---

## 关键设计模式（值得借鉴）

1. **Zero fabrication 约束**（ats-resume-agent）
   求职场景 AI 最容易虚构经历和数字。硬约束：简历中每条陈述必须能溯源到用户提供的真实材料。

2. **JD 匹配驱动**（resume-optimizer、jd-interview-prep）
   不做泛泛的"简历美化"，而是对着目标岗位 JD 定向改写：关键词对齐、匹配度评分、短板清单。

3. **多代理分工**（resume-assistant-skill）
   挖掘经历（引导式对话）、差距分析、改写润色各司其职，比一个 prompt 包打天下效果好。

4. **本土场景适配**（jobsfindCN）
   八股文题库、真题抓取、国内主流技术栈方向划分——本地化处理是中文求职 skill 的核心差异化点。

5. **拷问式审查**（resume-optimizer）
   "所以呢？"逐条追问法：每条职责描述必须回答"带来了什么结果"，把职责改写为成就（STAR/CAR 法则）。

6. **多形态交付**（interview-coach-skill）
   同一套 skill 逻辑，同时提供 Web 应用和终端 skill 两种形态，降低使用门槛。

---

## 结论

如果要在本仓库沉淀一个求职类 skill，建议：

- **简历优化方向**参考 resume-optimizer 的拷问式五步流程 + ats-resume-agent 的 zero-fabrication 约束；
- **面试准备方向**参考 jobsfindCN 的本土化设计（真题数据源 + 技术栈分方向）；
- 通用骨架用"JD + 简历 → 匹配度分析 → 定向产出"这条主线，是多个成熟 skill 验证过的模式。
