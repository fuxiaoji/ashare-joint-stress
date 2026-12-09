"""Risk performance of the funded strategies from daily net returns.

All statistics come from one daily net-return path per strategy, rule and cost
level, so no figure mixes results from different parameter choices.  Annualization
uses the number of sessions per year observed in the reported window.
"""
import numpy as np
import pandas as pd

from portfolios import D, R, fit

PERIODS = {'full': ('2001-02', '2024-12'), 'early': ('2001-02', '2012-12'),
           'late': ('2013-01', '2024-12'), 'extension': ('2025-01', '2025-12')}
COSTS = (0, 10, 20)
TILTS = ['lowvol', 'tilt25', 'tilt50']


def metrics(net, riskfree, months):
    """Performance of one daily path; `months` is the holding month of each session."""
    count = len(net)
    years = len(np.unique(months)) / 12
    scale = count / years
    nav = np.r_[1., np.cumprod(1 + net)]
    drawdown = nav / np.maximum.accumulate(nav) - 1
    excess = net - riskfree
    downside = np.sqrt(np.mean(np.minimum(net, 0.) ** 2))
    tail = np.sort(net)[:int(np.ceil(.05 * count))]
    growth = nav[-1] ** (1 / years) - 1
    return dict(cagr=growth, vol=net.std(ddof=1) * np.sqrt(scale), downside=downside * np.sqrt(scale),
                mdd=drawdown.min(), es95=tail.mean(), worst=net.min(),
                sharpe=excess.mean() / excess.std(ddof=1) * np.sqrt(scale),
                sortino=excess.mean() / downside * np.sqrt(scale),
                calmar=growth / abs(drawdown.min()), wealth=nav[-1], sessions=count, per_year=scale)


def episodes(market, dates, length=250, count=4):
    """Shared stress windows: the deepest non-overlapping rolling one-year market losses.

    Every window holds `length` consecutive sessions and starts on the session
    after `start`; the market column is the benchmark loss inside the window.
    """
    log = np.r_[0., np.log1p(market).cumsum()]
    pending, found = np.ones(len(market) - length + 1, bool), []
    for _ in range(count):
        totals = log[length:] - log[:-length]
        totals[~pending] = np.inf
        worst = int(np.argmin(totals))
        found.append((worst, worst + length - 1, float(np.expm1(totals[worst])), dates[worst], dates[worst + length - 1], length))
        pending[max(0, worst - length + 1):worst + length] = False
    return sorted(found, key=lambda item: item[0])


