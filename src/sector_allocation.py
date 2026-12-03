"""Frozen A–D sector strategies. The specification is in research/sector_protocol.md."""
import numpy as np
import pandas as pd

from execution import settle
from portfolios import D, R, ORIGINAL, REPLACEMENT


def run():
    quotes = pd.read_csv(D/'month_ends.csv.gz')
    quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6],freq='M')
    prices = quotes.pivot(index='month', columns='code', values='adjusted_close')
    observed = quotes.pivot(index='month', columns='code', values='date')
    returns = prices.pct_change(fill_method=None)
    f = pd.read_csv(D/'factors.csv',index_col=0)
    forecasts = pd.read_csv(D/'replay.csv')
    forecasts['month'] = pd.PeriodIndex(forecasts.date.astype(str).str[:6],freq='M')
    probs = pd.concat([forecasts.rename(columns={side:'sector','pm_'+side:'p','cb_'+side:'c'})[
        ['month','panel','sector','p','c','pm','cb']] for side in ['i','j']])
    scores = probs.groupby(['month','panel','sector']).mean()
    alerts = pd.read_csv(R/'breadth_alerts.csv').pivot(index='formation',columns='panel',values='alert')
    fixed_budget = 1 - alerts.loc['2024-01':'2025-11'].mean()
    panel_codes={'original':ORIGINAL,'replacement':REPLACEMENT}
    sector_vol = {}
    for panel,codes in panel_codes.items():
        baskets = pd.DataFrame({i:returns[codes[2*i:2*i+2]].mean(axis=1,skipna=False) for i in range(8)})
        sector_vol[panel] = baskets.rolling(12,min_periods=12).std().shift(1)
    previous = {}
    records,positions = [],[]
    for month in pd.period_range('2024-01','2025-11',freq='M'):
        hold = month+1
        rf = f.at[str(hold),'rf']
        targets = {}
        for panel,codes in panel_codes.items():
            risk = scores.loc[month,panel]
            inverse = 1 / sector_vol[panel].loc[month]
            assert np.isfinite(inverse).all()
            measures={'A':risk.p*0,'B':risk.p,'C':risk.cb/risk.c,'D':risk.pm/risk.p}
            for method, measure in measures.items():
                adjusted = inverse * (1-measure)
                allocation = adjusted/adjusted.sum()
                for budget, share in {'full':1.,'alert':1-alerts.at[str(month),panel],
                                      'constant':fixed_budget[panel]}.items():
                    w = pd.Series(np.repeat(allocation.to_numpy()/2,2)*share,index=codes)
                    w = w.where(observed.loc[month,codes]==observed.loc[month].max(),0)
                    targets[panel,method,budget] = w
        for method in 'ABCD':
            for budget in ['full','alert','constant']:
                targets['composite',method,budget] = pd.concat([targets[p,method,budget]*.5 for p in panel_codes])
        for key,target in targets.items():
            panel,method,budget=key
            r = returns.loc[hold,target.index].fillna(rf)
            gross = target.dot(r)+(1-target.sum())*rf
            trade,net = settle(target,previous.get(key,pd.Series(dtype=float)),gross,10)
            previous[key]=target*(1+r)/(1+gross)
            records.append([str(hold),panel,method,budget,target.sum(),gross,trade,net])
            if panel!='composite':
                for i,w in enumerate(target.to_numpy().reshape(8,2).sum(axis=1)):
                    positions.append([str(month),panel,method,budget,i,w])
    history=pd.DataFrame(records,columns=['month','panel','method','budget','equity','gross','turnover','net'])
    history.to_csv(R/'ai_returns.csv',index=False)
    pd.DataFrame(positions,columns=['formation','panel','method','budget','sector','weight']).to_csv(R/'ai_weights.csv',index=False)
    summary=[]
    for key,g in history.groupby(['panel','method','budget']):
        y=g.net.to_numpy()
        nav=np.r_[1.,(1+y).cumprod()]
        m=f.loc[g.month,'MKT'].to_numpy()
        excess=y-f.loc[g.month,'rf'].to_numpy()
        summary.append([*key,len(y),nav[-1]**(12/len(y))-1,y.std(ddof=1)*np.sqrt(12),
                        excess.mean()/excess.std(ddof=1)*np.sqrt(12),
                        (nav/np.maximum.accumulate(nav)-1).min(),y[m<=np.quantile(m,.2)].mean(),
                        y.mean(),g.turnover.mean(),g.equity.mean()])
    pd.DataFrame(summary,columns=['panel','method','budget','n','cagr','vol','sharpe','mdd','stress','mean','turnover','equity']).to_csv(R/'ai_summary.csv',index=False)


if __name__=='__main__':
    run()
