"""Fama-style univariate quintile sort on the co-distress score S.

Each month-end, rank every eligible stock by S, split into Q1 (lowest S) to
Q5 (highest S), and hold the value-weighted (main) or equal-weighted
(robustness) portfolios for the next month.  Formation information fixes the
names and weights; the next month supplies the realized return.
"""
import numpy as np
import pandas as pd

from portfolios import D, R, bins, fit

MAIN = (pd.Period('2001-01', 'M'), pd.Period('2024-12', 'M'))
PERIODS = {'full': MAIN, 'early': (pd.Period('2001-01', 'M'), pd.Period('2012-12', 'M')),
           'late': (pd.Period('2013-01', 'M'), pd.Period('2024-12', 'M')), 'extension': (pd.Period('2025-01', 'M'), pd.Period('2025-12', 'M'))}
MODELS = [('CAPM', ['MKT']), ('FF3', ['MKT', 'SMB', 'HML']), ('CH3', ['CH_MKT', 'CH_SMB', 'VMG'])]
GROUPS = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'H-L']


def form():
    """Monthly formation records: group, weights and next-month return."""
    quotes = pd.read_csv(D / 'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
    price = quotes.pivot(index='month', columns='code', values='adjusted_close').sort_index()
    returns = price.pct_change(fill_method=None)
    cap = quotes.pivot(index='month', columns='code', values='cap_wan').sort_index()
    signal = pd.read_csv(D / 'signal.csv.gz', dtype={'month': str})
    signal['month'] = pd.PeriodIndex(signal.month, freq='M')
    factors = pd.read_csv(D / 'factors.csv', index_col=0)
    factors.index = pd.PeriodIndex(factors.index, freq='M')
    records, characteristics = [], []
    for month, frame in signal.groupby('month'):
        hold = month + 1
        if hold not in returns.index or hold < MAIN[0]:
            continue
        stocks = frame.set_index('code').sort_index()
        stocks['cap'] = cap.loc[month]
        stocks = stocks.loc[stocks.cap > 0].copy()
        stocks['group'] = bins(stocks.score)
        stocks['return'] = returns.loc[hold]
        stocks['book'] = stocks['return'].fillna(factors.loc[hold, 'rf'])
        stocks['vw'] = stocks.cap / stocks.groupby('group').cap.transform('sum')
        stocks['ew'] = 1 / stocks.groupby('group').size().reindex(stocks.group).to_numpy()
        for group, part in stocks.groupby('group'):
            name = f'Q{int(group)}'
            characteristics.append([str(hold), name, len(part), part.cap.sum() / stocks.cap.sum(),
                                    np.average(part.vol, weights=part.cap), part.vol.mean(),
                                    np.average(np.log(part.cap), weights=part.cap), part['return'].isna().mean()])
            for weight in ['vw', 'ew']:
                records.append([str(hold), f'{weight}_{name}', (part[weight] * part.book).sum()])
    series = pd.DataFrame(records, columns=['month', 'portfolio', 'return']).pivot(index='month', columns='portfolio', values='return').sort_index()
    for weight in ['vw', 'ew']:
        series[f'{weight}_H-L'] = series[f'{weight}_Q5'] - series[f'{weight}_Q1']
    traits = pd.DataFrame(characteristics, columns=['month', 'group', 'names', 'cap_share', 'vw_vol', 'ew_vol', 'vw_log_cap', 'missing'])
    return series, traits


def stock_observations():
    """Stock-month rows (S, own volatility, next-month return) behind the sorts."""
    signal = pd.read_csv(D / 'signal.csv.gz', dtype={'month': str})
    signal['month'] = pd.PeriodIndex(signal.month, freq='M')
    quotes = pd.read_csv(D / 'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
    price = quotes.pivot(index='month', columns='code', values='adjusted_close').sort_index()
    returns = price.pct_change(fill_method=None)
    cap = quotes.pivot(index='month', columns='code', values='cap_wan').sort_index()
    rows = []
    for month, frame in signal.groupby('month'):
        hold = month + 1
        if hold not in returns.index or not MAIN[0] <= hold <= MAIN[1]:
            continue
        stocks = frame.set_index('code').sort_index()
        stocks = stocks.loc[cap.loc[month].reindex(stocks.index) > 0]
        rows.append(pd.DataFrame({'S': stocks.score.to_numpy(), 'vol': stocks.vol.to_numpy(),
                                  'return': returns.loc[hold].reindex(stocks.index).to_numpy()}))
    return pd.concat(rows, ignore_index=True)


def describe(values):
    values = pd.Series(values).dropna()
    return [len(values), values.mean(), values.std(), values.median(), values.quantile(.1), values.quantile(.9)]


def run():
    series, traits = form()
    series.index = pd.PeriodIndex(series.index, freq='M')
    factors = pd.read_csv(D / 'factors.csv', index_col=0)
    factors.index = pd.PeriodIndex(factors.index, freq='M')
    series.to_csv(R / 'univariate_monthly.csv', index_label='month', float_format='%.10g')
    assert len(series.loc[MAIN[0]:MAIN[1]]) == 288 and series.index.is_monotonic_increasing
    traits.to_csv(R / 'univariate_characteristics.csv', index=False, float_format='%.10g')

    # Table 1: stock-month observations and month observations are kept apart.
    stocks = stock_observations()
    main = series.loc[MAIN[0]:MAIN[1]]
    factors = factors.loc[series.index[0]:series.index[-1]]
    table = []
    for name, values, unit, kind in [
            ('S', stocks.S, 'ratio', 'stock-month'), ('Vol', stocks.vol, 'daily', 'stock-month'),
            ('Firm return', stocks['return'], 'monthly', 'stock-month'),
            *[(f'Q{k}', main[f'vw_Q{k}'], 'monthly', 'month') for k in range(1, 6)],
            ('H-L', main['vw_H-L'], 'monthly', 'month'),
            ('RF', factors.rf, 'monthly', 'month'), ('MKT', factors.MKT, 'monthly', 'month'),
            ('SMB', factors.SMB, 'monthly', 'month'), ('HML', factors.HML, 'monthly', 'month'),
            ('CH_MKT', factors.CH_MKT, 'monthly', 'month'), ('CH_SMB', factors.CH_SMB, 'monthly', 'month'),
            ('VMG', factors.VMG, 'monthly', 'month')]:
        if kind == 'month':
            values = values.loc[MAIN[0]:MAIN[1]]
        table.append([name, unit, kind, *describe(values)])
    pd.DataFrame(table, columns=['variable', 'unit', 'kind', 'N', 'mean', 'sd', 'median', 'p10', 'p90']).to_csv(
        R / 'univariate_descriptive.csv', index=False, float_format='%.10g')

    # Tables 2 and 3: raw means and factor-model intercepts with six-lag HAC errors.
    estimates = []
    for period, (start, end) in PERIODS.items():
        sample = series.loc[start:end]
        factor = factors.loc[start:end]
        for weight in ['vw', 'ew']:
            for name in GROUPS:
                y = sample[f'{weight}_{name}']
                mean, t, se = fit(y)
                estimates.append([period, weight, name, 'raw', mean[0], t[0], se[0], np.nan, np.nan, np.nan])
                for model, columns in MODELS:
                    excess = y if name == 'H-L' else y - factor.rf
                    alpha, t, se = fit(excess, factor[columns])
                    estimates.append([period, weight, name, model, alpha[0], t[0], se[0], *alpha[1:], *([np.nan] * (3 - len(columns)))])
    table = pd.DataFrame(estimates, columns=['period', 'weight', 'portfolio', 'model', 'estimate', 't', 'se', 'b1', 'b2', 'b3'])
    table.to_csv(R / 'univariate_regressions.csv', index=False, float_format='%.10g')

    # How much of the raw spread do the traditional factors carry?
    decomposition = []
    for weight in ['vw', 'ew']:
        spread = series.loc[MAIN[0]:MAIN[1], f'{weight}_H-L']
        for model, columns in MODELS:
            alpha, t, _ = fit(spread, factors.loc[MAIN[0]:MAIN[1], columns])
            contributions = alpha[1:] * factors.loc[MAIN[0]:MAIN[1], columns].mean().to_numpy()
            decomposition.append([weight, model, spread.mean(), alpha[0], t[0], *contributions])
    pd.DataFrame(decomposition, columns=['weight', 'model', 'spread', 'alpha', 't', 'factor_1', 'factor_2', 'factor_3']).to_csv(
        R / 'univariate_decomposition.csv', index=False, float_format='%.10g')

    # Returns in shared market-stress months (worst tenth of local MKT over the main sample).
    stress = factors.MKT <= factors.MKT.quantile(.1)
    states = [[name, stress.sum(), main[f'vw_{name}'][stress].mean(), main[f'vw_{name}'][~stress].mean(),
               main[f'vw_{name}'].min(), main[f'vw_{name}'].max()] for name in GROUPS]
    pd.DataFrame(states, columns=['portfolio', 'stress_months', 'stress', 'other', 'worst', 'best']).to_csv(
        R / 'univariate_states.csv', index=False, float_format='%.10g')
    # Average monthly rank correlations show what S does and does not measure.
    caps = quotes_capitalization()
    links = []
    for month, frame in signal_frames():
        frame = frame.set_index('code')
        frame = frame.loc[caps.loc[month].reindex(frame.index) > 0]
        rank = frame[['score', 'vol']].rank()
        links.append([rank.score.corr(rank.vol), rank.score.corr(np.log(caps.loc[month].reindex(frame.index)).rank())])
    pd.DataFrame([np.nanmean(links, axis=0)], columns=['score_vol', 'score_log_cap']).to_csv(
        R / 'univariate_correlations.csv', index=False, float_format='%.10g')
    return series


def signal_frames():
    signal = pd.read_csv(D / 'signal.csv.gz', dtype={'month': str})
    signal['month'] = pd.PeriodIndex(signal.month, freq='M')
    signal = signal[signal.month.between(pd.Period('2000-12', 'M'), pd.Period('2024-11', 'M'))]
    return signal.groupby('month')


def quotes_capitalization():
    quotes = pd.read_csv(D / 'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
    return quotes.pivot(index='month', columns='code', values='cap_wan').sort_index()


if __name__ == '__main__':
    run()
