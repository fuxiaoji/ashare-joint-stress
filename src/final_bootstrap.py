"""Paired block bootstrap for the unified-position experiment and tradeability statistics.

Monthly net returns are resampled in six-month blocks with a fixed seed.  The
statistics are differences between two strategies measured on the same resampled
months, so calendar shocks cancel.  This is inference about the historical
sample, not a test on an independent period.
"""
import numpy as np
import pandas as pd

from portfolios import R

BLOCK, DRAWS, SEED = 6, 5000, 20261208
PAIRS = [('middle', 'unified', 'lowvol', 'unified'), ('tilt25', 'unified', 'lowvol', 'unified'),
         ('tilt50', 'unified', 'lowvol', 'unified'), ('middle', 'budget', 'lowvol', 'budget'),
         ('middle', 'fixed', 'lowvol', 'fixed')]


def blocks(count, length, rng):
    start = rng.integers(0, count - length + 1, size=int(np.ceil(count / length)))
    return np.concatenate([np.arange(s, s + length) for s in start])[:count]


def tail(values, share=.05):
    count = max(1, int(np.ceil(share * len(values))))
    return np.sort(values)[:count].mean()


def run():
    monthly = pd.read_csv(R / 'strategy_monthly.csv', dtype={'month': str})
    records = monthly[(monthly.month >= '2001-02') & (monthly.month <= '2024-12')].copy()
    wide = records.pivot(index='month', columns=['strategy', 'rule'], values='net10').sort_index()
    rows = []
    rng = np.random.default_rng(SEED)
    for left, left_rule, right, right_rule in PAIRS:
        a = wide[(left, left_rule)].to_numpy()
        b = wide[(right, right_rule)].to_numpy()
        diff = a - b
        observed = dict(mean=diff.mean() * 12, downside=np.sqrt(np.mean(np.minimum(a, 0) ** 2)) * np.sqrt(12)
                        - np.sqrt(np.mean(np.minimum(b, 0) ** 2)) * np.sqrt(12), es=tail(a) - tail(b))
        draws = {key: [] for key in observed}
        for _ in range(DRAWS):
            idx = blocks(len(diff), BLOCK, rng)
            x, y = a[idx], b[idx]
            draws['mean'].append((x - y).mean() * 12)
            draws['downside'].append(np.sqrt(np.mean(np.minimum(x, 0) ** 2)) * np.sqrt(12)
                                     - np.sqrt(np.mean(np.minimum(y, 0) ** 2)) * np.sqrt(12))
            draws['es'].append(tail(x) - tail(y))
        for key, value in observed.items():
            sample = np.array(draws[key])
            rows.append([left, left_rule, right, right_rule, key, value, np.quantile(sample, .025), np.quantile(sample, .975),
                         float(np.mean(sample <= 0))])
    pd.DataFrame(rows, columns=['strategy', 'rule', 'benchmark', 'benchmark_rule', 'statistic', 'estimate', 'lo', 'hi', 'share_below_zero']
                 ).to_csv(R / 'unified_bootstrap.csv', index=False, float_format='%.10g')

    unified = records[records.rule.isin(['unified', 'fixed'])].copy()
    summary = unified.groupby(['rule', 'strategy']).agg(target=('budget', 'mean'), realized=('equity', 'mean'),
                                                         shortfall=('shortfall', 'mean'), shortfall_max=('shortfall', 'max'),
                                                         months_short=('shortfall', lambda x: int((x > 1e-6).sum())),
                                                         months=('shortfall', 'size'))
    summary['shortfall_ratio'] = summary.shortfall / summary.target
    summary.to_csv(R / 'unified_shortfall.csv', float_format='%.10g')
    return summary


if __name__ == '__main__':
    print(run().round(4).to_string())
