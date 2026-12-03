"""Produce classroom exhibits from the audited simulations (returns in decimals)."""
import pandas as pd
import numpy as np
from portfolios import D,R,fit


def build():
    labels={f'Q{i}':f'CD{i}' for i in range(1,6)}
    desc=pd.read_csv(R/'descriptive.csv').replace({'variable':labels})
    desc.to_csv(R/'table1.csv',index=False)
    estimates=pd.read_csv(R/'regressions.csv').query("weight=='vw'").replace({'portfolio':labels})
    raw=estimates.query("model=='raw'")[['portfolio','estimate','t']].merge(
        desc[['variable','sd']],left_on='portfolio',right_on='variable').drop(columns='variable')
    raw.rename(columns={'estimate':'monthly_mean'}).to_csv(R/'table3.csv',index=False)
    estimates.query("model!='raw'")[['portfolio','model','estimate','t','se','beta','size','value']].rename(
        columns={'estimate':'monthly_alpha'}).to_csv(R/'table4.csv',index=False)
    f=pd.read_csv(D/'factors.csv',index_col=0)
    pricing=pd.read_csv(R/'monthly.csv',index_col='month').loc['2001-01':'2024-12']
    ff=f.loc[pricing.index,['MKT','SMB','HML']]
    spread=pricing.vw5-pricing.vw1
    coef,_,_=fit(spread,ff)
    diagnostics=dict(zip(['market_contribution','size_contribution','value_contribution'],coef[1:]*ff.mean()))
    diagnostics['size_loading']=coef[2]
    for model,x in [('raw',None),('FF3',ff)]:
        b,t,_=fit(pricing.size_neutral_spread,x)
        diagnostics['matched_'+model]=b[0]
        diagnostics['matched_'+model+'_t']=t[0]
    pd.Series(diagnostics,name='estimate').rename_axis('measure').to_csv(R/'pricing_diagnostics.csv')
    h=pd.read_csv(R/'implementation_monthly.csv')
    a=h.query("rule=='sqrt' and month<='2024-12'")
    sample=a.month.unique()
    rate=f.loc[sample]
    market=rate.MKT+rate.rf
    stress=rate.MKT <= rate.MKT.quantile(.1)
    rows=[]
    paths={}
    for name in ['band','Q1','Q5','middle','market']:
        if name=='market':
            net=gross=market
            trade=np.nan
        else:
            block=a.query('portfolio==@name').set_index('month')
            net,gross=block.net10,block.gross
            trade=block.trade10.mean()
        paths[name]=net
        wealth=(1+net).cumprod()
        excess=net-rate.rf
        alpha,t,_=fit(excess,rate[['MKT','SMB','HML']])
        rows.append([name,len(net),wealth.iloc[-1],wealth.iloc[-1]**(12/len(net))-1,
                     (1+gross).prod()**(12/len(net))-1,net.std()*np.sqrt(12),excess.mean()/excess.std()*np.sqrt(12),
                     (wealth/wealth.cummax().clip(lower=1)-1).min(),net.mean(),trade,alpha[0],t[0],
                     net[stress].mean(),net[~stress].mean(),stress.sum()])
    table = pd.DataFrame(rows,columns=['name','n','wealth','cagr','gross_cagr','vol','sharpe','mdd','mean','turn','alpha','alpha_t','stress','ordinary','stress_n'])
    table.loc[table.name=='market',['alpha','alpha_t']]=np.nan
    table.to_csv(R/'table5.csv',index=False)
    pd.DataFrame(paths).to_csv(R/'table5_monthly.csv')
    trades=pd.read_csv(R/'ai_returns.csv')
    output=[]
    for (panel,budget),group in trades.groupby(['panel','budget']):
        x=group.pivot(index='month',columns='method',values='net')
        delta=x.D-x.C
        b,t,se=fit(delta)
        output.append([panel,budget,len(delta),b[0],t[0],b[0]-1.96*se[0],b[0]+1.96*se[0]])
    pd.DataFrame(output,columns=['panel','budget','months','D_minus_C','t','lo','hi']).to_csv(R/'ai_paired.csv',index=False)
    # Annual joint and marginal probabilities from identical forecast dates.
    replay=pd.read_csv(D/'replay.csv')
    a=replay.query("panel=='original' and date<20250000")
    paired=a.groupby(['i','j'])[['pm','pm_i','pm_j']].mean().reset_index()
    paired.to_csv(R/'network_example.csv',index=False)


if __name__=='__main__':
    build()
