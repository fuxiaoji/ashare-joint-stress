# Beyond Volatility: Joint Risk, Asset Pricing and Portfolio Allocation

## 1. Beyond Volatility: Joint Risk, Asset Pricing and Portfolio Allocation

Suppose we divide our capital among steel, telecom, spirits and pharmaceuticals. Does this guarantee protection in a market downturn? Investors care about the stand-alone risk of each asset and how these risks coincide. We ask whether joint risk helps explain stock returns and improve capital allocation. A four-sector example motivates tests using 24 years of A shares and two intraday panels.

## 2. Same marginal risks, different pairings

These are hypothetical markets. Each industry has a 50% stress probability and exactly two are stressed at every draw. Steel and telecom share stress with probability 50% in A and 0% in B. A portfolio holding half its capital in each has all its capital stressed half the time in A, whereas in B only half is stressed each time. Equal marginals and breadth can therefore generate different portfolio risks. How does dependence enter formal portfolio theory?

## 3. Markowitz: own risk and covariance

Portfolio variance is σₚ²=Σᵢwᵢ²σᵢ²+2Σᵢ<ⱼwᵢwⱼCov(rᵢ,rⱼ). The first term measures own-risk contributions and the second records return comovement. For two assets with 10% volatility and equal weights, correlations of −1, 0 and 1 produce portfolio standard deviations of 0%, 7.07% and 10%. In mean–variance theory investors prefer less variance at a given expected return. Ordinary correlation pools good and bad days, raising the question of whether adverse states deserve special attention.

## 4. What compensation do investors require for bad-day losses?

Risk aversion raises marginal utility u′(W) as wealth falls. Losing money when aggregate wealth is already low can be especially costly. The pricing condition E[mR]=1 implies that, other things equal, a more negative covariance of return with the stochastic discount factor m requires a higher premium. Ang, Chen and Xing (2006) study downside risk; Longin and Solnik (2001) study extreme correlation. Our finite-threshold event measure differs from return covariance and limiting tail dependence. Do stocks that share more adverse days earn more within similar volatility groups?

## 5. Historical exposure S: count peers on bad days

At each month-end, use 252 market trading days. For stocks with at least 200 valid returns and a valid final day, set each cutoff at its ceiling(0.1n)-th smallest return. On a target stock’s bad days, calculate the share of other observed stocks below their own cutoffs and average those shares. The teaching example yields (2/4+1/3)/2 = 41.7%. Missing peers enter neither numerator nor denominator; sorting additionally requires positive formation capitalization. We now measure this feature across the market.

## 6. A 24-year panel reveals substantial cross-sectional heterogeneity

The main sample covers 288 months in 2001–2024, 5,333 distinct Shanghai/Shenzhen tickers and 644,307 stock-months. Adjusted daily returns and month-end capitalization come from the local archive with monthly formation. Median S is 35.37%, mean S 36.23%, and the 10th–90th percentiles are 22.15% and 52.43%. Average daily own volatility is 2.83%. Funded holdings form a narrower subset. We first examine the signals and coverage, then returns and factors.

## 7. Descriptive statistics: portfolios and factors

The main sample covers 288 months in 2001–2024, 5,333 distinct Shanghai/Shenzhen tickers and 644,307 stock-months. Adjusted daily returns and month-end capitalization come from the local archive with monthly formation. Median S is 35.37%, mean S 36.23%, and the 10th–90th percentiles are 22.15% and 52.43%. Average daily own volatility is 2.83%. Funded holdings form a narrower subset. We first examine the signals and coverage, then returns and factors. All descriptive columns are percentages.

## 8. Descriptive statistics: portfolios and factors

The main sample covers 288 months in 2001–2024, 5,333 distinct Shanghai/Shenzhen tickers and 644,307 stock-months. Adjusted daily returns and month-end capitalization come from the local archive with monthly formation. Median S is 35.37%, mean S 36.23%, and the 10th–90th percentiles are 22.15% and 52.43%. Average daily own volatility is 2.83%. Funded holdings form a narrower subset. We first examine the signals and coverage, then returns and factors. All descriptive columns are percentages.

## 9. Control volatility composition before comparing returns

Take 100 hypothetical stocks. Split them into five volatility bands of 20; within each band rank S into five groups of four. Pool corresponding exposure groups across all five bands and compare the highest with the lowest. In the real data, cell returns are capitalization-weighted using formation information, then averaged across the five bands; the outcome is next-month return. This controls volatility-band composition, while other characteristics may still differ.

## 10. Co-distress exposure and average returns

The heatmap shows actual mean returns for 25 portfolios. Pooled monthly returns rise from 0.510% at the lowest exposure to 0.968% at the highest. The high-minus-low spread is 0.458%, HAC t=1.73. The direction is consistent with compensation but does not reject zero at the two-sided 5% level. The table retains raw returns and t-statistics for all portfolios. Could conventional risk exposures account for the premium?

