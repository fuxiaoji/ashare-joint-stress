"""Stronger same-frequency EWMA financial baseline and matched joint methods."""
import numpy as np
import pandas as pd
from market import ROOT,market,base_weight,matrix
from phase1 import load_laws
from strategy import solve

OUT=ROOT/"results"
MODELS=["historical","independent","cb","pm","maxent"]


def intraday_cov(m,d,ci):
    raw=m["raw"][d,:ci+1]
    close=raw[:,:,1]
    ret=np.empty_like(close)
    ret[0]=close[0]/raw[0,:,0]-1
    ret[1:]=close[1:]/close[:-1]-1
    if ci>=24:ret[24]=close[24]/raw[24,:,0]-1
    c=m["cov"][d].copy()
    for r in ret.reshape(-1,8,2).mean(2):
        if np.isfinite(r).all():
            x=np.outer(r,r);x=.75*x+.25*np.diag(np.diag(x))
            c=.97*c+.03*x
    return c


def run():
    for panel in ["original","replacement"]:
        m=market(panel);output=[]
        for year in [2024,2025]:
            t,bits,y,laws,_=load_laws(panel,year)
            if year==2024:previous={}
            for k,o in enumerate(t):
                d=np.searchsorted(m["dates"],o//10000);ci=np.searchsorted(m["clock"],o%10000)
                c=intraday_cov(m,d,ci);b=base_weight(c)
                for freq in ["F1","F2"]:
                    if freq=="F1" and o%10000!=1400:continue
                    for method,model in [("dynamic_inverse","none"),("dynamic_markowitz","none")]+[("dynamic_hybrid",name) for name in MODELS]:
                        key=(freq,method,model);prev=previous.get(key,b)
                        if method=="dynamic_inverse":w=b
                        elif method=="dynamic_markowitz":w=solve(c,np.eye(8),b,prev,0,.05,.10)
                        else:w=solve(c,matrix(laws[model][k],bits),b,prev,.5,.05,.10)
                        previous[key]=w
                        assert np.max(abs(w-b))<.0500001
                        row=dict(panel=panel,frequency=freq,method=method,model=model,lam="0.5" if method=="dynamic_hybrid" else "0",
                                 band=.05,exposure="full",origin=o,share=1,alert=float(laws["pm"][k,bits.sum(1)>=4].sum()))
                        row.update({f"w{j}":w[j] for j in range(8)});output.append(row)
        pd.DataFrame(output).to_csv(OUT/f"targets_dynamic_{panel}.csv.gz",index=False)
        print(panel,len(output),flush=True)


if __name__=="__main__":run()
