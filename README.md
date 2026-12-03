# Co-distress Risk and Low-Volatility Investment Strategies: Evidence from the Chinese A-Share Market

[中文版](README.zh-CN.md)

Consider two A shares with similar volatility. If one loses money exactly when the rest of a portfolio does, what compensation does its owner receive? We ask this of stocks first, then portfolios and finally sectors. The pricing spread averaged 0.46% per month. In the funded comparison, the middle groups compounded at 10.84% against 9.73% for the whole low-volatility band.

[Print PDF](deliverables/en/Co-distress%20and%20asset%20pricing.pdf) · [Word](deliverables/en/Co-distress%20and%20asset%20pricing.docx) · [PowerPoint](deliverables/en/Class%20presentation.pptx) · [Projection PDF](deliverables/en/Class%20presentation.pdf) · [Speaker notes](deliverables/en/Speaker%20notes.md)

## Course requirements and page map

Both editions use the same page numbers. Slides 1–14 are the main talk and slides 15–21 are backups.

|Requirement | Report | Slides | File|
|---|---:|---:|---|
| Motivation, question and literature | 1–2 | 1–2 | [literature/sources.json](literature/sources.json) |
| Sample, signal and formation | 3–5 | 3–5 | [results/coverage_summary.csv](results/coverage_summary.csv) |
| Table 1. Descriptive statistics | 6 | 6, 20–21 | [results/table1.csv](results/table1.csv) |
| Table 2. Double sort and heat map | 7 | 7, 15 | [results/pricing_grid.csv](results/pricing_grid.csv) |
| Table 3. Raw returns and spread | 8 | 7 | [results/table3.csv](results/table3.csv) |
| Table 4. Risk-adjusted returns and t-statistics | 9 | 8 | [results/table4.csv](results/table4.csv) |
| Table 5. Funded portfolios and market | 10–11 | 9–10, 16 | [results/table5.csv](results/table5.csv) |
| Robustness, attribution and matched risk | 12–13 | 11, 17–18 | [results/course_evaluation.csv](results/course_evaluation.csv) |
| PairMask | 14–15 | 12–13, 19 | [results/ai_summary.csv](results/ai_summary.csv) |
| Conclusions, sources and limits | 16–17 | 14 | [research/sector_protocol.md](research/sector_protocol.md) |
| 12-row excerpt, contributions and code | 18–19 | — | [results/snapshot.csv](results/snapshot.csv) |

Report p. 18 reserves space for actual names, student IDs, work, programming responsibility and contribution percentages totaling 100%. The instructor asks for the roster by Dec 10, 2026 and the printed report on presentation day.

## Evidence and interpretation

Across volatility bands, CD1 and CD5 average 0.51% and 0.97% per month. The spread has a six-lag HAC t-statistic of 1.73. Every heat-map row ends higher than it starts, although the cells in between can move either way.

One unit grows to 11.72 in the middle three and 9.21 in the full band. The strategy has a maximum drawdown of -59.90% and loses more than the band in stress months. Higher final wealth coexists with substantial downside risk.

Adding the low-minus-high volatility return reduces monthly alpha from 0.295% to 0.076%, with t=0.82. In 2013–24, the strategy and band compounded at 12.40% and 12.59%. The historical comparison helps interpret the rule but was already seen during its design.

All four methods start with inverse sector volatility. B tilts on marginal stress, C on conditional Bernoulli co-stress and D on PairMask co-stress. Each panel receives half the capital. At full equity, D minus C earns -0.35 bp per month, with a 95% interval of [-1.19, 0.49] bp. The panels share 23 calendar months.

## Replication

Install requirements.txt from the repository root. The public result tables support checks of group means, wealth, fee identities and sector performance, and regenerate DOCX and PPTX. Licensed-input reconstruction and PDF export are described in the [data guide](data/README.md).

```shell
python src/verify_results.py
python src/publish.py
python src/project_notes.py
```

[Findings](research/findings.md) · [Changes and independent reconstruction](research/audit.md) · [Frozen sector design](research/sector_protocol.md)
