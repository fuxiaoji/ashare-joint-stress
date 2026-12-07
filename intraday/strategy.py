"""Causal target construction; common financial and probabilistic risk objectives."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from market import ROOT,base_weight,matrix
from phase1 import load_laws


def solve(cov,M,b,previous,lam,bound=.05,penalty=.02):
    S=cov/(b@cov@b)
    A=M/max(b@M@b,1e-12)
    Q=A if lam=="stress" else S+float(lam)*A
    # Auxiliary variables implement the same exact L1 penalty for each model.
    low=np.maximum(0,b-bound);high=np.minimum(1,b+bound)
    w0=b;u0=abs(w0-previous)
    def objective(x):return x[:8]@Q@x[:8]+penalty*x[8:].sum()
    def grad(x):return np.r_[2*Q@x[:8],np.full(8,penalty)]
    con=[{"type":"eq","fun":lambda x:x[:8].sum()-1,"jac":lambda x:np.r_[np.ones(8),np.zeros(8)]},
         {"type":"ineq","fun":lambda x:np.r_[x[8:]-x[:8]+previous,x[8:]+x[:8]-previous],
          "jac":lambda x:np.block([[-np.eye(8),np.eye(8)],[np.eye(8),np.eye(8)]])}]
    r=minimize(objective,np.r_[w0,u0],jac=grad,bounds=list(zip(low,high))+[(0,1)]*8,
               constraints=con,method="SLSQP",options={"ftol":1e-9,"maxiter":60})
    if not r.success:
        if abs(r.x[:8].sum()-1)>1e-7 or np.min(r.x[8:]-abs(r.x[:8]-previous))<-1e-7:
            raise RuntimeError(r.message)
    return r.x[:8]


def tail_solve(law,bits,b,previous,bound=.05):
    # Linear-programming CVaR over the full stress-state law; auxiliary losses and turnover.
    from scipy.optimize import linprog
    n=len(law);a=np.zeros((n+16,17+n));rhs=np.zeros(n+16)
    a[:n,:8]=bits;a[:n,8]=-1;a[:n,17:]=-np.eye(n)
    a[n:n+8,:8]=np.eye(8);a[n:n+8,9:17]=-np.eye(8);rhs[n:n+8]=previous
    a[n+8:,:8]=-np.eye(8);a[n+8:,9:17]=-np.eye(8);rhs[n+8:]=-previous
    obj=np.r_[np.zeros(8),1.,np.full(8,.02),law/.05]
    eq=np.zeros((1,17+n));eq[0,:8]=1
    r=linprog(obj,A_ub=a,b_ub=rhs,A_eq=eq,b_eq=[1.],
              bounds=list(zip(np.maximum(0,b-bound),np.minimum(1,b+bound)))+[(0,1)]*(9+n),method="highs")
    assert r.success
    return r.x[:8]


def targets(panel,m):
    caches=[]
    for year in [2023,2024,2025]:
        t,bits,y,laws,audit=load_laws(panel,year);caches.append((t,laws))
    origins=np.concatenate([a[0] for a in caches]);laws={name:np.concatenate([x[1][name] for x in caches]) for name in caches[0][1]}
    counts=bits.sum(1)
    pm_alert=laws["pm"][:,counts>=4].sum(1)
    fixed=1-.5*pm_alert[origins//100000000==2023].mean()
    val_days=m["dates"]//10000==2023
    proxy=np.mean(np.sqrt(np.diagonal(m["cov"],axis1=1,axis2=2)),axis=1)
    proxy_cut=np.quantile(proxy[val_days],[.1,.9])
    selected=(origins//100000000>=2024)
    ydays=m["dates"][(m["dates"]//10000>=2024)&(m["dates"]//10000<=2025)]
    output=[];spec=[]
    names=["historical","independent","cb","pm","maxent"]
    for freq in ["F0","F1","F2"]:
        for method in ["inverse","markowitz"]:
            spec.append((freq,method,"none",0,.05,"full"))
        for model in names:
            for method,lam in [("stress","stress"),("hybrid",.5)]:
                spec.append((freq,method,model,lam,.05,"full"))
        if freq in ["F1","F2"]:
            for lam in [.25,1.]:
                for model in ["pm","cb"]:
                    spec.append((freq,"hybrid",model,lam,.05,"full"))
            for band in [.02,.10]:
                for model in ["pm","cb"]:
                    spec.append((freq,"hybrid",model,.5,band,"full"))
            for exposure in ["fixed90","matched_fixed","alert","rv"]:
                spec.append((freq,"hybrid","pm",.5,.05,exposure))
                if exposure=="alert":spec.append((freq,"hybrid","cb",.5,.05,exposure))
            if freq=="F1":
                for model in ["pm","cb"]:
                    spec.append((freq,"tail",model,"tail",.05,"full"))
                for model in ["pm_s1","pm_s2","pm_s3","cb_s1","cb_s2","cb_s3"]:
                    spec.append((freq,"hybrid",model,.5,.05,"full"))
    by_freq={}
    # Monthly prior-month probability average is available before first scheduled origin.
    month=origins//1000000
    for freq in ["F0","F1","F2"]:
        if freq=="F0":
            days=ydays[np.r_[True,np.diff(ydays//100)!=0]]
            times=days*10000+1400
            by_freq[freq]=[(int(t),np.flatnonzero(month< (t//1000000))[-1:]) for t in times]
        else:
            keep=selected & ((origins%10000==1400) if freq=="F1" else True)
            by_freq[freq]=[(int(origins[i]),np.array([i])) for i in np.flatnonzero(keep)]
    for freq,method,model,lam,band,expo in spec:
        previous=None
        for origin,ix in by_freq[freq]:
            day=origin//10000;di=np.searchsorted(m["dates"],day)
            cov=m["cov"][di];assert np.isfinite(cov).all();b=base_weight(cov)
            if previous is None:previous=b
            if freq=="F0":
                prior=month[ix[0]];ids=np.flatnonzero(month==prior)
            else:ids=ix
            alert=float(pm_alert[ids].mean())
            if method=="inverse":w=b
            elif method=="markowitz":w=solve(cov,np.eye(8),b,previous,0,band)
            else:
                law=laws[model][ids].mean(0)
                if method=="tail":w=tail_solve(law,bits,b,previous,band)
                else:w=solve(cov,matrix(law,bits),b,previous,lam,band)
            assert abs(w.sum()-1)<1e-7 and np.max(abs(w-b))<=band+1e-7
            previous=w
            share={"full":1.,"fixed90":.9,"matched_fixed":fixed,"alert":1-.5*alert,
                   "rv":1-.5*np.clip((proxy[di]-proxy_cut[0])/(proxy_cut[1]-proxy_cut[0]),0,1)}[expo]
            row=dict(panel=panel,frequency=freq,method=method,model=model,lam=str(lam),band=band,exposure=expo,
                     origin=origin,share=share,alert=alert)
            row.update({f"w{i}":w[i] for i in range(8)});output.append(row)
    d=pd.DataFrame(output);d.to_csv(ROOT/"results"/f"targets_{panel}.csv.gz",index=False)
    return d
