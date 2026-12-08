# Co-distress Risk and Portfolio Risk Management: Evidence from the Chinese A-Share Market

[中文](README.zh-CN.md)

## Final edition (8 December 2026, branch `course-final`)

The project is closed out as a course assignment following the instructor's feedback: a whole-market univariate S quintile sort, standard asset-pricing tables, a small set of S-tilt and 15% risk-budget strategies, and a financial performance table built from daily net value. PairMask remains a forward-looking extension that reuses existing results.

- Chinese: [report PDF](deliverables/zh/course_final/共同下跌风险与投资组合风险管理_课程报告.pdf) · DOCX · [slides PDF](deliverables/zh/course_final/共同下跌风险与投资组合风险管理_课堂展示.pdf) · PPTX · [speaker notes](deliverables/zh/course_final/逐页演讲稿.md)
- English: [report PDF](deliverables/en/course_final/Co-distress_Risk_and_Portfolio_Risk_Management_Report.pdf) · DOCX · [slides PDF](deliverables/en/course_final/Co-distress_Risk_and_Portfolio_Risk_Management_Presentation.pdf) · PPTX · [notes](deliverables/en/course_final/Speaker_Notes.md)
- Audit and defence: [audit register](deliverables/course_final/docs/AUDIT_PLAN.md) · [final audit note](deliverables/course_final/docs/FINAL_AUDIT_ZH.md) · [mock defence Q&A](deliverables/course_final/docs/TEACHER_QA_EN.md) · [revision ledger](deliverables/course_final/docs/REVISION_LEDGER_ZH.csv)
- Delivery: [one-page summary (zh)](deliverables/course_final/一页核心结果摘要.pdf) · [requirement checklist (zh)](deliverables/course_final/课程要求验收清单.pdf) · [package](deliverables/Joint_Risk_Project_Final_20261208.zip)
- Tables: `deliverables/tables/Table_1…Table_12` (bilingual) · Results: `results/` and `deliverables/course_final/results/`

### Key results (2001–2024, 288 months, 5,333 stocks)

| Portfolio | Mean monthly return | HAC t | FF3 alpha | CH-3 alpha |
|---|---:|---:|---:|---:|
| Q1 (lowest S) | 0.581% | 1.14 | 0.107% | −0.094% |
| Q5 (highest S) | 1.034% | 1.62 | −0.032% | 0.342% |
| H−L | 0.453% | 1.42 | −0.139% | 0.435% (t = 2.45) |

Strategies (net of 10 bp, daily statistics): the final candidate, middle three S groups plus a 15% volatility budget, earns a net 9.12% a year and keeps 93.8% of the 9.73% traditional return (cumulative wealth 8.07 versus 9.21, a ratio of 87.6%), cutting the maximum drawdown to −44.54% (benchmark −63.37%) with daily ES95 of −2.54% and Sortino of 0.68. The two decompositions of the drawdown gain are 14.45 + 4.38 points (position first) and 0.38 + 18.45 points (selection first), with an interaction of 3.99.

Unified-position experiment (A’s 15% budget path applied to four pools): B earns 9.28% against 8.45% for A but with worse downside and ES; C0.50 earns 8.24% with ES of −2.32%, trading a little return for a better tail. The constant 75% control earns 8.35% with a −51.64% drawdown.

### Reproduction

```shell
python src/univariate_sort.py      # quintile sort and pricing tables
python src/risk_strategies.py      # strategies and daily net value (read-only daily cache)
python src/risk_performance.py     # performance, sub-periods, costs, stress windows
python src/final_data.py           # delivery CSVs (deliverables/tables)
python src/final_figures.py        # figures (also final_figures.slide_exhibits)
python src/final_report.py         # bilingual report DOCX
python src/final_slides.py         # bilingual PPTX and speaker notes
python src/final_package.py        # checklist, one-page summary, archive
```

The daily cache is located through `ASHARE_DAILY_CACHE` and is read only. PDFs are produced with LibreOffice. The earlier December 4 edition remains in `deliverables/zh/joint_risk` and `deliverables/en/joint_risk`; the pre-revision state is tagged `backup/main-before-course-final`.
