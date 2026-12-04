# Co-distress Risk and Low-Volatility Investment Strategies: Evidence from the Chinese A-Share Market

[中文](README.zh-CN.md)

At end-2023 two stocks in the calmest volatility band had markedly different shares of distressed peers on their own bad days. Starting from this investment choice, we examine pricing, losses in bad months and long-only allocation, then explore forward-looking risk pairings across sectors.

[Print PDF](deliverables/en/Co-distress%20and%20asset%20pricing.pdf) · [Word](deliverables/en/Co-distress%20and%20asset%20pricing.docx) · [PowerPoint](deliverables/en/Class%20presentation.pptx) · [Projection PDF](deliverables/en/Class%20presentation.pdf) · [Speaker notes](deliverables/en/Speaker%20notes.md)

## Course requirements and locations

The English report runs to 12 pages. Slides 1–16 form the main talk; 17–20 are backups.

|Requirement | Report page | Slide | Evidence|
|---|---:|---:|---|
| Motivation, opening pair and literature | 1–2 | 1–3 | [results/snapshot.csv](results/snapshot.csv) |
| Universe, exposure and double sort | 1–3 | 3–6 | [results/coverage_summary.csv](results/coverage_summary.csv) |
| Table 1. Descriptive statistics | 2 | 5 | [results/table1.csv](results/table1.csv) |
| Table 2. Double sort and heat map | 3 | 6, 9, 17 | [results/pricing_grid.csv](results/pricing_grid.csv) |
| Table 3. Raw returns and spread | 3 | 7 | [results/table3.csv](results/table3.csv) |
| Table 4. Alpha, t-statistics and size attribution | 4 | 8 | [results/table4.csv](results/table4.csv) |
| Stress and ordinary months | 5 | 9 | [results/table5.csv](results/table5.csv) |
| Traditional and enhanced strategy performance | 5–6 | 10–11, 18 | [results/table5_monthly.csv](results/table5_monthly.csv) |
| Active returns, matched risk and subperiods | 6–7 | 12, 19 | [results/course_evaluation.csv](results/course_evaluation.csv) |
| Historical measurement to sector forecasts | 7–8 | 13–14 | [results/network_example.csv](results/network_example.csv) |
| Allocation, breadth and limitations | 8–9 | 15–16, 20 | [results/ai_paired.csv](results/ai_paired.csv) |
| Twelve real rows, contributions and code | 11–12 | — | [results/snapshot.csv](results/snapshot.csv) |

Before printing, complete names, student IDs, responsibilities, programming lead and contribution shares totaling 100% on p. 11. The class roster is due to the TA by Dec 10, 2026. Submit the printed report on presentation day.

## Findings

After combining the bands, monthly means rise from 0.51% for CD1 to 0.97% for CD5. The gross high-minus-low spread is 0.458%, with a serial-dependence-adjusted t of 1.73. The direction fits compensation, but the estimate is imprecise. Perhaps the endpoints simply hold different size or value stocks.

Read wealth above and drawdowns from running peaks below. Enhanced and traditional portfolios end at 11.72 and 9.21, compounding net at 10.84% and 9.73%. Enhanced volatility is higher and its drawdown reaches -59.90%. The gross market line gives context. The two calm portfolios isolate the selection change. How much of the full-period result reflects low-volatility style?

A allocates by inverse sector volatility; B tilts it by marginal stress. C tilts by conditional Bernoulli co-stress, D by PairMask. C and D share the stress-count distribution, universe, fees and full equity budget. D has slightly lower volatility and drawdown. Its net monthly edge is -0.35 bp, with a 95% interval of [-1.19, 0.49]. Both panels share 23 months. The joint structure describes risk pairings; its incremental payoff is imprecise.

## Replication and version history

The build uses verified monthly returns, forecasts and observed stock records. Run the public checks, rebuild DOCX, PPTX, charts and notes, then export PDFs using the data guide before rebuilding the page map.

```shell
python src/verify_results.py
python src/publish.py
# Export both DOCX and PPTX to PDF (data/README.md)
python src/project_notes.py
```

[Old and new order](research/sequence-crosswalk.md) · [Independent reconstruction](research/audit.md) · [Data guide](data/README.md) · [Findings](research/findings.md)
