"""Independent monthly reconstruction using order statistics, bisection and HAC influence weights."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from portfolios import ORIGINAL, REPLACEMENT

ROOT=Path(__file__).resolve().parents[1]
R,D=ROOT/'results',ROOT/'data'
def same(x,y,atol=2e-8):
    np.testing.assert_allclose(np.asarray(x,dtype=float),np.asarray(y,dtype=float),atol=atol,rtol=1e-7)
def intercept(y,x):
    design=np.column_stack([np.ones(len(y)),x])
    inverse=np.linalg.pinv(design)
    coef=inverse@y
    influence=inverse[0]*(y-design@coef)
    weighted=sum((1-l/7)*np.dot(influence[l:],influence[:-l]) for l in range(1,7))
    se=np.sqrt((influence@influence+2*weighted)*len(y)/(len(y)-len(coef)))
    return coef[0],coef[0]/se
def settlement(w,v,r,rf):
    gross=w@r+(1-w.sum())*rf
    lo,hi=.99,1.
    for _ in range(45):
        mid=(lo+hi)/2
        if mid+.001*np.abs(mid*w-v).sum()>1:hi=mid
        else:lo=mid
    trade=np.abs(mid*w-v).sum()
    return [gross,trade,mid*(1+gross)-1],w*(1+r)/(1+gross)
def public_checks():
    funded=pd.read_csv(R/'implementation_monthly.csv')
    spreads=pd.read_csv(R/'funded_spreads.csv').set_index('month')
    legs=funded.query("rule=='sqrt' and month<='2024-12'").set_index(['portfolio','month'])
    h,l=legs.loc['Q5'],legs.loc['Q1']
    same(h.net10-l.net10,spreads.net_long_difference)
    same(h.gross-l.gross-.001*(h.trade10+l.trade10),spreads.theoretical_HL)
    hist=pd.read_csv(R/'ai_returns.csv')
    summary=pd.read_csv(R/'ai_summary.csv').set_index(['panel','method','budget'])
    for key,g in hist.groupby(['panel','method','budget']):
        nav=np.r_[1,np.exp(np.log1p(g.net).cumsum())]
        draw=np.min(nav/np.maximum.accumulate(nav))-1.
        same([np.expm1(np.log(nav[-1])*12/len(g)),draw,g.net.std()*np.sqrt(12)],summary.loc[key,['cagr','mdd','vol']].values)
    print('PASS public spread cost identities and all 36 sector performance series.')
def private_checks():
    factors=pd.read_csv(D/'factors.csv',index_col=0)
    monthly=pd.read_csv(R/'wealth_inputs.csv',index_col='month')
    reg=pd.read_csv(R/'regressions.csv').query("weight=='vw'").set_index(['portfolio','model'])
    f=factors.loc[monthly.index]
    for k in ['Q1','Q2','Q3','Q4','Q5','H-L']:
        for model,cols in [('raw',[]),('CAPM',['MKT']),('FF3',['MKT','SMB','HML']),('CH3',['CH_MKT','CH_SMB','VMG'])]:
            y=monthly[k]-(f.rf if cols and k!='H-L' else 0)
            same(intercept(y.to_numpy(),f[cols].to_numpy()),reg.loc[(k,model),['estimate','t']].to_numpy())
    q=pd.read_csv(D/'month_ends.csv.gz');q['period']=pd.PeriodIndex(q.date.astype(str).str[:6],freq='M')
    px=q.pivot(index='period',columns='code',values='adjusted_close'); cap=q.pivot(index='period',columns='code',values='cap_wan')
    end=q.pivot(index='period',columns='code',values='date')
    ret=px.div(px.shift()).sub(1)
    stock=pd.read_csv(D/'signal.csv.gz')
    fund=pd.read_csv(R/'implementation_monthly.csv').query("rule=='sqrt' and portfolio=='middle'").set_index('month')
    v=np.zeros(len(px.columns))
    for date,s in stock.groupby('month'):
        t=pd.Period(str(date),freq='M');hold=str(t+2)
        if hold not in fund.index:continue
        s=s.set_index('code').join(cap.loc[t].rename('capital')).query('capital>0').sort_index()
        calm=s.sort_values('vol',kind='stable').iloc[:len(s)//5].sort_index()
        order=calm.sort_values('score',kind='stable')
        subset=order.iloc[len(order)//5:4*len(order)//5]
        wg=np.sqrt(subset.capital);wg=wg/wg.sum()
        target=wg.reindex(px.columns,fill_value=0.).where(end.loc[t+1]==end.loc[t+1].max(),0).values
        rf=factors.at[hold,'rf'];r=ret.loc[t+2].fillna(rf).values
        outcome,v=settlement(target,v,r,rf)
        same(outcome,fund.loc[hold,['gross','trade10','net10']].values)
    forecast=pd.read_csv(D/'replay.csv');forecast['period']=pd.PeriodIndex(forecast.date.astype(str).str[:6],freq='M')
    alerts=pd.read_csv(R/'breadth_alerts.csv').pivot(index='formation',columns='panel',values='alert').loc['2024-01':'2025-11']
    weights=pd.read_csv(R/'ai_weights.csv').set_index(['formation','panel','method','budget','sector']).sort_index()
    ai=pd.read_csv(R/'ai_returns.csv').set_index(['month','panel','method','budget'])
    prev={}; panels={'original':ORIGINAL,'replacement':REPLACEMENT}
    for t,z in forecast.groupby('period'):
        if str(t) not in alerts.index:continue
        hold=str(t+1);rf=factors.at[hold,'rf'];targets={}
        for panel,codes in panels.items():
            zz=z[z.panel==panel]
            baskets=ret.loc[t-12:t-1,codes].values.reshape(12,8,2).mean(axis=2)
            base=1/np.std(baskets,axis=0,ddof=1);risk=[]
            for idx in range(8):
                a,b=zz[zz.i==idx],zz[zz.j==idx]
                pm=a.pm_i.sum()+b.pm_j.sum();cb=a.cb_i.sum()+b.cb_j.sum()
                risk.append([0,pm/(len(a)+len(b)),(a.cb.sum()+b.cb.sum())/cb,(a.pm.sum()+b.pm.sum())/pm])
            for m,rr in zip('ABCD',np.array(risk).T):
                exposure=base*(1-rr);exposure/=exposure.sum()
                for budget,share in [('full',1.),('alert',1-alerts.at[str(t),panel]),('constant',1-alerts[panel].mean())]:
                    tar=np.repeat(exposure*share/2,2)*(end.loc[t,codes].values==end.loc[t].max())
                    same(tar.reshape(8,2).sum(1),weights.loc[(str(t),panel,m,budget),'weight'])
                    targets[(panel,m,budget)]=tar
        for m in 'ABCD':
            for budget in ['full','alert','constant']:
                targets['composite',m,budget]=np.concatenate([targets[p,m,budget] for p in panels])*.5
        for key,tar in targets.items():
            panel,m,budget=key
            codes=panels.get(panel,ORIGINAL+REPLACEMENT)
            result,prev[key]=settlement(tar,prev.get(key,np.zeros(len(tar))),ret.loc[t+1,codes].fillna(rf).values,rf)
            same(result,ai.loc[(hold,*key),['gross','turnover','net']].values)
    print('PASS 24 pricing fits including FF3/CH-3 HAC t; 299 funded monthly trades; 828 sector portfolio-months, reconstructed from forecasts and prices.')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--private',action='store_true',help='rebuild positions using locally licensed prices, signals, factors and frozen forecasts')
    public_checks()
    if parser.parse_args().private:private_checks()
