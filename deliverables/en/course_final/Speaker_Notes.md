# Speaker notes: Co-distress Risk and Portfolio Risk Management: Evidence from the Chinese A-Share Market

## 1. Why can several low-risk assets form a high-risk portfolio?

Hello. Our topic is co-distress risk and portfolio risk management. We start with a simple question: if we hold four sectors and each is stable on its own, is the portfolio safe? The chart says: not necessarily. Suppose steel, telecom, pharmaceuticals and spirits each have 20% annual volatility and we hold 25% of each. If they are uncorrelated, the portfolio volatility is only 10%. If the correlation is as high as 0.9, it rises to 19.2%, almost no diversification at all. This is a hypothetical teaching example, not real data. The point is a single one: whether diversification works depends on whether the assets fall on the same day. We call this co-distress, and it is where the project begins.

## 2. Portfolio theory: variance, covariance and diversification

In the formula from class, portfolio variance has two parts. The first adds up each stock’s own variance. The second is the covariance between pairs, which is exactly “when you fall, I fall too”. The trouble is that a stock’s own volatility says nothing about whether it falls together with others. The table shows four real stocks at the end of November 2024. Kweichow Moutai and Baosteel have similar daily volatility, about 1.6% to 1.7%, and both have a low share of peers in distress on their own bad days, roughly 19% to 22%. ZTE is more volatile at 2.6% and also has the highest share, 35%. So among stocks that look equally calm, the chance that others will share the loss differs a lot. The last column shows next-month returns, a reminder that single months are noisy.

## 3. The sorting score S and a simple example

This is our score S, computed in three steps. Step one: for each stock, look at the past 252 trading days and mark the worst 10% of returns as the stock’s own bad days. Step two: on each bad day, count the share of other stocks that are also in one of their own bad days. Step three: average those shares. The chart is a teaching illustration. The telecom stock has three bad days: on the first, two of seven peers are in distress; on the second, four of seven; on the third, none. The average is about 29%. A higher S means the stock can rely less on other stocks when it falls. In the real data S averages about 36%. It is almost uncorrelated with a stock’s own volatility, about minus 0.07, and negatively correlated with size. So S measures who falls together with whom, not how much a stock falls.

## 4. Data and sample

Our data are daily records for Shanghai and Shenzhen A shares: closing price, volume, adjustment factor and total market capitalization. The universe covers ordinary A shares on the main, SME, ChiNext and STAR boards. A stock needs at least 200 valid trading days over the past year and must be tradable at month-end; stocks that later stopped trading stay in the history. The main sample runs from January 2001 to December 2024, 288 months, with 5,333 distinct stocks and about 644,000 stock-months. The number of eligible stocks grows from 884 in the first month to over 5,000 recently. The market, size and value factors are built from the same quotes; the Chinese three-factor CH-3 data come from the database published by Liu, Stambaugh and Yuan. Calendar 2025 is reported separately as an extension.

## 5. Descriptive statistics (1): score, stock returns and portfolios

This table is the descriptive statistics in percent. Look first at the “Unit” column. It separates two kinds of data. The first three rows are stock-month observations, one record per stock per month. The rows below are monthly portfolio observations, one per month. S averages 36.2% with a median of 35.4% and a 10th-to-90th percentile range of roughly 22% to 52%. The firm monthly return has a mean near 1% but a median of minus 0.23% and a standard deviation of 13.7%: individual A-share returns are right-skewed, with a few large gains pulling the mean up. After diversification, the standard deviation of the quintile returns falls to 6.8%–9.3% and rises from Q1 to Q5.

## 6. Descriptive statistics (2): risk factors

This page covers the risk factors and the spread. The risk-free rate averages 0.18% a month and is very stable. The market factor averages 0.42% but has a standard deviation of 7.3%, so it swings a lot. The size factor SMB averages 0.48%, the value factor HML 0.33%, and the CH-3 value factor VMG 1.10%, the highest mean of all. Now look at the H−L row. It means buying the highest-S group and selling the lowest-S group earns an average of 0.45% more a month, with a standard deviation of 6.2%. The pricing test asks exactly this: can the traditional factors above explain that 0.45%?

## 7. Fama-style quintile sort

