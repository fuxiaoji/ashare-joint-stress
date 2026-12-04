## 1. Which calm stock protects a falling portfolio?

Suppose we can add just one stock to an existing position. In the illustration A and B each move one percentage point either way. Their individual volatility is identical. Read down a column: A shares the existing loss, while B offsets it. Covariance enters Markowitz’s portfolio variance for exactly this reason. Can we see differences in loss timing in actual A shares?

## 2. Two stocks from the same low-volatility band

At end-December 2023 the two tickers in the left panel had daily volatility of 1.37% and 1.29%. Both belonged to V1. On their own bad days the mean fraction of peers also in distress was 14.25% and 26.31%. The calmer stock faced more shared distress. This pair illustrates what a volatility screen can miss. A market-wide test needs one consistent definition of a bad day.

## 3. Count peers on a stock’s own bad days

At month-end we look back 252 trading days. We require 200 valid returns and a valid final day. Each stock gets its own tenth-percentile cutoff. Follow the target across the illustration: on its two bad days the peer shares are 2/4 and 1/3, averaging 41.7%. S is a conditional peer share at a finite threshold. Own loss probability, full-sample correlation and limiting tail dependence measure different quantities. How broad a sample can we measure this way?

## 4. Twenty-four years of A-share formation records

The universe is rebuilt monthly. The coverage exhibit counts 5,333 distinct tickers and 644,307 eligible stock-months. A firm observed for ten months contributes ten records. Daily returns use adjusted prices and portfolio weights use formation-date capitalization. With that coverage, we can ask how dispersed the signal is across firms.

## 5. How many peers share a stock’s bad days?

Start with S. At the median, 35.37% of peers are in distress conditional on the target being in distress. The tenth and ninetieth percentiles are 22.15% and 52.43%. Firm rows pool stock-months; portfolios and factors count months. Does the spread in exposure command compensation? To test that, first compare stocks of similar volatility.

## 6. Compare exposure within volatility bands

Sorting only on S might simply separate volatile stocks from calm ones. Read the heat map by row: V1 to V5 rank own volatility. Within each row the five columns rank S. A cell earns next-month returns weighted by formation cap. Each row then receives one fifth of a column portfolio. Compare endpoints within a row, then look at the size of the pooled spread.

## 7. How much does high co-distress earn?

After combining the bands, monthly means rise from 0.51% for CD1 to 0.97% for CD5. The gross high-minus-low spread is 0.458%, with a serial-dependence-adjusted t of 1.73. The direction fits compensation, but the estimate is imprecise. Perhaps the endpoints simply hold different size or value stocks.

## 8. Size absorbs most of the raw spread

First price familiar style exposures, then read the intercept. The waterfall starts with size, which contributes 0.413 percentage points per month. Local FF3 leaves -0.021% alpha; China CH-3 changes the universe and uses earnings-to-price, leaving 0.405%. Judging abnormal returns requires a normal-return model. Even with uncertainty about a separate premium, an investor must choose how much shared downside to hold.

## 9. Back to the calmest band: the price of compensation

Focus on V1 in the outline. Inside this calmest fifth, use the same funded execution and fees. In the 29 weakest market months, low and high exposure returned -8.82% and -11.63%; in other months they earned 1.71% and 2.54%. The middle groups also lost more than the entire band in stress. These states are labeled after the fact. They illuminate the trade-off behind exploring an interior allocation.

## 10. Change one selection rule inside the same calm band

Follow the upper track: the traditional strategy owns all of V1. On the lower track we sort V1 by S and pool groups two through four. Both use square-root cap weights, wait one month to enter, then hold for one month. Unfilled entries stay in cash and each unit bought or sold costs 10 bp. The middle rule was explored after observing history. Put one unit in each portfolio to see what the change bought.

## 11. One unit of capital, two wealth paths

Read wealth above and drawdowns from running peaks below. Enhanced and traditional portfolios end at 11.72 and 9.21, compounding net at 10.84% and 9.73%. Enhanced volatility is higher and its drawdown reaches -59.90%. The gross market line gives context. The two calm portfolios isolate the selection change. How much of the full-period result reflects low-volatility style?

## 12. Separate the style return from the selection return

Adding low-minus-high volatility, LVOL, cuts the strategy’s monthly alpha from 0.295% to 0.076%. Subtracting the full band directly leaves active FF3 alpha of 0.067%. The lecture’s volatility-matched RAP difference is 0.056% per month. In 2013–24 annual growth was 12.40% versus 12.59%, with the full band slightly ahead. Past bad days carry information, but the fixed rule cannot respond to tomorrow’s stress. Could we anticipate which holdings will be stressed together?

## 13. Which sector adds risk to a telecom holding?

Now move the question forward in time. Stock S counts historical lower-tail returns. The sector experiment forecasts next-hour high volatility at 14:00. The three-node diagram gives machinery and steel marginal risks of 18.6% and 18.1%, but joint risk with telecom is 9.9% and 6.8%. Similar stand-alone risks imply different partners for an existing position. Extending this comparison to eight sectors requires probabilities for combinations.

## 14. From one sector pair to a joint distribution

The two links just shown are two of 28 pairs. Nodes carry marginal risk and thicker edges indicate higher joint risk. PairMask assigns probabilities to 256 states of eight sectors. Summing states containing a given pair gives its edge. Over a month we pool pair probabilities and divide by seven times summed target marginals. This estimates the fraction of stressed peers conditional on target stress. It informs next month’s allocation. Does using it improve investor outcomes?

## 15. Does the joint forecast improve allocation?

A allocates by inverse sector volatility; B tilts it by marginal stress. C tilts by conditional Bernoulli co-stress, D by PairMask. C and D share the stress-count distribution, universe, fees and full equity budget. D has slightly lower volatility and drawdown. Its net monthly edge is -0.35 bp, with a 95% interval of [-1.19, 0.49]. Both panels share 23 months. The joint structure describes risk pairings; its incremental payoff is imprecise.

## 16. Return to the original stock choice

Asked again to choose between the opening stocks, I would look at how each behaves when the existing portfolio loses. S makes that difference measurable. In the full market, the return spread depends on the pricing benchmark. Inside the calm band, endpoints exchange ordinary returns for stress losses, and the middle groups produced higher full-history wealth. Sector forecasts extend the same question to which holdings may be stressed together. The added information concerns when risk arrives and with whom. Persistent investment gains need fresh market months.

## 17. Precision of the within-band spreads

To check the heat map, read the final two columns as the endpoint difference and its six-lag HAC t. The five signs agree but precision varies. Implementing the sort then raises the question of costs.

## 18. Trading and wealth after fees

At 10 bp a portfolio that trades more pays more. Read traded value as buys plus sells and wealth after the fee. The market row is gross. We can also check whether performance survives changes in period and weighting.

## 19. Change the period, fees or weighting

Each row compares enhanced and traditional annual growth under the same specification. The later half had been seen during strategy design; 2025 is separate. Higher fees shrink the gain. A related question in sectors is whether less equity explains the result.

## 20. Breadth alerts versus constant equity

All rows use D’s sector weights. Dynamic exposure reduces equity by the chance of four or more stressed sectors. Constant exposure matches its sample-average equity. Compare those rows to distinguish timing from simply holding less stock. This short-window diagnostic qualifies the investment interpretation.
