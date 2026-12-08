"""Portfolio formation, HAC time-series inference and archived model portfolio replay."""
from pathlib import Path
from execution import settle
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'; R=ROOT/'results'
def write(frame,name):
    frame.to_csv(R/(name+'.csv'),index=True,float_format='%.10g')
def fit(y,X=None):
    y=np.asarray(y,dtype=float);n=len(y)
    X=np.ones((n,1)) if X is None else np.column_stack([np.ones(n),X])
    inv=np.linalg.inv(X.T@X);coef=inv@X.T@y;v=X*(y-X@coef)[:,None];meat=v.T@v
    for lag in range(1,7):
        cross=v[lag:].T@v[:-lag];meat+=(1-lag/7)*(cross+cross.T)
    se=np.sqrt(np.diag(inv@meat@inv)*n/(n-X.shape[1]));return coef,coef/se,se
def bins(s,k=5):
    return np.ceil(s.rank(method='first')*k/s.notna().sum())
def build():
    m=pd.read_csv(D/'month_ends.csv.gz');m['month']=pd.PeriodIndex(m.date.astype(str).str[:6],freq='M')
    def wide(key):return m.pivot(index='month',columns='code',values=key).sort_index()
    price=wide('adjusted_close');returns=price.pct_change(fill_method=None);cap=wide('cap_wan')
    sig=pd.read_csv(D/'signal.csv.gz');sig['month']=pd.PeriodIndex(sig.month.astype(str),freq='M')
    f=pd.read_csv(D/'factors.csv',index_col=0);f.index=pd.PeriodIndex(f.index,freq='M')
    long=[];features=[];snaps=[];grid=[];prev={}
    for month,d in sig.groupby('month'):
        hold=month+1
        if hold not in returns.index:continue
        d=d.set_index('code').copy();d['cap']=cap.loc[month];d=d[d.cap.gt(0)].sort_index()
        d['vbin']=bins(d.vol)
        d['group']=d.groupby('vbin').score.transform(bins)
        d['raw']=returns.loc[hold];d['book']=d.raw.fillna(f.loc[hold,'rf'])
        d['ew']=1/d.groupby(['vbin','group']).score.transform('size')/5
        d['vw']=d.cap/d.groupby(['vbin','group']).cap.transform('sum')/5
        if hold<=pd.Period('2024-12','M'):
            features.append(d[['score','vol','raw']])
            if str(hold)=='2024-01':snaps=d.head(12)[['score','vol','vbin','group','cap','raw']].copy()
        row={'month':str(hold),'names':len(d),'missing':d.raw.isna().sum(),'borrowed_weight':d.loc[d.raw.isna(),'vw'].sum()/5}
        for weight in ['vw','ew']:
            for g,part in d.groupby('group'):
                label=f'{weight}{int(g)}';w=part[weight]
                assert np.isclose(w.sum(),1)
                r=(w*part.book).sum()
                traded=w.sub(prev.get(label,pd.Series(dtype=float)),fill_value=0).abs().sum()
                row[label]=r
                row[label+'_trade']=traded
                if weight=='vw' and int(g) in (1,3,5):
                    _,row[label+'_net10']=settle(w,prev.get(label,pd.Series(dtype=float)),r,10)
                prev[label]=w*(1+part.book)/(1+r)
        d['sizeband']=d.groupby('vbin').cap.transform(lambda x: bins(x,3))
        d['within_size']=d.groupby(['vbin','sizeband']).score.transform(bins)
        neutral=d.groupby(['vbin','sizeband','within_size']).apply(lambda z: np.average(z.book,weights=z.cap),include_groups=False).groupby(level=2).mean()
        row['size_neutral_spread']=neutral.loc[5]-neutral.loc[1]
        quiet=d[d.vbin==1]
        for label,part in [('quiet',quiet),('quiet_high',quiet[quiet.group==5])]:
            w=part.cap/part.cap.sum()
            r=(w*part.book).sum()
            row[label]=r
            row[label+'_trade']=w.sub(prev.get(label,pd.Series(dtype=float)),fill_value=0).abs().sum()
            prev[label]=w*(1+part.book)/(1+r)
        for (v,g),p in d.groupby(['vbin','group']):
            grid.append([str(hold),int(v),int(g),np.average(p.book,weights=p.cap)])
        long.append(row)
    port=pd.DataFrame(long).set_index('month');write(port,'monthly')
    main=port.loc['2001-01':'2024-12'].copy();assert len(main)==288
    fac=f.loc['2001-01':'2024-12'].copy();fac.index=fac.index.astype(str)
    def portfolios(kind):
        p=main[[f'{kind}{k}' for k in range(1,6)]].copy();p.columns=[f'Q{k}' for k in range(1,6)];p['H-L']=p.Q5-p.Q1;return p
    q=portfolios('vw')
    desc=[]
    for key,arr in [*pd.concat(features).items(),*q.items(),*fac[['rf','MKT','SMB','HML','CH_MKT','CH_SMB','VMG']].items()]:
        s=arr.dropna();desc.append([key,len(s),s.mean(),s.std(),*s.quantile([.1,.5,.9])])
    write(pd.DataFrame(desc,columns=['variable','N','mean','sd','p10','median','p90']).set_index('variable'),'descriptive')
    write(snaps,'snapshot')
    estimates=[]
    for kind in ['vw','ew']:
        for name,y in portfolios(kind).items():
            for model,cols in [('raw',[]),('CAPM',['MKT']),('FF3',['MKT','SMB','HML']),('CH3',['CH_MKT','CH_SMB','VMG'])]:
                a,t,se=fit(y if not cols or name=='H-L' else y-fac.rf,fac[cols] if cols else None)
                estimates.append([kind,name,model,a[0],t[0],se[0],*list(a[1:]),*([np.nan]*(3-len(cols)))])
    write(pd.DataFrame(estimates,columns=['weight','portfolio','model','estimate','t','se','beta','size','value']),'regressions')
    g=pd.DataFrame(grid,columns=['month','vol','group','ret']);write(g[g.month<='2024-12'].pivot_table(index='vol',columns='group',values='ret'),'grid')
    cells = g[g.month <= '2024-12'].pivot(index='month',columns=['vol','group'],values='ret')
    cell_results=[]
    for level in range(1,6):
        diff=cells[level,5]-cells[level,1]
        cell_results.append([level,*cells[level].mean().tolist(),diff.mean(),fit(diff)[1][0]])
    pd.DataFrame(cell_results,columns=['band','CD1','CD2','CD3','CD4','CD5','H-L','t']).to_csv(R/'pricing_grid.csv',index=False)
    ref=pd.read_csv(D/'portfolios_vw.csv',index_col=0).reindex(main.index)
    performance=[]
    def one(label,y):
        wealth=(1+y).cumprod(); draw=wealth/wealth.cummax().clip(lower=1)-1
        performance.append([label,len(y),y.mean(),y.std(),(wealth.iloc[-1]**(12/len(y))-1),draw.min(),wealth.iloc[-1],y.min()])
    for k in ['Q1','Q3','Q5']:
        one(k,q[k]);one(k+' net',main['vw'+k[-1]+'_net10'])
    one('low volatility',ref.Q1);one('market',fac.MKT+fac.rf)
    write(pd.DataFrame(performance,columns=['strategy','N','mean','sd','CAGR','MDD','wealth','worst']).set_index('strategy'),'performance')
    q['low volatility']=ref.Q1;q['market']=fac.MKT+fac.rf;write(q,'wealth_inputs')
    tail=fac.MKT<=fac.MKT.quantile(.1)
    reg=[]
    for k,y in q[['Q1','Q5','H-L']].items():
        b,t,se=fit(y,tail.astype(int))
        reg.append([k,tail.sum(),y[tail].mean(),y[~tail].mean(),b[1],t[1]])
    write(pd.DataFrame(reg,columns=['group','badN','bad','other','difference','t']).set_index('group'),'market_states')
    periods=[]
    for a,b in [('2001-01','2012-12'),('2013-01','2024-12'),('2025-01','2025-12')]:
        v=port.loc[a:b]; spread=v.vw5-v.vw1
        periods.append([a,b,len(v),spread.mean(),fit(spread)[1][0],v.vw1.mean(),v.vw5.mean()])
    write(pd.DataFrame(periods,columns=['from','to','months','H-L','t','Q1','Q5']),'periods')
    return returns