This is the Fama-style sort required by the course. At each month-end, rank all eligible stocks by S from low to high and split them into five equal groups: Q1 is the lowest 20%, Q5 the highest. Names and weights are fixed with information known in that month. The main result is value weighted, and equal weights serve as robustness. We then hold for one month and record the realized return. Q5 minus Q1 is the high-minus-low spread H−L. The next month we repeat. The procedure uses only information available at formation, never future data. Note that Q1 to Q5 here is the whole-market univariate sort. Our earlier double sort, volatility bands first and then S, is called CD1 to CD5 in the report and is kept separate.

## 8. Raw monthly returns of the five groups and H−L: value weighted versus equal weighted

Here are the results. The dark bars are the value-weighted main result: mean monthly returns from Q1 to Q5 are 0.581%, 0.752%, 0.763%, 0.897% and 1.034%, rising group by group. The high-minus-low spread is 0.453% a month with a Newey–West t-statistic of 1.42. The grey bars are the equal-weighted results, with a larger spread of 0.687% and a t-statistic of 3.59. So the first conclusion is that high-S stocks do earn more on average, in the direction predicted by risk compensation. But the value-weighted t-statistic is only about 1.4, below the usual significance level, and we state that honestly.

## 9. CAPM, FF3 and CH-3 abnormal returns and t-statistics

A high raw return is not automatically an abnormal return. We ran time-series regressions on three models; the table gives monthly alphas and t-statistics. Under the CAPM, which adjusts for market risk only, the H−L alpha is 0.352% with a t-statistic of 1.17. After adding size and value, the local FF3 model gives -0.139%. Under the CH-3 model for China the alpha is 0.435% with a t-statistic of 2.45, significant at 5%. Why does the answer change with the model? It comes down to the style exposure of the long–short portfolio, which is the next slide.

## 10. Inside the calm band: the return and risk gradient of five groups

Before turning to strategies, look at the five S groups inside the lowest-volatility 20%. Top left: net CAGR is not monotone—the lowest-S group earns only 5.60%, the highest 9.65%, and the second group the most, 11.01%. Top right: annualized volatility rises monotonically from 19.71% to 26.64%. Bottom left: the daily ES95 return falls monotonically from -3.09% to -4.38%, so tail losses grow group by group. Bottom right puts return against risk: the lowest-S group has the least risk but too little return, the highest-S group has the most risk without the highest return, and the middle groups sit at a more favorable point. This motivates exploring the middle three, but it is not a proof of optimality—the rule came from earlier historical exploration.

## 11. From asset pricing to risk management: the economic logic

The key is what each group holds. In the upper-right chart, Q1, the lowest-S group, contains 47.6% of total market capitalization on average, while Q5 holds only 8.5%. Low-S stocks are often large firms such as banks and utilities; high-S stocks are smaller. So H−L carries a long-small, short-large exposure. The waterfall on the left splits the 0.453% spread: the size factor alone contributes 0.495%, more than the whole spread, which is why the FF3 alpha has to be negative. The CH-3 size factor excludes the smallest 30% of stocks, so an alpha remains. The lower-right chart takes another angle: in the worst tenth of market months, Q1 loses -10.70% and Q5 -13.16%. High-S stocks earn a little more because they lose more when the market falls. Can we use that knowledge to protect a portfolio? That is the question for the second part.

## 12. The trading strategies and the monthly rebalancing process

The pricing test shows that high S is compensated, but it does not tell us how to invest. In the second part we apply S to a strategy that can actually be traded, aiming to keep long-run returns while limiting extreme losses. Every strategy selects from the lowest-volatility 20% of stocks and weights them by the square root of capitalization. Strategy A is traditional low volatility: hold the whole pool. Strategy B is the middle three we found earlier: split the pool into five S groups and hold only the middle three. Strategy C is the new tilt: keep the whole pool but shift weight toward low-S stocks. The timeline shows the process: signals at month-end, trading one month later, then one month of holding, with cash earning the risk-free rate. On top sits a 15% risk budget: if the strategy’s past volatility is 20%, we hold 75% in stocks and keep the rest in cash.

## 13. Long-run returns and cumulative wealth

