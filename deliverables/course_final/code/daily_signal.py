"""Compute point-in-time exposure to other stocks' bad days at each month end."""
import argparse,re, warnings
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
PATTERN=re.compile(r'(?:(?:600|601|603|605|688)\d{3}\.SH|(?:000|001|002|003|300|301)\d{3}\.SZ)')
def compute(folder):
    paths=[p for p in sorted(folder.glob('*.npz')) if PATTERN.fullmatch(p.stem)]
    dates=np.unique(np.concatenate([np.load(p)['dates'] for p in paths]))
    dates=dates[(dates>=19990101)&(dates<=20251231)]
    prices=np.full((len(dates),len(paths)),np.nan,'f')
    for i,p in enumerate(paths):
        with np.load(p) as z:
            d=z['dates'];v=z['values'];ok=(d>=dates[0])&(d<=dates[-1])&(v[:,5]>0)&(v[:,3]>0)&(v[:,7]>0)
            prices[np.searchsorted(dates,d[ok]),i]=v[ok,3]*v[ok,7]
    valid=np.isfinite(prices).sum(1)>=100;dates=dates[valid];prices=prices[valid]
    ret=prices[1:]/prices[:-1]-1;dates=dates[1:]
    codes=np.array([p.stem for p in paths]); rows=[]
    for t in np.flatnonzero(np.r_[dates[:-1]//100!=dates[1:]//100,True]):
        if dates[t]<20001201 or t<251:continue
        x=ret[t-251:t+1];n=np.isfinite(x).sum(0);keep=(n>=200)&np.isfinite(x[-1])
        x=x[:,keep];n=n[keep];sorted_x=np.sort(x,axis=0)
        threshold=sorted_x[np.ceil(.1*n).astype(int)-1,np.arange(len(n))]
        distress=(x<=threshold); denominator=np.isfinite(x).sum(1)[:,None]-1
        peers=(distress.sum(1)[:,None]-distress)/np.maximum(denominator,1)
        score=(distress*peers).sum(0)/distress.sum(0)
        rows.append(pd.DataFrame(dict(month=str(dates[t])[:6],code=codes[keep],score=score,vol=np.nanstd(x,axis=0,ddof=1),tail_n=distress.sum(0))))
    pd.concat(rows).to_csv(ROOT/'data/signal.csv.gz',index=False)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('folder',type=Path);compute(parser.parse_args().folder)
