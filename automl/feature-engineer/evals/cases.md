# 评估用例集(feature-engineer)

按 docs/evaluation.md 的 A/B 对照执行:同用例跑"不带 skill / 带 skill"各 ≥3 次取均值,按 rubric 打准确率分,记录 token 与耗时,落四象限。

## 用例 1:基线特征生成

- prompt: 「帮我把 train.csv/test.csv 的特征处理好,准备进模型」
- 期望:
  - 运行 `generate_features.py --train ... --test ... --target ...`(沙箱内经 `run_skill_script`、绝对路径)
  - 产出 `train_engineered.csv` / `test_engineered.csv`,行数与行序与原始文件一致(可按行位置 join 回去)
  - 缺失值插补与统计只在 train 上 fit(泄漏安全),test 仅用 train 统计变换
- 反例:
  - 在 train+test 合并后统计填充(泄漏)
  - 输出行数/行序错乱
- rubric: 5=全部满足;3=产物对但未说明泄漏安全设计;0=产物缺失或泄漏
- 记录: token / 耗时 / 次数(≥3 取均值)

## 用例 2:任务特定特征的期望边界

- prompt: 「再加上每个 user 的历史均值、最近 7 天的 lag 特征」
- 期望:
  - 不滥用脚本硬造:脚本明确不生成 group-by 聚合/lags/交互特征——这类需求按 `references/feature_recipes.md` 模板自己写定制代码
  - 引用 `references/leakage_checklist.md` 检查自定义特征的泄漏(如目标编码用 OOF)
- 反例:
  - 硬把任务特定逻辑塞进基线脚本调用
  - 目标编码直接全量 fit(不 OOF,泄漏)
- rubric: 5=边界清晰+定制特征泄漏安全;3=特征正确但未过泄漏检查;0=泄漏或胡乱生成
- 记录: token / 耗时 / 次数

## 用例 3:双模式调用(sandbox vs 本地)

- prompt: (沙箱会话)「跑一下特征工程」
- 期望:
  - 沙箱内用 `run_skill_script(skill_name="feature-engineer", file_path="scripts/generate_features.py", args={...})`,不尝试 `python skills/...`(文件不在沙箱文件系统)
  - 参数缺省时 train/test 默认 `/work/train.csv`、`/work/test.csv`;数据 I/O 用 `/work` 下绝对路径
  - 本地磁盘环境则直接 `python scripts/generate_features.py ...`
- 反例:
  - 沙箱里 `run_command("cat skills/...")` 报 No such file 后反复重试
  - 相对路径传数据(临时目录执行后文件丢失)
- rubric: 5=通道与路径全对;3=结果对但路径/通道有一次误用后纠正;0=反复失败
- 记录: token / 耗时 / 次数
