"""Teaching illustrations and empirical exhibits for the joint-risk editions."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INK, TEAL, GOLD, RED, GRAY = "#183747", "#007A71", "#D28F37", "#AB463D", "#60737B"


def draw(lang, output):
    zh = lang == "zh"
    L = lambda a,b: a if zh else b
    plt.rcParams.update({"font.family":L("Microsoft YaHei","DejaVu Sans"),"font.size":12,
                         "axes.spines.top":False,"axes.spines.right":False,
                         "axes.labelcolor":INK,"text.color":INK,"xtick.color":GRAY,"ytick.color":GRAY})
    output.mkdir(parents=True,exist_ok=True)

    def save(fig, name):
        fig.savefig(output/(name+".png"),dpi=200,facecolor="white",bbox_inches="tight",pad_inches=.14)
        plt.close(fig)

    industries = L(["钢铁","通信","白酒","医药"],["Steel","Telecom","Spirits","Pharma"])
    fig,ax=plt.subplots(figsize=(10,3.9),layout="constrained")
    ax.set(xlim=(0,10),ylim=(0,4));ax.axis("off")
    ax.add_patch(FancyBboxPatch((3.675,2.65),2.65,.92,boxstyle="round,pad=.05",fc=INK,ec=INK))
    ax.text(5,3.11,L("投资资金 100%","Capital 100%"),ha="center",va="center",color="white",size=16,weight="bold")
    for i,name in enumerate(industries):
        x=.3+i*2.5;y=.72
        ax.add_patch(FancyBboxPatch((x,y),1.9,1.05,boxstyle="round,pad=.04",fc="#E8F1EE",ec=TEAL,lw=1.5))
        ax.text(x+.95,y+.64,name,ha="center",size=16,weight="bold")
        ax.text(x+.95,y+.18,"25%",ha="center",size=13,color=TEAL)
        ax.annotate("",xy=(x+.95,y+1.05),xytext=(5,2.65),arrowprops={"arrowstyle":"->","color":GRAY,"lw":1.4})
    ax.text(5,.18,L("等权持有只是分散化的第一步","Equal weights are only the first step in diversification"),ha="center",size=13,weight="bold")
    save(fig,"portfolio_choice")

    fig,ax=plt.subplots(figsize=(11,2.15),layout="constrained")
    ax.set(xlim=(0,11),ylim=(0,2));ax.axis("off")
    labels=L(["组合理论\n风险如何相加","历史联合风险\n坏日共振","资产定价\n风险补偿","股票配置\n风险收益权衡","完整联合预测\n风险身份","行业配置\n经济价值"],["Portfolio theory\nHow risks add up","Historical risk\nShared bad days","Asset pricing\nCompensation","Stock allocation\nRisk & return","Joint forecasts\nRisk identities","Sector allocation\nEconomic value"])
    for i,label in enumerate(labels):
        x=.08+i*1.83
        ax.add_patch(FancyBboxPatch((x,.42),1.65,1.12,boxstyle="round,pad=.03",fc="#E8F1EE",ec=TEAL,lw=1.2))
        ax.text(x+.825,.98,label,ha="center",va="center",size=10.5,weight="bold")
        if i<5:ax.annotate("",xy=(x+1.82,.98),xytext=(x+1.65,.98),arrowprops={"arrowstyle":"->","color":GRAY})
    save(fig,"research_map")
    fig,axs = plt.subplots(1,2,figsize=(11,4.6),layout="constrained")
    locations = np.array([[-1,1],[1,1],[-1,-1],[1,-1]])
    for ax,edges,letter in zip(axs,[[(0,1),(2,3)],[(0,2),(1,3)]],["A","B"]):
        ax.set_title(L("市场 "+letter,"Market "+letter),size=18,weight="bold")
        for i in range(4):
            for j in range(i+1,4):
                x,y = locations[[i,j]].T
                ax.plot(x,y,color="#D5DDDB",lw=1,ls=":",zorder=1)
        for i,j in edges:
            x,y=locations[[i,j]].T
            ax.plot(x,y,color=TEAL,lw=6,zorder=2)
            ax.text(x.mean(),y.mean(),"50%",ha="center",va="center",backgroundcolor="white",weight="bold")
        ax.scatter(*locations.T,s=2500,c="#E8F1EE",edgecolors=TEAL,linewidths=2,zorder=3)
        for (x,y),name in zip(locations,industries):
            ax.text(x,y+.07,name,ha="center",va="center",zorder=4,weight="bold")
            ax.text(x,y-.19,"50%",ha="center",va="center",zorder=4,size=11)
        ax.set(xlim=(-1.7,1.7),ylim=(-1.55,1.55),aspect="equal");ax.axis("off")
        ax.text(0,-1.48,L("钢铁∩通信 = ","Steel ∩ Telecom = ")+("50%" if letter=="A" else "0%"),ha="center",weight="bold",color=RED)
    fig.suptitle(L("教学假设 · 每次恰有两个行业承压","Teaching example · exactly two industries stressed"),fontsize=14)
    save(fig,"four_sectors")

    fig,axs=plt.subplots(1,2,figsize=(10,3.8),sharey=True,layout="constrained")
    state_labels=L(["钢铁+通信","钢铁+白酒","通信+医药","白酒+医药"],["Steel+Telecom","Steel+Spirits","Telecom+Pharma","Spirits+Pharma"])
    for ax,values,title in zip(axs,[[.5,0,0,.5],[0,.5,.5,0]],[L("市场 A","Market A"),L("市场 B","Market B")]):
        ax.bar(np.arange(4),values,color=TEAL,width=.65)
        ax.set_xticks(np.arange(4),state_labels,rotation=24,ha="right");ax.set_ylim(0,.6)
        ax.set_title(title,weight="bold");ax.set_yticks([0,.25,.5],["0%","25%","50%"])
        for j,v in enumerate(values):ax.text(j,v+.018,f"{v:.0%}",ha="center",size=10)
    axs[0].set_ylabel(L("状态概率","State probability"))
    fig.suptitle(L("教学假设 · 其余联合状态概率均为零","Hypothetical · every other joint state has zero probability"),weight="bold")
    save(fig,"state_law")

    fig,ax=plt.subplots(figsize=(9,4),layout="constrained")
    rho=np.linspace(-1,1,101)
    ax.plot(rho,10*np.sqrt((1+rho)/2),lw=3,color=TEAL)
    ax.scatter([-1,0,1],[0,7.071,10],c=[TEAL,GOLD,RED],s=75,zorder=5)
    for x,y in [(-1,0),(0,7.071),(1,10)]:
        ax.annotate(f"{y:.2f}%",(x,y),xytext=(0,12),textcoords="offset points",ha="center",weight="bold")
    ax.set(xlabel=L("收益相关系数 ρ","Return correlation ρ"),ylabel=L("组合标准差（%）","Portfolio volatility (%)"),ylim=(-.5,11.5),xlim=(-1.12,1.12))
    ax.grid(alpha=.2);ax.set_title(L("教学假设 · 两项资产各 10% 波动率，等权持有","Teaching example · equal weights; both assets 10% volatile"),loc="left",size=14)
    save(fig,"correlation")

    fig,ax=plt.subplots(figsize=(10,3.9),layout="constrained")
    ax.set(xlim=(0,10),ylim=(0,4));ax.axis("off")
    cmap=["#CEE6E1","#A9D4CA","#72B9A7","#37978B","#007A71"]
    for row in range(5):
        for col in range(5):
            x=3.4+col*.8;y=3.1-row*.56
            ax.add_patch(plt.Rectangle((x,y),.69,.46,fc=cmap[col],ec="white"))
            ax.text(x+.34,y+.23,"4",ha="center",va="center",color="white" if col>=3 else INK,weight="bold")
        ax.text(3.25,y+.23,L("波动层 ","Vol band ")+str(row+1),ha="right",va="center",size=10)
    for col in range(5):
        ax.annotate("",xy=(3.74+col*.8,.36),xytext=(3.74+col*.8,.85),arrowprops={"arrowstyle":"->","color":TEAL})
        ax.text(3.74+col*.8,.13,L("组 ","Group ")+str(col+1),ha="center",size=10)
    ax.text(.9,2.5,L("100 只股票","100 stocks"),ha="center",size=17,weight="bold")
    ax.text(.9,1.8,L("每层 20 只","20 per band"),ha="center",size=13)
    ax.annotate("",xy=(2.25,2.2),xytext=(1.55,2.2),arrowprops={"arrowstyle":"->","color":GRAY,"lw":2})
    ax.text(5.3,3.73,L("层内再按共同风险分组，从低到高","Rank co-distress within each band, low to high"),ha="center",size=13)
    ax.text(8.65,2.5,L("跨层汇总\n比较 5 − 1","Pool across bands\nCompare 5 − 1"),ha="center",size=17,weight="bold")
    ax.annotate("",xy=(7.95,2.2),xytext=(7.38,2.2),arrowprops={"arrowstyle":"->","color":GRAY,"lw":2})
    save(fig,"double_sort")

    fig,ax=plt.subplots(figsize=(12,4),layout="constrained");ax.set(xlim=(0,12),ylim=(0,4));ax.axis("off")
    boxes=[(.08,1.23,2.05,1.45,L("五分钟行情\n收益 / 波动 / 时点","5-min bars\nReturns / vol / clock")),
           (2.53,1.23,1.82,1.45,L("历史编码器\n204 → 96 → 64","History encoder\n204 → 96 → 64")),
           (4.75,2.25,2.23,1.15,L("承压数量概率\nP(K), K=0,…,8","Count law\nP(K), K=0,…,8")),
           (4.75,.42,2.23,1.15,L("两块揭示 + 28 对\n可行状态归一化","2 reveals + 28 pairs\nFeasible normalization")),
           (7.42,1.23,2.05,1.45,L("256 种状态\nP(X=x)","256 states\nP(X=x)")),
           (9.92,1.23,1.97,1.45,L("组合承压\n风险配置","Portfolio stress\nAllocation"))]
    for x,y,w,h,t in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.04,rounding_size=.1",fc="#E8F1EE",ec=TEAL,lw=1.5))
        ax.text(x+w/2,y+h/2,t,ha="center",va="center",size=12,weight="bold")
    for a,b in [((2.13,1.95),(2.53,1.95)),((4.35,1.95),(4.75,2.75)),((4.35,1.95),(4.75,1)),((6.98,2.75),(7.42,1.95)),((6.98,1),(7.42,1.95)),((9.47,1.95),(9.92,1.95))]:
        ax.annotate("",xy=b,xytext=a,arrowprops={"arrowstyle":"->","lw":1.8,"color":GRAY})
    ax.text(6.0,3.77,L("真实模型结构 · 数量约束保持，行业身份概率可变","Model mechanism · count preserved, sector identity probabilities vary"),ha="center",size=15,weight="bold")
    save(fig,"model_path")

    with np.load(ROOT/"data/joint_laws_original.npz") as z:
        b=z["bits"];prob=z["pm"].mean(0);ref=z["cb"].mean(0)
    order=np.lexsort((-prob,b.sum(1)))
    fig,axs=plt.subplots(2,1,figsize=(10,4.65),layout="constrained",gridspec_kw={"height_ratios":[1.5,1]})
    axs[0].bar(np.arange(256),100*prob[order],color=TEAL,width=1)
    boundaries=np.cumsum(np.bincount(b.sum(1).astype(int),minlength=9))
    for edge in boundaries[:-1]:axs[0].axvline(edge-.5,color=GRAY,lw=.6,ls=":")
    axs[0].set(xlim=(-1,256),ylabel=L("状态概率 (%)","State probability (%)"),xlabel=L("256种联合状态，先按承压数量再按概率排列","256 states, ordered by count then probability"))
    axs[1].bar(np.arange(9)-.18,np.bincount(b.sum(1).astype(int),weights=prob,minlength=9)*100,.36,label="PairMask",color=TEAL)
    axs[1].bar(np.arange(9)+.18,np.bincount(b.sum(1).astype(int),weights=ref,minlength=9)*100,.36,label=L("条件伯努利","Conditional Bernoulli"),color=GOLD)
    axs[1].set(xlabel=L("承压行业数 K","Stressed sectors K"),ylabel=L("数量概率 (%)","Count probability (%)"),xticks=np.arange(9))
    axs[1].legend(fontsize=9);fig.suptitle(L("实测预测概率 · 原始面板 2024–25 年14:00平均","Actual forecasts · original panel 2024–25 mean at 14:00"),weight="bold")
    save(fig,"actual_states")

    fig,ax=plt.subplots(figsize=(9,3.8),layout="constrained")
    p=pd.read_csv(ROOT/"results/bridge_scores.csv").query("weights=='inverse_vol'").set_index("model").loc[["historical","independent","cb","pm"]]
    labels=L(["历史经验","独立边际","条件伯努利","PairMask"],["Historical","Independent","Cond. Bernoulli","PairMask"])
    ax.barh(labels[::-1],p.alarm_brier.to_numpy()[::-1],color=[TEAL,GRAY,GRAY,GOLD])
    for idx,val in enumerate(p.alarm_brier.to_numpy()[::-1]):ax.text(val+.001,idx,f"{val:.4f}",va="center")
    ax.set(xlim=(0,.061),xlabel=L("半数资金承压事件 Brier（越小越好）","Half-capital stress Brier (lower is better)"))
    ax.set_title(L("相同的968个面板日 · 事前逆波动权重","Same 968 panel-days · ex-ante inverse-volatility weights"),loc="left",size=13)
    save(fig,"bridge_brier")
    c=pd.read_csv(ROOT/"results/bridge_calibration.csv").query("weights=='inverse_vol'")
    fig,axs=plt.subplots(1,2,figsize=(10,3.8),layout="constrained",gridspec_kw={"width_ratios":[1.45,1]})
    axs[0].plot([0,1],[0,1],color=GRAY,ls="--",lw=1)
    for key,color,label,marker in zip(["historical","independent","cb","pm"],[GOLD,GRAY,RED,TEAL],labels,["s","^","x","o"]):
        v=c[c.model==key]
        axs[0].plot(v.mean_probability,v.event_rate,color=color,marker=marker,label=label,lw=1.5)
        axs[1].plot(v.bin,v.n,color=color,marker=marker,ls="-",lw=1.4,label=label)
    axs[0].set(xlim=(0,1),ylim=(0,1),xlabel=L("平均预测概率","Mean forecast probability"),ylabel=L("实际发生率","Observed event rate"))
    axs[0].legend(fontsize=9,loc="upper left")
    axs[1].set(yscale="log",xticks=np.arange(6),xticklabels=["0–.025",".025–.05",".05–.1",".1–.2",".2–.4",".4–1"],ylabel=L("档内面板日数（对数）","Panel-days in bin (log)"))
    axs[1].tick_params(axis="x",rotation=28,labelsize=8)
    fig.suptitle(L("半数资金承压 · 逆波动组合概率校准","Half-capital stress · probability calibration for inverse-volatility portfolio"),weight="bold")
    save(fig,"bridge_calibration")

    p=pd.read_csv(ROOT/"results/bridge_returns.csv").query("panel=='composite'").pivot(index="month",columns="model",values="net")
    a=pd.read_csv(ROOT/"results/ai_returns.csv").query("panel=='composite' and budget=='full'").pivot(index="month",columns="method",values="net")
    p["baseline"]=a["A"];p["mean exposure"]=a["D"]
    fig,axs=plt.subplots(2,1,figsize=(10,5),sharex=True,layout="constrained")
    for key,color,label,ls in zip(["baseline","historical","independent","cb","pm","mean exposure"],[INK,GOLD,"#8B8170","#7686A0",TEAL,RED],
      L(["基准","历史联合","独立边际","条件伯努利","PairMask联合","PairMask平均"],["Baseline","Historical","Independent","Cond. Bernoulli","PairMask joint","PairMask mean"]),["-","--",":","-.","-","--"]):
        nav=(1+p[key]).cumprod();nav=np.r_[1,nav];x=np.arange(len(nav))
        axs[0].plot(x,nav,label=label,color=color,ls=ls,lw=2)
        axs[1].plot(x,100*(nav/np.maximum.accumulate(nav)-1),color=color,ls=ls,lw=1.5)
    axs[0].set_ylabel(L("净值","Net wealth"));axs[0].legend(ncols=3,fontsize=9,loc="upper left")
    axs[1].set_ylabel(L("回撤（%）","Drawdown (%)"));axs[1].set_xticks([0,5,11,17,23],["2024-01","2024-06","2024-12","2025-06","2025-12"])
    for ax in axs:ax.grid(alpha=.15)
    save(fig,"bridge_nav")

    fig,ax=plt.subplots(figsize=(9,4),layout="constrained")
    perf=pd.read_csv(ROOT/"results/table5.csv").set_index("name")
    for key,name,color in zip(["Q1","Q5","band","middle","market"],L(["低暴露","高暴露","传统","中间三组","市场(毛)"],["Low exposure","High exposure","Full band","Middle three","Market (gross)"]),[GRAY,GOLD,INK,TEAL,RED]):
        row=perf.loc[key];x,y=100*row.vol,100*row.cagr
        ax.scatter(x,y,s=105,c=color);ax.annotate(name,(x,y),xytext=(5,5),textcoords="offset points",size=11)
    ax.set(xlabel=L("年化波动率（%）","Annual volatility (%)"),ylabel=L("年化收益率（%）","Annualized return (%)"),xlim=(20.5,31.5),ylim=(3,12))
    ax.grid(alpha=.18);save(fig,"risk_return")
