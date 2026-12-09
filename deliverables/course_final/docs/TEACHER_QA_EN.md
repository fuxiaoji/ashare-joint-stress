# Mock defence: questions and answers

所有数字来自 `results/` 与报告同一数据源。

## 1. Is this a risk-premium or a risk-management study?

Both, but the main question is risk management: first test whether S is compensated, then whether it can keep returns while limiting extreme losses.

## 2. How does S differ from a correlation?

A correlation uses all daily returns and linear comovement; S looks only at bad days and counts how many peers are in their own bad days when a stock has its worst days.

## 3. Why not study covariance directly?

Covariance averages comovement over all days and is diluted by calm periods; S focuses on adverse states, closer to loss aversion.

## 4. Why 252 days and 10%?

About 252 sessions a year; the 10% cut gives roughly 25 bad days per stock, enough observations while focusing on the tail. Both were fixed in advance.

## 5. Why quintiles?

A Fama-style sort shows monotonicity without imposing linearity and gives a clean H−L spread.

## 6. Why a double sort?

Sorting within volatility bands rules out “high S is just high volatility”; it does not control every confounder.

## 7. Why do value and equal weights differ?

Q1 holds 47.6% of market capitalization and Q5 only 8.5%; equal weights amplify small firms and widen the spread (0.687% versus 0.453%).

## 8. How are SMB and HML built?

June sorts on the size median and prior-December B/M with 30/70 breakpoints, value weighted, held twelve months; a local simplified version.

## 9. Why is FF3 alpha insignificant but CH-3 significant?

The local size factor absorbs the spread (contribution 0.495%); CH-3 excludes the smallest 30% of stocks and prices size differently.

## 10. Is this just a small-cap effect?

Size is the main channel, but a positive spread survives size matching (0.35%, t = 2.56) with less precision.

## 11. Why not buy the lowest-S group?

It has the least risk (volatility 19.71%) but earns only 5.60%, too little for long-run wealth.

## 12. Why the middle three?

They sit at a better risk–return point; the rule is the product of historical exploration, not a theoretical optimum.

## 13. Is the middle-three rule chosen ex post?

Yes, it came from earlier work. It is presented as a candidate, with its weaker 2013–2024 record.

## 14. Why square-root capitalization weights?

It lies between cap and equal weights, limiting single-stock dominance without ignoring size.

## 15. Why monthly rebalancing and a one-month delay?

S uses month-end information, trading one month later makes it implementable, and holding for a further month avoids look-ahead.

## 16. Why a 15% risk budget?

A pre-specified teaching target near the lower end of the strategy’s realized volatility; no parameter search.

## 17. Is the improvement just holding cash?

The position is the main source, but no fixed share should be quoted: with position first it contributes 14.45 points, with selection first 18.45, and the interaction is 3.99. Both orders are descriptive, not causal. At the same position B still earns about 0.8 points more.

## 18. How do you show S has independent value?

The unified experiment: B beats A by +0.83 (95% interval -0.46 to +2.23) a year but with a worse tail; the C tilt improves the tail. The value is conditional.

## 19. Why is B’s ES worse at the same position?

B drops the low-S large caps and concentrates in the middle, earning more normally but losing more in extreme months.

## 20. Can drawdown fall while ES rises?

Yes. Drawdown depends on the path and duration, ES on the worst 5% of days; B has a worse daily tail but a shorter crisis path.

## 21. Why weaker results in 2013–2024?

The rule was frozen and the later period is indeed weaker. Possible explanations include stronger compensation early on and later changes in size/style and market structure, but these remain unverified possibilities; the paper does not identify the mechanism and does not present them as proven causes.

## 22. Return retention versus wealth retention?

It keeps 93.8% of the annual return but only 87.6% of terminal wealth (8.07 versus 9.21) after compounding.

## 23. How are suspensions and delistings handled?

Missing quotes carry the last price; a whole month without a quote earns RF. Limit-down sales and delisting recoveries are not modelled; these are simulations.

## 24. CB versus PairMask?

CB fixes the stressed count and allocates by marginals; PairMask adds pair interactions while sharing the count distribution.

## 25. Did PairMask enter the long-run strategy?

No. The long-run strategy uses historical S and the risk budget; PairMask is a separate forward-looking extension.

## 26. Why did the intraday model not deliver?

Turnover is absorbed by costs: four rebalances a day earn 0.53% under institutional fees with 52.79% daily turnover.

## 27. What is the main finding?

Co-distress carries return information, but the independent premium depends on the model; drawdown protection comes mainly from the position, and S trades return against tail risk.

## 28. What is the biggest limitation?

Every period was analysed earlier; ST/delisting/suspension fills are missing; the PairMask sample is small.
