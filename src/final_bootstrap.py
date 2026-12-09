"""Daily paired block bootstrap for the unified-position and budget experiments.

Point estimates come from the full daily path with the same function used by the
main performance table, so they match it exactly.  Intervals come from resampling
six-calendar-month blocks of the paired daily series with a fixed seed; each draw
uses a fixed session-per-year convention so that repeated calendar labels cannot
distort the number of years.
"""
import numpy as np
import pandas as pd

from portfolios import R
from risk_performance import metrics

BLOCK_MONTHS, DRAWS, SEED = 6, 5000, 20261208
SENSITIVITY = ((3, 2000), (12, 2000))
def sample_scale(index):
    """Sessions per year implied by the original sample length and its calendar span."""
    months = index.strftime('%Y-%m')
    years = len(np.unique(months)) / 12
    return len(index) / years, years


def stats(net, rf, scale):
    """Daily statistics; `scale` is the annualization implied by the original sample."""
    count = len(net)
    nav = np.cumprod(1 + net)
    excess = net - rf
    downside = np.sqrt(np.mean(np.minimum(net, 0.) ** 2))
    tail = np.sort(net)[:int(np.ceil(.05 * count))]
    peak = np.maximum.accumulate(np.r_[1., nav])[1:]
    return dict(cagr=nav[-1] ** (1 / (count / scale)) - 1, vol=net.std(ddof=1) * np.sqrt(scale),
                downside=downside * np.sqrt(scale), es_loss=-tail.mean(),
                sharpe=excess.mean() / excess.std(ddof=1) * np.sqrt(scale),
                sortino=excess.mean() / downside * np.sqrt(scale),
                mdd=(nav / peak - 1).min())


def blocks(months, length):
    """Contiguous blocks of `length` calendar months, expressed as day positions."""
    labels = pd.Series(months)
    order = labels.drop_duplicates().tolist()
    starts = [int(np.flatnonzero(labels.to_numpy() == m)[0]) for m in order]
    ends = [int(np.flatnonzero(labels.to_numpy() == m)[-1]) + 1 for m in order] + [len(labels)]
    return [(starts[i], ends[i + length - 1]) for i in range(len(starts) - length + 1)]


def run():
    daily = pd.read_csv(R / 'strategy_daily_net10.csv', index_col=0)
    daily.index = pd.to_datetime(daily.index.astype(str))
    assert daily.index.is_monotonic_increasing, 'daily file must be sorted by date'
    assert daily.index.is_unique, 'daily file has duplicate dates'
    daily = daily.loc['2001-02-01':'2024-12-31']
    assert not daily.isna().any().any(), 'daily file has missing values inside the sample'
    scale, years = sample_scale(daily.index)
    months = daily.index.strftime('%Y-%m').to_numpy()
    rf = daily.rf.to_numpy()
    assert len(months) == len(daily) and np.isfinite(rf).all()
    pairs = [('middle', 'unified', 'lowvol', 'unified'), ('tilt25', 'unified', 'lowvol', 'unified'),
             ('tilt50', 'unified', 'lowvol', 'unified'), ('middle', 'budget', 'lowvol', 'budget')]
    keys = ('cagr', 'vol', 'downside', 'es_loss', 'sharpe', 'sortino', 'mdd')
    rows, checks = [], []
    rng = np.random.default_rng(SEED)
    for left, left_rule, right, right_rule in pairs:
        a = daily[f'{left}|{left_rule}'].to_numpy()
        b = daily[f'{right}|{right_rule}'].to_numpy()
        assert len(a) == len(b) == len(rf) and np.isfinite(a).all() and np.isfinite(b).all(), 'series not aligned'
        # Point estimates use the main table's function so the two agree exactly.
        ma, mb = metrics(a, rf, months), metrics(b, rf, months)
        point = dict(cagr=ma['cagr'] - mb['cagr'], vol=ma['vol'] - mb['vol'], downside=ma['downside'] - mb['downside'],
                     es_loss=-ma['es95'] + mb['es95'], sharpe=ma['sharpe'] - mb['sharpe'],
                     sortino=ma['sortino'] - mb['sortino'], mdd=ma['mdd'] - mb['mdd'])
        checks.append(dict(left=left, left_rule=left_rule, right=right, right_rule=right_rule,
                           cagr_gap_main=ma['cagr'] - mb['cagr'], cagr_gap_boot=point['cagr']))
        for block in [BLOCK_MONTHS] + [b for b, _ in SENSITIVITY]:
            draws = int(DRAWS if block == BLOCK_MONTHS else dict(SENSITIVITY)[block])
            spans = blocks(months, block)
            samples = {k: [] for k in keys}
            for _ in range(draws):
                idx = []
                while len(idx) < len(a):
                    span = spans[rng.integers(0, len(spans))]
                    idx.extend(range(span[0], span[1]))
                idx = np.array(idx[:len(a)])
                assert len(idx) == len(a), 'resample must keep the original number of sessions'
                x, y, r = a[idx], b[idx], rf[idx]
                sx, sy = stats(x, r, scale), stats(y, r, scale)
                for k in keys:
                    samples[k].append(sx[k] - sy[k])
            for k, values in samples.items():
                values = np.array(values)
                rows.append([left, left_rule, right, right_rule, k, block, point[k], np.quantile(values, .025),
                             np.quantile(values, .975), float(np.mean(values <= 0)), draws])
    table = pd.DataFrame(rows, columns=['strategy', 'rule', 'benchmark', 'benchmark_rule', 'statistic', 'block_months',
                                        'estimate', 'lo', 'hi', 'share_below_zero', 'draws'])
    table.attrs['scale'] = scale
    table.attrs['years'] = years
    table.to_csv(R / 'unified_bootstrap_daily.csv', index=False, float_format='%.10g')
    pd.DataFrame(checks).to_csv(R / 'unified_bootstrap_check.csv', index=False, float_format='%.10g')
    return table, pd.DataFrame(checks)


if __name__ == '__main__':
    table, checks = run()
    print(checks.round(12).to_string())
    print(table[table.block_months == 6].round(4).to_string())
