"""Load audited archived bars and construct point-in-time portfolio inputs."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
ART=Path("E:/dllm/finance_dllm_research_20261023/artifacts")
DAILY=ART.parent/"experiments/ashare_pilot_20261023/standardized"
ARCHIVE=Path.home()/"AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/dllm_research/ashare_breadth_mask_20261105/eswa_20261105"
STOCKS={
    "original":"sh600028 sh601857 sh600019 sz000709 sh600031 sz000425 sz000651 sh600690 sh600519 sz000858 sh600276 sh600196 sz000063 sh600498 sh600900 sh600886".split(),
    "replacement":"sh600583 sh600688 sh600282 sh600010 sz000528 sz000157 sh600060 sh600839 sz000568 sh600809 sh600085 sh600521 sz002281 sz002194 sh600011 sh600795".split()}
SECTORS=["Petroleum","Steel","Machinery","Appliances","Spirits","Pharma","Telecom","Electricity"]
CLOCKS=np.array([m//60*100+m%60 for m in list(range(575,691,5))+list(range(785,901,5))])


def market(panel,years=(2022,2023,2024,2025)):
    stocks=STOCKS[panel]
    bars=[]
    for stock in stocks:
        ts=[];vs=[]
        for year in years:
            base=(ART/"r88_multisector_panel_data/bars" if panel=="original" else ARCHIVE/"transfer_data/bars")
            if year==2026:base=ART/"r120_public_5min_backfill_probe/weekly_early/bars"
            with np.load(base/str(year)/f"{stock}.npz") as z:ts.append(z["timecode"]);vs.append(z["values"])
        bars.append((np.concatenate(ts),np.concatenate(vs)))
    dates=np.unique(np.concatenate([t//10000 for t,_ in bars]))
    grid=(dates[:,None]*10000+CLOCKS).ravel()
    raw=np.full((len(grid),16,6),np.nan)
    for i,(t,v) in enumerate(bars):
        ix=np.searchsorted(grid,t);good=ix<len(grid);good[good]&=grid[ix[good]]==t[good]
        raw[ix[good],i]=v[good]
    valid=(np.isfinite(raw[:,:,:4]).all(2)&(raw[:,:,:4]>0).all(2))
    raw[~valid]=np.nan
    close=raw[:,:,1].reshape(-1,48,16)
    factor=np.ones((len(dates),16));daily_close=np.full_like(factor,np.nan)
    track={}
    for i,code in enumerate(stocks):
        with np.load(DAILY/(code[2:]+"."+code[:2].upper()+".npz")) as d:
            ds=d["dates"];v=d["values"];k=np.searchsorted(ds,dates);g=k<len(ds);g[g]&=ds[k[g]]==dates[g]
            factor[g,i]=v[k[g],7];daily_close[g,i]=v[k[g],3]
            match=g & np.isfinite(close[:,-1,i]) & np.isfinite(daily_close[:,i])
            error=np.abs(close[match,-1,i]/daily_close[match,i]-1)
            track[code]={"matched":int(match.sum()),"max_relative_close_error":float(error.max()) if len(error) else None,
                         "different_gt_0.1pct":int((error>.001).sum()),"missing_daily_factors":int((~g).sum())}
            # Missing 2026 factor is outside the executable sample. Other missing values are marked only.
            factor[~g,i]=np.nan
    factor=pd.DataFrame(factor).ffill().to_numpy()
    price=close*factor[:,None,:]
    # Daily factor changes turn raw quotes into total-return marks. Intraday relative returns are raw.
    previous_raw=np.vstack([np.full((1,16),np.nan),daily_close[:-1]])
    previous_factor=np.vstack([factor[:1],factor[:-1]])
    reference=previous_raw*previous_factor/factor
    high=raw[:,:,2].reshape(-1,48,16);low=raw[:,:,3].reshape(-1,48,16)
    vol=raw[:,:,4].reshape(-1,48,16)
    limit_up=np.round(reference*1.1,2);limit_down=np.round(reference*.9,2)
    active=np.isfinite(close)&(vol>0)
    buy=active & ~((high-low<1e-8)&(close>=limit_up[:,None,:]-.005))
    sell=active & ~((high-low<1e-8)&(close<=limit_down[:,None,:]+.005))
    # Forecast weights use only prior full trading days, including neither overnight nor lunch jumps.
    ret=price[:,1:]/price[:,:-1]-1
    ret[:,23]=np.nan
    sector=ret.reshape(len(dates),47,8,2).mean(3)
    cov=np.empty((len(dates),8,8));cov[:]=np.nan
    for i in range(20,len(dates)):
        x=sector[i-20:i].reshape(-1,8);x=x[np.isfinite(x).all(1)]
        if len(x)<400:continue
        c=np.cov(x,rowvar=False);cov[i]=.75*c+.25*np.diag(np.diag(c))
    return dict(dates=dates,clock=CLOCKS,price=price,daily_adjusted_close=daily_close*factor,raw=raw.reshape(-1,48,16,6),
                buy=buy,sell=sell,cov=cov,audit=track)


def base_weight(cov):
    w=1/np.sqrt(np.diag(cov).clip(1e-15));return w/w.sum()


def matrix(law,bits):
    return np.einsum("...s,si,sj->...ij",law,bits,bits,optimize=True)


def independent(mean,bits):
    return np.prod(np.where(bits[None,:,:]==1,mean[:,None,:],1-mean[:,None,:]),axis=-1)


def maxent(pm,bits):
    """Conditional exponential family with PM breadth and marginals, damped Newton."""
    count=bits.sum(1).astype(int);q=pm@np.eye(9)[count];target=pm@bits;beta=np.zeros((len(pm),8))
    p=np.empty_like(pm,dtype=float)
    for _ in range(35):
        H=np.zeros((len(pm),8,8));mu=np.zeros_like(beta)
        for k in range(9):
            b=bits[count==k]
            a=beta@b.T;a-=a.max(1,keepdims=True);a=np.exp(a);a/=a.sum(1,keepdims=True)
            p[:,count==k]=q[:,k,None]*a
            m=a@b;mu+=q[:,k,None]*m
            H+=q[:,k,None,None]*(matrix(a,b)-m[:,:,None]*m[:,None,:])
        err=target-mu
        if abs(err).max()<2e-7:break
        delta=np.linalg.solve(H[:,:7,:7]+np.eye(7)*1e-8,err[:,:7,None]).squeeze(-1)
        beta[:,:7]+=np.clip(delta,-1.5,1.5)*.85
    return p,float(np.max(abs(p@bits-target))),float(np.max(abs(p@np.eye(9)[count]-q)))
