# 数据与复现 / Data and replication

## 从行情重建 / Rebuild from quotes

日线归档每只沪深股票一份 CSV。文件名形如 `000001.SZ.csv`，文件可位于 ZIP 子目录。月频提取读取交易日（YYYYMMDD）、收盘价、复权因子、总市值（万元）、市净率、成交量（手）。日频计算使用收盘价乘复权因子；成交量为正才使用该价格。相邻市场交易日都观察到有效价格才计算当日收益。两套股票池使用代码前缀筛选沪深普通 A 股，形成期按当月信息筛选。原始报价由本地行情档案提供。

The daily ZIP contains one CSV per stock, named by exchange code. The monthly extractor reads date, close, adjustment factor, capitalization in ten-thousand CNY, price-to-book and trading volume. Daily returns require consecutive observed trading sessions with positive adjusted closes and volume. The daily cache stores dates and numeric fields 3 (close), 5 (volume), 7 (adjustment), all zero-indexed. A pre-existing standardized archive with this layout also works.

将月度中国三因子工作簿保存为 `data/CH3.xlsx`。按原作者下载格式，首个工作表的五列依次为日期、RF、市场、规模、价值（VMG），收益以小数表示。组内自建因子由同一行情数据构造。独立来源见 [Mingshi China equity factors](https://en.mingshiim.com/database)。

Save the authors' monthly CH-3 workbook as `data/CH3.xlsx`. The first sheet contains date, RF, market, size and earnings-price value (VMG), in decimal returns. The local three factors are built from the daily stock archive.

```shell
python src/extract_months.py PATH_TO_DAILY_ZIP
python src/daily_cache.py PATH_TO_DAILY_ZIP data/daily_cache
python src/daily_signal.py data/daily_cache
python src/prepare_factors.py
python src/implementation.py
python src/course_evaluation.py
python -c "import sys; sys.path.insert(0, 'src'); from portfolios import build; build()"
```

## 行业压力模型 / Sector model

该部分另需 PyTorch 和小组行业压力实验归档。归档包含 evaluate、interactions、run_breadth 模块、两套面板特征、样本划分、模型权重、验证选择和原预测评分。程序回放所有三个种子，每个面板每日取 14:00 一个预测时点；逐条对照归档中的已实现状态对数评分。八个行业有 28 对，两套面板各 16 只股票、成分不重叠。

The model replay requires PyTorch and the sector research archive, including the two panel feature sets, archived Python modules, validation lock, checkpoints and outcome scores. Use the archive's own Python environment and data paths. Per-seed likelihoods are checked against the stored scores before joint and marginal probabilities are averaged. The private archive and licensed quotes stay outside version control. The published sector tables allow independent inspection of the monthly portfolio results.

```shell
python src/paper_replay.py PATH_TO_SECTOR_MODEL_ARCHIVE
python src/risk_factors.py --archive PATH_TO_SECTOR_MODEL_ARCHIVE
python src/portfolios.py
python src/verify_results.py
python src/publish.py
```

## 汇总表 / Result tables

| File in results/ | 含义 / Contents |
|---|---|
| implementation_monthly.csv, implementation_summary.csv | 延迟交易、资金曲线、交易成本、风险预算和分期 / delayed trades, returns, costs, risk budget and subperiods |
| implementation_pricing.csv, cross_section.csv | 扣费后策略定价与逐月个股横截面斜率 / net strategy pricing and monthly stock-level slopes |
| coverage_summary.csv, coverage_monthly.csv, course_evaluation.csv | 去重覆盖、逐月持仓数与课堂绩效评价 / distinct tickers, monthly counts and risk-adjusted performance |
| volatility_factor.csv, risk_exposures.csv | 与实施规则时点匹配的低减高波动因子及归因 / execution-matched gross low-minus-high volatility spread and regression coefficients |
| breadth_alerts.csv, sector_risk_signals.csv, joint_risk_factors.csv | 形成月的广度告警、边际与条件板块压力；持有月对应的上月预测与当月行业价差 / formation-month alerts and sector signals; holding-month lagged forecasts and contemporaneous sector spread |
| monthly.csv | 月度组合收益、双向成交额、缺失权重及匹配市值后的价差 / monthly returns, gross traded weights, missing weights and size-matched spread |
| wealth_inputs.csv | 主样本 Q1–Q5、H−L、市场和传统低波对照 / main-period portfolio and benchmark returns |
| descriptive.csv | 指标、收益及因子的分布 / signal, stock, portfolio and factor distributions |
| regressions.csv | 原始月均收益和各因子模型截距、HAC 标准误、t 与载荷 / means, alphas, HAC errors, t-statistics and loadings |
| grid.csv | 五个自身波动层 × 五个共同下跌暴露组 / mean monthly returns of 25 cells |
| performance.csv, periods.csv, market_states.csv | 绩效、分时期和市场状态检验 / performance, subperiods and market-state tests |
| pairs.csv, monitor.csv | 年度行业对概率、观测频率与预测诊断 / predicted and realized sector-pair frequencies and monitoring diagnostics |
| sector_portfolios.csv | 每月低、中、高联合压力暴露行业组合 / monthly sector returns for each panel and model |
| snapshot.csv | 2023 年 12 月形成、2024 年 1 月持有的 12 行真实样本 / twelve formation records with subsequent realized returns |

CSV 收益率、概率、波动率和权重均用小数；报告和课件将收益换算为百分数。主样本 2001–2024，扩展单列 2025 年。Returns, probabilities, volatility and weights are decimals in CSV. The main sample is 2001–2024. Calendar 2025 is reported separately.
