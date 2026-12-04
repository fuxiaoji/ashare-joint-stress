# 超越个体波动率：联合风险的资产定价与投资组合管理——基于中国 A 股的实证研究

[English](README.md)

## 最新版（2026年12月4日）

从投资组合理论出发，连接历史共同下跌暴露、资产定价检验和完整联合风险预测。日线主样本覆盖2001–2024年5,333只不同股票，新增同标签预测比较覆盖968个面板日，并在23个共同持有月检验联合风险配置。

[中英文完整项目包](deliverables/Joint_Risk_Course_Project_Bilingual.zip) · [打印 PDF](deliverables/zh/joint_risk/Joint_Risk_Report.pdf) · [Word](deliverables/zh/joint_risk/Joint_Risk_Report.docx) · [PowerPoint](deliverables/zh/joint_risk/Joint_Risk_Presentation.pptx) · [放映 PDF](deliverables/zh/joint_risk/Joint_Risk_Presentation.pdf) · [逐页讲稿](deliverables/zh/joint_risk/Speaker_Notes.md)

中英文报告各16页，PPT各21页主体和12页备用页。组员真实贡献表位于报告第15页。

[修改与复现说明](research/joint_theory_revision.md) · [预测实验结果](results/bridge_scores.csv) · [行业配置结果](results/bridge_allocation.csv) · [逐年股票覆盖](results/universe_inventory_annual.csv)

## 旧版材料

2023 年末，两只同在最低波动层的股票，在自己的坏日却有截然不同的同跌同伴比例。项目从这笔选股决定出发，检验同跌暴露的价格、坏月损失和多头配置，再用行业共同压力预测研究未来的风险搭配。

[打印 PDF](deliverables/zh/%E8%81%94%E5%90%88%E4%B8%8B%E8%B7%8C%E4%B8%8E%E8%B5%84%E4%BA%A7%E5%AE%9A%E4%BB%B7.pdf) · [Word](deliverables/zh/%E8%81%94%E5%90%88%E4%B8%8B%E8%B7%8C%E4%B8%8E%E8%B5%84%E4%BA%A7%E5%AE%9A%E4%BB%B7.docx) · [PowerPoint](deliverables/zh/%E8%AF%BE%E5%A0%82%E5%B1%95%E7%A4%BA.pptx) · [放映 PDF](deliverables/zh/%E8%AF%BE%E5%A0%82%E5%B1%95%E7%A4%BA.pdf) · [讲稿](deliverables/zh/%E9%80%90%E9%A1%B5%E8%AE%B2%E7%A8%BF.md)

## 课程要求对应表

中文版报告 13 页。主体投影片 1–16，备用页 17–20。

|要求 | 报告页 | 课件页 | 证据|
|---|---:|---:|---|
| 投资动机、案例及文献 | 1–2 | 1–3 | [results/snapshot.csv](results/snapshot.csv) |
| 样本、S 及双重排序 | 1–4 | 3–6 | [results/coverage_summary.csv](results/coverage_summary.csv) |
| 表 1 描述性统计 | 3 | 5 | [results/table1.csv](results/table1.csv) |
| 表 2 双重排序与热力图 | 3–4 | 6, 9, 17 | [results/pricing_grid.csv](results/pricing_grid.csv) |
| 表 3 原始收益与价差 | 4 | 7 | [results/table3.csv](results/table3.csv) |
| 表 4 六组 α、t 值与规模归因 | 5 | 8 | [results/table4.csv](results/table4.csv) |
| 压力时期与普通月份 | 5–6 | 9 | [results/table5.csv](results/table5.csv) |
| 传统与增强低波动策略、绩效 | 6–7 | 10–11, 18 | [results/table5_monthly.csv](results/table5_monthly.csv) |
| 主动收益、同风险比较与分期 | 7–8 | 12, 19 | [results/course_evaluation.csv](results/course_evaluation.csv) |
| 历史度量到行业风险预测 | 8–9 | 13–14 | [results/network_example.csv](results/network_example.csv) |
| 联合配置、告警对照与局限 | 10 | 15–16, 20 | [results/ai_paired.csv](results/ai_paired.csv) |
| 12 行数据、成员贡献及程序 | 12–13 | — | [results/snapshot.csv](results/snapshot.csv) |

打印前请在报告第 12 页填写真实姓名、学号、具体工作、编程负责人和合计 100% 的贡献比例。按课程要求，名单须于 2026 年 12 月 10 日前报助教，展示当天提交纸质报告。

## 研究结果

五组等比例汇总后，平均月收益从 CD1 的 0.51% 升到 CD5 的 0.97%。持有高组、减去低组的毛价差为 0.458%，考虑月度相关性的 t 值为 1.73。方向与风险补偿相符，精度仍然有限。还有一种解释：两个端点持有的公司在规模或价值风格上就不一样。

上图看累积财富，下图看相对过去高点的损失。增强策略与整层最终分别达到 11.72 和 9.21，净年化 10.84% 和 9.73%。增强策略的年波动更高，最大回撤仍达 -59.90%。市场毛收益曲线帮助判断环境；检验 S 的贡献要比较两条低波动曲线。全期的差距是否只是传统低波动风格带来的？

A 按行业历史波动率倒数配置，B 用边际预测调整它；C 改按条件伯努利的共同压力调权，D 用 PairMask。在相同满仓、成本和行业池下比较 C 与 D，承压行业数分布相同，差异来自联合结构。D 的波动和回撤略低，月均净收益差为 -0.35 bp，95% 区间 [-1.19, 0.49]。两套面板共享 23 个月。我们可以说明风险搭配的不同，投资增量目前仍不够精确。

## 复现与版本

复用已核验的月度收益、预测和行情快照。先运行公开复核，再重建 DOCX、PPTX、所有配图与讲稿。按数据说明导出 PDF 后生成页码表。

```shell
python src/verify_results.py
python src/publish.py
# Export both DOCX and PPTX to PDF (data/README.md)
python src/project_notes.py
```

[新旧顺序对照](research/叙事顺序对照.md) · [实证复核](research/audit.md) · [完整数据说明](data/README.md) · [研究结论](research/研究结论.md)