## 11. From raw return to alpha: pricing depends on the benchmark

Beta measures sensitivity to a risk factor. CAPM uses market excess return; FF3 adds size and value; China CH-3 uses market-specific size and earnings-to-price value factors. Alpha is the model-unexplained average excess return, and t divides an estimate by its HAC standard error. The high-minus-low alpha is −0.021% under our FF3 and +0.405% under CH-3; the FF3 size contribution is about 0.413 percentage points. Fama’s (1991) joint-hypothesis problem makes conclusions conditional on the pricing model. The evidence is directional and does not establish an independent premium.

## 12. Pricing test: portfolio alphas and t

Beta measures sensitivity to a risk factor. CAPM uses market excess return; FF3 adds size and value; China CH-3 uses market-specific size and earnings-to-price value factors. Alpha is the model-unexplained average excess return, and t divides an estimate by its HAC standard error. The high-minus-low alpha is −0.021% under our FF3 and +0.405% under CH-3; the FF3 size contribution is about 0.413 percentage points. Fama’s (1991) joint-hypothesis problem makes conclusions conditional on the pricing model. The evidence is directional and does not establish an independent premium.

## 13. Compensation and whether to hold the risk are distinct questions

Within the lowest-volatility band, the lowest S group averaged −8.82% in the 29 worst market months and the highest S group −11.63%; in the other months they earned 1.71% and 2.54%. Higher ordinary-month returns come with worse adverse-month losses. A risk-averse investor may want compensation without concentrating in the highest exposure. We explore the middle 60% against the full low-volatility band; the rule is not established as optimal.

## 14. A joint-risk-aware low-volatility portfolio

At formation t, freeze the lowest-volatility band and its middle three S groups, using square-root capitalization weights. Execute at end t+1 where a final-session quote exists; hold in t+2. Unfilled capital earns RF and both strategies pay 10 bp per traded currency unit. In Feb 2001–Dec 2024, net annualized returns are 9.73% versus 10.84%, Sharpe ratios 0.42 versus 0.45 and annual volatility 23.69% versus 25.27%. Higher return accompanies higher volatility. NAV, drawdown, active returns, subperiods and LVOL attribution evaluate the economic outcome. The middle rule trails the full band in 2013–24.

## 15. Historical S averages away the identities of risky holdings

Historical dependence changes with market conditions and an average can lose sector identities. For fixed N and law, let K=ΣᵢXᵢ. Since E[K−1|Xᵢ=1]=Σⱼ≠ᵢP(Xⱼ=1|Xᵢ=1), Sᵢ=E[K−1|Xᵢ=1]/(N−1). In both original hypothetical markets K=2, so every S is 1/3, although steel–telecom joint probability is 50% versus zero. The actual daily measure uses a varying observed-peer denominator; this identity explains the fixed-universe case. How can we predict complete sector configurations?

## 16. PairMask predicts the joint stress state over the next hour

Eight baskets represent petroleum, steel, machinery, appliances, spirits, pharma, telecom equipment and electricity, two stocks each. Five-minute histories form 204 features encoded through layers of 96 and 64 units. The model forecasts the count K, then reveals two masked blocks with 28 pair interactions, normalizing over feasible completions to yield 256 state probabilities. Training is 2019–22, validation 2023, test 2024–25, on disjoint stock panels. The label is next-hour realized volatility exceeding the same-clock training 80th percentile; it is distinct from a negative return.

## 17. Marginals, breadth and the complete joint law

Marginals describe how risky steel is on its own; breadth describes how many industries are stressed; the joint law says whether steel and telecom are stressed together. In the two teaching markets marginals and P(K=2)=1 are identical. The full law distinguishes them. The independent comparator matches all PairMask marginals but leaves the count free. Conditional Bernoulli allocates states by industry odds while matching PairMask's count probabilities exactly; its marginals can differ slightly. The two comparisons answer complementary questions.

## 18. From the joint law to portfolio exposure

Define the stressed capital share Z=ΣwᵢXᵢ. Its second moment is E[Z²]=Σwᵢ²P(Xᵢ=1)+2Σᵢ<ⱼwᵢwⱼP(Xᵢ=1,Xⱼ=1). The state law also gives P(Z≥50%). In the example with half invested in steel and half in telecom, E[Z²] is 0.5 in A and 0.25 in B. P(Z≥50%) is 0.5 in A and 1 in B, while all-capital stress is impossible in B. These describe concentration and threshold stress respectively; neither measures realized losses nor return variance. We first forecast them using fixed equal and inverse-volatility weights, then allocate capital.

## 19. Same labels and dates: historical versus forecast laws

