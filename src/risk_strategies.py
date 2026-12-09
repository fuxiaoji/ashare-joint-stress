"""Low-volatility strategies with a co-distress tilt and a 15% volatility budget.

Every strategy shares one timeline.  At the close of signal month M the score S,
own volatility and capitalization are observed.  Targets are traded one month
later, at the closing prices of the last session of month M+1.  Wealth is then
valued day by day through the holding month M+2, and cash earns the risk-free
rate.  A failed entry stays in cash.  A stock with no valid quote in the whole
holding month is valued at the risk-free rate, as in the monthly pricing study.

Strategies
  lowvol      lowest-volatility fifth, capitalization^0.5 weights (benchmark)
  middle      the middle three S groups inside the calm fifth
  tiltXX      whole calm fifth, weights scaled by 1 + XX (1 - 2 u), u = S rank
  LV-CD1..5   the five S groups inside the calm fifth (pricing exhibit)
  market      all stocks, previous-month capitalization weights, gross
Rules: full equity, a 15% volatility budget, or a constant equity share.
"""
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

from execution import settle_arrays
from portfolios import D, R, bins

CACHE = Path(os.environ.get('ASHARE_DAILY_CACHE',
    'E:/dllm/finance_dllm_research_20261023/experiments/ashare_pilot_20261023/standardized'))
PATTERN = re.compile(r'(?:(?:600|601|603|605|688)\d{3}\.SH|(?:000|001|002|003|300|301)\d{3}\.SZ)')
TARGET, THETAS, COSTS = 0.15, (0.25, 0.5), (0, 10, 20)
FIRST, RESEARCH_END, MAIN_END = (pd.Period(p, 'M') for p in ('2001-02', '2012-12', '2024-12'))
FIXED_SHARE = 0.75
number = lambda period: period.year * 100 + period.month
PRICING = ['market', *[f'LV-CD{k}' for k in range(1, 6)]]


def load_daily():
    """Adjusted closes on the common calendar; invalid quotes are NaN (read-only cache)."""
    paths = [p for p in sorted(CACHE.glob('*.npz')) if PATTERN.fullmatch(p.stem)]
    archives = [np.load(p) for p in paths]
    dates = np.unique(np.concatenate([z['dates'] for z in archives]))
    dates = dates[(dates >= 19990101) & (dates <= 20251231)]
    prices = np.full((len(dates), len(paths)), np.nan)
    for j, z in enumerate(archives):
        d, v = z['dates'], z['values']
        ok = (d >= dates[0]) & (d <= dates[-1]) & (v[:, 5] > 0) & (v[:, 3] > 0) & (v[:, 7] > 0)
        prices[np.searchsorted(dates, d[ok]), j] = v[ok, 3] * v[ok, 7]
    keep = np.isfinite(prices).sum(1) >= 100
    return dates[keep], np.array([p.stem for p in paths]), prices[keep]


def sleeve_growth(prices, entry, sessions, columns, rf):
    """Growth of one currency in each stock from the entry close to each session close.

    A session without a valid quote carries the last observed price.  The second
    result flags stocks with no valid quote in the whole holding month; they earn
    the risk-free rate, which keeps the daily path equal to the monthly return.
    """
    base = prices[entry, columns]
    block = prices[sessions[0]:sessions[-1] + 1, columns]
    silent = ~np.isfinite(block).any(0)
    carried = pd.DataFrame(block).ffill().to_numpy()
    carried[np.isnan(carried)] = np.broadcast_to(base, carried.shape)[np.isnan(carried)]
    growth = carried / base
    steps = np.arange(1, len(sessions) + 1)[:, None] / len(sessions)
    growth[:, silent] = (1 + rf) ** steps
    return growth, silent


