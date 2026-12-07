"""Self-financing five-minute NAV, stock-level T+1 inventory and proxy execution."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from market import ROOT,market,base_weight,STOCKS

OUT=ROOT/"results"
KEYS=["frequency","method","model","lam","band","exposure"]


def scenario_grid(t):
    spec=t[KEYS].drop_duplicates().reset_index(drop=True)
    rows=[]
    for i,row in spec.iterrows():
        for env in ["T0","T1"]:
            for cost in ["0","5","10","20","real"]:
                rows.append(dict(row,env=env,cost=cost,target_id=i))
    return spec,pd.DataFrame(rows)


def run(panel,m,t):
    spec,scenarios=scenario_grid(t);n=len(scenarios)
    target_id=scenarios.target_id.to_numpy()
    asof=m["dates"]//10000>=2024;dates=m["dates"][asof];assert dates[-1]//10000==2025
    positions={int(o):g for o,g in t.merge(spec.reset_index(names="target_id"),on=KEYS).groupby("origin")}
    # Initial common investment at the first available 09:35 mark.
    nday=len(dates);paths=np.empty((nday,50,n));costs=np.zeros((nday,n));turn=np.zeros_like(costs);requested=np.zeros_like(costs)
    fills=np.zeros_like(costs);orders=np.zeros_like(costs);events=np.zeros_like(costs)
    stockshare=np.zeros_like(costs);gross_edge=np.zeros_like(costs);overnight=np.zeros_like(costs)
    shares=np.zeros((n,16));sellable=np.zeros_like(shares);cash=np.ones(n)
    mark=np.ones(16);last_nav=np.ones(n);log=[]
    is_t1=scenarios.env.to_numpy()=="T1"
    rates=np.array([float(c)/1e4 if c!="real" else .00051 for c in scenarios.cost])
    sell_rates=rates+np.where(scenarios.cost.to_numpy()=="real",.0005,0)
    primary=(scenarios.cost.to_numpy()=="10") & (scenarios.exposure.to_numpy()=="full") & (scenarios.band.to_numpy()==.05) & (scenarios.lam.astype(str).to_numpy()=="0.5") & np.isin(scenarios.model,["pm","cb"])
    ledger_idx=np.flatnonzero(primary)
    day_idx=np.flatnonzero(asof)
    for k,di in enumerate(day_idx):
        date=int(m["dates"][di]);sellable=shares.copy();start_nav=last_nav.copy();ix=0
        prior=mark.copy()
        for ci,clock in enumerate(m["clock"]):
            if ci in (0,24):
                rawopen=m["raw"][di,ci,:,0];rawclose=m["raw"][di,ci,:,1]
                openmark=rawopen/rawclose*m["price"][di,ci]
                mark=np.where(np.isfinite(openmark),openmark,mark)
                paths[k,ix]=cash+shares@mark;ix+=1
                if ci==0:overnight[k]=paths[k,0]/start_nav-1
            close=m["price"][di,ci]
            if ci==47:
                # The actual daily close can value holdings on a day with missing intraday quotes.
                close=np.where(np.isfinite(close),close,m["daily_adjusted_close"][di])
            mark=np.where(np.isfinite(close),close,mark)
            nav=cash+shares@mark
            origin=date*10000+int(m["clock"][ci-1]) if ci>0 else -1
            group=positions.get(origin)
            if k==0 and ci==0:
                selected=np.arange(n);w0=base_weight(m["cov"][di])
                target=np.tile(np.repeat(w0/2,2),(n,1))
            elif group is not None and ci not in (0,24):
                g=group.set_index("target_id");valid=np.isin(target_id,g.index)
                selected=np.flatnonzero(valid)
                targets=g.loc[target_id[selected]]
                target=np.repeat(targets[[f"w{i}" for i in range(8)]].to_numpy()/2,2,axis=1)*targets.share.to_numpy()[:,None]
            else:selected=np.array([],dtype=int)
            if len(selected):
                pos=shares[selected];available=sellable[selected];money=cash[selected];v=nav[selected]
                before_pos=pos.copy();before_sellable=available.copy();before_cash=money.copy()
                intended=target*v[:,None]/mark-pos
                demand_sell=np.maximum(-intended,0)
                sell=np.minimum(demand_sell,np.where(is_t1[selected,None],available,pos))
                sell*=m["sell"][di,ci]
                revenue=sell@mark;fee_sell=revenue*sell_rates[selected];money+=revenue-fee_sell
                pos-=sell;available=np.maximum(available-sell,0)
                want=np.maximum(intended,0)*m["buy"][di,ci]
                due=(want@mark)*(1+rates[selected]);ratio=np.minimum(1,money/np.maximum(due,1e-30)).clip(0)
                buy=want*ratio[:,None]
                expense=buy@mark;fee_buy=expense*rates[selected];money-=expense+fee_buy
                pos+=buy;available=np.where(is_t1[selected,None],available,pos)
                assert np.min(money)>-1e-10 and np.min(pos)>-1e-10 and np.max(available-pos)<1e-10
                assert np.max(np.where(is_t1[selected,None],sell-before_sellable,0))<1e-10
                post=money+pos@mark;fee=fee_sell+fee_buy
                assert np.max(abs(post-(v-fee)))<1e-10
                turnover=(revenue+expense)/v
                turn[k,selected]+=turnover;costs[k,selected]+=fee;requested[k,selected]+=abs(intended)@mark/v
                fills[k,selected]+=((buy+sell)>1e-12).sum(1);orders[k,selected]+=(abs(intended)>1e-12).sum(1)
                events[k,selected]+=1
                shares[selected]=pos;sellable[selected]=available;cash[selected]=money
                nav[selected]=post
                if np.intersect1d(selected,ledger_idx).size:
                    for j in np.flatnonzero(np.isin(selected,ledger_idx)):
                        s=selected[j]
                        for stock,code in enumerate(STOCKS[panel]):
                            log.append((date,int(clock),origin,int(s),code,mark[stock],before_pos[j,stock],before_sellable[j,stock],
                                        intended[j,stock],sell[j,stock],buy[j,stock],pos[j,stock],available[j,stock],
                                        before_cash[j],money[j],fee[j],target[j,stock],v[j],post[j]))
            paths[k,ix]=nav;ix+=1
        assert ix==50
        last_nav=paths[k,-1].copy()
        stockshare[k]=(shares@mark)/last_nav
    # Open -> 24 bar closes per session, with lunch/overnight returns excluded from RV.
    daily_close=paths[:,-1];prev=np.concatenate([np.ones((1,n)),daily_close[:-1]])
    dayret=daily_close/prev-1
    intra=np.concatenate([paths[:,1:25]/paths[:,:24]-1,paths[:,26:50]/paths[:,25:49]-1],axis=1)
    rv=np.sqrt((intra**2).sum(1));down=np.sqrt((np.minimum(intra,0)**2).sum(1))
    # Fixed 14:05 execution-window holding return and all valid rolling hours.
    after=paths[:,-1]/paths[:,38]-1
    worst=np.minimum((paths[:,12:25]/paths[:,:13]-1).min(1),(paths[:,37:50]/paths[:,25:38]-1).min(1))
    actual_gross=(daily_close+costs)/prev-1  # fee-addback diagnostic at day's end, not frictionless counterfactual
    metrics={"ret":dayret,"rv":rv,"down":down,"afternoon":after,"worst_hour":worst,
             "turn":turn,"requested":requested,"fee":costs,"stockshare":stockshare,"fills":fills,
             "orders":orders,"events":events,"gross_fee_addback":actual_gross,"overnight":overnight}
    # Realized stress measures use actual stock weights right after the order, computed from event log separately.
    records=[]
    for s,row in scenarios.iterrows():
        z=pd.DataFrame({"date":dates,"scenario":s,**{name:v[:,s] for name,v in metrics.items()}})
        records.append(z)
    daily=pd.concat(records,ignore_index=True).merge(scenarios.reset_index(names="scenario"),on="scenario")
    daily.insert(0,"panel",panel)
    daily.to_csv(OUT/f"daily_{panel}.csv.gz",index=False)
    np.savez_compressed(ROOT/"cache"/f"net_path_{panel}.npz",dates=dates,paths=paths.astype("float32"))
    scenarios.to_csv(OUT/f"scenarios_{panel}.csv",index_label="scenario")
    cols=["date","execution_clock","origin","scenario","stock","adjusted_quote","prior_units","prior_sellable","requested_delta",
          "sell_units","buy_units","post_units","post_sellable","cash_before","cash_after","total_fee","target_stock_weight","wealth_before","wealth_after"]
    pd.DataFrame(log,columns=cols).to_csv(OUT/f"stock_log_{panel}.csv.gz",index=False)
    return daily


if __name__=="__main__":
    import argparse
    from strategy import targets
    p=argparse.ArgumentParser();p.add_argument("--reuse-targets",action="store_true");p.add_argument("--covariance",action="store_true");p.add_argument("--dynamic",action="store_true");a=p.parse_args()
    for panel in ["original","replacement"]:
        m=market(panel)
        t=pd.read_csv(OUT/f"targets_{panel}.csv.gz",dtype={"lam":str},keep_default_na=False) if a.reuse_targets else targets(panel,m)
        if a.covariance:
            t=pd.concat([t,pd.read_csv(OUT/f"targets_cov_{panel}.csv.gz",dtype={"lam":str},keep_default_na=False)],ignore_index=True)
        if a.dynamic:
            t=pd.concat([t,pd.read_csv(OUT/f"targets_dynamic_{panel}.csv.gz",dtype={"lam":str},keep_default_na=False)],ignore_index=True)
        run(panel,m,t);print("ledger",panel,flush=True)
