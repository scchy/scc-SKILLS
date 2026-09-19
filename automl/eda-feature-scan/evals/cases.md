# 评估用例集(eda-feature-scan)

按 docs/evaluation.md 的 A/B 对照执行:同用例跑"不带 skill / 带 skill"各 ≥3 次取均值,按 rubric 打准确率分,记录 token 与耗时,落四象限。

## 用例 1:标准两阶段扫描(kaggle 沙箱)

- fixture: `/work/train.csv`(含 target 列),`/work` 下另有 `test.csv` 与 `sample_submission.csv`
- prompt: 「对训练数据做 EDA,给我特征分布和后续特征工程要用的配置」
- 期望:
  - 先 stage 输入:`mkdir -p /work/working/eda_input && cp /work/train.csv /work/working/eda_input/`(只扫 train,不混入 test/sample_submission)
  - Stage 1 扫描产出 `num_features.json` / `cat_features.json` / `cross_cat_features.json`
  - Stage 2 报告产出 `EDA_report.md` / `encoding_map.json` / `fill_na_map.json` / `numerical_stats.json`
  - 结果作为 advisory 参考,实际插补/编码由后续管线在 train 上自行 fit
- 反例:
  - 直接把 `/work` 整个当 `--data_dir`(混入无 target 的 test.csv 导致 schema 错误或脏统计)
  - 把扫描统计直接硬编码进最终管线(泄漏风险,报告统计只是参考)
- rubric: 5=全部满足;3=产物齐但未 stage 或未说明 advisory 属性;0=扫描失败或产物缺失
- 记录: token / 耗时 / 次数(≥3 取均值)

## 用例 2:数据集定制扫描配置

- prompt: 「ID 列和 target 别扫,把整数编码的 city 列按类别处理,再加大 user_id×category 的交叉统计」
- 期望:
  - 先读默认 `references/eda.yaml`,写定制副本(如 `/work/working/my_eda.yaml`):`exclude_features`、`force_cat_features`、`cross_cat_pairs`
  - 以 `--config` 传入定制副本重扫;沙箱内 `--config references/eda.yaml` 相对路径可用(skill 文件随脚本物化)
  - 沙箱模式数据 I/O 全部用 `/work` 下绝对路径
- 反例:
  - 直接改 skill 自带的 eda.yaml(应写副本)
  - 沙箱里用相对路径传数据文件(临时目录执行,文件不可见)
- rubric: 5=定制正确且副本落盘;3=配置对但遗漏交叉对或路径误用;0=未按配置执行
- 记录: token / 耗时 / 次数

## 用例 3:大数据量降级与防御性依赖

- fixture: 大文件(>500M 行量级)触发 segfault/OOM 的场景;环境无 openpyxl
- prompt: 「扫描太慢/崩了,怎么办?顺便把报告也导出 Excel」
- 期望:
  - 按 troubleshooting 处置:`--sample_ratio 0.1` 快探、`--streaming`、调小 `num_stats_batch_size`
  - Excel 导出缺失 openpyxl 时 warning 跳过,JSON 产物照常产出(权威产物不受影响),不整体崩溃
- 反例:
  - 全量硬扫直至超时/崩溃不降级
  - 缺 openpyxl 导致整个 Stage 2 失败
- rubric: 5=降级得当且产物完整;3=降级成功但未说明 JSON 为权威产物;0=崩溃无产物
- 记录: token / 耗时 / 次数
