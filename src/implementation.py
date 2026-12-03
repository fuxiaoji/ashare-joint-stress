"""Lagged long-only strategies and monthly cross-sectional pricing tests."""
import numpy as np
import pandas as pd

from execution import cost_columns, spread_series
from portfolios import D, R, bins, fit


def run():
    quotes = pd.read_csv(D / 'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
    prices = quotes.pivot(index='month', columns='code', values='adjusted_close')
    caps = quotes.pivot(index='month', columns='code', values='cap_wan')
    dates = quotes.pivot(index='month', columns='code', values='date')
    returns = prices.pct_change(fill_method=None)
    signals = pd.read_csv(D / 'signal.csv.gz')
    signals['month'] = pd.PeriodIndex(signals.month.astype(str), freq='M')
    factors = pd.read_csv(D / 'factors.csv', index_col=0)
    factors.index = pd.PeriodIndex(factors.index, freq='M')
    records, slopes, prior, trailing = [], [], {}, {}
    for month, frame in signals.groupby('month'):
        assets = frame.set_index('code').sort_index()
        assets['cap'] = caps.loc[month]
        assets = assets.loc[assets.cap > 0].copy()
        assets['vol_band'] = bins(assets.vol)
        assets['exposure_group'] = assets.groupby('vol_band').score.transform(bins)
        if month + 1 in returns.index:
            cross = assets.assign(outcome=returns.loc[month + 1]).dropna(subset=['outcome'])
            controls = cross[['score', 'vol', 'cap']].rank(pct=True)
            design = np.column_stack([np.ones(len(cross)), controls])
            coef = np.linalg.lstsq(design, cross.outcome, rcond=None)[0]
            slopes.append([str(month + 1), len(cross), *coef[1:]])
        entry, hold = month + 1, month + 2
        if hold not in returns.index or hold < pd.Period('2001-01', freq='M'):
            continue
        quiet = assets.loc[assets.vol_band == 1]
        filled = dates.loc[entry].eq(dates.loc[entry].max())
        groups = [('band', quiet), ('middle', quiet.loc[quiet.exposure_group.between(2, 4)])] + [(f'Q{k}', quiet.loc[quiet.exposure_group == k]) for k in range(1, 6)]
        for name, part in groups:
            for rule in ['cap', 'sqrt', 'equal']:
                key = (name, rule)
                capital = {'cap': part.cap, 'sqrt': np.sqrt(part.cap), 'equal': pd.Series(1., index=part.index)}[rule]
                target = capital / capital.sum()
                stock = target[filled.reindex(target.index)]
                cash = 1 - stock.sum()
                rf = factors.loc[hold, 'rf']
                outcome = returns.loc[hold, stock.index].fillna(rf)
                # A failed entry stays in cash. Equity turnover excludes cash.
                gross = stock.dot(outcome) + cash * rf
                traded = stock.sub(prior.get(key, pd.Series(dtype=float)), fill_value=0).abs().sum()
                costs = cost_columns(stock, prior.get(key, pd.Series(dtype=float)), gross)
                prior[key] = stock * (1 + outcome) / (1 + gross)
                records.append([str(hold), name, rule, gross, traded, len(stock), cash, stock.max(), *costs])
                if rule == 'sqrt' and name in ['band', 'Q5', 'middle']:
                    past = trailing.setdefault(name, [])
                    # Omit the return ending at the execution close. This budget
                    # can be calculated a whole month before placing the trade.
                    budget = 1.0
                    if len(past) >= 13:
                        annual_risk = np.std(past[-13:-1], ddof=1) * np.sqrt(12)
                        budget = min(1.0, 0.15 / annual_risk) if annual_risk > 0 else 1.0
                    exposure = stock * budget
                    liquidity = 1 - exposure.sum()
                    earned = exposure.dot(outcome) + liquidity * rf
                    managed_key = (name, 'budget')
                    trade = exposure.sub(prior.get(managed_key, pd.Series(dtype=float)), fill_value=0).abs().sum()
                    costs = cost_columns(exposure, prior.get(managed_key, pd.Series(dtype=float)), earned)
                    prior[managed_key] = exposure * (1 + outcome) / (1 + earned)
                    records.append([str(hold), name, 'budget', earned, trade, len(stock), liquidity, exposure.max(), *costs])
                    past.append(gross)
    history = pd.DataFrame(records, columns=['month','portfolio','rule','gross','trade','count','cash','largest','trade10','net10','trade20','net20'])
    history.to_csv(R / 'implementation_monthly.csv', index=False)
    fm = pd.DataFrame(slopes, columns=['month','stocks','score','vol','cap']).set_index('month')
    fm.to_csv(R / 'cross_section.csv')
    primary = history.query("rule == 'sqrt' and month <= '2024-12'").copy()
    primary['net'] = primary.net10
    net = primary.pivot(index='month', columns='portfolio', values='net')
    risk = factors.loc[net.index].copy()
    risk.index = net.index
    estimates = []
    spreads = spread_series(primary)
    spreads.to_csv(R/'funded_spreads.csv')
    for name, y in {**dict(net.items()), 'net_long_difference': spreads.net_long_difference, 'theoretical_HL': spreads.theoretical_HL,
                    'middle-band':net.middle-net.band}.items():
        spread = name in ['net_long_difference','theoretical_HL','middle-band']
        for model, columns in [('mean',[]), ('FF3',['MKT','SMB','HML']), ('CH3',['CH_MKT','CH_SMB','VMG'])]:
            target = y if spread or not columns else y-risk.rf
            b, t, _ = fit(target, risk[columns] if columns else None)
            estimates.append([name,model,b[0],t[0]])
    pd.DataFrame(estimates, columns=['portfolio','model','estimate','t']).to_csv(R/'implementation_pricing.csv', index=False)
    summaries = []
    for (name, rule), group in history.groupby(['portfolio','rule']):
        for label, begin, end in [('full','2001-02','2024-12'),('early','2001-02','2012-12'),
                                  ('late','2013-01','2024-12'),('extension','2025-01','2025-12')]:
            block = group.set_index('month').sort_index().loc[begin:end]
            factors_block = factors.loc[block.index].copy()
            for bp in [0, 10, 20]:
                net = (block[f'net{bp}'] if bp else block.gross).to_numpy()
                nav = np.cumprod(1 + net)
                peak = np.maximum.accumulate(np.r_[1.,nav])[1:]
                excess = net - factors_block.rf.to_numpy()
                alpha, t, _ = fit(excess, factors_block[['MKT','SMB','HML']])
                summaries.append([name, rule, label, bp, len(net), nav[-1], nav[-1]**(12/len(net))-1,
                                  (nav/peak-1).min(), np.sqrt(12)*excess.mean()/excess.std(ddof=1),
                                  net.mean(), alpha[0], t[0],(block[f'trade{bp}'] if bp else block.trade).mean(),block['count'].median(),block.largest.mean()])
    pd.DataFrame(summaries, columns=['portfolio','rule','period','bp','n','wealth','cagr','drawdown','sharpe',
                 'mean','alpha','alpha_t','turnover','count','largest']).to_csv(R/'implementation_summary.csv',index=False)


if __name__ == '__main__':
    run()
