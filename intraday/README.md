# PairMask-Intraday

独立研究分支 `PairMask-Intraday`，从课程项目提交 `6a9a69e` 派生。既有课程报告及课件保持原状态。

## 复现顺序

1. 在原研究PyTorch环境（此机器 Python 3.13）运行 `py -3.13 intraday/replay.py --archive PATH_TO_ESWA_ARCHIVE`。
2. 市场数据路径见 `market.py`，本机原始行情及日线复权档保持只读。使用已归档训练数据与五分钟行情。
3. 课程 Python（NumPy、SciPy、Pandas、Matplotlib）执行：

```powershell
$env:OPENBLAS_NUM_THREADS='2'
$env:OMP_NUM_THREADS='2'
python intraday/phase1.py
python intraday/ledger.py
python intraday/covariance_extension.py
python intraday/dynamic_extension.py
python intraday/ledger.py --reuse-targets --covariance --dynamic
python intraday/analysis.py
python intraday/audit.py
python intraday/plots.py
python intraday/report.py
# Use reportlab and Microsoft YaHei font from the local/bundled Python environment.
python intraday/render_report.py
```

首次 `ledger.py` 生成并保留主策略目标和原始回测；随后追加两种机制并重新执行统一账本。运行 `analysis.py` 使用课程项目已存的24个月因子表（可修改 `FACTOR` 路径）；若因子数据缺失，仅跳过alpha。完整预测概率、分钟净值、逐日和逐股票明细为本地生成的压缩文件，验收ZIP只提供汇总、代码、案例和图。绝不覆盖上游原始权重和行情。

## 产物

- 主报告 `report_zh.pdf`、`report_zh.md`，预先记录的协议 `protocol.md`，交易规则核实 `rules_sources.md`。
- `results/table1_prediction.csv` 至 `table8_matched.csv`（第7表含分面板、年度及种子），另含日期块配对检验和两项后续机制。
- `results/phase1_origins.csv.gz` 与 `phase1_mapped.csv.gz` 保存每个预测点、每个权重和每个模型；`cache/*_202*.npz` 保存三个种子的256状态概率。
- `results/targets_*.csv.gz` 保存全部目标权重；`daily_*.csv.gz`、`all_daily.csv.gz`、`monthly_ledger.csv.gz` 保存全部策略逐日、月收益和成交明细；`stock_log_*.csv.gz` 保存主比较的逐股票库存、买卖、金额及现金；其他策略股票级账本在回放运行时同样逐笔验证，未为所有费用敏感性重复导出大体量明细。 `cache/net_path_*.npz` 保存50个每日开盘/收盘节点的净值。
- `results/leakage_audit.json` 是独立重建与账本核查。 `results/cases.csv`、`case_weights.csv`、`case_networks.csv` 使用各面板年度的最大预测联合矩阵差异选例。
- `figures/` 提供10张真实数据科学图。
