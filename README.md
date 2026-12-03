# Do stocks that fall together earn a premium?

[中文版](README.zh-CN.md)

A financial economics course project on co-distress exposure in Shanghai and Shenzhen equities. Two stocks may have the same daily volatility but offer different diversification when a portfolio is under stress. We ask whether that difference predicts next-month returns and how much of the spread reflects size and value exposure.

[Print report](deliverables/en/Co-distress%20and%20asset%20pricing.pdf) · [Editable report](deliverables/en/Co-distress%20and%20asset%20pricing.docx) · [Presentation with speaker notes](deliverables/en/Class%20presentation.pptx) · [Projection PDF](deliverables/en/Class%20presentation.pdf)

## Course sequence

| Requirement | Report pages | Slides |
|---|---:|---:|
| Motivation and economic intuition | 1–2 | 1–2 |
| Data, formation, sorts and pricing model | 3 | 3 |
| Signal, stock returns, portfolio returns and factors | 4 | 4–5 |
| Mean monthly raw returns for Q1–Q5 and H−L | 5 | 6 |
| Monthly alphas and t-statistics for all six portfolios | 6 | 7 |
| Further analysis and interpretation | 6–9 | 8–12 |

Page 10 lists sources. Page 11 includes twelve observations from the estimation sample and a table for actual group contributions. Page 12 gives the main code excerpts. The instructor requires names, student IDs, individual tasks, programming responsibility and contributions adding to 100%. The group completes these fields before printing. Submit the printed report on presentation day. The class deadline to email the roster to the TA is December 10, 2026.

## Findings

Over 288 holding months from January 2001 through December 2024, the high-exposure endpoint out-earned the low-exposure endpoint in all five own-volatility bands. Q1 through Q5 returned 0.51%, 0.71%, 0.80%, 0.87% and 0.97% per month. The spread averaged 0.46 percentage points (t = 1.73). Its local three-factor alpha was −0.02% (t = −0.12), versus +0.40% (t = 2.06) under CH-3. The report examines size matching, equal weighting, trading costs and subperiods.

The sector extension uses the original PairMask model's 256 joint states over eight sectors. For each sector we estimate the average fraction of other sectors under stress conditional on its own stress and form next-month portfolios. The matched conditional Bernoulli benchmark shares its predicted count distribution. The intraday experiment defines stress as high volatility, while the historical stock-level sort defines a bad day by downside returns.

## Rebuild

With Python 3.10, run from the repository root. The published result tables suffice to rebuild both language editions and all seven figures per language. The Chinese edition uses Microsoft YaHei and SimSun.

```shell
python -m pip install -r requirements.txt
python src/verify_results.py
python src/publish.py
```

Export DOCX to A4 PDF and PPTX to widescreen PDF with Word/PowerPoint or LibreOffice. See the [bilingual data guide](data/README.md) for input formats and the full analysis workflow, and the [reference list](literature/sources.json) for the paper titles, journals, years and DOIs.
