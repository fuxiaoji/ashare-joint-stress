"""Financial performance, matched-day inference and genuine stock-level execution examples."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from market import ROOT,market,matrix
from ledger import KEYS
from phase1 import load_laws

OUT=ROOT/"results"
GROUP=KEYS+["env","cost"]
FACTOR=ROOT.parent.parent/"ashare-joint-stress/data/factors.csv"


def metrics(r,nav,rv,down,after,worst,turn,fee,stockshare,requested,fills,orders,events,stress,overnight,rf=0.):
    n=len(r);annual=(np.prod(1+r)**(252/n)-1)
    vol=np.std(r,ddof=1)*np.sqrt(252)
    dnav=np.r_[1,np.cumprod(1+r)]
    loss=-r;es=np.sort(loss)[-max(1,int(np.ceil(.05*n))):].mean()
    initial=nav[0,-1]/(1+r[0])
    nav=nav.copy()
    nav[~np.isfinite(rv),:-1]=np.nan
    flat=np.r_[1,nav.ravel()/initial];flat=flat[np.isfinite(flat)]
    maxdd=(flat/np.maximum.accumulate(flat)-1).min()
    dailydd=(dnav/np.maximum.accumulate(dnav)-1).min()
    excess=r-rf
    downside=np.sqrt(np.mean(np.minimum(excess,0)**2))*np.sqrt(252)
    return dict(n=n,cagr=annual,vol=vol,sharpe=excess.mean()*252/vol,sortino=excess.mean()*252/downside,
                calmar=annual/(-maxdd),nav=dnav[-1],mdd=maxdd,daily_mdd=dailydd,rv=np.nanmean(rv),down=np.nanmean(down),risk_days=int(np.isfinite(rv).sum()),
                var95=np.quantile(loss,.95),cvar95=es,worst_day=r.min(),worst_hour=np.nanmin(worst),
                stress_loss=r[stress].mean(),afternoon_mean=np.nanmean(after),afternoon_risk=np.nanstd(after,ddof=1),
                overnight_mean=overnight.mean(),mean_stockshare=stockshare.mean(),daily_turn=turn.mean(),
                avg_rebalance_turn=turn.sum()/max(events.sum(),1),total_fees=fee.sum(),fee_per_turn=fee.sum()/max(turn.sum(),1e-12),
                fills=fills.sum(),orders=orders.sum(),fill_ratio=fills.sum()/max(orders.sum(),1),
                dollar_fill_ratio=turn.sum()/max(requested.sum(),1e-12),trades=events.sum())


def price_market(panel):
    m=market(panel);p=pd.DataFrame(m["daily_adjusted_close"]).ffill().to_numpy()
    r=(p[1:]/p[:-1]).mean(1)-1
    return pd.Series(r,index=m["dates"][1:])


def factor_regression(dates,r):
    if not FACTOR.exists():return {}
    f=pd.read_csv(FACTOR,index_col=0);f.index=f.index.astype(str)
    mo=pd.Series(r,index=dates//100).groupby(level=0).apply(lambda x:np.prod(1+x)-1)
    mo.index=mo.index.astype(str).str[:4]+"-"+mo.index.astype(str).str[4:]
    f=f.reindex(mo.index)
    if not f[["rf","MKT","SMB","HML","CH_MKT","CH_SMB","VMG"]].notna().all().all():return {}
    result={}
    for name,cols in [("CAPM",["MKT"]),("FF3",["MKT","SMB","HML"]),("CH3",["CH_MKT","CH_SMB","VMG"])]:
        X=np.column_stack([np.ones(len(mo)),f[cols]]);y=mo.to_numpy()-f.rf.to_numpy()
        v=np.linalg.pinv(X.T@X);coef=v@X.T@y;g=X*(y-X@coef)[:,None];meat=g.T@g
        for k in range(1,min(4,len(mo))):
            a=g[k:].T@g[:-k];meat+=(1-k/4)*(a+a.T)
        se=np.sqrt((v@meat@v)[0,0]*len(mo)/(len(mo)-X.shape[1]))
        result[name+"_alpha"]=coef[0];result[name+"_t"]=coef[0]/se if se else np.nan
    result["monthly_mean"]=mo.mean();return result


def evaluate():
    names=["original","replacement"]
    d=[pd.read_csv(OUT/f"daily_{p}.csv.gz",dtype={"lam":str,"cost":str},keep_default_na=False) for p in names]
    sc=[pd.read_csv(OUT/f"scenarios_{p}.csv",dtype={"lam":str,"cost":str},keep_default_na=False) for p in names]
    with np.load(ROOT/"cache/net_path_original.npz") as z:days=z["dates"];pa=z["paths"].astype(float)
    with np.load(ROOT/"cache/net_path_replacement.npz") as z:assert np.array_equal(days,z["dates"]);pb=z["paths"].astype(float)
    assert sc[0][GROUP].equals(sc[1][GROUP])
    risk_valid=np.ones(len(days),dtype=bool)
    for p in names:
        m=market(p);ix=np.searchsorted(m["dates"],days)
        risk_valid &= np.isfinite(m["price"][ix]).all((1,2))
    common=price_market("original").add(price_market("replacement")).div(2).reindex(days)
    assert common.notna().all();stress=(common<=common.quantile(.10)).to_numpy()
    pd.DataFrame({"date":days,"common_market_return":common.values,"stress":stress,"complete_intraday":risk_valid}).to_csv(OUT/"common_market_dates.csv",index=False)
    rows=[];all_daily=[]
    for label,paths in [("original",pa),("replacement",pb),("combined",(pa+pb)/2)]:
        for s,sp in sc[0].iterrows():
            a=d[0][d[0].scenario==s].sort_values("date");b=d[1][d[1].scenario==s].sort_values("date")
            if label=="original":z=a.copy()
            elif label=="replacement":z=b.copy()
            else:
                z=a.copy();wealth_a=np.r_[1,pa[:-1,-1,s]];wealth_b=np.r_[1,pb[:-1,-1,s]]
                wa=wealth_a/(wealth_a+wealth_b)
                for key in ["turn","requested","stockshare","gross_fee_addback","overnight"]:
                    z[key]=wa*a[key].to_numpy()+(1-wa)*b[key].to_numpy()
                for key in ["fills","orders","events"]:z[key]=a[key].to_numpy()+b[key].to_numpy()
                z["fee"]=(a.fee.to_numpy()+b.fee.to_numpy())/2
            v=paths[:,:,s]
            ret=v[:,-1]/np.r_[1,v[:-1,-1]]-1
            intra=np.concatenate([v[:,1:25]/v[:,:24]-1,v[:,26:50]/v[:,25:49]-1],axis=1)
            rv=np.sqrt((intra**2).sum(1));down=np.sqrt((np.minimum(intra,0)**2).sum(1))
            after=v[:,-1]/v[:,38]-1
            worst=np.minimum((v[:,12:25]/v[:,:13]-1).min(1),(v[:,37:50]/v[:,25:38]-1).min(1))
            afternoon_rv=np.sqrt((v[:,39:50]/v[:,38:49]-1).__pow__(2).sum(1))
            for series in (rv,down,after,worst,afternoon_rv):series[~risk_valid]=np.nan
            z["panel"]=label;z["ret"]=ret;z["rv"]=rv;z["down"]=down;z["afternoon"]=after
            z["afternoon_rv"]=afternoon_rv;z["worst_hour"]=worst;z["wealth"]=v[:,-1]
            all_daily.append(z)
            for year in ["all","2024","2025"]:
                keep=np.ones(len(days),bool) if year=="all" else days//10000==int(year)
                g=z.loc[keep];r=ret[keep];vr=v[keep]
                st=stress[keep]
                row=dict(panel=label,period=year,scenario=s,**{k:sp[k] for k in GROUP})
                row.update(metrics(r,vr,rv[keep],down[keep],after[keep],worst[keep],g.turn.to_numpy(),
                    g.fee.to_numpy(),g.stockshare.to_numpy(),g.requested.to_numpy(),g.fills.to_numpy(),g.orders.to_numpy(),g.events.to_numpy(),st,g.overnight.to_numpy()))
                row["afternoon_rv"]=np.nanmean(afternoon_rv[keep])
                row["gross_fee_addback_cagr"]=np.prod(1+g.gross_fee_addback.to_numpy())**(252/len(g))-1
                if year=="all":row.update(factor_regression(days,r))
                rows.append(row)
    table=pd.DataFrame(rows);table.to_csv(OUT/"table7_robustness.csv",index=False)
    daily=pd.concat(all_daily,ignore_index=True);daily.to_csv(OUT/"all_daily.csv.gz",index=False)
    daily["month"]=daily.date//100
    monthly=daily.groupby(["panel","scenario","month"]).agg(net=("ret",lambda s:np.prod(1+s)-1),
            cum_turnover_of_nav=("turn","sum"),fees=("fee","sum"),orders=("orders","sum"),fills=("fills","sum"))
    monthly.to_csv(OUT/"monthly_ledger.csv.gz")
    x=table[(table.panel=="combined")&(table.period=="all")]
    primary=x[(x.band==.05)&(x.exposure=="full")&((x.lam=="0.5")|(x.lam=="0")|(x.lam=="stress"))&(~x.model.str.contains("_s"))]
    primary[(primary.env=="T0")&(primary.cost=="10")].to_csv(OUT/"table2_frequency.csv",index=False)
    primary[(primary.frequency=="F1")&(primary.env=="T0")&(primary.cost=="10")].to_csv(OUT/"table3_models.csv",index=False)
    x[(x.method.isin(["markowitz","hybrid"]))&(x.band==.05)&(x.exposure=="full")&(x.cost=="10")&(x.env=="T0")].to_csv(OUT/"table4_markowitz.csv",index=False)
    primary.to_csv(OUT/"table5_costs.csv",index=False)
    primary[primary.cost.isin(["10","real"])].to_csv(OUT/"table6_T1.csv",index=False)
    paired(daily);matched(x,daily);pressure();cases()
    if "covariance" in x.method.unique():
        x[x.method.isin(["covariance","markowitz_slow"])].to_csv(OUT/"state_covariance_allocation.csv",index=False)
        paired(daily,family="covariance")
    if "dynamic_hybrid" in x.method.unique():
        x[x.method.str.startswith("dynamic_")].to_csv(OUT/"dynamic_benchmark.csv",index=False)
        paired(daily,family="dynamic_hybrid")
    return table,daily


def paired(d,family="hybrid"):
    rng=np.random.default_rng(20261207);rows=[]
    all_d=d[(d.panel=="combined")&(d.band==.05)&(d.exposure=="full")&(d.cost.isin(["10","real"]))]
    for (freq,env,cost),g in all_d.groupby(["frequency","env","cost"]):
        pm=g[(g.method==family)&(g.model=="pm")&(g.lam=="0.5")].sort_values("date")
        if not len(pm):continue
        n=len(pm);starts=rng.integers(0,n-9,(3000,int(np.ceil(n/10))))
        ix=(starts[:,:,None]+np.arange(10)).reshape(3000,-1)[:,:n]
        for ref in ["cb","independent","historical","maxent","markowitz"]:
            baseline={"hybrid":"markowitz","covariance":"markowitz_slow","dynamic_hybrid":"dynamic_markowitz"}[family]
            q=g[g.method==baseline] if ref=="markowitz" else g[(g.method==family)&(g.model==ref)&(g.lam=="0.5")]
            q=q.sort_values("date");assert np.array_equal(pm.date,q.date)
            for measure in ["rv","down","afternoon_rv","ret","turn"]:
                delta=(pm[measure].to_numpy()-q[measure].to_numpy()) if measure=="ret" else q[measure].to_numpy()-pm[measure].to_numpy()
                v=np.nanmean(delta[ix],axis=1);lo,hi=np.quantile(v,[.025,.975])
                rows.append([freq,env,cost,ref,measure,int(np.isfinite(delta).sum()),np.nanmean(delta),lo,hi])
            # Risk reduction measured from the joint resampled daily return sequences.
            a=pm.ret.to_numpy();b=q.ret.to_numpy()
            for measure in ["cvar95","vol"]:
                if measure=="vol":
                    func=lambda z:np.std(z,axis=-1,ddof=1)*np.sqrt(252)
                else:
                    k=int(np.ceil(.05*n));func=lambda z: -np.partition(z,k-1,axis=-1)[...,:k].mean(-1)
                v=func(b[ix])-func(a[ix]);lo,hi=np.quantile(v,[.025,.975])
                rows.append([freq,env,cost,ref,measure,n,float(func(b)-func(a)),lo,hi])
    output={"hybrid":"paired_financial.csv","covariance":"state_covariance_financial_paired.csv","dynamic_hybrid":"dynamic_financial_paired.csv"}[family]
    pd.DataFrame(rows,columns=["frequency","env","cost","reference","metric","dates","gain_pm","lo","hi"]).to_csv(OUT/output,index=False)


def matched(x,d):
    rows=[]
    for freq in ["F1","F2"]:
        for env,cost in [("T0","10"),("T1","real")]:
            a=x[(x.frequency==freq)&(x.env==env)&(x.cost==cost)&(x.exposure=="full")&(x.band==.05)]
            pm=a[(a.method=="hybrid")&(a.model=="pm")&(a.lam=="0.5")].iloc[0]
            for ref in ["cb","independent","historical","maxent","markowitz"]:
                q=a[a.method=="markowitz"] if ref=="markowitz" else a[(a.method=="hybrid")&(a.model==ref)&(a.lam=="0.5")]
                r=q.iloc[0]
                pmt=d[(d.panel=="combined")&(d.scenario==pm.scenario)].ret.to_numpy()
                qt=d[(d.panel=="combined")&(d.scenario==r.scenario)].ret.to_numpy()
                for mode,target,den in [("same_vol",min(pm.vol,r.vol),[pm.vol,r.vol]),
                    ("same_mean",min(pmt.mean(),qt.mean()),[pmt.mean(),qt.mean()])]:
                    if min(den)<=0:continue
                    vals=[]
                    for y,v in zip([pmt,qt],den):
                        w=target/v;z=w*y
                        vals.append((w,np.prod(1+z)**(252/len(z))-1,z.std(ddof=1)*np.sqrt(252),-np.sort(z)[:int(np.ceil(len(z)*.05))].mean()))
                    rows.append([freq,env,cost,ref,mode,*vals[0],*vals[1],pm.daily_turn,r.daily_turn])
                # nearest turnover within the predeclared sensitivity grid, descriptive ex-post comparison.
                pool=x[(x.frequency==freq)&(x.env==env)&(x.cost==cost)&(x.exposure=="full")&(x.method=="hybrid")&(x.model==ref)]
                if len(pool):
                    r=pool.loc[(pool.daily_turn-pm.daily_turn).abs().idxmin()]
                    rows.append([freq,env,cost,ref,"nearest_turn",1,pm.cagr,pm.vol,pm.cvar95,1,r.cagr,r.vol,r.cvar95,pm.daily_turn,r.daily_turn])
    pd.DataFrame(rows,columns=["frequency","env","cost","reference","match","pm_scale","pm_cagr","pm_vol","pm_es","ref_scale","ref_cagr","ref_vol","ref_es","pm_turn","ref_turn"]).to_csv(OUT/"table8_matched.csv",index=False)


def pressure():
    rows=[]
    for panel in ["original","replacement"]:
        sc=pd.read_csv(OUT/f"scenarios_{panel}.csv",dtype={"lam":str,"cost":str},keep_default_na=False)
        ledger=pd.read_csv(OUT/f"stock_log_{panel}.csv.gz")
        y=[]
        for year in [2024,2025]:
            with np.load(ROOT/"cache"/f"{panel}_{year}.npz") as z:
                a=pd.DataFrame(z["bits"][z["truth"]],columns=[f"z{i}" for i in range(8)]);a["origin"]=z["origin"];y.append(a)
        truth=pd.concat(y).set_index("origin")
        for (s,o),g in ledger[ledger.origin>0].groupby(["scenario","origin"]):
            if o not in truth.index:continue
            w=(g.post_units*g.adjusted_quote/g.wealth_after).to_numpy().reshape(8,2).sum(1)
            event=truth.loc[o].to_numpy();z=w@event
            rows.append(dict(panel=panel,scenario=s,origin=o,z=z,z2=z*z,half=z>=.5,**{k:sc.iloc[s][k] for k in GROUP}))
    pd.DataFrame(rows).to_csv(OUT/"executed_pressure.csv",index=False)
    people=pd.DataFrame(rows)
    people.groupby(["panel"]+GROUP).agg(n=("origin","size"),z=("z","mean"),z2=("z2","mean"),half=("half","mean")).reset_index().to_csv(OUT/"executed_pressure_summary.csv",index=False)


def cases():
    rows=[];weights=[];networks=[]
    for panel in ["original","replacement"]:
        sc=pd.read_csv(OUT/f"scenarios_{panel}.csv",dtype={"lam":str,"cost":str},keep_default_na=False)
        sc=sc[(sc.frequency=="F1")&(sc.method=="hybrid")&(sc.lam=="0.5")&(sc.band==.05)&(sc.exposure=="full")&(sc.env=="T0")&(sc.cost=="10")&sc.model.isin(["cb","pm"])]
        log=pd.read_csv(OUT/f"stock_log_{panel}.csv.gz")
        with np.load(ROOT/"cache"/f"net_path_{panel}.npz") as z:paths=z["paths"];dates=z["dates"]
        for year in [2024,2025]:
            with np.load(ROOT/"cache"/f"{panel}_{year}.npz") as z:
                origin=z["origin"];bits=z["bits"];truth=bits[z["truth"]];pm=z["pm"].mean(1);cb=z["cb"].mean(1)
            ix=np.flatnonzero(origin%10000==1400);a=matrix(pm,bits);b=matrix(cb,bits)
            # Select exactly one date per panel-year using forecast disagreement only.
            diff=np.linalg.norm(a-b,axis=(1,2));i=ix[np.argmax(diff[ix])];o=origin[i];day=o//10000;di=np.searchsorted(dates,day)
            for u in range(8):
                for v in range(u+1,8):networks.append([panel,year,o,u,v,a[i,u,v],b[i,u,v],truth[i,u]*truth[i,v]])
            for s in sc.itertuples():
                idx=int(s.scenario);v=paths[di,:,idx].astype(float)
                g=log[(log.scenario==idx)&(log.origin==o)]
                assert len(g)==16
                actual=(g.post_units*g.adjusted_quote/g.wealth_after).to_numpy().reshape(8,2).sum(1)
                before=(g.prior_units*g.adjusted_quote/g.wealth_before).to_numpy().reshape(8,2).sum(1)
                target=g.target_stock_weight.to_numpy().reshape(8,2).sum(1)
                y=truth[i];p=pm[i] if s.model=="pm" else cb[i]
                rows.append([panel,year,o,s.model,diff[i],actual@y,(actual@y)**2,v[-1]/v[38]-1,np.sqrt(((v[39:]/v[38:-1]-1)**2).sum()),g.total_fee.iloc[0]])
                for k in range(8):weights.append([panel,year,o,s.model,k,before[k],target[k],actual[k],p@bits[:,k],y[k]])
    pd.DataFrame(rows,columns=["panel","year","origin","model","matrix_gap","z","z2","after_return","after_rv","fee"]).to_csv(OUT/"cases.csv",index=False)
    pd.DataFrame(weights,columns=["panel","year","origin","model","sector","before","target","actual","marginal","realized"]).to_csv(OUT/"case_weights.csv",index=False)
    pd.DataFrame(networks,columns=["panel","year","origin","i","j","pm","cb","realized"]).to_csv(OUT/"case_networks.csv",index=False)


if __name__=="__main__":
    evaluate()