ORIGINAL='600028.SH 601857.SH 600019.SH 000709.SZ 600031.SH 000425.SZ 000651.SZ 600690.SH 600519.SH 000858.SZ 600276.SH 600196.SH 000063.SZ 600498.SH 600900.SH 600886.SH'.split()
REPLACEMENT='600583.SH 600688.SH 600282.SH 600010.SH 000528.SZ 000157.SZ 600060.SH 600839.SH 000568.SZ 600809.SH 600085.SH 600521.SH 002281.SZ 002194.SZ 600011.SH 600795.SH'.split()
def model_test(ret):
    d=pd.read_csv(D/'replay.csv');d['month']=pd.PeriodIndex(d.date.astype(str).str[:6],freq='M')
    metrics=[];ranked=[];pairs=[]
    for (panel,year),a in d.groupby(['panel',d.date//10000]):
        mse=lambda k:np.mean((a[k]-a.observed)**2)
        best=lambda k:a.sort_values(['date',k,'pair'],ascending=[True,False,True]).groupby('date').head(2).observed.mean()
        metrics.append([panel,year,a.date.nunique(),a.observed.mean(),best('pm'),best('cb'),mse('pm'),mse('cb')])
        for (i,j),z in a.groupby(['i','j']):pairs.append([panel,year,i,j,z.pm.mean(),z.observed.mean()])
    for (panel,m),a in d.groupby(['panel','month']):
        hold=m+1
        if hold not in ret.index:continue
        codes=ORIGINAL if panel=='original' else REPLACEMENT
        returns=ret.loc[hold,codes].to_numpy().reshape(8,2).mean(axis=1)
        assert np.isfinite(returns).all()
        for model in ['pm','cb']:
            scores=[]
            for i in range(8):
                left=a[a.i==i];right=a[a.j==i]
                num=left[model].sum()+right[model].sum()
                den=left[model+'_i'].sum()+right[model+'_j'].sum()
                scores.append(num/den)
            order=np.argsort(scores,kind='stable')
            ranked.append([str(hold),panel,model,returns[order[:2]].mean(),returns[order[2:-2]].mean(),returns[order[-2:]].mean(),returns.mean()])
    write(pd.DataFrame(metrics,columns=['panel','year','days','rate','precision_pm','precision_cb','brier_pm','brier_cb']),'monitor')
    write(pd.DataFrame(pairs,columns=['panel','year','i','j','predicted','realized']),'pairs')
    write(pd.DataFrame(ranked,columns=['month','panel','model','low','middle','high','universe']),'sector_portfolios')
if __name__=='__main__':model_test(build())
