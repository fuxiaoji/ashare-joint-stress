# 共同下跌风险与低波动投资策略——基于中国 A 股的实证研究

[English](README.md)

我们研究沪深 A 股中两只自身波动相近的股票。如果一只总在其他股票也下跌时亏钱，投资者会要求多少补偿？先看全市场定价，再看真实资金多头组合，最后把同一问题带到行业预测。全市场高减低月均 0.46%，低波动中间三组与完整低波动层的净年化分别为 10.84% 和 9.73%。

[纸质报告 PDF](deliverables/zh/联合下跌与资产定价.pdf) · [Word](deliverables/zh/联合下跌与资产定价.docx) · [PowerPoint](deliverables/zh/课堂展示.pptx) · [放映 PDF](deliverables/zh/课堂展示.pdf) · [逐页讲稿](deliverables/zh/逐页讲稿.md)

## 课程要求与页码

两个语言版本的页码一致。课件第 1–14 页为主体，第 15–21 页备查。

|要求 | 报告 | 课件 | 文件|
|---|---:|---:|---|
| 动机、研究问题与文献 | 1–2 | 1–2 | [literature/sources.json](literature/sources.json) |
| 样本、信号与分组 | 3–5 | 3–5 | [results/coverage_summary.csv](results/coverage_summary.csv) |
| 表 1 描述性统计 | 6 | 6, 20–21 | [results/table1.csv](results/table1.csv) |
| 表 2 双重排序与热力图 | 7 | 7, 15 | [results/pricing_grid.csv](results/pricing_grid.csv) |
| 表 3 原始收益与价差 | 8 | 7 | [results/table3.csv](results/table3.csv) |
| 表 4 风险调整收益与 t 值 | 9 | 8 | [results/table4.csv](results/table4.csv) |
| 表 5 扣费多头、市场与基准 | 10–11 | 9–10, 16 | [results/table5.csv](results/table5.csv) |
| 稳健性、风险归因及同风险评价 | 12–13 | 11, 17–18 | [results/course_evaluation.csv](results/course_evaluation.csv) |
| PairMask | 14–15 | 12–13, 19 | [results/ai_summary.csv](results/ai_summary.csv) |
| 结论、文献与局限 | 16–17 | 14 | [research/sector_protocol.md](research/sector_protocol.md) |
| 12 行数据、贡献表与程序 | 18–19 | — | [results/snapshot.csv](results/snapshot.csv) |

报告第 18 页留有待填的成员姓名、学号、任务、编程负责人及贡献比例。全组合计 100%。按老师要求，2026 年 12 月 10 日前向助教报送名单，展示当天交纸质报告。

## 证据与解释

把各层等权合并后，CD1 与 CD5 平均月收益是 0.51% 和 0.97%。价差的六阶 HAC t 值为 1.73。分层热力图中，每一行的最后一格都高于第一格，但中间各格会上下波动。

以一元起步，中间三组和完整低波动层分别达到 11.72 和 9.21 元。中间三组最大回撤 -59.90%，压力月平均损失也比整层重。净值优势伴随着风险，不能把更高终值读成每次下跌都能避开。

加入低减高波动收益 LVOL，月截距从 0.295% 降到 0.076%，t 值降到 0.82。后半段中间三组和整层年化分别为 12.40% 和 12.59%。因此整段历史适合用来理解策略，也提醒我们中间三组规则是探索性的。

四组都从历史低波动行业配置出发。B 用单行业概率调整，C 用条件伯努利联合预测，D 用 PairMask 联合预测。两套面板各占一半。满仓时 D 对 C 的月均净收益差是 -0.35 bp，95% 区间 [-1.19, 0.49] bp。两个面板共享 23 个市场月份。

## 复现

在仓库根目录安装 requirements.txt。公开数据可复核组别均值、净值、成本恒等式及行业绩效，并重建双语 DOCX 与 PPTX。完整行情复算、实验归档及 PDF 导出步骤见[数据说明](data/README.md)。

```shell
python src/verify_results.py
python src/publish.py
python src/project_notes.py
```

[研究结论](research/研究结论.md) · [修改记录与独立复算](research/audit.md) · [行业配置预先固定规则](research/sector_protocol.md)
