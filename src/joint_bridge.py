"""Portfolio-level evaluation using the joint probabilities from frozen checkpoint replay."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize

from portfolios import D, R, ORIGINAL, REPLACEMENT
from execution import settle


def optimize(matrix, baseline):
    solution = minimize(lambda w: w @ matrix @ w, baseline,
                        jac=lambda w: 2 * matrix @ w,
                        bounds=list(zip(np.maximum(0, baseline-.05), np.minimum(1, baseline+.05))),
                        constraints={"type":"eq","fun":lambda w: w.sum()-1},
                        method="SLSQP", options={"ftol":1e-12,"maxiter":100})
    assert solution.success
    return solution.x


def run():
    quotes = pd.read_csv(D/"month_ends.csv.gz")
    quotes["month"] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq="M")
    prices = quotes.pivot(index="month", columns="code", values="adjusted_close")
    observed = quotes.pivot(index="month", columns="code", values="date")
    returns = prices.pct_change(fill_method=None)
    factors = pd.read_csv(D/"factors.csv", index_col=0)
    predictions, differences, positions, actual, realized = [], [], [], [], []
    previous = {}
    all_targets = {}
    for panel, codes in {"original":ORIGINAL,"replacement":REPLACEMENT}.items():
        with np.load(D/f"joint_laws_{panel}.npz") as z:
            bits, dates, truth = z["bits"], z["dates"], z["truth"]
            laws = {key:z[key] for key in ("historical","cb","pm")}
        marginal = laws["pm"] @ bits
        laws["independent"] = np.prod(np.where(bits[None,:,:] == 1,
                                              marginal[:,None,:],1-marginal[:,None,:]),axis=2)
        assert all(np.allclose(law.sum(1),1,atol=2e-5) for law in laws.values())
        counts = bits.sum(1)
        q = np.eye(9)[counts.astype(int)]
        assert np.allclose(laws["pm"] @ q,laws["cb"] @ q,atol=2e-6)
        months = pd.PeriodIndex(pd.Series(dates).astype(str).str[:6],freq="M")
        baskets = pd.DataFrame({i:returns[codes[2*i:2*i+2]].mean(axis=1,skipna=False) for i in range(8)})
        vol = baskets.rolling(12,min_periods=12).std().shift(1)
        i,j = np.triu_indices(8,1)
        pair_bits = bits[:,i]*bits[:,j]
        old_weights = pd.read_csv(R/"ai_weights.csv")
        old_weights = old_weights.query("panel == @panel and budget == 'full'")
        differences.append(dict(panel=panel,mean_abs_marginal_gap=np.mean(abs((laws["pm"]-laws["cb"])@bits)),
                                max_count_gap=np.max(abs((laws["pm"]-laws["cb"])@q))))
        for month in months.unique():
            take = np.flatnonzero(months == month)
            v = 1/vol.loc[month].to_numpy()
            baseline = v/v.sum()
            for name, law in laws.items():
                p = law[take]
                y = bits[truth[take]]
                pair_error = ((p@pair_bits - y[:,i]*y[:,j])**2).mean(axis=1)
                for group,w in (("equal",np.repeat(.125,8)),("inverse_vol",baseline)):
                    mass = bits@w
                    event = mass >= .5-1e-10
                    observed_mass = y@w
                    second = p@(mass**2)
                    alarm = p@event
                    for k, day in enumerate(dates[take]):
                        predictions.append([panel,day,name,group,pair_error[k],second[k],observed_mass[k]**2,alarm[k],float(observed_mass[k]>=.5-1e-10)])
                if month >= pd.Period("2025-12"):
                    continue
                matrix = bits.T @ (bits*p.mean(0)[:,None])
                w = optimize(matrix,baseline)
                targets = pd.Series(np.repeat(w/2,2),index=codes)
                targets = targets.where(observed.loc[month,codes]==observed.loc[month].max(),0)
                all_targets[month,panel,name] = targets
                for sector,weight in enumerate(w):
                    positions.append([str(month),panel,name,sector,weight])
                future = bits[truth[months == month+1]] @ targets.to_numpy().reshape(8,2).sum(1)
                for x in future:
                    realized.append([panel,str(month+1),name,x*x,float(x>=.5-1e-10)])
            if month < pd.Period("2025-12"):
                for method in ["A","B","C","D"]:
                    weights = old_weights[(old_weights.formation==str(month)) & (old_weights.method==method)]
                    w = weights.sort_values("sector").weight.to_numpy()
                    assert len(w)==8
                    future = bits[truth[months == month+1]] @ w
                    for x in future:
                        realized.append([panel,str(month+1),method,x*x,float(x>=.5-1e-10)])
    for month in pd.period_range("2024-01","2025-11",freq="M"):
        hold = month+1
        rf = factors.at[str(hold),"rf"]
        for name in laws:
            for panel in ("original","replacement","composite"):
                target = all_targets[month,panel,name] if panel!="composite" else pd.concat(
                    [all_targets[month,p,name]*.5 for p in ("original","replacement")])
                r = returns.loc[hold,target.index].fillna(rf)
                gross = target.dot(r)+(1-target.sum())*rf
                key = (panel,name)
                trade,net = settle(target,previous.get(key,pd.Series(dtype=float)),gross,10)
                previous[key] = target*(1+r)/(1+gross)
                actual.append([str(hold),panel,name,gross,trade,net])
    p = pd.DataFrame(predictions,columns=["panel","date","model","weights","pair_brier","second","second_observed","alarm","event"])
    p["second_mse"] = (p.second-p.second_observed)**2
    p["alarm_brier"] = (p.alarm-p.event)**2
    p.to_csv(R/"bridge_daily.csv",index=False)
    p.groupby(["model","weights"]).agg(n=("date","size"),pair_brier=("pair_brier","mean"),
        second_mse=("second_mse","mean"),alarm_brier=("alarm_brier","mean"),alarm=("alarm","mean"),event=("event","mean")).to_csv(R/"bridge_scores.csv")
    # Resample common dates in ten-session moving blocks, keeping both panels together.
    rng = np.random.default_rng(20261204)
    contrasts = []
    for weights, group in p.groupby("weights"):
        for metric in ["pair_brier","second_mse","alarm_brier"]:
            daily = group.groupby(["date","model"])[metric].mean().unstack()
            n = len(daily)
            starts = rng.integers(0,n-9,size=(3000,int(np.ceil(n/10))))
            draws = (starts[:,:,None]+np.arange(10)).reshape(3000,-1)[:,:n]
            for other in ["historical","independent","cb"]:
                delta = (daily[other]-daily["pm"]).to_numpy()
                lo,hi = np.quantile(delta[draws].mean(axis=1),[.025,.975])
                contrasts.append([weights,metric,other,n,delta.mean(),lo,hi])
    pd.DataFrame(contrasts,columns=["weights","metric","comparison","dates","improvement","lo","hi"]).to_csv(R/"bridge_paired.csv",index=False)
    intervals = [0,.025,.05,.10,.20,.40,1.0]
    p["bin"] = pd.cut(p.alarm,intervals,include_lowest=True,labels=False)
    p.groupby(["model","weights","bin"]).agg(n=("event","size"),mean_probability=("alarm","mean"),
        event_rate=("event","mean")).to_csv(R/"bridge_calibration.csv")
    pd.DataFrame(differences).to_csv(R/"bridge_matching.csv",index=False)
    a = pd.DataFrame(actual,columns=["month","panel","model","gross","turnover","net"])
    a.to_csv(R/"bridge_returns.csv",index=False)
    pd.DataFrame(positions,columns=["formation","panel","model","sector","weight"]).to_csv(R/"bridge_weights.csv",index=False)
    exposure = pd.DataFrame(realized,columns=["panel","month","model","realized_second","realized_half"])
    exposure.groupby("model").agg(n=("month","size"),realized_second=("realized_second","mean"),
        realized_half=("realized_half","mean")).to_csv(R/"bridge_realized.csv")
    metrics = []
    for (panel,model),g in a.groupby(["panel","model"]):
        y = g.net.to_numpy()
        nav = np.r_[1.,(1+y).cumprod()]
        excess = y-factors.loc[g.month,"rf"].to_numpy()
        metrics.append([panel,model,len(y),nav[-1]**(12/len(y))-1,y.std(ddof=1)*np.sqrt(12),
                        excess.mean()/excess.std(ddof=1)*np.sqrt(12),(nav/np.maximum.accumulate(nav)-1).min(),g.turnover.mean()])
    pd.DataFrame(metrics,columns=["panel","model","n","cagr","vol","sharpe","mdd","turnover"]).to_csv(R/"bridge_allocation.csv",index=False)


if __name__ == "__main__":
    run()
