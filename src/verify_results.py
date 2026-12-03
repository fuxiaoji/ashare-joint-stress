"""Cross-check published portfolio tables using independently calculated moments."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'


def check_results():
    monthly = pd.read_csv(RESULTS / 'monthly.csv', index_col='month')
    main = monthly.loc['2001-01':'2024-12']
    wealth = pd.read_csv(RESULTS / 'wealth_inputs.csv', index_col='month')
    grid = pd.read_csv(RESULTS / 'grid.csv', index_col='vol')
    estimates = pd.read_csv(RESULTS / 'regressions.csv')
    sectors = pd.read_csv(RESULTS / 'sector_portfolios.csv')
    snapshot = pd.read_csv(RESULTS / 'snapshot.csv')

    assert main.index.tolist() == pd.period_range('2001-01', '2024-12', freq='M').astype(str).tolist()
    assert main.index.equals(wealth.index)
    assert len(snapshot) == 12 and snapshot[['code', 'score', 'raw']].notna().all().all()
    for group in range(1, 6):
        name = f'Q{group}'
        np.testing.assert_allclose(main[f'vw{group}'], wealth[name], atol=1e-10)
        np.testing.assert_allclose(grid[str(group)].mean(), wealth[name].mean(), atol=1e-10)
    np.testing.assert_allclose(wealth.Q5 - wealth.Q1, wealth['H-L'], atol=1e-9)

    for group in ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'H-L']:
        rows = estimates.query("weight == 'vw' and portfolio == @group")
        assert set(rows.model) == {'raw', 'CAPM', 'FF3', 'CH3'}
        np.testing.assert_allclose(rows.estimate / rows.se, rows.t, atol=1e-7)
        row = rows.loc[rows.model == 'raw'].iloc[0]
        ret = wealth[group].to_numpy()
        n = len(ret)
        centered = ret - ret.mean()
        variance = np.mean(centered ** 2)
        for lag in range(1, 7):
            variance += 2 * (1 - lag / 7) * np.dot(centered[lag:], centered[:-lag]) / n
        np.testing.assert_allclose([ret.mean(), (variance / (n - 1)) ** .5],
                                   [row.estimate, row.se], atol=1e-10)
    assert (grid['5'] > grid['1']).all()
    assert len(sectors) == 92
    assert (sectors.groupby(['panel', 'model']).month.nunique() == 23).all()
    np.testing.assert_allclose((2 * sectors.low + 4 * sectors.middle + 2 * sectors.high) / 8,
                               sectors.universe, atol=1e-9)
    trades = pd.read_csv(RESULTS / 'implementation_monthly.csv')
    summary = pd.read_csv(RESULTS / 'implementation_summary.csv')
    assert trades[['month','portfolio','rule']].duplicated().sum() == 0
    assert trades.cash.between(-1e-10, 1+1e-10).all()
    for row in summary.query("period == 'full'").itertuples():
        data = trades.loc[(trades.month <= '2024-12') & (trades.portfolio == row.portfolio)
                          & (trades.rule == row.rule)].sort_values('month')
        assert len(data) == row.n == 287
        net = data.gross if not row.bp else (1.-row.bp/10000*data[f'trade{row.bp}'])*(1.+data.gross)-1
        values = np.r_[1., (1 + net).cumprod().to_numpy()]
        np.testing.assert_allclose([values[-1], values[-1] ** (12 / row.n)-1,
                                    (values / np.maximum.accumulate(values)-1).min()],
                                   [row.wealth, row.cagr, row.drawdown], atol=1e-8)
    windows = summary.query("portfolio == 'middle' and rule == 'sqrt' and bp == 10").set_index('period')
    np.testing.assert_allclose(windows.loc['early','wealth']*windows.loc['late','wealth'],
                               windows.loc['full','wealth'])
    assert windows.loc['extension','n'] == 12
    assert len(pd.read_csv(RESULTS/'cross_section.csv').set_index('month').loc['2001-01':'2024-12']) == 288
    print('Verified 288 months, 25 cells, six means and HAC errors, 12 snapshot rows, and 92 sector records.')


if __name__ == '__main__':
    from independent_audit import public_checks
    check_results()
    public_checks()
