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
    print('Verified 288 months, 25 cells, six means and HAC errors, 12 snapshot rows, and 92 sector records.')


if __name__ == '__main__':
    check_results()
