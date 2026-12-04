"""Visual exhibits for the investment decision, based on archived classroom results."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from classroom import ROOT, read

NAVY, TEAL, RED, GREY = '#163749','#007975','#AD493B','#536976'

def draw_sequence(lang):
    L=lambda z,e:z if lang=='zh' else e
    out=ROOT/'deliverables'/lang/'figures'
    def plot(name,title,size=(8.2,3.25)):
        fig,ax=plt.subplots(figsize=size,layout='constrained')
        ax.set_title(title,loc='left',fontsize=13,color=NAVY,pad=12)
        fig.set_facecolor('white')
        return fig,ax
    def save(fig,name):
        fig.savefig(out/(name+'.png'),dpi=180,bbox_inches='tight',pad_inches=.13);plt.close(fig)
    # Matched stand-alone variation with different loss timing; purely illustrative.
    fig,ax=plot('timing',L('教学示意 · 相同的单股收益分布','Illustration · identical individual return distributions'))
    obs=np.array([[-1,1,-1,1],[-1,1,-1,1],[1,-1,1,-1]])
    for i in range(3):
        for j in range(4):
            ax.add_patch(Rectangle((j-.46,i-.39),.92,.78,color='#F5DFD8' if obs[i,j]<0 else '#D9EBE7'))
            ax.text(j,i,'−1%' if obs[i,j]<0 else '+1%',ha='center',va='center',color=RED if obs[i,j]<0 else TEAL)
    ax.set(xlim=(-.5,3.5),ylim=(2.5,-.55),xticks=range(4),xticklabels=[L('日 ','Day ')+str(j) for j in range(1,5)],yticks=range(3),yticklabels=L(['已有持仓','候选 A','候选 B'],['Existing holding','Candidate A','Candidate B']))
    ax.tick_params(length=0);save(fig,'loss_timing')
    pair=read('snapshot').set_index('code').loc[['000001.SZ','000008.SZ']]
    fig,axs=plt.subplots(1,2,figsize=(8.6,2.9),layout='constrained')
    for ax,col,h,top in zip(axs,['vol','score'],[L('自身日波动率','Own daily volatility'),L('坏日中同跌的同伴占比','Peer share on own bad days')],[1.65,32]):
        values=pair[col]*100
        ax.barh([1,0],values,height=.38,color=[NAVY,TEAL])
        for y,v in zip([1,0],values):ax.text(v+top*.012,y,f'{v:.2f}%',va='center',fontsize=12)
        ax.set(xlim=(0,top),ylim=(-.65,1.6),yticks=[1,0],yticklabels=pair.index,xlabel='%');ax.set_title(h,fontsize=12)
    fig.suptitle(L('2023 年 12 月末 · 两股均处于最低波动层 V1','End-Dec 2023 · both stocks in the lowest volatility band (V1)'),fontsize=13,color=NAVY)
    save(fig,'stock_pair')
    frame=read('pricing_grid').set_index('band').iloc[:,:5]*100
    fig,ax=plot('v1',L('2001–2024 · 全市场双重排序的平均月收益（%）','2001–24 · mean monthly return of the 25 pricing cells (%)'))
    ax.imshow(frame,cmap='PuBuGn',aspect='auto',alpha=.50)
    for (i,j),v in np.ndenumerate(frame.values):ax.text(j,i,f'{v:.2f}',ha='center',va='center',color=NAVY)
    ax.set(xticks=range(5),xticklabels=frame.columns,yticks=range(5),yticklabels=['V1','V2','V3','V4','V5'])
    ax.tick_params(length=0)
    fig.savefig(out/'grid_base.png',dpi=180,bbox_inches='tight',pad_inches=.13)
    ax.add_patch(Rectangle((-.48,-.48),4.96,.96,fill=False,lw=3.2,edgecolor=RED))
    save(fig,'v1_highlight')
    diag=read('pricing_diagnostics').set_index('measure').estimate
    alpha=read('table4').query("portfolio=='H-L' and model=='FF3'").iloc[0].monthly_alpha
    actual=read('table3').iloc[-1].monthly_mean*100
    pieces=100*np.array([diag.size_contribution,diag.value_contribution,diag.market_contribution,alpha])
    assert abs(pieces.sum()-actual)<1e-6
    fig,ax=plot('ff3',L('高减低月均收益的 FF3 分解（百分点）','Local FF3 decomposition of the monthly spread (percentage points)'))
    level=0.
    for i,v in enumerate(pieces):
        ax.bar(i,v,bottom=level,width=.62,color=TEAL if v>=0 else RED)
        level+=v;ax.plot([i+.31,i+.69],[level]*2,color=GREY,lw=.9,ls=':')
        ax.text(i,level+.017 if v>=0 else level-.025,f'{v:+.3f}',ha='center',va='bottom' if v>=0 else 'top',fontsize=11)
    ax.bar(4,actual,width=.62,color=NAVY);ax.text(4,actual+.017,f'{actual:.3f}',ha='center');ax.set(ylim=(0,.58),xticks=range(5),xticklabels=L(['规模','价值','市场','剩余 α','毛价差'],['Size','Value','Market','Residual α','Raw spread']));save(fig,'ff3_waterfall')
    legs=read('table5').set_index('name').loc[['Q1','band','middle','Q5']]
    fig,ax=plot('states',L('最低波动层 · 两种市场状态下的平均月净收益（%）','Calmest band · mean monthly net return by market state (%)'))
    for j,(c,color,tag) in enumerate([('stress',RED,L('最弱 29 个月','Weakest 29 months')),('ordinary',TEAL,L('其他 258 个月','Other 258 months'))]):
        pos=np.arange(4)+(j-.5)*.24;val=100*legs[c]
        ax.barh(pos,val,height=.22,color=color,label=tag)
        for y,v in zip(pos,val):ax.text(v+(.14 if v>=0 else -.14),y,f'{v:.2f}',ha='left' if v>=0 else 'right',va='center',fontsize=10)
    ax.set(yticks=range(4),yticklabels=L(['低暴露','完整 V1','中间三组','高暴露'],['Low exposure','Full V1','Middle three','High exposure']),xlim=(-14,4.2));ax.invert_yaxis();ax.axvline(0,color=NAVY,lw=.8);ax.legend(loc='upper left',bbox_to_anchor=(0,-.13),ncol=2,frameon=False);save(fig,'state_tradeoff')
    def flow(name,title,lanes):
        fig,ax=plot(name,title,(9,2.6));ax.axis('off');ax.set(xlim=(-.7,3.65),ylim=(-.7,1.75))
        for row,(tag,steps) in enumerate(lanes):
            y=1.28-row*1.24;color=(NAVY,TEAL)[row]
            ax.text(-.67,y+.04,tag,fontsize=11,color=color,weight='bold',va='center')
            for i,label in enumerate(steps):
                x=.45+i*1.32;ax.text(x,y,label,ha='center',va='center',fontsize=11,color=color)
                if i<2:ax.annotate('',xy=(x+.86,y),xytext=(x+.47,y),arrowprops=dict(arrowstyle='->',color=color))
        save(fig,name)
    flow('formation',L('同一形成日、成交日和持有月','Matched formation, execution and holding dates'),[
       ('1.0',L(['最低波动层','保留整层','平方根市值加权'],['Lowest vol band','Hold all stocks','Square-root cap'])),
       ('2.0',L(['同一最低波动层','按 S 分五组','合并第 2–4 组\n平方根市值加权'],['Same calm band','Rank into 5 by S','Pool groups 2–4\nSquare-root cap']))])
    flow('bridge',L('同一个问题 · 当一项资产承压时，谁会同时承压？','One question · when one asset is stressed, who else is stressed?'),[
       (L('个股','Stocks'),L(['历史日收益','坏日同伴比例','月末股票排序'],['Past daily returns','Peer losses on bad days','Monthly stock ranks'])),
       (L('行业','Sectors'),L(['14:00 市场信息','下一小时联合状态','月内汇总条件暴露\n次月配置'],['Market data at 14:00','Joint next-hour states','Pool by month\nAllocate next month']))])
    edges=read('network_example').set_index(['i','j'])
    fig,ax=plot('three',L('2024 年原始面板 · 未来一小时的平均预测概率','Original panel, 2024 · mean forecast probabilities for the next hour'),(8.5,3.1))
    ax.axis('off');ax.set(xlim=(-.3,1.4),ylim=(-.5,1.4));ax.text(0,.45,L('已有持仓\n通信','Existing position\nTelecom'),ha='center',va='center',color=NAVY,fontsize=14)
    for i,y,name in [(2,1,L('工程机械','Machinery')),(1,0,L('钢铁','Steel'))]:
        z=edges.loc[(i,6)];ax.plot([.20,.88],[.45,y],color=TEAL,lw=35*z.pm)
        ax.text(.52,(.45+y)/2+.08,f'{z.pm:.1%}',ha='center',color=NAVY,fontsize=14,bbox=dict(facecolor='white',edgecolor='none',pad=1))
        ax.text(.94,y,name+'\n'+f'{z.pm_i:.1%}',ha='left',va='center',fontsize=13,color=NAVY)
    ax.text(.5,-.38,L('节点旁为行业自身承压概率，连线为该行业与通信共同承压概率。','Node labels show marginal risk. Lines show joint risk with telecom.'),ha='center',fontsize=10,color=GREY);save(fig,'three_sectors')
    ai=read('ai_summary').query("panel=='composite' and budget=='full'").set_index('method')
    fig,axs=plt.subplots(1,2,figsize=(8.7,2.9),layout='constrained')
    for ax,c,h in zip(axs,['cagr','vol'],[L('扣费年化收益','Net annual growth'),L('年化波动率','Annual volatility')]):
        v=ai[c]*100
        ax.hlines(range(4),0,v,color='#CCDADA');ax.scatter(v,range(4),s=48,color=[GREY,GREY,NAVY,TEAL])
        for y,t in enumerate(v):ax.text(t+.25,y,f'{t:.2f}%',va='center',fontsize=11)
        ax.set(yticks=range(4),yticklabels=v.index,xlim=(0,23),ylim=(3.6,-.6),xlabel='%');ax.set_title(h,fontsize=12)
    fig.suptitle(L('2024.02–2025.12 · 满仓、同一股票池、每元成交额 10 bp','Feb 2024–Dec 2025 · full equity, identical universe, 10 bp per unit traded'),fontsize=12)
    save(fig,'sector_compare')
