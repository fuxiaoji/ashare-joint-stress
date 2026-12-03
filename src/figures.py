"""Bilingual figures, drawn from the exported course tables."""
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.ticker import PercentFormatter,MaxNLocator
ROOT=Path(__file__).resolve().parents[1];RES=ROOT/'results'
def read(name):return pd.read_csv(RES/(name+'.csv'),index_col=0)
INK='#182F3D';RED='#B64A30';GREEN='#087F76';GRAY='#637681';PALE='#D7E5E2';GOLD='#AA7838'
def make(lang):
    zh=lang=='zh'; L=lambda a,b:a if zh else b
    out=ROOT/'deliverables'/lang/'figures';out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'Microsoft YaHei' if zh else 'DejaVu Sans','font.size':11,'axes.labelcolor':INK,'text.color':INK,'xtick.color':GRAY,'ytick.color':GRAY,'axes.edgecolor':PALE,'axes.spines.right':False,'axes.spines.top':False,'axes.unicode_minus':False,'figure.facecolor':'white'})
    def finish(fig,key):
        fig.savefig(out/(key+'.png'),dpi=200,facecolor='white',bbox_inches='tight',pad_inches=.10);plt.close(fig)
    pairs=read('pairs');names=L(['石油','钢铁','工程机械','家电','白酒','医药','通信','电力'],['Oil','Steel','Machinery','Appliances','Spirits','Pharma','Telecom','Power'])
    fig,axs=plt.subplots(1,2,figsize=(9.4,3.0),layout='constrained')
    theta=np.pi/2-np.arange(8)*2*np.pi/8;xy=np.c_[np.cos(theta),np.sin(theta)]
    for ax,year in zip(axs,[2024,2025]):
        a=pairs.query("panel=='original' and year==@year").nlargest(8,'predicted')
        for _,r in a.iterrows():
            i,j=int(r.i),int(r.j);ax.plot(*xy[[i,j]].T,c=GREEN,alpha=.7,lw=45*r.predicted)
        for t,(x,y) in enumerate(xy):
            ax.scatter(x,y,s=65,c=INK,zorder=4,edgecolors='white',linewidths=.9)
            ax.text(x*1.22,y*1.22,names[t],ha='left' if x>.25 else 'right' if x<-.25 else 'center',va='center',fontsize=9)
        ax.set(xlim=(-2,2),ylim=(-1.43,1.43),aspect='equal');ax.axis('off');ax.set_title(str(year),fontweight='bold',fontsize=13)
    finish(fig,'network')
    desc=read('descriptive');fig,ax=plt.subplots(figsize=(8.3,2.9),layout='constrained')
    keys=['Q1','Q2','Q3','Q4','Q5'];y=np.arange(5)
    ax.hlines(y,desc.loc[keys,'p10']*100,desc.loc[keys,'p90']*100,color=PALE,lw=10)
    ax.scatter(desc.loc[keys,'median']*100,y,color=INK,s=36,label=L('中位数','Median'));ax.scatter(desc.loc[keys,'mean']*100,y,color=RED,s=50,marker='D',label=L('均值','Mean'))
    ax.axvline(0,color=GRAY,lw=.7);ax.set_yticks(y,[k.replace("Q","CD") for k in keys]);ax.invert_yaxis();ax.set_xlabel(L('持有月收益（%），线段为第 10 至 90 分位','Holding-month return (%), bar spans 10th to 90th percentile'));ax.legend(loc='lower right',frameon=False,ncol=2);finish(fig,'range')
    grid=read('grid')*100
    fig,ax=plt.subplots(figsize=(7.8,3.65),layout='constrained')
    im=ax.imshow(grid,cmap=colors.LinearSegmentedColormap.from_list('sea',['#fcf6e7','#b7d8ce','#006a65']),aspect='auto',vmin=0,vmax=grid.to_numpy().max())
    for i in range(5):
        for j in range(5):ax.text(j,i,f'{grid.iloc[i,j]:.2f}',ha='center',va='center',fontsize=14,color='white' if grid.iloc[i,j]>.89 else INK)
    ax.set_xticks(np.arange(5),[k.replace("Q","CD") for k in keys]);ax.set_yticks(np.arange(5),[f'V{i}' for i in range(1,6)]);ax.set_xlabel(L('联合下跌暴露　低 → 高','Co-distress exposure   low → high'));ax.set_ylabel(L('自身波动　低 → 高','Own volatility   low → high'));finish(fig,'grid')
    e=read('regressions');fig,ax=plt.subplots(figsize=(8.2,3.0),layout='constrained')
    for w,shift,col,marker in [('vw',-.1,GREEN,'o'),('ew',.1,RED,'s')]:
        a=e[(e.weight==w)&(e.portfolio=='H-L')];ax.errorbar(a.estimate*100,np.arange(4)+shift,xerr=1.96*a.se*100,fmt=marker,color=col,ms=7,capsize=4,label=({'vw':L('层内市值加权','Value weighted'),'ew':L('层内等权','Equal weighted')})[w])
    ax.axvline(0,color=GRAY,lw=.9,ls='--');ax.set_yticks(np.arange(4),[L('原始价差','Raw spread'),'CAPM',L('自建 FF3','Local FF3'),'CH-3']);ax.invert_yaxis();ax.set_xlabel(L('月收益或截距（%）及 95% HAC 区间','Monthly return or intercept (%) and 95% HAC interval'));ax.legend(frameon=False,ncol=2,fontsize=9);finish(fig,'forest')
    m=read('monthly').iloc[:288]
    trades=pd.read_csv(RES/'implementation_monthly.csv')
    trades=trades.loc[trades.month<='2024-12'].copy()
    trades['net']=trades.net10
    monthly=trades.pivot(index='month',columns=['portfolio','rule'],values='net')
    nav=(1+monthly).cumprod()
    nav.loc['2001-01']=1.0
    nav=nav.sort_index()
    fig,(ax,dd)=plt.subplots(2,1,figsize=(8.4,4.25),sharex=True,gridspec_kw={'height_ratios':[2.4,1]},layout='constrained')
    for key,name,col,ls in [(('middle','sqrt'),L('中间三组','Middle three'),GREEN,'-'),
                            (('band','sqrt'),L('整个低波动层','Full low-vol band'),INK,'--'),
                            (('middle','budget'),L('中间三组 · 控仓','Middle three · risk cap'),GOLD,'-.')]:
        line=nav[key];dates=pd.to_datetime(line.index)
        ax.plot(dates,line,lw=1.7,ls=ls,color=col,label=name)
        dd.plot(dates,100*(line/line.cummax()-1),lw=1,ls=ls,color=col)
    ax.set_ylabel(L('扣费后净值','Net wealth'));dd.set_ylabel(L('回撤 %','Drawdown %'))
    ax.legend(frameon=False,fontsize=9,ncol=3);ax.grid(axis='y',alpha=.2);dd.grid(axis='y',alpha=.2);finish(fig,'wealth')
    a=m.vw5-m.vw1;yr=a.groupby(a.index.str[:4]).mean()*100;v=yr.to_numpy().reshape(4,6)
    fig,ax=plt.subplots(figsize=(9,2.8),layout='constrained');bound=np.abs(v).max();ax.imshow(v,cmap='BrBG',norm=colors.CenteredNorm(halfrange=bound),aspect='auto')
    for i in range(4):
        for j in range(6):ax.text(j,i,f'{yr.index[i*6+j]}\n{v[i,j]:+.2f}%',ha='center',va='center',color='white' if abs(v[i,j])>bound*.57 else INK,fontsize=11)
    ax.axis('off');finish(fig,'years')
    risk=pd.read_csv(RES/'sector_risk_signals.csv')
    alert=pd.read_csv(RES/'breadth_alerts.csv').groupby('formation').alert.mean()
    ratios=risk.pivot_table(index='sector',columns='formation',values='peer_given_sector')
    order=['Oil','Steel','Machinery','Appliances','Spirits','Pharma','Telecom','Power']
    chart=ratios.loc[order,alert.index]
    fig,(top,heat)=plt.subplots(2,1,figsize=(9.2,4.3),layout='constrained',gridspec_kw={'height_ratios':[1,1.6]})
    months=np.arange(len(alert))
    top.plot(months,alert*100,color=RED,marker='o',ms=3,lw=1.6)
    top.set_ylabel(L('告警概率 %','Alert probability %'));top.grid(axis='y',alpha=.18)
    top.set_xlim(-.5,len(alert)-.5);top.set_xticks([])
    im=heat.imshow(chart*100,aspect='auto',cmap='YlGnBu',vmin=0,vmax=100)
    heat.set_yticks(range(8),names);heat.tick_params(axis='y',labelsize=8)
    heat.set_xticks(months[::3],alert.index[::3],fontsize=8)
    fig.colorbar(im,ax=heat,pad=.015,shrink=.86,label=L('同伴承压 %','Peer stress %'))
    finish(fig,'stress_factors')
    s=read('sector_portfolios');s['spread']=100*(s.low-s.high)
    fig,axs=plt.subplots(1,2,figsize=(9.0,2.9),sharey=True,layout='constrained')
    for ax,panel in zip(axs,['original','replacement']):
        for model,shift,col in [('pm',-.16,GREEN),('cb',.16,GOLD)]:
            part=s.query('panel==@panel and model==@model');means=part[['low','middle','high']].mean()*100
            ax.bar(np.arange(3)+shift,means,.3,color=col,label='PairMask' if model=='pm' else L('同广度对照','Matched count'))
        ax.set_xticks(range(3),L(['低','中','高'],['Low','Middle','High']));ax.set_title(L('原始面板','Original panel') if panel=='original' else L('替换面板','Replacement panel'),fontsize=12);ax.legend(frameon=False,fontsize=8)
    axs[0].set_ylabel(L('次月平均收益（%）','Mean next-month return (%)'));finish(fig,'sector')
if __name__=='__main__':
    for lang in ['zh','en']:make(lang)
