# Co-distress and portfolio construction in China

[中文版](README.zh-CN.md)

A financial economics course project on co-distress exposure in Shanghai and Shenzhen equities. Two stocks may have the same daily volatility but offer different diversification when a portfolio is under stress. We ask whether that difference predicts next-month returns and how much of the spread reflects size and value exposure.

[Print report](deliverables/en/Co-distress%20and%20asset%20pricing.pdf) · [Editable report](deliverables/en/Co-distress%20and%20asset%20pricing.docx) · [Presentation with speaker notes](deliverables/en/Class%20presentation.pptx) · [Projection PDF](deliverables/en/Class%20presentation.pdf)

## Course sequence

| Requirement | Report pages | Slides |
|---|---:|---:|
| Motivation and economic intuition | 1–2 | 1–2 |
| Data, formation, sorts and pricing model | 3–4 | 3–4 |
| Signal, stock returns, portfolio returns and factors | 5 | 5–6 |
| Mean monthly raw returns for Q1–Q5 and H−L | 6 | 7 |
| Monthly alphas and t-statistics for all six portfolios | 7 | 8 |
| Further analysis and interpretation | 8–14 | 9–18 |

Page 15 lists sources. Page 16 includes twelve observations from the estimation sample and a table for actual group contributions. Page 17 gives the main code excerpts. The instructor requires names, student IDs, individual tasks, programming responsibility and contributions adding to 100%. The group completes these fields before printing. Submit the printed report on presentation day. The class deadline to email the roster to the TA is December 10, 2026.

## Findings

The funded portfolio holds the middle three co-distress quintiles in the lowest volatility band, weights by square-root capitalization and waits one month to execute. Over 287 months (Feb 2001–Dec 2024), net CAGR at 10 bp per unit traded was 10.84% versus 9.73% for the matched full band. Terminal wealth was 11.73 versus 9.21. The strategy drew down 59.93%. A 15% risk budget reduced drawdown to 39.21% and CAGR to 9.13%. The middle-three rule was explored after examining quintile returns. It earned 12.40% annualized in 2013–24, slightly below the full band’s 12.59%.

Over 288 holding months from January 2001 through December 2024, the high-exposure endpoint out-earned the low-exposure endpoint in all five own-volatility bands. Q1 through Q5 returned 0.51%, 0.71%, 0.80%, 0.87% and 0.97% per month. The spread averaged 0.46 percentage points (t = 1.73). Its local three-factor alpha was −0.02% (t = −0.12), versus +0.40% (t = 2.06) under CH-3. The report examines size matching, equal weighting, trading costs and subperiods.

The sector extension uses the project’s PairMask model's 256 joint states over eight sectors. For each sector we estimate the average fraction of other sectors under stress conditional on its own stress and form next-month portfolios. The matched conditional Bernoulli benchmark shares its predicted count distribution. The intraday experiment defines stress as high volatility, while the historical stock-level sort defines a bad day by downside returns.

## Volatility and joint risk

Report pp. 12–13; slides 16–17. Adding the low-minus-high volatility return to FF3 reduces monthly alpha from 0.295% to 0.076% (t = 0.82) over 287 months. For 23 overlapping months we additionally examine the lagged probability of at least four stressed sectors and the realized high-minus-low sector-stress spread. This short regression is descriptive.

## Coverage and course evaluation

The pricing universe contains 5,333 distinct tickers (median 1,864 per month). The 287-month funded simulation held 3,174 distinct names, ranging from 99 to 603 per month with a median of 219. The sector exercise uses 32 separate panel constituents in total. Report Appendix C (pages 18–19) and backup slides 19–20 give the details. At equal benchmark risk the strategy earned 0.056 percentage points more per month using Lecture 4, page 47.

## Rebuild

With Python 3.10, run from the repository root. The published result tables suffice to rebuild both language editions and all eight figures per language. The Chinese edition uses Microsoft YaHei and SimSun.

```shell
python -m pip install -r requirements.txt
python src/verify_results.py
python src/publish.py
```

Export DOCX to A4 PDF and PPTX to widescreen PDF with Word/PowerPoint or LibreOffice. See the [bilingual data guide](data/README.md) for input formats and the full analysis workflow, and the [reference list](literature/sources.json) for the paper titles, journals, years and DOIs.
