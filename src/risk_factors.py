"""Link the stock volatility sort and sector-model forecasts to strategy returns."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from portfolios import D, R, bins, fit


SECTORS = ['Oil', 'Steel', 'Machinery', 'Appliances', 'Spirits', 'Pharma', 'Telecom', 'Power']


def volatility_spread(factors):
    quotes = pd.read_csv(D / 'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
    prices = quotes.pivot(index='month', columns='code', values='adjusted_close')
    returns = prices.pct_change(fill_method=None)
    dates = quotes.pivot(index='month', columns='code', values='date')
    caps = quotes.pivot(index='month', columns='code', values='cap_wan')
    stocks = pd.read_csv(D/'signal.csv.gz', dtype={'month':str})
    records = []
    for month, part in stocks.groupby('month'):
        signal = pd.Period(month, freq='M')
        entry, hold = signal + 1, signal + 2
        if hold not in prices.index or str(hold) not in factors.index:
            continue
        assets = part.set_index('code').sort_index().assign(cap=caps.loc[signal])
        assets = assets[assets.cap.gt(0)]
        band = bins(assets.vol)
        traded = dates.loc[entry].eq(dates.loc[entry].max())
        legs = []
        for group in [1, 5]:
            capital = np.sqrt(assets.loc[band == group, 'cap'])
            target = capital / capital.sum()
            filled = target[traded.reindex(target.index)]
            rf = factors.loc[str(hold), 'rf']
            r = returns.loc[hold, filled.index].fillna(rf)
            legs.append(filled.dot(r) + (1 - filled.sum()) * rf)
        records.append([str(hold), *legs, legs[0] - legs[1]])
    vol = pd.DataFrame(records,columns=['month','low_vol','high_vol','LVOL']).set_index('month')
    check = pd.read_csv(R/'implementation_monthly.csv').query("rule=='sqrt' and portfolio=='band'").set_index('month')
    np.testing.assert_allclose(vol.loc[check.index,'low_vol'],check.gross,atol=1e-10)
    return vol


def sector_forecasts():
    forecasts = pd.read_csv(D/'replay.csv')
    forecasts['formation'] = pd.PeriodIndex(forecasts.date.astype(str).str[:6],freq='M')
    endpoints = pd.concat([forecasts.rename(columns={side:'sector','pm_'+side:'marginal'})[
        ['formation','panel','date','sector','marginal','pm']] for side in ['i','j']])
    counts = endpoints.groupby(['panel','date','sector']).size()
    assert counts.eq(7).all()
    # Every marginal appears once for each of seven partners.
    sector = endpoints.groupby(['formation','panel','sector']).agg(
        probability=('marginal','mean'), pair_probability=('pm','mean')).reset_index()
    sector['peer_given_sector'] = sector.pair_probability / sector.probability
    sector['breadth_share'] = sector.groupby(['formation','panel']).probability.transform('mean')
    sector['holding'] = (sector.formation + 1).astype(str)
    sector['sector'] = sector.sector.map(dict(enumerate(SECTORS)))
    assert sector.peer_given_sector.between(0,1).all()
    sector.to_csv(R/'sector_risk_signals.csv',index=False)
    return sector.groupby(['holding','panel']).breadth_share.first().unstack()


def extract_alert(archive):
    """Use the count head shared by the two depths and the PairMask refinement."""
    rows = []
    for panel in ['original','replacement']:
        for year in [2024,2025]:
            with np.load(archive/panel/f'scores_{year}.npz') as scores:
                sel = scores['origin'] % 10000 == 1400
                probs = scores['alert_Mask2'][:,sel]
                np.testing.assert_allclose(probs,scores['alert_Mask1'][:,sel])
                assert probs.shape == (3,242)
                rows.append(pd.DataFrame({'panel':panel,'date':scores['date'][sel],
                                          'alert':probs.mean(0)}))
    raw = pd.concat(rows)
    keys = pd.read_csv(D/'replay.csv', usecols=['panel','date']).drop_duplicates()
    assert set(map(tuple,raw[['panel','date']].values)) == set(map(tuple,keys.values))
    raw['formation'] = pd.PeriodIndex(raw.date.astype(str).str[:6],freq='M')
    grouped = raw.groupby(['formation','panel']).agg(alert=('alert','mean'),days=('date','size'))
    grouped.to_csv(R/'breadth_alerts.csv')


def run(archive=None):
    if archive is not None:
        extract_alert(archive)
    factors = pd.read_csv(D/'factors.csv',index_col=0)
    vol = volatility_spread(factors)
    vol.to_csv(R/'volatility_factor.csv')
    breadth = sector_forecasts()
    sectors = pd.read_csv(R/'sector_portfolios.csv').query("model=='pm'").copy()
    sectors['sector_spread'] = sectors.high - sectors.low
    spread = sectors.pivot(index='month',columns='panel',values='sector_spread')
    # Equal panel weights; the two panels share dates and are not independent months.
    market = breadth.mean(axis=1).rename('market_stress')
    sector_return = spread.mean(axis=1).rename('sector_HL')
    alerts = pd.read_csv(R/'breadth_alerts.csv')
    alerts['month'] = (pd.PeriodIndex(alerts.formation,freq='M')+1).astype(str)
    alert = alerts.pivot(index='month',columns='panel',values='alert').mean(axis=1).rename('alert')
    joint = pd.concat([market,alert,sector_return],axis=1,join='inner')
    joint.index.name = 'month'
    joint.to_csv(R/'joint_risk_factors.csv')
    traded = pd.read_csv(R/'implementation_monthly.csv').query("rule=='sqrt' and portfolio=='middle'").set_index('month')
    returns = traded.net10 - factors.rf.reindex(traded.index)
    design = factors.join(vol[['LVOL']]).join(joint)
    # Coefficient is the change per ten percentage points in the prior alert probability.
    design['A10'] = design.alert / .1
    base = ['MKT','SMB','HML']
    fits = []
    for window, names in [('2001-02:2024-12', [['MKT'],base,base+['LVOL'],['CH_MKT','CH_SMB','VMG']]),
                          ('2024-02:2025-12', [base,base+['LVOL'],base+['LVOL','A10','sector_HL']])]:
        begin,end = window.split(':')
        for cols in names:
            x = design.loc[begin:end,cols];y=returns.loc[x.index]
            assert x.notna().all().all() and y.notna().all()
            b,t,_ = fit(y,x)
            residual = y - b[0] - x @ b[1:]
            r2 = 1 - residual.var()/y.var()
            adj = 1 - (1-r2)*(len(x)-1)/(len(x)-len(cols)-1)
            fits.append({'window':window,'n':len(x),'model':'+'.join(cols),'R2':r2,'adj_R2':adj,
                         **dict(zip(['intercept']+cols,b)),**dict(zip(['t_intercept']+['t_'+c for c in cols],t))})
    pd.DataFrame(fits).to_csv(R/'risk_exposures.csv',index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive",type=Path,help="Rebuild monthly alert probabilities from archived scores")
    run(parser.parse_args().archive)