First, is the return preserved? The chart shows the wealth of one unit on a log scale, net of 10 basis points of costs. Grey is the market: over 24 years it grows to 2.7 times, 4.18% a year. The dark solid line is traditional low volatility at 9.73% a year, ending at 9.2 times; the middle three is slightly higher at 10.84%. The dashed lines add the risk budget: 8.45% for traditional low volatility and 9.12% for the middle three. So the budget costs roughly 0.6 to 1.3 percentage points of annual return, yet both remain far above the market. The gold S-tilt line overlaps traditional low volatility and adds no return.

## 14. Maximum drawdown and protection against extreme losses

More important is the drawdown chart. The market fell as much as -70.49%. Traditional low volatility looks robust, yet it lost about -63.37% in 2008 and around 40% in 2015. In a systemic decline, low-volatility stocks fall together as well. That is co-distress risk, and stock selection cannot dodge it. The dashed budget versions cut the maximum drawdown to -48.92% and -44.54%. The lower chart compares daily statistics. The average loss on the worst 5% of days is -3.51% for traditional low volatility and improves to -2.54% for the middle three with budget; downside deviation falls from 15.70% to 11.70%, and Sortino rises from 0.61 to 0.68.

## 15. Financial performance and robustness

This is the project’s central table; every statistic comes from the same daily wealth paths. Let us go row by row. The market earns only 4.2% with a drawdown of minus 70%. Fully invested traditional low volatility earns 9.73% with a drawdown of minus 63.4%. The middle three earns more but with almost the same drawdown. The S tilt earns slightly less with almost the same drawdown, so reweighting alone does not protect the portfolio. Traditional low volatility with budget earns 8.45%, keeps 87% of the benchmark and cuts the drawdown to minus 48.9%. The middle three with budget earns 9.12%, keeps 94%, has a drawdown of minus 44.5%, improves ES and downside deviation by more than a quarter, and has the highest Sortino and Calmar. On the right are returns by sub-period and by cost: in 2013–2024 both budget strategies earn about 11%, and raising costs from 0 to 20 basis points lowers the annual return by less than one percentage point.

## 16. Unified position: what is left of S once the position is fixed?

A + budget and B + budget do not hold the same position (77.7% versus 74.5%), so their gap is not pure selection. This experiment fixes A’s monthly 15% budget as a common path and invests it in four stock pools with identical target equity, timing and costs, plus a constant 75% control. On the left, B earns 9.28% at the same position against 8.45% for A, lifting wealth from 6.96 to 8.36, a ratio of 120.1%. But B’s ES95 is -2.63%, worse than A’s -2.42%, and its downside is worse too. The C tilt goes the other way: slightly lower return, ES improved to -2.32%. The right bars show drawdown and ES. S adds return through selection but not for free: it also enlarges tail risk, and the position still drives drawdowns. The constant 75% control is slightly worse than the dynamic budget, so de-risking adds a little value.

## 17. How PairMask forecasts joint risk, and how it differs from CB

The last part is PairMask, which we present as a forward-looking extension. S has a limitation: it only counts co-distress that has already happened over the past year, like driving by the rear-view mirror. PairMask is a model our group trained earlier. It looks ahead: it predicts which of eight sectors will enter a high-volatility state together within the next hour. You do not need the neural network details, only three ideas. First, marginal probabilities: the chance that a single sector is stressed. Second, conditional Bernoulli, or CB: it knows roughly how many sectors will be stressed and allocates by each sector’s own tendency. Third, PairMask: it further accounts for particular sector pairings, such as whether telecom and appliances tend to stress together. The bars on the right show forecast error, lower is better. The historical law has an error of 0.0516; PairMask brings it down to 0.0323, a clear improvement. But CB and independent marginals are about the same, so the financially useful information is mostly “how many sectors are stressed”.

## 18. PairMask allocation results and the limits of high-frequency trading

So can PairMask help us make money? The upper charts show the real sector allocation results. Optimizing weights directly on the PairMask joint law lowers the stressed-capital concentration Z² from 0.0443 to 0.0353, about 20.3%. Less capital does sit in sectors that stress together. But note that Z² is not a loss; it measures the share of capital in jointly high-volatility sectors. The bars on the right show returns: over 23 months PairMask earns 16.14% a year, below the historical law’s 18.92%, with a deeper drawdown. We also tried faster rebalancing. The table below gives the intraday acceptance results under realistic fees: 13.52% a year when rebalancing monthly, 9.60% daily and only 0.53% four times a day, because that turns over 52.79% of the portfolio every day. The conclusion: the high-frequency route does not pay, and we choose the low-frequency risk-management route. PairMask takes no part in any of the earlier main strategies.

