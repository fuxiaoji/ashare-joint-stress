"""Prepare pricing factors and the 12-month low-volatility reference."""
from pathlib import Path
import zipfile, xml.etree.ElementTree as ET
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parents[1] / 'data'
def save(frame,name):
    frame.to_csv(HERE/(name+'.csv'),encoding='utf-8-sig',index=True)
def read_factors():
    with zipfile.ZipFile(HERE/'CH3.xlsx') as z:
        root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    rows=[[float(c.text) for c in row.findall('.//{*}v')] for row in root.findall('.//{*}row')[1:]]
    f=pd.DataFrame(rows,columns=['date','rf','CH_MKT','CH_SMB','VMG'])
    f.index=pd.PeriodIndex(f.date.astype(int).astype(str).str[:6],freq='M')
    return f.drop(columns='date')
def matrices():
    d=pd.read_csv(HERE/'month_ends.csv.gz')
    d['m']=pd.PeriodIndex(d.date.astype(str).str[:6],freq='M')
    def wide(v): return d.pivot(index='m',columns='code',values=v).sort_index()
    price,cap,pb,date=map(wide,['adjusted_close','cap_wan','pb','date'])
    # Require an executable, observed close on the last market session at formation.
    active=date.eq(date.max(axis=1),axis=0)
    ret=price.pct_change(fill_method=None)
    return cap,pb,active,ret
def value_return(cap,mask,outcome):
    w=cap.where(mask)
    return (w*outcome).sum(axis=1,min_count=1)/w.sum(axis=1,min_count=1)
def factors(cap,pb,active,ret,rf):
    # June 2 x 3 independent sorts. The December reported P/B supplies our B/M proxy.
    f=pd.DataFrame(index=cap.index)
    observed=ret.T.fillna(rf).T
    f['MKT']=value_return(cap.shift(),active.shift(fill_value=False)&cap.shift().gt(0),observed)-rf
    labels=pd.DataFrame(np.nan,index=cap.index,columns=cap.columns)
    for m in cap.index[cap.index.month==6]:
        dec=m-6
        if dec not in pb.index:continue
        bm=1/pb.loc[dec];size=cap.loc[m]
        ok=bm.gt(0)&size.gt(0)&active.loc[m]
        q=bm[ok].quantile([.3,.7]);small=size<=size[ok].median()
        group=((~small).astype(int)*3+bm.gt(q.iloc[0]).astype(int)+bm.gt(q.iloc[1]).astype(int)).where(ok)
        labels.loc[m+1:m+12]=np.tile(group,(len(labels.loc[m+1:m+12]),1))
    six=pd.concat([value_return(cap.shift(),labels.eq(i)&cap.shift().gt(0),observed) for i in range(6)],axis=1)
    f['SMB']=six.iloc[:,:3].mean(axis=1)-six.iloc[:,3:].mean(axis=1)
    f['HML']=(six[2]+six[5]-six[0]-six[3])/2
    return f
def main():
    cap,pb,active,ret=matrices()
    ch=read_factors().reindex(cap.index);rf=ch.rf
    ff=factors(cap,pb,active,ret,rf)
    fac=ff.join(ch); save(fac,'factors')
    vol=ret.rolling(12,min_periods=12).std()
    signal=vol.where(active&cap.gt(0))
    rank=signal.rank(axis=1,method='first')
    group=np.ceil(rank.mul(5).div(rank.max(axis=1),axis=0))
    held=group.shift();weight=cap.shift()
    observed=ret.T.fillna(rf).T
    Q=pd.DataFrame(index=ret.index)
    for k in range(1,6):
        mask=held.eq(k)
        Q[f'Q{k}']=value_return(weight,mask,observed)
    Q['L-H'] = Q.Q1 - Q.Q5
    save(Q, 'portfolios_vw')


if __name__ == '__main__':
    main()
