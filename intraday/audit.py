"""Independent input-path, inventory and leakage/reproduction checks."""
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from market import ROOT,ART,ARCHIVE,market,STOCKS,base_weight
from dynamic_extension import intraday_cov

OUT=ROOT/"results"


def audit():
    results={"base_commit":"6a9a69e","panels":{}}
    for panel in ["original","replacement"]:
        m=market(panel,years=(2022,2023,2024,2025,2026) if panel=="original" else (2022,2023,2024,2025))
        info={"paths":[]}
        for year in [2023,2024,2025,2026]:
            cache=ROOT/"cache"/f"{panel}_{year}.npz"
            if not cache.exists():continue
            if panel=="replacement":source=ARCHIVE/"transfer_data/panels"/f"{year}.npz"
            elif year==2023:source=ART/"r125_temporal_sector_head/data_2019.npz"
            elif year==2024:source=ART/"r125_temporal_sector_head/data_2024.npz"
            elif year==2025:source=ARCHIVE.parent/"holdout2025/data_2025.npz"
            else:source=ART/"r132_early2026_path_data/data_2026.npz"
            with np.load(cache) as z:t=z["origin"]
            with np.load(source) as z:
                ix=np.searchsorted(z["timecode"],t);assert np.array_equal(z["timecode"][ix],t)
                a=z["y_future"][ix]
                if "stock_codes" in z:assert z["stock_codes"].tolist()==STOCKS[panel]
            b=[]
            for o in t:
                di=np.searchsorted(m["dates"],o//10000);ci=np.searchsorted(m["clock"],o%10000)
                assert ci+12<48 and ((ci<24)==(ci+12<24))
                v=m["raw"][di,ci:ci+13,:,1]
                b.append(np.log(v[1:]/v[:-1]))
            err=float(np.max(abs(a-np.array(b))))
            assert err<1e-7
            info["paths"].append(dict(year=year,n=len(t),max_raw_log_return_error=err))
        target=pd.concat([pd.read_csv(OUT/f"targets_{panel}.csv.gz"),pd.read_csv(OUT/f"targets_cov_{panel}.csv.gz")])
        w=target[[f"w{i}" for i in range(8)]].to_numpy()
        days=target.origin.to_numpy()//10000
        b=np.stack([base_weight(c) for c in m["cov"][np.searchsorted(m["dates"],days)]])
        info["target_sum_error"]=float(abs(w.sum(1)-1).max())
        info["target_bound_excess"]=float(np.maximum(0,abs(w-b).max(1)-target.band.to_numpy()).max())
        assert info["target_sum_error"]<1e-7 and info["target_bound_excess"]<1e-7
        dyn=pd.read_csv(OUT/f"targets_dynamic_{panel}.csv.gz")
        dyn_b={}
        for o in dyn.origin.unique():
            di=np.searchsorted(m["dates"],o//10000);ci=np.searchsorted(m["clock"],o%10000)
            dyn_b[o]=base_weight(intraday_cov(m,di,ci))
        wd=dyn[[f"w{i}" for i in range(8)]].to_numpy();bd=np.stack([dyn_b[o] for o in dyn.origin])
        info["dynamic_bound_excess"]=float(np.maximum(0,abs(wd-bd).max(1)-dyn.band).max())
        assert info["dynamic_bound_excess"]<1e-7
        ledger=pd.read_csv(OUT/f"stock_log_{panel}.csv.gz")
        sc=pd.read_csv(OUT/f"scenarios_{panel}.csv",keep_default_na=False)
        ledger=ledger.merge(sc[["scenario","env"]],on="scenario")
        tt=ledger[ledger.env=="T1"]
        info["stock_log_rows"]=int(len(ledger))
        info["max_t1_sell_excess"]=float(np.maximum(0,tt.sell_units-tt.prior_sellable).max())
        info["min_cash"]=float(ledger.cash_after.min())
        info["max_share_identity_error"]=float(abs(ledger.prior_units-ledger.sell_units+ledger.buy_units-ledger.post_units).max())
        errors=[];cash_errors=[]
        for _,g in ledger.groupby(["scenario","date","execution_clock"]):
            if len(g)!=16:raise ValueError("incomplete stock log")
            assert g.cash_before.nunique()==g.cash_after.nunique()==g.total_fee.nunique()==1
            a=g.iloc[0]
            cash_error=a.cash_before+g.sell_units.dot(g.adjusted_quote)-g.buy_units.dot(g.adjusted_quote)-a.total_fee-a.cash_after
            wealth_error=a.cash_after+g.post_units.dot(g.adjusted_quote)-a.wealth_after
            cash_errors.append(abs(cash_error));errors.append(abs(wealth_error))
        info["cash_identity_max_error"]=float(max(cash_errors))
        info["wealth_identity_max_error"]=float(max(errors))
        t=tt.sort_values(["scenario","stock","date","execution_clock"])
        grouped=t.groupby(["scenario","stock"])
        prior_day=grouped.date.shift();prior_post=grouped.post_sellable.shift()
        expected=np.where(t.date==prior_day,prior_post,t.prior_units)
        info["t1_refresh_max_error"]=float(abs(t.prior_sellable-expected).max())
        assert all(info[x]<1e-8 for x in ["max_t1_sell_excess","max_share_identity_error","cash_identity_max_error","wealth_identity_max_error","t1_refresh_max_error"])
        assert info["min_cash"]>=-1e-8
        di=(m["dates"]//10000>=2024)&(m["dates"]//10000<=2025)
        info["missing_minute_close_cells_2024_25"]=int(np.isnan(m["price"][di]).sum())
        info["minute_close_cells_2024_25"]=int(m["price"][di].size)
        info["nonpositive_volume_or_missing_cells"]=int((~(m["raw"][di,:,:,4]>0)).sum())
        results["panels"][panel]=info
    results["matching"]=pd.read_csv(OUT/"matching.csv").to_dict("records")
    results["evaluation_note"]="2024-25 previously used; 2026 previous original-panel provider-transfer study, only one-hour analysis. Archived complete-case origins may depend on retrospective data availability; strategies skip missing archives, do not drop entire days."
    # Read prior course numbers and check executed quote coverage using the same formation months.
    base=ROOT.parent.parent/"ashare-joint-stress"
    a=pd.read_csv(base/"results/ai_summary.csv").query("panel=='composite' and budget=='full' and method=='A'").iloc[0]
    b=pd.read_csv(base/"results/bridge_allocation.csv").query("panel=='composite'")
    rows=[["inverse",a.cagr,a.vol,a.sharpe,a.mdd]]+[[r.model,r.cagr,r.vol,r.sharpe,r.mdd] for r in b.itertuples()]
    pd.DataFrame(rows,columns=["strategy","cagr","vol","sharpe","mdd"]).to_csv(OUT/"prior_monthly_reference.csv",index=False)
    quotes=pd.read_csv(base/"data/month_ends.csv.gz")
    quotes["month"]=quotes.date//100
    misses=0;total=0
    for mo,g in quotes[quotes.month.between(202401,202511)].groupby("month"):
        for stock in sum(STOCKS.values(),[]):
            s=stock[2:]+"."+stock[:2].upper()
            total+=1;misses+=int(not ((g.code==s)&(g.date==g.date.max())).any())
    results["old_monthly_formation_quote_check"]={"stock_months":total,"missing_last_market_day":misses,
                "old_inverse_equity":float(a.equity)}
    (OUT/"leakage_audit.json").write_text(json.dumps(results,indent=2),encoding="utf8")
    print(json.dumps(results["panels"],indent=2),flush=True)


if __name__=="__main__":audit()
