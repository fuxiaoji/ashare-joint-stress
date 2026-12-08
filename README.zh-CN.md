# 共同下跌风险与投资组合风险管理——基于中国 A 股的实证研究

[English](README.md)

## 最终版（2026 年 12 月 8 日，course-final 分支）

按授课老师反馈收束为课程项目：新增全市场单变量 S 五分组、标准资产定价表、少量 S 风险倾斜与 15% 风险预算策略对照，并以日度净值重建金融绩效总表。PairMask 仅作为前瞻性拓展复用既有结果。

- 中文：[报告 PDF](deliverables/zh/course_final/共同下跌风险与投资组合风险管理_课程报告.pdf) · DOCX · [演示 PDF](deliverables/zh/course_final/共同下跌风险与投资组合风险管理_课堂展示.pdf) · PPTX · [逐页演讲稿](deliverables/zh/course_final/逐页演讲稿.md)
- 英文：[Report PDF](deliverables/en/course_final/Co-distress_Risk_and_Portfolio_Risk_Management_Report.pdf) · DOCX · Presentation PDF · PPTX · Speaker notes
- 审计与答辩：[修复清单](deliverables/course_final/docs/AUDIT_PLAN.md) · [最终审计说明](deliverables/course_final/docs/FINAL_AUDIT_ZH.md) · [模拟答辩问答](deliverables/course_final/docs/TEACHER_QA_ZH.md) · [修订对照表](deliverables/course_final/docs/REVISION_LEDGER_ZH.csv)
- 交付：[一页核心结果摘要](deliverables/course_final/一页核心结果摘要.pdf) · [课程要求验收清单](deliverables/course_final/课程要求验收清单.pdf) · [完整打包](deliverables/Joint_Risk_Project_Final_20261208.zip)
- 表格：`deliverables/tables/Table_1…Table_12`（中英文）· 结果：`results/` 与 `deliverables/course_final/results/`

### 核心结果（2001–2024，288 个月，5,333 只股票）

| 组合 | 月均原始收益 | HAC t | FF3 α | CH-3 α |
|---|---:|---:|---:|---:|
| Q1（S 最低） | 0.581% | 1.14 | 0.107% | −0.094% |
| Q5（S 最高） | 1.034% | 1.62 | −0.032% | 0.342% |
| H−L | 0.453% | 1.42 | −0.139% | 0.435%（t = 2.45） |

策略（净，10 bp，日度指标）：最终候选“中间三组 + 15% 风险预算”净年化 9.12%，保留传统低波动基准 9.73% 的 93.8%（累计财富 8.07 对 9.21，比值 87.6%），最大回撤 −44.54%（基准 −63.37%），日度 ES95 −2.54%，Sortino 0.68。回撤改善的两种分解：先减仓为 14.45 + 4.38 个百分点，先选股为 0.38 + 18.45 个百分点，交互 3.99。

统一仓位实验（A 的 15% 预算路径固定给四个股票池）：B 年化 9.28%（A 8.45%），但下行与 ES 更差；C0.50 年化 8.24%、ES −2.32%，以小幅收益换取尾部改善。统一 75% 恒定对照年化 8.35%、回撤 −51.64%。

### 复现

```shell
python src/univariate_sort.py      # 五分组与资产定价表
python src/risk_strategies.py      # 策略与日度净值（需只读日线缓存）
python src/risk_performance.py     # 绩效、分期、成本、压力窗口
python src/final_data.py           # 交付 CSV（deliverables/tables）
python src/final_figures.py        # 图（含 final_figures.slide_exhibits）
python src/final_report.py         # 中英文报告 DOCX
python src/final_slides.py         # 中英文 PPTX 与演讲稿
python src/final_package.py        # 验收清单、一页摘要、打包
```

日线缓存路径由 `ASHARE_DAILY_CACHE` 指定，默认指向本地标准化存档；行情只在读取时使用，不写入。PDF 由 LibreOffice 转换。2024 年 12 月 4 日版本保留在 `deliverables/zh/joint_risk` 与 `deliverables/en/joint_risk`；修改前状态见标签 `backup/main-before-course-final`。
