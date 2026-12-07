"""Evaluate risk forecasts against the actual stock return path with frozen 2023 mapping."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import spearmanr
from market import ROOT,market,base_weight,independent,maxent,matrix

CACHE=ROOT/"cache";OUT=ROOT/"results";OUT.mkdir(exist_ok=True)


def minvar(cov,b):
    m=cov/(b@cov@b)
    r=minimize(lambda w:w@m@w,b,jac=lambda w:2*m@w,
               bounds=list(zip(np.maximum(0,b-.05),b+.05)),
               constraints={"type":"eq","fun":lambda w:w.sum()-1},method="SLSQP",
               options={"ftol":1e-10,"maxiter":50})
    assert r.success
    return r.x


def load_laws(panel,year):
    path=CACHE/f"{panel}_{year}.npz"
    with np.load(path) as z:
        origins=z["origin"];bits=z["bits"].astype(float);truth=z["truth"];pm=z["pm"].astype(float);cb=z["cb"].astype(float);hist=z["historical"]
    law={"historical":hist,"independent":independent(pm.mean(1)@bits,bits),"cb":cb.mean(1),"pm":pm.mean(1)}
    ent,me,qe=maxent(law["pm"],bits)
    if me<1e-5 and qe<1e-6:law["maxent"]=ent
    for s in range(3):
        law[f"pm_s{s+1}"]=pm[:,s];law[f"cb_s{s+1}"]=cb[:,s]
    count=np.eye(9)[bits.sum(1).astype(int)]
    audit=dict(panel=panel,year=year,n=len(origins),max_count_gap=float(abs((law["pm"]-law["cb"])@count).max()),
               mean_marginal_gap=float(abs((law["pm"]-law["cb"])@bits).mean()),
               mean_pair_gap=float(abs(matrix(law["pm"],bits)-matrix(law["cb"],bits)).mean()),
               mean_state_tv=float(abs(law["pm"]-law["cb"]).sum(1).mean()/2),
               maxent_marginal_gap=me,maxent_count_gap=qe,maxent_included="maxent" in law)
    return origins,bits,truth,law,audit


def path_metrics(m,t,w):
    d=np.searchsorted(m["dates"],t//10000);c=np.searchsorted(m["clock"],t%10000)
    close=m["raw"][d,c:c+13,:,1]
    assert len(close)==13 and np.all(np.isfinite(close))
    target=np.repeat(w/2,2)
    nav=(close/close[:1])@target
    r=nav[1:]/nav[:-1]-1
    after=(close[1:]/close[1:2])@target
    rr=after[1:]/after[:-1]-1
    return [np.sqrt((r*r).sum()),np.sqrt((np.minimum(r,0)**2).sum()),nav[-1]-1,
            (nav/np.maximum.accumulate(nav)-1).min(),np.sqrt((rr*rr).sum()),after[-1]-1]


def predict():
    audits=[];frames=[]
    for panel in ("original","replacement"):
        m=market(panel,years=(2022,2023,2024,2025,2026) if panel=="original" else (2022,2023,2024,2025))
        (OUT/f"quote_audit_{panel}.json").write_text(json.dumps(m["audit"],indent=2),encoding="utf8")
        for year in (2023,2024,2025,2026):
            if not (CACHE/f"{panel}_{year}.npz").exists():continue
            origin,bits,truth,laws,audit=load_laws(panel,year);audits.append(audit)
            day=np.searchsorted(m["dates"],origin//10000);cov=m["cov"][day]
            assert np.isfinite(cov).all()
            b=np.stack([base_weight(c) for c in cov]);mv=np.stack([minvar(c,w) for c,w in zip(cov,b)])
            y=bits[truth]
            i,j=np.triu_indices(8,1)
            for weight,w in [("equal",np.full_like(b,.125)),("inverse",b),("minvar",mv),
                             ("unequal",np.tile([.25,.20,.15,.12,.10,.08,.06,.04],(len(origin),1)))]:
                mass=w@bits.T;event=(y*w).sum(1);actual=np.array([path_metrics(m,t,ww) for t,ww in zip(origin,w)])
                for name,p in laws.items():
                    mu=(p*mass).sum(1);second=(p*mass**2).sum(1)
                    tail=[(p*(mass>=k-1e-12)).sum(1) for k in [.25,.5,.75]]
                    pairs=p@(bits[:,i]*bits[:,j]);true_pair=y[:,i]*y[:,j]
                    content=dict(panel=panel,year=year,origin=origin,date=origin//10000,clock=origin%10000,weight=weight,model=name,
                                 z=event,real_z2=event**2,expected_z=mu,z2=second,var_z=second-mu**2,p25=tail[0],p50=tail[1],p75=tail[2],
                                 pair_brier=((pairs-true_pair)**2).mean(1),nll=-np.log(np.maximum(1e-12,p[np.arange(len(p)),truth])),
                                 rv=actual[:,0],down=actual[:,1],ret=actual[:,2],draw=actual[:,3],execution_rv=actual[:,4],execution_ret=actual[:,5])
                    frames.append(pd.DataFrame(content))
            print("risk",panel,year,len(origin),audit,flush=True)
    pd.DataFrame(audits).to_csv(OUT/"matching.csv",index=False)
    f=pd.concat(frames,ignore_index=True)
    f.to_csv(OUT/"phase1_origins.csv.gz",index=False)
    return f


def mapped(f):
    out=[]
    for (panel,weight,model),d in f.groupby(["panel","weight","model"]):
        d=d.copy();train=d.year==2023
        X=np.column_stack([np.ones(len(d)),d[["expected_z","z2","p50"]]])
        for key in ["rv","down"]:
            y=np.log(1e-8+d[key].to_numpy()**2)
            theta=np.linalg.lstsq(X[train],y[train],rcond=None)[0]
            d["pred_"+key]=np.sqrt(np.clip(np.exp(X@theta)-1e-8,0,None))
        limit=d.loc[train,"ret"].quantile(.1);event=d.ret<limit
        x=X[train];y=event[train].to_numpy()
        r=minimize(lambda b:np.logaddexp(0,x@b).sum()-y@(x@b)+.01*(b[1:]@b[1:]),np.zeros(X.shape[1]),method="BFGS")
        d["loss_event"]=event;d["loss_prob"]=expit(X@r.x);d["loss_threshold"]=limit
        out.append(d)
    d=pd.concat(out,ignore_index=True)
    d["z2_mse"]=(d.z2-d.real_z2)**2
    for k in [25,50,75]:d[f"brier{k}"]=(d[f"p{k}"]-(d.z>=k/100-1e-12))**2
    d["rv_mse"]=(d.pred_rv-d.rv)**2;d["down_mse"]=(d.pred_down-d.down)**2
    d["loss_brier"]=(d.loss_prob-d.loss_event)**2
    d.to_csv(OUT/"phase1_mapped.csv.gz",index=False)
    metrics=["pair_brier","nll","z2_mse","brier25","brier50","brier75","rv_mse","down_mse","loss_brier"]
    rows=[]
    for name,subset in [("all",d),("F1",d[d.clock==1400])]:
        for (panel,year,weight,model),g in subset.groupby(["panel","year","weight","model"]):
            rows.append(dict(schedule=name,panel=panel,year=year,weight=weight,model=model,n=len(g),
                             **g[metrics].mean().to_dict(),rv_rank=spearmanr(g.z2,g.rv).statistic,
                             down_rank=spearmanr(g.z2,g.down).statistic,mean_p50=g.p50.mean(),
                             realized_p50=(g.z>=.5-1e-12).mean(),loss_rate=g.loss_event.mean()))
        for (weight,model),g in subset[subset.year.isin([2024,2025])].groupby(["weight","model"]):
            rows.append(dict(schedule=name,panel="pooled",year="2024-25",weight=weight,model=model,n=len(g),
                             **g[metrics].mean().to_dict(),rv_rank=spearmanr(g.z2,g.rv).statistic,
                             down_rank=spearmanr(g.z2,g.down).statistic,mean_p50=g.p50.mean(),
                             realized_p50=(g.z>=.5-1e-12).mean(),loss_rate=g.loss_event.mean()))
    pd.DataFrame(rows).to_csv(OUT/"table1_prediction.csv",index=False)
    return d


def bootstrap(d):
    metrics=["pair_brier","nll","z2_mse","brier50","rv_mse","down_mse","loss_brier"]
    rows=[];rng=np.random.default_rng(20261207)
    for (weight,),g in d[d.year.isin([2024,2025])].groupby(["weight"]):
        for m in metrics:
            x=g.pivot_table(index=["panel","origin"],columns="model",values=m)
            for ref in ["historical","independent","cb","maxent"]:
                if ref not in x:continue
                a=(x[ref]-x.pm).dropna().rename("delta").reset_index()
                a["date"]=a.origin//10000
                v=a.groupby("date").delta.mean().to_numpy();n=len(v)
                starts=rng.integers(0,n-9,(3000,int(np.ceil(n/10))))
                ids=(starts[:,:,None]+np.arange(10)).reshape(3000,-1)[:,:n]
                lo,hi=np.quantile(v[ids].mean(1),[.025,.975])
                rows.append([weight,m,ref,n,v.mean(),lo,hi])
    pd.DataFrame(rows,columns=["weight","metric","reference","dates","gain_pm","lo","hi"]).to_csv(OUT/"phase1_paired.csv",index=False)


if __name__=="__main__":
    d=mapped(predict());bootstrap(d)
