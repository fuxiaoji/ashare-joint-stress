# Beyond Volatility — 2026-12-04 revision / 超越个体波动率

The new editions are in `deliverables/zh/joint_risk` and `deliverables/en/joint_risk`. The previous report, deck and scripts remain available. The report follows eight chapters and the presentation follows one continuous question about the joint risk of industry holdings. Additional evidence tables follow the conclusion.

## New experiments / 新增实证

- `joint_bridge_replay.py` restores all three original frozen seeds for both panels, reproduces the archived observed-state likelihoods, enumerates all 256 complete states and verifies the common count distribution.
- `joint_bridge.py` constructs a causal 60-observation same-clock historical law, a marginal-independent law, count-matched conditional Bernoulli and PairMask. The historical and new forecasts all evaluate the same 968 panel-days (484 common dates). It also fixes weights before the forecast period and compares the equal and inverse-volatility portfolio event scores.
- The observed label is the next-hour sector volatility exceedance, not negative stock returns. The 23-month allocation experiment uses formation-month forecasts, the common execution convention, full-equity target, ±5 percentage point sector tracking band and 10 bp cost.
- Data outputs: `bridge_scores.csv`, `bridge_paired.csv`, `bridge_matching.csv`, `bridge_calibration.csv`, `bridge_allocation.csv`, `bridge_returns.csv`, `bridge_weights.csv`, `bridge_realized.csv` and `bridge_daily.csv`. The latter contains panel IDs and aggregate portfolio risk scores; the private full laws remain under `data/`.

## Main results / 主要结果

Two panels, 484 common test dates. For inverse-volatility portfolio, half-capital stress Brier = 0.051592 (historical), 0.031509 (independent), 0.032529 (CB), 0.032350 (PairMask). PairMask versus history and CB differences exclude zero under the ten-date moving-block bootstrap, while the independent comparator has the lower point estimate and its interval crosses zero. Equal-weight second moments and threshold probabilities agree between the count-matched models up to numerical precision, as predicted by the theoretical identity. The mean absolute marginal mismatch between PairMask and CB is 0.22 and 0.44 percentage points by panel.

The direct PairMask allocation achieves realized stressed-capital squared share 0.03529 versus 0.04428 under the inverse-volatility baseline (approximately 20.3% lower), but with worse 23-month net CAGR (16.14% versus 18.90%), volatility (18.13% versus 17.03%) and maximum drawdown (−9.85% versus −9.20%). The historical law yields 18.92% CAGR. Both the favorable risk result and the weaker return result are included in the new editions. No new model training or return-based tuning.

## Reproduction / 复现

Run the frozen archive's PyTorch runtime to export the laws, then use the course environment for the bridge and deliverables:

```shell
python src/joint_bridge_replay.py PATH_TO_SECTOR_MODEL_ARCHIVE
python src/joint_bridge.py
python src/joint_theory_publish.py
```

Convert each `Joint_Risk_Report.docx` and `Joint_Risk_Presentation.pptx` to PDF with LibreOffice. The report retains the original sample description, raw portfolio returns, CAPM, FF3 and CH-3 estimates, main code extracts, actual twelve-row snapshot and group contributions template. Names, tasks and contribution shares still require the group's actual information.