def form(prices, dates, codes):
    """Monthly targets, realized stock returns and the point-in-time volatility budget."""
    quotes = pd.read_csv(D / 'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
    wide = {key: quotes.pivot(index='month', columns='code', values=key).sort_index()
            for key in ['adjusted_close', 'cap_wan', 'date']}
    returns = wide['adjusted_close'].pct_change(fill_method=None)
    signal = pd.read_csv(D / 'signal.csv.gz', dtype={'month': str})
    signal['month'] = pd.PeriodIndex(signal.month, freq='M')
    factors = pd.read_csv(D / 'factors.csv', index_col=0)
    factors.index = pd.PeriodIndex(factors.index, freq='M')
    last = {int(m): i for i, m in enumerate(dates // 100)}
    # Column positions refer to the daily price matrix, whose order follows the cache listing.
    missing = wide['adjusted_close'].columns.difference(codes)
    assert len(missing) == 0, missing.tolist()
    column = {code: j for j, code in enumerate(codes)}
    history, months = {}, []
    for month, frame in signal.groupby('month'):
        entry, hold = month + 1, month + 2
        if hold not in returns.index or hold < FIRST:
            continue
        assets = frame.set_index('code').sort_index()
        assets['cap'] = wide['cap_wan'].loc[month]
        assets = assets.loc[assets.cap > 0].copy()
        assets['vol_band'] = bins(assets.vol)
        assets['exposure_group'] = assets.groupby('vol_band').score.transform(bins)
        calm = assets.loc[assets.vol_band == 1]
        quoted = wide['date'].loc[entry].eq(wide['date'].loc[entry].max())
        rf = factors.loc[hold, 'rf']
        outcome = returns.loc[hold].fillna(rf)
        capital = np.sqrt(calm.cap)
        rank = calm.score.rank(method='first') / len(calm)
        targets = {'lowvol': capital, 'middle': capital.where(calm.exposure_group.between(2, 4)).dropna()}
        targets.update({f'tilt{int(100 * theta)}': capital * (1 + theta * (1 - 2 * rank)) for theta in THETAS})
        targets.update({f'LV-CD{k}': capital.where(calm.exposure_group == k).dropna() for k in range(1, 6)})
        for name, target in targets.items():
            weight = target / target.sum()
            stock = weight[quoted.reindex(weight.index).astype(bool)]
            stock = stock.loc[stock > 0]
            gross = stock.dot(outcome.reindex(stock.index)) + (1 - stock.sum()) * rf
            # The budget reads the twelve holding months that end two months earlier, so
            # every input is known a whole month before the trade is placed.
            budget = 1.
            if len(history.get(name, [])) >= 13:
                annual = np.std(history[name][-13:-1], ddof=1) * np.sqrt(12)
                budget = min(1., TARGET / annual) if annual > 0 else 1.
            history.setdefault(name, []).append(gross)
            held = outcome.reindex(stock.index).to_numpy()
            months.append(dict(strategy=name, month=hold, stock=stock, budget=budget, gross=gross,
                               entry=last[number(entry)], sessions=np.flatnonzero(dates // 100 == number(hold)),
                               columns=np.array([column[c] for c in stock.index]), outcome=held, rf=rf))
    # The market benchmark covers every stock quoted at the entry close with positive
    # capitalization at that close, which reproduces the local monthly market factor.
    for hold in returns.index[(returns.index >= FIRST) & (returns.index <= pd.Period('2025-12', 'M'))]:
        entry = hold - 1
        cap = wide['cap_wan'].loc[entry]
        quoted = wide['date'].loc[entry].eq(wide['date'].loc[entry].max())
        stock = cap.where(quoted & cap.gt(0)).dropna()
        stock = stock / stock.sum()
        outcome = returns.loc[hold].reindex(stock.index).fillna(factors.loc[hold, 'rf'])
        held = outcome.to_numpy()
        months.append(dict(strategy='market', month=hold, stock=stock, budget=1., rf=factors.loc[hold, 'rf'],
                           gross=float(stock.to_numpy() @ held), entry=last[number(entry)], sessions=np.flatnonzero(dates // 100 == number(hold)),
                           columns=np.array([column[c] for c in stock.index]), outcome=held))
    months.sort(key=lambda m: (m['month'], m['strategy'] != 'market'))
    return months, factors


def value(months, prices, constant=None, shared=None, fixed=None):
    """Daily paths and monthly records for every strategy and rule.

    `constant` maps a strategy to a fixed equity share; `shared` maps a holding
    month to the equity share of the traditional strategy's 15% budget, applied
    to every stock pool; `fixed` is one constant share for all pools.  When an
    argument is None the matching rule is skipped.  Fees are charged on the
    first session of each holding month, so the daily path compounds to the
    monthly net return.
    """
    n_days = prices.shape[0]
    paths, records = {}, []
    names = list(dict.fromkeys(m['strategy'] for m in months))
    for name in names:
        rules = ['full'] if name in PRICING else ['full', 'budget'] + (['constant'] if constant else [])             + (['unified'] if shared else []) + (['fixed'] if fixed else [])
        for rule in rules:
            prior = pd.Series(dtype=float)
            path, first, investable = np.full(n_days, np.nan), [], []
            for m in (x for x in months if x['strategy'] == name):
                share = {'full': lambda: 1., 'budget': lambda: m['budget'], 'constant': lambda: constant[name],
                         'unified': lambda: shared[str(m['month'])], 'fixed': lambda: fixed}[rule]()
                target = share
                exposure = m['stock'] * share
                earned = exposure.to_numpy() @ m['outcome'] + (1 - exposure.sum()) * m['rf']
                growth, silent = sleeve_growth(prices, m['entry'], m['sessions'], m['columns'], m['rf'])
                np.testing.assert_allclose(growth[-1], 1 + m['outcome'], atol=1e-10)
                count = len(m['sessions'])
                cash = 1 - exposure.sum()
                wealth = growth @ exposure.to_numpy() + cash * (1 + m['rf']) ** (np.arange(1, count + 1) / count)
                path[m['sessions']] = wealth / np.r_[1., wealth[:-1]] - 1
                first.append(m['sessions'][0])
                now, old = exposure.align(prior, join='outer', fill_value=0.)
                traded = float(np.abs(now.to_numpy() - old.to_numpy()).sum())
                net = {bp: settle_arrays(now.to_numpy(), old.to_numpy(), earned, bp)[1] for bp in COSTS}
                if name == 'market':
                    net = {bp: earned for bp in COSTS}
                investable.append([(1 + net[bp]) / (1 + earned) for bp in COSTS])
                records.append(dict(strategy=name, rule=rule, month=str(m['month']), names=len(exposure), budget=target,
                                    equity=exposure.sum(), shortfall=target - exposure.sum(), turnover=traded / 2,
                                    gross=m['gross'], earned=earned,
                                    silent=exposure.to_numpy()[silent].sum(), **{f'net{bp}': net[bp] for bp in COSTS}))
                prior = exposure * (1 + m['outcome']) / (1 + earned)
            paths[name, rule] = (path, np.array(first), np.array(investable))
    return paths, pd.DataFrame(records)


def net_returns(path, first, investable, bp):
    """Apply the entry fee of each holding month to its first session."""
    column = COSTS.index(bp)
    out = path.copy()
    out[first] = investable[:, column] * (1 + path[first]) - 1
    return out


def run():
    dates, codes, prices = load_daily()
    months, factors = form(prices, dates, codes)
    # Pass one fixes each constant share at the mean budget of the 2001-2012 research period.
    _, records = value(months, prices)
    research = records[records.month <= str(RESEARCH_END)]
    constant = research.loc[research.rule == 'budget'].groupby('strategy').equity.mean().to_dict()
    # The unified path is the traditional strategy's own 15% budget, month by month.
    shared = records[(records.strategy == 'lowvol') & (records.rule == 'budget')].set_index('month').budget.to_dict()
    paths, records = value(months, prices, constant, shared, FIXED_SHARE)
    records.to_csv(R / 'strategy_monthly.csv', index=False, float_format='%.10g')
    for bp in COSTS:
        table = pd.DataFrame({f'{name}|{rule}': net_returns(*path, bp) for (name, rule), path in paths.items()}, index=dates)
        table.index.name = 'date'
        table['rf'] = risk_free(dates, factors)
        table.to_csv(R / f'strategy_daily_net{bp}.csv', float_format='%.10g')
    pd.Series(constant, name='constant_share').rename_axis('strategy').to_csv(R / 'strategy_constant_share.csv')
    return records


def risk_free(dates, factors):
    """Monthly risk-free rate spread over the sessions of its month."""
    month = dates // 100
    count = pd.Series(month).groupby(month).transform('size').to_numpy()
    rf = pd.Series(factors.rf.to_numpy(), index=factors.index.astype(str).str.replace('-', '').astype(int)).reindex(month).to_numpy()
    return (1 + rf) ** (1 / count) - 1


if __name__ == '__main__':
    run()
