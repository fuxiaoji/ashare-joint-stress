"""Count distinct eligible stocks and executed holdings; evaluate on common dates."""
import numpy as np
import pandas as pd

from portfolios import D, R, bins, fit


def audit_sample(trades):
    quotes = pd.read_csv(D / 'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
    caps = quotes.pivot(index='month', columns='code', values='cap_wan')
    dates = quotes.pivot(index='month', columns='code', values='date')
    signals = pd.read_csv(D / 'signal.csv.gz', dtype={'month': str})
    signals['month'] = pd.PeriodIndex(signals.month, freq='M')
    sets = {'eligible': set(), 'held': set()}
    rows = []
    target = trades.query("portfolio == 'middle' and rule == 'sqrt'").set_index('month')
    for signal_month, group in signals.groupby('month'):
        price_month = signal_month + 1
        if not pd.Period('2001-01') <= price_month <= pd.Period('2024-12'):
            continue
        group = group.set_index('code').sort_index()
        group = group.loc[caps.loc[signal_month].reindex(group.index).gt(0)]
        sets['eligible'].update(group.index)
        info = {'signal_month': str(signal_month), 'pricing_month': str(price_month),
                'eligible': len(group), 'holding_month': None, 'held': None}
        holding_month = price_month + 1
        if holding_month <= pd.Period('2024-12'):
            calm = group.loc[bins(group.vol).eq(1)]
            middle = calm.loc[bins(calm.score).between(2, 4)]
            entry = dates.loc[price_month]
            held = middle.index.intersection(entry.index[entry.eq(entry.max())])
            assert len(held) == target.at[str(holding_month), 'count']
            sets['held'].update(held)
            info.update(holding_month=str(holding_month), held=len(held))
        rows.append(info)
    counts = pd.DataFrame(rows)
    ref = pd.read_csv(R/'monthly.csv', index_col='month')
    np.testing.assert_array_equal(ref.loc[counts.pricing_month, 'names'], counts.eligible)
    counts.to_csv(R/'coverage_monthly.csv', index=False)
    records = []
    for name, tickers in sets.items():
        values = counts[name].dropna()
        records.append([name, len(values), len(tickers), int(values.sum()), values.min(),
                        values.median(), values.max(), values.iloc[-1]])
    pd.DataFrame(records, columns=['sample','months','unique_tickers','stock_months',
                                   'min','median','max','last']).to_csv(R/'coverage_summary.csv',index=False)


def evaluate(trades):
    f = pd.read_csv(D/'factors.csv', index_col=0)
    history = trades.query("rule == 'sqrt' and month <= '2024-12'").copy()
    history['net'] = history.net10
    net = history.pivot(index='month',columns='portfolio',values='net')
    gross = history.pivot(index='month',columns='portfolio',values='gross')
    from execution import spread_series
    spreads = spread_series(history)
    for frame in [gross, net]:
        frame['net_long_difference'] = frame.Q5 - frame.Q1
        frame['theoretical_HL'] = spreads.theoretical_HL if frame is net else spreads.gross_HL
        frame['middle-band'] = frame.middle - frame.band
    f = f.loc[net.index]
    results = []
    for k in ['Q1','Q2','Q3','Q4','Q5','net_long_difference','theoretical_HL','middle','band','middle-band']:
        raw = gross[k]
        y = net[k]
        spread = k in ['net_long_difference','theoretical_HL','middle-band']
        excess = y if spread else y - f.rf
        row = dict(portfolio=k, gross_mean=raw.mean(), gross_t=fit(raw)[1][0],
                   net_mean=y.mean(), net_t=fit(y)[1][0])
        for name,cols in [('CAPM',['MKT']),('FF3',['MKT','SMB','HML']),('CH3',['CH_MKT','CH_SMB','VMG'])]:
            b,t,_ = fit(excess, f[cols])
            row[name] = b[0]
            row[name+'_t'] = t[0]
            if name == 'CAPM':
                row['beta'] = b[1]
        if not spread:
            # Lecture 4 uses the portfolio return SD and benchmark return SD.
            slope = excess.mean() / y.std()
            row['annual_vol'] = y.std() * np.sqrt(12)
            row['sharpe_lecture'] = slope * np.sqrt(12)
            row['rap_month'] = f.rf.mean() + slope * net.band.std()
            row['rap_minus_band'] = row['rap_month'] - net.band.mean()
        results.append(row)
    pd.DataFrame(results).to_csv(R/'course_evaluation.csv',index=False)


if __name__ == '__main__':
    trades = pd.read_csv(R/'implementation_monthly.csv')
    audit_sample(trades)
    evaluate(trades)
