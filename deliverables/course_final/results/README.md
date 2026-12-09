# 结果文件 / Result files

组合层面的日度净收益路径（不含个股原始行情）：

| 文件 | 内容 |
|---|---|
| `strategy_daily_net0.csv` | 每列一个策略/规则，0 bp 成本下的日度净收益；`rf` 为日度无风险收益 |
| `strategy_daily_net10.csv` | 10 bp（主结果） |
| `strategy_daily_net20.csv` | 20 bp |
| `strategy_monthly.csv` | 月度目标、成交、毛/净收益、仓位与换手 |
| `risk_performance.csv` | 全期/分期/2025 的日度绩效（10 bp 为主） |
| `unified_bootstrap_daily.csv` | 日度配对区块 bootstrap：3/6/12 月区块、点估计与 95% 区间、重抽样次数 |
| `unified_bootstrap_check.csv` | 点估计与主表 CAGR 差的对账 |
| `verification_report.csv` | 独立循环复算与主表、bootstrap 点估计的逐项差异 |
| `verification_summary.csv` | 区块、次数、最大差异与通过标记 |
| `verification_stdout.txt` | `final_verify.py` 的真实运行输出 |

**范围说明**：`final_verify.py` 独立复算的是 CAGR、下行波动与 ES 损失的**点估计**，用于确认主表与 bootstrap 点估计采用同一口径；它不独立验证 bootstrap 的 95% 置信区间（区间由 `final_bootstrap.py` 以固定种子重抽样得到，代码与重抽样次数一并提供）。
