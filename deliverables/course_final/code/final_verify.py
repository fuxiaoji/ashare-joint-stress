"""Independent recomputation of the unified-position statistics.

The check re-derives CAGR, downside deviation and the ES loss from the daily net
return paths with plain NumPy loops, then compares them with (i) the main
performance table and (ii) the bootstrap point estimates.  It also confirms that
the 3-, 6- and 12-month block results are present and that each point estimate
equals the main-table difference exactly.
"""
import numpy as np
import pandas as pd

from portfolios import R


def recompute(net, months):
    """Deliberately simple loop implementation, independent of risk_performance.

    Annualization follows the main table: years are the distinct calendar months
    divided by twelve, and the scale is the number of sessions divided by years.
    """
    wealth = 1.0
    for value in net:
        wealth *= 1.0 + value
    years = len(np.unique(months)) / 12
    scale = len(net) / years
    cagr = wealth ** (1 / years) - 1
    squares = 0.0
    for value in net:
        squares += min(value, 0.0) ** 2
    downside = (squares / len(net)) ** 0.5 * scale ** 0.5
    ordered = sorted(net)
    count = int(np.ceil(0.05 * len(net)))
    es_loss = -sum(ordered[:count]) / count
    return dict(cagr=cagr, downside=downside, es_loss=es_loss)


def run():
    daily = pd.read_csv(R / 'strategy_daily_net10.csv', index_col=0)
    daily.index = pd.to_datetime(daily.index.astype(str))
    daily = daily.loc['2001-02-01':'2024-12-31']
    keys = ('cagr', 'downside', 'es_loss')
    pairs = [('middle', 'unified', 'lowvol', 'unified'), ('tilt25', 'unified', 'lowvol', 'unified'),
             ('tilt50', 'unified', 'lowvol', 'unified'), ('middle', 'budget', 'lowvol', 'budget')]
    boot = pd.read_csv(R / 'unified_bootstrap_daily.csv')
    perf = pd.read_csv(R / 'risk_performance.csv')
    perf = perf[(perf.period == 'full') & (perf.bp == 10)].set_index(['strategy', 'rule'])
    rows = []
    for left, left_rule, right, right_rule in pairs:
        a = daily[f'{left}|{left_rule}'].to_numpy()
        b = daily[f'{right}|{right_rule}'].to_numpy()
        months = daily.index.strftime('%Y-%m').to_numpy()
        sa, sb = recompute(a, months), recompute(b, months)
        for key in keys:
            estimate = sa[key] - sb[key]
            table = {'cagr': perf.loc[(left, left_rule), 'cagr'] - perf.loc[(right, right_rule), 'cagr'],
                     'downside': perf.loc[(left, left_rule), 'downside'] - perf.loc[(right, right_rule), 'downside'],
                     'es_loss': -(perf.loc[(left, left_rule), 'es95'] - perf.loc[(right, right_rule), 'es95'])}[key]
            point = boot[(boot.strategy == left) & (boot.rule == left_rule) & (boot.benchmark == right) &
                         (boot.benchmark_rule == right_rule) & (boot.statistic == key) & (boot.block_months == 6)].estimate.iloc[0]
            rows.append([left, left_rule, right, right_rule, key, estimate, table, point,
                         abs(estimate - table), abs(estimate - point)])
    table = pd.DataFrame(rows, columns=['strategy', 'rule', 'benchmark', 'benchmark_rule', 'statistic', 'recomputed',
                                        'main_table', 'bootstrap_point', 'diff_table', 'diff_bootstrap'])
    table.to_csv(R / 'verification_report.csv', index=False, float_format='%.12g')
    blocks = sorted(boot.block_months.unique().tolist())
    draws = boot.groupby('block_months').draws.max().to_dict()
    ok = (table.diff_table.max() < 1e-10) and (table.diff_bootstrap.max() < 1e-10) and blocks == [3, 6, 12]
    summary = pd.DataFrame([dict(blocks=str(blocks), draws=str(draws), max_diff_table=table.diff_table.max(),
                                 max_diff_bootstrap=table.diff_bootstrap.max(), passed=bool(ok))])
    summary.to_csv(R / 'verification_summary.csv', index=False, float_format='%.12g')
    print(summary.to_string(index=False))
    print(table.round(8).to_string(index=False))
    return ok


if __name__ == '__main__':
    raise SystemExit(0 if run() else 1)
