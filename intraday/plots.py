"""Core exhibits from audited tables, with identical comparison samples."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from market import ROOT,SECTORS

OUT=ROOT/"results";FIG=ROOT/"figures";FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family":"Microsoft YaHei","axes.spines.top":False,"axes.spines.right":False,
                     "font.size":10,"axes.unicode_minus":False,"axes.labelcolor":"#183747"})
COLORS=["#007A71","#BD7D24","#536780","#AB463D","#8F6C9E","#495F57"]
LABEL={"pm":"PairMask","cb":"CB","independent":"独立边际","historical":"历史联合","maxent":"最大熵","none":"传统基准"}
ZSECTORS=["石油","钢铁","机械","家电","白酒","医药","通信","电力"]


def save(fig,name):
    fig.savefig(FIG/(name+".png"),dpi=170,facecolor="white",bbox_inches="tight",pad_inches=.12)
    plt.close(fig)


def run():
    table=pd.read_csv(OUT/"table7_robustness.csv",dtype={"cost":str,"lam":str})
    main=table[(table.panel=="combined")&(table.period=="all")]
    q=main[(main.frequency=="F1")&(main.cost=="real")&(main.env=="T1")&(main.band==.05)&(main.exposure=="full")]
    spec=[("inverse","none","0","逆波动"),("markowitz","none","0","Markowitz"),
          ("hybrid","cb","0.5","CB 混合"),("hybrid","pm","0.5","PairMask 混合"),
          ("covariance","pm","0.5","PairMask 条件协方差"),("dynamic_markowitz","none","0","动态 Markowitz")]
    picks=[(int(q[(q.method==a)&(q.model==b)&(q.lam==c)].scenario.iloc[0]),name) for a,b,c,name in spec]
    pick2=q=main[(main.frequency=="F2")&(main.cost=="real")&(main.env=="T1")&(main.band==.05)&(main.exposure=="full")]
    picked2=[(int(pick2[(pick2.method==a)&(pick2.model==b)&(pick2.lam==c)].scenario.iloc[0]),name) for a,b,c,name in spec]
    ids={s for s,_ in picks+picked2}
    frames=[]
    for chunk in pd.read_csv(OUT/"all_daily.csv.gz",usecols=["panel","scenario","date","ret","rv","down","wealth"],chunksize=250000):
        frames.append(chunk[(chunk.panel=="combined")&chunk.scenario.isin(ids)])
    daily=pd.concat(frames);daily["day"]=pd.to_datetime(daily.date.astype(str))
    fig,ax=plt.subplots(2,1,figsize=(10,6.2),sharex=True,layout="constrained")
    for (s,label),color in zip(picks,COLORS):
        d=daily[daily.scenario==s].sort_values("date");nav=d.wealth;draw=nav/nav.cummax().clip(lower=1)-1
        ax[0].plot(d.day,nav,label=label,color=color,lw=1.5)
        ax[1].plot(d.day,100*draw,color=color,lw=1.3)
    ax[0].legend(ncols=3,fontsize=9);ax[0].set_ylabel("累计净值");ax[1].set_ylabel("日终回撤（%）")
    ax[0].set_title("F1 每日14:00预测 / 14:05成交 · T+1 及样本期费率",loc="left",weight="bold")
    save(fig,"01_wealth_drawdown")

    fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True,layout="constrained")
    s=[s for s,name in picked2 if name=="PairMask 混合"][0]
    raw=daily[daily.scenario==s].sort_values("date")
    axs[0].plot(raw.day,100*raw.rv,color="#ABB8B9",lw=.55,alpha=.55,label="PM 实际每日RV")
    axs[1].plot(raw.day,100*raw.down,color="#ABB8B9",lw=.55,alpha=.55)
    for (s,name),color in zip(picked2,COLORS):
        d=daily[daily.scenario==s].sort_values("date")
        axs[0].plot(d.day,100*d.rv.rolling(20,min_periods=15).mean(),label=name,color=color,lw=1.45)
        axs[1].plot(d.day,100*d.down.rolling(20,min_periods=15).mean(),color=color,lw=1.45)
    axs[0].legend(ncols=3,fontsize=9);axs[0].set_ylabel("20日平均 RV（%）")
    axs[1].set_ylabel("20日平均下行 RV（%）");axs[0].set_title("F2 近小时级真实风险（缺失日不作五分钟估计）",loc="left",weight="bold")
    save(fig,"02_realized_risk")

    fig,axs=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    q=main.set_index("scenario").loc[[s for s,_ in picks]]
    names=[n for _,n in picks]
    for ax,col,title in zip(axs,["down","cvar95"],["平均日内下行 RV","日收益最差5%平均损失 ES"]):
        ax.barh(names,100*q[col],color=COLORS);ax.invert_yaxis();ax.set_xlabel("%");ax.set_title(title,weight="bold")
    save(fig,"03_downside_es")

    sc=pd.read_csv(OUT/"scenarios_original.csv",dtype={"cost":str,"lam":str})
    s=int(sc.query("method=='hybrid' and frequency=='F2' and model=='pm' and lam=='0.5' and env=='T1' and cost=='10' and exposure=='full' and band==0.05").scenario.iloc[0])
    log=pd.read_csv(OUT/"stock_log_original.csv.gz")
    g=log[(log.scenario==s)&(log.origin>0)].copy()
    g["value_weight"]=g.post_units*g.adjusted_quote/g.wealth_after
    g["sector"]=g.groupby("origin").cumcount()//2
    h=g.pivot_table(index="sector",columns="origin",values="value_weight",aggfunc="sum").iloc[:,-80:]
    fig,ax=plt.subplots(figsize=(11,4),layout="constrained")
    im=ax.imshow(100*h,aspect="auto",cmap="viridis");ax.set_yticks(range(8),ZSECTORS)
    tick=np.arange(0,h.shape[1],10);ax.set_xticks(tick,[str(h.columns[i])[4:8]+" "+str(h.columns[i])[-4:] for i in tick],rotation=45,ha="right")
    fig.colorbar(im,ax=ax,label="实际持仓权重（%）");ax.set_title("F2 PairMask：T+1成交后的行业权重（最后80个决策）",loc="left",weight="bold")
    save(fig,"04_actual_weight_heatmap")

    case=pd.read_csv(OUT/"case_weights.csv");one=case[(case.panel=="original")&(case.year==2024)]
    origin=int(one.origin.iloc[0]);fig,axs=plt.subplots(2,1,figsize=(10,6.2),sharex=True,layout="constrained")
    for ax,model in zip(axs,["cb","pm"]):
        g=one[one.model==model].sort_values("sector")
        x=np.arange(8);ax.bar(x-.23,100*g.before,.23,label="调仓前",color="#98A9AA")
        ax.bar(x,100*g.target,.23,label="目标",color="#D8B36C");ax.bar(x+.23,100*g.actual,.23,label="成交后",color=COLORS[0])
        for k,r in enumerate(g.realized):
            if r:ax.text(k,100*max(g.before.iloc[k],g.target.iloc[k],g.actual.iloc[k])+1,"承压",ha="center",color="#AB463D",fontsize=8)
        ax.set_ylabel("权重（%）");ax.set_title(LABEL[model],loc="left",weight="bold")
    axs[0].legend(ncols=3);axs[-1].set_xticks(range(8),ZSECTORS);fig.suptitle(f"真实案例 {origin} · 按预测差异选日，非事后收益",weight="bold")
    save(fig,"05_case_allocation")

    fig,axs=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    t=main[(main.method=="hybrid")&(main.model=="pm")&(main.lam=="0.5")&(main.band==.05)&(main.exposure=="full")&main.cost.isin(["0","5","10","20"])]
    for ax,env in zip(axs,["T0","T1"]):
        for k,color in zip(["F0","F1","F2"],COLORS):
            g=t[(t.env==env)&(t.frequency==k)].copy();g["numcost"]=g.cost.astype(int);g=g.sort_values("numcost")
            ax.plot(g.numcost,100*g.cagr,marker="o",label=k,color=color)
        ax.axhline(0,color="#A0A0A0",lw=.6);ax.set(xlabel="每边交易成本（bp）",ylabel="净年化收益（%）",title=env)
        ax.legend()
    fig.suptitle("调仓频率与成本的权衡 · PairMask 混合配置",weight="bold");save(fig,"06_frequency_cost")

    fig,axs=plt.subplots(1,3,figsize=(12.5,4.15),layout="constrained")
    g=main[(main.env=="T1")&(main.cost=="real")&(main.frequency=="F1")&(main.exposure=="full")&main.method.isin(["hybrid","markowitz","inverse","covariance","dynamic_markowitz","dynamic_hybrid"])]
    g=g[~g.model.str.contains("_s")]
    for ax,risk,title in zip(axs,["vol","mdd","cvar95"],["年化波动率","最大回撤绝对值","日收益 ES95%"]):
        for model,color in zip(["none","historical","independent","cb","pm","maxent"],COLORS):
            a=g[g.model==model];x=100*abs(a[risk]);y=100*a.cagr
            ax.scatter(x,y,s=30,alpha=.8,label=LABEL[model],color=color,marker="D" if model=="pm" else "o")
        ax.set(xlabel=title+"（%）",ylabel="净年化收益（%）");ax.grid(alpha=.15)
    axs[0].legend(fontsize=8);fig.suptitle("预先设定参数网格的实际风险—收益点（非事后最优前沿）",weight="bold")
    save(fig,"07_risk_return_frontier")

    nets=pd.read_csv(OUT/"case_networks.csv");a=nets[(nets.panel=="original")&(nets.year==2024)].copy()
    a["delta"]=a.pm-a.cb;a=a.iloc[np.argsort(-abs(a.delta.to_numpy()))[:6]]
    fig,ax=plt.subplots(figsize=(7,5.2),layout="constrained")
    theta=np.arange(8)*2*np.pi/8+np.pi/2;x=np.cos(theta);y=np.sin(theta)
    for row in a.itertuples():
        i,j=int(row.i),int(row.j);color="#007A71" if row.delta>0 else "#AB463D"
        ax.plot(x[[i,j]],y[[i,j]],color=color,lw=1+6*abs(row.delta)/max(abs(a.delta)),alpha=.75,ls="-" if row.delta>0 else "--")
        ax.text(.51*(x[i]+x[j]),.51*(y[i]+y[j]),f"{100*row.delta:+.2f}pp",color=color,fontsize=9,ha="center",bbox={"fc":"white","ec":"none","alpha":.8})
    ax.scatter(x,y,s=600,color="#DBECE8",edgecolor="#007A71",zorder=3)
    for k,n in enumerate(ZSECTORS):ax.text(x[k],y[k],n,ha="center",va="center",zorder=4)
    ax.set(xlim=(-1.3,1.3),ylim=(-1.25,1.25),aspect="equal");ax.axis("off")
    ax.set_title(f"{int(a.origin.iloc[0])} · PairMask − CB 联合概率差最大的6条边",weight="bold")
    save(fig,"08_case_network_difference")

    f=pd.read_csv(OUT/"state_covariance_forecast.csv.gz")
    f=f[(f.year.isin([2024,2025]))&f.model.isin(["cb","pm"])]
    fig,axs=plt.subplots(1,2,figsize=(9.5,4.6),sharex=True,sharey=True,layout="constrained")
    for ax,model,color in zip(axs,["cb","pm"],[COLORS[1],COLORS[0]]):
        a=f[f.model==model]
        ax.scatter(100*a.forecast_rv,100*a.actual_rv,s=5,alpha=.18,color=color,rasterized=True)
        top=max(100*f.actual_rv.max(),100*f.forecast_rv.max());ax.plot([0,top],[0,top],ls="--",color="#888888",lw=1)
        ax.set(xlabel="条件协方差预测 RV（%）",ylabel="真实未来一小时 RV（%）",title=LABEL[model])
    fig.suptitle("同一事前逆波动权重 · 2024–25 每个预测起点",weight="bold")
    save(fig,"09_forecast_actual")

    fig,axs=plt.subplots(1,2,figsize=(9,4),layout="constrained")
    q=main[(main.frequency=="F1")&(main.env=="T1")&(main.cost=="real")&(main.band==.05)&(main.exposure=="full")]
    base=q[q.method=="markowitz"]
    for name,color in [("cb",COLORS[1]),("pm",COLORS[0])]:
        p=q[(q.method=="hybrid")&(q.model==name)].copy()
        p=pd.concat([base,p]);p["lambda"]=p.lam.astype(float);p=p.sort_values("lambda")
        axs[0].plot(p["lambda"],100*p.cagr,marker="o",color=color,label=LABEL[name])
        axs[1].plot(p["lambda"],100*p.daily_turn,marker="o",color=color,label=LABEL[name])
    axs[0].set(xlabel="压力项 λ",ylabel="净年化收益（%）");axs[1].set(xlabel="压力项 λ",ylabel="日均成交金额 / 净值（%）")
    axs[0].legend();fig.suptitle("λ 敏感性 · 同一约束、同一交易记录口径",weight="bold")
    save(fig,"10_lambda")


if __name__=="__main__":run()