## 19. Conclusions

Four conclusions. First, co-distress risk is compensated: returns rise monotonically from the lowest to the highest S group, although significance is limited and whether the spread is “abnormal” depends on which size factor we use. Second, managing risk with S raises returns but hardly reduces drawdowns on its own: under the same risk budget, the middle three earns 0.67 percentage points more a year than traditional low volatility. Third, what really cuts the drawdown from minus 63% to minus 45% is mainly the 15% risk budget, in other words holding fewer stocks and more cash. About three quarters of the drawdown improvement comes from the lower equity share. The final strategy is the middle three plus the risk budget: it keeps 94% of the return and reduces the drawdown by 19 percentage points. Fourth, PairMask lowers the concentration of capital in jointly stressed sectors but has not yet produced a stable improvement in returns. The study has limits: all sample periods had been analyzed earlier, so the sub-period checks are not fully independent confirmation. Thank you.

## 备用 20. Double sort: S groups after controlling own volatility (CD1–CD5)

If high S were just another name for high volatility, this 5×5 table would show it. Stocks are first split into five own-volatility bands and then into five S groups inside each band. Along every row the mean return mostly rises from left to right, and CD5 minus CD1 is positive in all five bands, between 0.18% and 0.58%, though only bands 1、3 are significant at 10%. Pooled over the bands, the CD spread is 0.458% a month with a t-statistic of 1.73 and a size loading of 0.87. So S is not the same as own volatility, but it is strongly related to size.

## 备用 21. Equal-weighted robustness

The main test is value weighted because prices of large firms are more reliable. But small firms are more numerous, and an equal-weighted sort tells us whether the conclusion rests only on a few large caps. On the left, equal-weighted raw returns run from 0.71% to 1.40%, and the spread widens to 0.687% a month with a t-statistic of 3.59. On the right, the equal-weighted FF3 alpha is 0.362% with a t-statistic of 2.51 and the CH-3 alpha 0.626% with 3.53, both stronger than value weighting. The direction is the same under both schemes.

## 备用 22. Shared stress windows and attribution

Stress periods use one market definition shared by all strategies: the four deepest one-year windows of the capitalization-weighted all-A-share portfolio. Fully invested low volatility loses -58.09% in the 2007 to 2008 window, only a little better than the market; the budget cuts that loss to -21.53%. The right-hand panel answers where the improvement comes fromTaking position first, the 18.8-point drawdown reduction splits into 14.45 + 4.38 points; taking selection first, into 0.38 + 18.45, with an interaction of 3.99. Both are descriptive decompositions, not causal attribution.

## 备用 23. Reference-target checks

This table checks the three pre-stated reference targets: keep at least 90% of the positive annual return, cut the maximum drawdown by at least 3 percentage points, and improve ES or downside deviation by at least 5%. Only the middle three with risk budget, and its constant-share version, meet all three. Traditional low volatility with budget cuts drawdown and tail risk further but keeps only 86.8% of the return. The two S-tilt versions earn less and also miss the targets.

## 备用 24. Actual data snapshot (15 rows)

These are the real records required by the course: fifteen rows formed at the end of November 2024 and held in December. Each row has the ticker, name, sorting variable S, daily volatility, whole-market S group, volatility band, market capitalization and the next-month return. S ranges from about 10.8% to 45.9%, and the groups are equal-sized cuts of S.

## 备用 25. PairMask sector allocation: full, alert and constant equity

A weights sectors by inverse historical volatility, B tilts by marginal stress, C is conditional Bernoulli and D is PairMask. Fully invested, D matches C in return and drawdown. Cutting equity by the probability that at least four sectors are stressed lowers the volatility of D from 16.78% to 15.35%; yet fixing equity at the same average level gives even lower volatility and drawdown. The risk reduction comes from holding more cash, not from PairMask timing, and the alert probability is shared by CB and PairMask.
