# 修改记录与独立复算 / Changes and independent reconstruction

基线版本 `5136c64` 保存重构前的代码、全部表格和可编辑文档。新增行业配置的规则在 `26044f2` 单独提交，然后才计算 A–D 的投资结果。全期相同规则，三个预测种子全部纳入，不选择收益最高的种子。

Baseline `5136c64` preserves the earlier documents, code and portfolio tables. Commit `26044f2` fixes the sector allocation rule before computing the A–D performance comparisons.

## 修改影响 / Impact of corrections

| 项目 / Quantity | 原实现 / Before | 现实现 / After |
|---|---:|---:|
| 中间三组终值 / Middle wealth | 11.72946 | 11.72242 |
| 整层终值 / Band wealth | 9.21381 | 9.21083 |
| 中间三组几何年化 / Middle CAGR | 10.8431% | 10.8403% |
| 中间三组最大回撤 / Middle maximum drawdown | -59.9335% | -59.9042% |
| 两个扣费多头之差 / Difference of two net long returns | 0.4687% | 0.4682% |
| 理论双腿价差 / Unit-long, unit-short proxy after both fees | 旧标签未区分 / previously mislabeled | 0.3811% |

上一版将两个多头净收益相减标为净 H−L，这会把低暴露组合的费用加回来。修复后保留该统计，同时报告两侧均计费的理论价差。毛价差为每月 0.4884%。持仓成本在月初从可投资资本中支付，按收益漂移更新上期权重。定价组合的毛收益和定价回归不受这项实施修复影响。

The former net H−L subtracted two cost-bearing long returns. The revised two-leg proxy subtracts both sleeve fees from the gross spread. It omits borrow availability, borrow fees, margin, and short financing. The funded backtest debits equity trades at rebalance, then accrues the holding return on post-cost capital. The pricing exercise uses gross returns.

## 独立核验 / Independent checks

1. **定价 / Pricing.** 从 25 个单元格重建五组月均值，用 288 期 CD5 − CD1 序列重算价差。独立脚本用伪逆、截距影响权重、Bartlett 六阶核及 n/(n−k) 修正，重算六个组合 × 四个设定的均值或 α 及 t。长期多头扣 RF，价差直接回归。All 24 estimates and t-statistics matched within numerical tolerance.
2. **资金与交易 / Funded trading.** 独立按稳定排序切片重建中间三组，逐月核对成交、毛净收益。以二分法解余额，覆盖含 2025 年的 299 个持有月；重新积累财富并从初始净值计算回撤。The primary simulation uses fixed-point iteration; the reconstruction uses bisection and independently selected stocks.
3. **行业 / Sectors.** 从原始冻结回放逐行业、逐端点求边际与联合概率，按上一年的行业篮子收益独立生成 A–D 权重，再按实际入场可用报价复算股票成交。两个面板和组合、三种仓位共 36 个序列、828 个组合月。Recomputed all full, alert and constant allocations and their monthly trades, net returns, geometric annual growth, volatility and maximum drawdown.
4. **因子 / Factors.** 独立读作者工作簿的 300 个持有月，逐列比较本地 RF、CH_MKT、CH_SMB、VMG。原始单位为小数，报告乘 100，未再次换算。自建 MKT 使用滞后市值，SMB/HML 来源于六月独立 2×3 排序与上年十二月正 B/M 代理。External factors and RF matched the workbook for Jan 2001–Dec 2025.
5. **覆盖 / Coverage.** 月末档内有 284 个代码的最后报价早于 2024 年 12 月，说明历史股票池包含已经停止报价的记录。停报原因未独立核实，不能认定这些全部退市，也不能证明覆盖所有退市。历史 ST/PT、退市回收值、停牌退出的实际成交均未获确认。The archive includes discontinued series, but historical flags, complete delisting coverage and liquidation receipts remain unverified.
6. **行业增量 / Incremental value.** 同仓位 D 对 C 的月均差 -0.353 bp，六阶 HAC t=-0.82，正态近似 95% 区间 [-1.19, 0.49] bp。D/C 年化波动 16.78%/16.83%，最大回撤 -9.13%/-9.18%。Only 23 distinct holding months; panels share calendar shocks.
7. **资料与排版 / Sources and layout.** 13 条文献的 Crossref DOI 元数据与收录标题逐条匹配。2026-12-03 版双语各 19 页纸质报告与 21 页投影片（14 页主体）按 PDF 实际渲染检查；每页演讲备注另有文本版。Each report includes twelve actual stock rows, code excerpts and the blank contribution table.

## 运行 / Reproduce

```shell
python src/verify_results.py
python src/independent_audit.py --private
```

公开检查使用仓库内的汇总结果。第二条命令需要本地受限的月末行情、日频信号、定价因子和冻结回放；重建方法和数据目录见 [data/README.md](../data/README.md)。本次未重新训练模型。The licensed price history and archived checkpoints remain outside version control.
