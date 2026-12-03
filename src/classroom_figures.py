"""Classroom figures for H1–H3. Units and periods are on each canvas."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.patches import Rectangle
from figures import ROOT, RES, GREEN, RED, INK, GOLD, GRAY, make


def draw(lang):
    make(lang)
    zh=lang=='zh'
    L=lambda a,b:a if zh else b
    out=ROOT/'deliverables'/lang/'figures'
    def save(fig,name):
        fig.savefig(out/(name+'.png'),bbox_inches='tight',dpi=180,pad_inches=.14)
        plt.close(fig)
    # Three remembered states: bad, ordinary, missing. A true schematic, not stock records.
    bad=np.array([[1,0,0,1,0],[1,0,0,1,0],[0,1,0,-1,0],[1,0,1,0,0],[0,0,0,0,1]])
    fig,ax=plt.subplots(figsize=(7.9,3.0),layout='constrained')
    ax.imshow(bad,cmap=colors.ListedColormap(['#ffffff','#d7e5e2',RED]),vmin=-1,vmax=1,aspect='auto')
    for i,j in np.ndindex(bad.shape):
        ax.text(j,i,{1:'×',0:'·',-1:'—'}[bad[i,j]],ha='center',va='center',fontsize=16,color=INK)
    for j in np.where(bad[0]==1)[0]:
        ax.add_patch(Rectangle((j-.48,-.47),.96,4.94,fill=False,lw=2.2,ec=INK))
    ax.set_yticks(range(5),[L('目标股','Target'),'B','C','D','E'])
    ax.set_xticks(range(5),[f'{L("日","Day ")}{i}' for i in range(1,6)])
    ax.set_title(L('教学示意：× 坏日    · 正常    — 缺失','Illustration: × bad day     · ordinary     — missing'))
    ax.set_xlabel('S = (2/4 + 1/3) / 2 = 41.7%')
    save(fig,'signal_example')
    r=pd.read_csv(RES/'regressions.csv').query("weight=='vw' and model=='raw' and portfolio!='H-L'")
    fig,ax=plt.subplots(figsize=(7.6,2.7),layout='constrained')
    ax.bar(range(5),100*r.estimate,color=[GRAY,GREEN,GREEN,GREEN,INK],width=.6)
    for j,y in enumerate(r.estimate*100):ax.text(j,y+.023,f'{y:.2f}',ha='center')
    ax.set_xticks(range(5),[f'CD{k}' for k in range(1,6)]);ax.set_ylim(0,1.15*(100*r.estimate).max())
    ax.set_ylabel(L('平均月收益 %','Mean monthly return %'));ax.set_title(L('全市场双重排序','Full-universe double sort')+'  |  2001–2024')
    save(fig,'pricing_bars')
    x=pd.read_csv(RES/'table5_monthly.csv',index_col=0)
    wealth=(1+x).cumprod();wealth.loc['2001-01']=1;wealth=wealth.sort_index()
    fig,(ax,dd)=plt.subplots(2,1,figsize=(8.7,4.2),sharex=True,layout='constrained',gridspec_kw={'height_ratios':[2,1]})
    for key,label,color,ls in [('middle',L('中间三组','Middle three'),GREEN,'-'),('band',L('完整低波动层','Full band'),INK,'--'),('market',L('市值加权市场（毛）','Market (gross)'),GOLD,':')]:
        nav=wealth[key];date=pd.to_datetime(nav.index);ax.plot(date,nav,color=color,ls=ls,label=label);dd.plot(date,100*(nav/nav.cummax()-1),color=color,ls=ls,lw=1)
    ax.legend(ncol=3,fontsize=9,frameon=False);ax.set_ylabel(L('1 元净值','Wealth per unit'));dd.set_ylabel(L('回撤 %','Drawdown %'))
    ax.set_title(L('2001.02–2024.12，组合按每笔成交额扣 10 bp','Feb 2001–Dec 2024 | portfolios at 10 bp per unit traded'))
    save(fig,'funded_nav')
    p=pd.read_csv(RES/'network_example.csv')
    fig,ax=plt.subplots(figsize=(7.5,3.65),layout='constrained')
    labels=L(['石油','钢铁','工程机械','家电','白酒','医药','通信','电力'],['Oil','Steel','Machinery','Appliances','Spirits','Pharma','Telecom','Power'])
    xy=np.c_[np.cos(np.arange(8)*np.pi/4),np.sin(np.arange(8)*np.pi/4)]
    marginal=pd.concat([p[['i','pm_i']].set_axis(['i','p'],axis=1),p[['j','pm_j']].set_axis(['i','p'],axis=1)]).groupby('i').p.mean()
    for _,row in p.nlargest(12,'pm').iterrows():
        ax.plot(*xy[[int(row.i),int(row.j)]].T,lw=55*row.pm,c=GREEN,alpha=.7,zorder=1)
    for i,(u,v) in enumerate(xy):
        ax.scatter(u,v,s=1200*marginal[i],color=INK,zorder=2)
        ax.text(1.36*u,1.32*v,labels[i]+f' {marginal[i]:.0%}',ha='center',va='center',fontsize=10)
    ax.set(xlim=(-1.95,1.95),ylim=(-1.58,1.58),aspect='equal');ax.axis('off')
    ax.set_title(L('2024 原始面板：节点为边际概率，边宽为联合概率（前 12 对）','Original panel, 2024 | node = marginal, edge = joint probability (top 12 pairs)'),fontsize=11)
    save(fig,'joint_network')