def run():
    monthly = pd.read_csv(R / 'strategy_monthly.csv', dtype={'month': str})
    factors = pd.read_csv(D / 'factors.csv', index_col=0)
    market = factors.MKT.loc['2001-02':'2024-12']
    stress = (market <= market.quantile(.1)).to_numpy()   # shared definition: worst tenth of market months
    rows, episode_rows, state_rows = [], [], []
    for bp in COSTS:
        daily = pd.read_csv(R / f'strategy_daily_net{bp}.csv', index_col=0)
        dates = pd.to_datetime(daily.index.astype(str))
        month = dates.strftime('%Y-%m')
        main = (month >= '2001-02') & (month <= '2024-12')
        windows = episodes(daily['market|full'].to_numpy()[main], dates[main])
        for (name, rule), block in monthly.groupby(['strategy', 'rule']):
            history = block.set_index('month')
            for period, (start, end) in PERIODS.items():
                inside = (month >= start) & (month <= end)
                net = daily[f'{name}|{rule}'].to_numpy()[inside]
                record = history.loc[start:end]
                rows.append(dict(strategy=name, rule=rule, bp=bp, period=period, months=len(record),
                                 equity=record.equity.mean(), turnover=record.turnover.mean(),
                                 names=record.names.median(), **metrics(net, daily.rf.to_numpy()[inside], month[inside])))
                if period != 'full':
                    continue
                for first, last, depth, first_day, last_day, _ in windows:
                    span = np.zeros(len(net), bool)
                    span[first:last + 1] = True
                    piece = net[span]
                    level = np.r_[1., np.cumprod(1 + piece)]
                    episode_rows.append(dict(strategy=name, rule=rule, bp=bp, start=str(pd.Timestamp(first_day).date()),
                                             end=str(pd.Timestamp(last_day).date()), market=depth, ret=level[-1] - 1,
                                             mdd=(level / np.maximum.accumulate(level) - 1).min(), worst=piece.min(),
                                             sessions=int(span.sum())))
                if bp == 10:
                    calendar = pd.Series(1 + net, index=month[inside]).groupby(level=0).prod() - 1
                    state_rows.append(dict(strategy=name, rule=rule, stress=calendar[stress].mean(), other=calendar[~stress].mean(), worst=calendar.min(), stress_n=int(stress.sum()),
                                           **{f'year{key}': value for key, value in ((1 + calendar).groupby(calendar.index.str[:4]).prod() - 1).items()}))
    table = pd.DataFrame(rows)
    table.to_csv(R / 'risk_performance.csv', index=False, float_format='%.10g')
    pd.DataFrame(episode_rows).to_csv(R / 'risk_episodes.csv', index=False, float_format='%.10g')
    pd.DataFrame(state_rows).to_csv(R / 'risk_states.csv', index=False, float_format='%.10g')

    # Pre-specified choice: the tilt strength with the best Calmar ratio in the 2001-2012 research period.
    research = table[(table.period == 'early') & (table.bp == 10)].set_index(['strategy', 'rule'])
    selection = research.loc[[(name, 'full') for name in TILTS], ['cagr', 'mdd', 'downside', 'es95', 'calmar']].reset_index()
    selection['chosen'] = selection.strategy == selection.strategy.iloc[int(np.argmax(selection.calmar.to_numpy()))]
    selection.to_csv(R / 'risk_selection.csv', index=False, float_format='%.10g')

    # Reference target against the fully invested benchmark over the whole main sample.
    full = table[(table.period == 'full') & (table.bp == 10)].set_index(['strategy', 'rule'])
    base = full.loc[('lowvol', 'full')]
    comparisons = [(name, rule) for name in ['middle', 'tilt25', 'tilt50'] for rule in ['full', 'budget', 'constant']] + [
        ('lowvol', 'budget'), ('lowvol', 'constant')]
    verdict = []
    for key in comparisons:
        row = full.loc[key]
        verdict.append(dict(strategy=key[0], rule=key[1], cagr=row.cagr, cagr_ratio=row.cagr / base.cagr, mdd=row.mdd,
                            mdd_gain=row.mdd - base.mdd, downside_ratio=row.downside / base.downside - 1,
                            es_ratio=row.es95 / base.es95 - 1, equity=row.equity, keeps_return=row.cagr >= .9 * base.cagr,
                            cuts_drawdown=row.mdd - base.mdd >= .03, trims_tail=min(row.downside / base.downside, row.es95 / base.es95) <= .95))
    pd.DataFrame(verdict).to_csv(R / 'risk_verdict.csv', index=False, float_format='%.10g')

    # Monthly excess-return regressions of the funded net returns at ten basis points.
    pricing = []
    for (name, rule), block in monthly.groupby(['strategy', 'rule']):
        series = block.set_index('month').net10
        for period in ['full', 'early', 'late']:
            start, end = PERIODS[period]
            y = series.loc[start:end] - factors.rf.loc[start:end]
            for model, columns in [('CAPM', ['MKT']), ('FF3', ['MKT', 'SMB', 'HML']), ('CH3', ['CH_MKT', 'CH_SMB', 'VMG'])]:
                alpha, t, _ = fit(y, factors.loc[start:end, columns])
                pricing.append([name, rule, period, model, alpha[0], t[0], *alpha[1:], *([np.nan] * (3 - len(columns)))])
    pd.DataFrame(pricing, columns=['strategy', 'rule', 'period', 'model', 'alpha', 't', 'b1', 'b2', 'b3']).to_csv(
        R / 'risk_pricing.csv', index=False, float_format='%.10g')
    return table


if __name__ == '__main__':
    run()
