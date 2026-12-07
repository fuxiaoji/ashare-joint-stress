"""Exploratory state-conditioned covariance; 2023-only calibration, same controls."""
import numpy as np
import pandas as pd
from market import ROOT,market,base_weight
from phase1 import load_laws,minvar,path_metrics
from strategy import solve

OUT=ROOT/"results"
MODELS=["historical","independent","cb","pm","maxent"]


def realized_sector_variance(m,origin):
    d=np.searchsorted(m["dates"],origin//10000);j=np.searchsorted(m["clock"],origin%10000)
    p=m["raw"][d,j:j+13,:,1]
    r=(p[1:]/p[:-1]-1).reshape(12,8,2).mean(2)
    return np.mean(r*r,axis=0)


def calibration(m,origin,bits,truth):
    clocks=np.unique(origin%10000);a={}
    x=bits[truth]
    d=np.searchsorted(m["dates"],origin//10000)
    ratios=np.array([realized_sector_variance(m,t) for t in origin])/np.diagonal(m["cov"][d],axis1=1,axis2=2)
    ratios=np.clip(ratios,.02,25)
    for c in clocks:
        arr=np.stack([np.array([ratios[(origin%10000==c)&(x[:,i]==s),i].mean() for i in range(8)]) for s in [0,1]])
        a[c]=np.sqrt(arr)
    return a


def run():
    scores=[];cal=[];transfer=[]
    for panel in ["original","replacement"]:
        m=market(panel,years=(2022,2023,2024,2025,2026) if panel=="original" else (2022,2023,2024,2025))
        origin,bits,truth,laws,_=load_laws(panel,2023)
        multiplier=calibration(m,origin,bits,truth)
        for c,a in multiplier.items():
            for state in [0,1]:
                for i in range(8):cal.append([panel,c,state,i,a[state,i]])
        output=[]
        for year in [2024,2025,2026]:
            if not (ROOT/"cache"/f"{panel}_{year}.npz").exists():continue
            origin,bits,truth,laws,_=load_laws(panel,year)
            prev={}
            for i,t in enumerate(origin):
                day=t//10000;c=int(t%10000);di=np.searchsorted(m["dates"],day);cov=m["cov"][di];b=base_weight(cov)
                a=multiplier[c][bits.astype(int),np.arange(8)]
                matrices={name:cov*np.einsum("s,si,sj->ij",laws[name][i],a,a,optimize=True) for name in MODELS}
                matrices["none"]=cov
                # Forecast accuracy uses identical ex-ante inverse weights.
                actual=path_metrics(m,t,b)[0]
                for name,sigma in matrices.items():
                    pred=np.sqrt(max(0,12*(b@sigma@b)))
                    scores.append([panel,year,t,name,pred,actual,(pred-actual)**2])
                for freq in ["F1","F2"]:
                    if freq=="F1" and c!=1400:continue
                    for name,sigma in matrices.items():
                        key=(freq,name);w0=prev.get(key,b)
                        blend=cov if name=="none" else .5*cov+.5*sigma
                        w=solve(blend,np.eye(8),b,w0,0,.05,.10);prev[key]=w
                        if year==2026:
                            aout=path_metrics(m,t,w)
                            transfer.append([panel,freq,t,name,aout[0],aout[1],aout[2],aout[3],aout[4],aout[5]])
                            continue
                        row=dict(panel=panel,frequency=freq,method="markowitz_slow" if name=="none" else "covariance",
                                 model=name,lam="0" if name=="none" else "0.5",band=.05,exposure="full",
                                 origin=t,share=1.,alert=float(laws["pm"][i,bits.sum(1)>=4].sum()))
                        row.update({f"w{j}":w[j] for j in range(8)});output.append(row)
        pd.DataFrame(output).to_csv(OUT/f"targets_cov_{panel}.csv.gz",index=False)
        print("state covariance",panel,len(output),flush=True)
    pd.DataFrame(cal,columns=["panel","clock","state","sector","multiplier"]).to_csv(OUT/"state_multiplier.csv",index=False)
    s=pd.DataFrame(scores,columns=["panel","year","origin","model","forecast_rv","actual_rv","mse"])
    s.to_csv(OUT/"state_covariance_forecast.csv.gz",index=False)
    s.groupby(["panel","year","model"]).mse.agg(["size","mean"]).to_csv(OUT/"state_covariance_accuracy.csv")
    s["date"]=s.origin//10000
    d=s[s.year.isin([2024,2025])].pivot(index=["panel","date","origin"],columns="model",values="mse")
    r=np.random.default_rng(20261207);rows=[]
    for ref in ["none","historical","independent","cb","maxent"]:
        delta=(d[ref]-d.pm).groupby("date").mean().to_numpy();n=len(delta)
        ix=(r.integers(0,n-9,(3000,int(np.ceil(n/10))))[:,:,None]+np.arange(10)).reshape(3000,-1)[:,:n]
        lo,hi=np.quantile(delta[ix].mean(1),[.025,.975]);rows.append([ref,n,delta.mean(),lo,hi])
    pd.DataFrame(rows,columns=["reference","dates","gain_pm","lo","hi"]).to_csv(OUT/"state_covariance_paired.csv",index=False)
    t=pd.DataFrame(transfer,columns=["panel","frequency","origin","model","rv","down","ret","draw","execution_rv","execution_ret"])
    t.to_csv(OUT/"transfer_2026_windows.csv",index=False)
    t.groupby(["frequency","model"])[["rv","down","ret","draw","execution_rv","execution_ret"]].agg(["count","mean"]).to_csv(OUT/"transfer_2026_summary.csv")


if __name__=="__main__":run()