The bridge uses 968 panel-days at 14:00 in 2024–25. Historical frequencies use the preceding 60 same-clock observed states. Other models are marginal independence, count-matched conditional Bernoulli and three frozen PairMask seeds averaged as probabilities. Inverse-volatility half-capital stress Brier scores are 0.05159, 0.03151, 0.03253 and 0.03235, respectively. PairMask clearly improves on history and slightly on conditional Bernoulli, while independence performs best. Average absolute marginal gaps between PairMask and conditional Bernoulli are 0.22 and 0.44 percentage points by panel; their count laws match to about 2×10⁻⁷. The small differences cannot be attributed exclusively to dependency.

## 20. Joint-law allocation reduces exposure concentration, with weaker returns

Average the formation month's one-hour joint laws and minimize E[Z²] subject to full investment and each sector within five percentage points of inverse-volatility weights. Implement next month, charging 10 bp per traded unit. Across 23 common holding months, PairMask direct allocation has realized E[Z²] of 0.03529 versus 0.04428 for the baseline, around 20.3% lower; its net CAGR is 16.14% versus 18.90%. Historical joint allocation earns 18.92%, independent marginals 16.26%, and conditional Bernoulli 16.44%. Lower stress concentration need not reduce return volatility or drawdown. The one-hour law informs allocation; monthly returns are a separate economic outcome.

## 21. Conclusion: the economic value of joint risk depends on the objective

Return to our four-industry investor: owning several sectors is only the start of diversification; we must know which risks coincide. Historical S distinguishes returns and bad-month losses, while familiar factors explain much of the premium. The middle-three rule raises full-sample net CAGR with greater volatility and uneven subperiod performance. PairMask retains configurations and clearly improves forecasting over rolling history. Direct joint allocation reduces realized stress concentration but has not surpassed conventional allocation returns. Wider point-in-time sector baskets offer a natural next test of transfer.

## 22. Backup: risk and return trade-off

At formation t, freeze the lowest-volatility band and its middle three S groups, using square-root capitalization weights. Execute at end t+1 where a final-session quote exists; hold in t+2. Unfilled capital earns RF and both strategies pay 10 bp per traded currency unit. In Feb 2001–Dec 2024, net annualized returns are 9.73% versus 10.84%, Sharpe ratios 0.42 versus 0.45 and annual volatility 23.69% versus 25.27%. Higher return accompanies higher volatility. NAV, drawdown, active returns, subperiods and LVOL attribution evaluate the economic outcome. The middle rule trails the full band in 2013–24.

## 23. Backup: actual probabilities of all 256 states

Top: average probability over 484 14:00 origins on the original panel in 2024–25, grouped by count and ranked within group. Bottom: both models share the breadth distribution up to numerical precision.

## 24. Backup: portfolio stress probability calibration

Compare mean forecast probability to observed event rates within fixed bins. Perfect calibration lies on the diagonal. Counts on the right show how much evidence each bin has.

## 25. Backup: subperiods and trading costs

The middle group earns 9.29% versus 6.92% early and 12.40% versus 12.59% late. Higher fees generally narrow its edge. The 2025 extension supplements the 24-year main sample.

## 26. Backup: active and factor-adjusted returns

Active return is the difference between two net long returns: 0.115% monthly, t=1.83. FF3 alpha is 0.067%, t=1.15, and CH-3 alpha 0.113%, t=2.05. Benchmark selection changes the inference.

## 27. Backup: LVOL attribution

Adding the execution-timed low-minus-high volatility factor reduces FF3 monthly alpha from 0.295% to 0.076%, and t from 2.76 to 0.82. Much performance is associated with low-volatility exposure.

## 28. Backup: complete probability scoring comparison

Four laws are scored using equal and inverse-volatility weights. PairMask lowers all three errors against history, whereas independence has slightly lower errors. With equal weights, the two count-matched laws necessarily agree on portfolio risk.

## 29. Backup: 23-month sector allocation results

The first four rows use inverse-volatility and average-risk tilts; the last four optimize joint second moments. All share 23 months and costs. Lower stress concentration must be interpreted alongside more trading and weaker returns.

## 30. Backup: coverage and holdings

The 5,333 eligible stocks and 3,174 funded stocks are distinct across time. Monthly counts vary, peaking at 5,039 eligible stocks.

## 31. Backup: monthly returns, trading and alpha

Compare funded monthly return, trading and final wealth. The 10 bp cost is charged on traded capital; post-cost funds are invested. The market row is a gross benchmark.

## 32. Backup: 5×5 double-sort estimates

Within each cell formation capitalization weights returns; pooled exposure portfolios equally average the bands. The final column is the HAC t-statistic of each band's high-minus-low spread.

## 33. Backup: actual data snapshot

These are actual December 2023 formation records. S, volatility, group and cap are formation information; the final column is the realized adjusted return in January 2024.