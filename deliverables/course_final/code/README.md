# 核心代码 / Core code

| 文件 | 作用 |
|---|---|
| `daily_signal.py` | 从日线缓存计算月末共同下跌指标 S、自身波动率（252 日窗口、10% 坏日） |
| `prepare_factors.py` | 本地 MKT/SMB/HML 的 2×3 排序构造，并合并外部 CH-3 与 RF |
| `portfolios.py` | 双重排序组合形成、HAC 推断、市场状态检验 |
| `execution.py` | 交易成本与自融资结算（`settle`/`settle_arrays`） |
| `univariate_sort.py` | 全市场 S 五分组、等权/市值加权、H−L、Table 1–3 与因子分解 |
| `risk_strategies.py` | 低波动池、B 中间三组、C 倾斜、15% 风险预算、统一仓位与 75% 对照、日度净值 |
| `risk_performance.py` | 日度绩效指标、分期、成本、共享压力窗口、年度复合收益 |
| `final_bootstrap.py` | 日度配对区块 bootstrap（3/6/12 月区块，固定种子） |
| `final_verify.py` | 独立循环复算 CAGR/下行/ES，与主表及 bootstrap 点估计对账 |
| `final_data.py` | 交付表格 CSV 的唯一入口（中英双语） |
| `final_story.py` | 全文数字格式化与表格（报告/PPT 共用） |
| `final_figures.py` | 全部图（含最低波动层梯度、四策略、统一仓位与 CI 图） |
| `final_report.py` | 中英文报告 DOCX |
| `final_slides.py` | 中英文 PPTX 与逐页演讲稿 |
| `final_docs.py` | 审计清单、最终审计说明、模拟答辩问答、修订对照表 |

运行顺序见报告附录 E 与仓库根目录 README。日线行情需通过 `ASHARE_DAILY_CACHE` 指向只读标准化目录；组合层面的日度净收益路径已随包提供（`results/strategy_daily_net*.csv`），不含个股原始行情。
