"""Bilingual classroom tables built from the same return files in both editions."""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def read(name):
    return pd.read_csv(ROOT/'results'/f'{name}.csv')

def materials(lang):
    L=lambda a,b:a if lang=='zh' else b
    def f(v,percent=True,d=2):
        return '—' if pd.isna(v) else f'{v*(100 if percent else 1):.{d}f}'
    T={}
    def put(k,h,rows):
        T[k]=(h,list(rows))
    mapping={f'Q{i}':f'CD{i}' for i in range(1,6)}
    label=lambda k:mapping.get(k,k)
    names={'score':'S','vol':'σ','raw':L('个股收益','Stock return'),'rf':'RF'}
    des=read('descriptive').set_index('variable')
    put('stats',[L('变量','Variable'),'N',L('均值','Mean'),'SD','P10','P50','P90'],[[names.get(k,label(k)),f'{int(x.N):,}',*[f(x[c]) for c in ['mean','sd','p10','median','p90']]] for k,x in des.iterrows()])
    grid=read('pricing_grid')
    put('grid',[L('波动层','Vol band'),*mapping.values(),'H−L','t'],[[f'V{int(x.iloc[0])}',*[f(a) for a in x.iloc[1:7]],f(x.iloc[7],False)] for _,x in grid.iterrows()])
    e=read('regressions').query("weight=='vw'").set_index(['portfolio','model'])
    raw=[];alpha=[]
    for k in [*mapping,'H-L']:
        row=e.loc[(k,'raw')]
        raw.append([label(k),f(row.estimate),f(row.t,False),f(des.loc[k,'sd'])])
        alpha.append([label(k),*[v for m in ['CAPM','FF3','CH3'] for v in (f(e.loc[(k,m),'estimate'],d=3),f(e.loc[(k,m),'t'],False))]])
    put('raw',[L('组合','Group'),L('月均 %','Mean %'),'t','SD %'],raw)
    put('alpha',[L('组合','Group'),'CAPM α','t','FF3 α','t','CH-3 α','t'],alpha)
    perf=read('table5').set_index('name')
    n={'band':L('完整低波动层','Full band'),'Q1':'LV-CD1','Q5':'LV-CD5','middle':L('中间三组','Middle three'),'market':L('市场（毛）','Market (gross)')}
    def metrics(k,cols,head):
        put(k,[L('组合','Portfolio'),*head],[[n[i],*[f(x[c],c not in ['sharpe','alpha_t','wealth']) for c in cols]] for i,x in perf.iterrows()])
    metrics('perf',['gross_cagr','cagr','vol','sharpe','mdd'],[L('毛年化 %','Gross CAGR %'),L('净年化 %¹','Net CAGR %¹'),L('年波动 %','Ann. SD %'),'Sharpe',L('最大回撤 %','Max DD %')])
    metrics('cost',['mean','turn','wealth','alpha','alpha_t'],[L('月均 %','Mean %'),L('月成交 %','Traded %'),L('终值','Wealth'),'FF3 α %','t'])
    metrics('stress',['stress','ordinary'],[L('压力月 %','Stress %'),L('其余月 %','Other %')])
    u=read('implementation_summary').set_index(['portfolio','rule','period','bp'])
    specs=[('sqrt','early',10,'2001–12'),('sqrt','late',10,'2013–24'),('sqrt','extension',10,'2025'),('sqrt','full',0,'0 bp'),('sqrt','full',10,'10 bp'),('sqrt','full',20,'20 bp'),('equal','full',10,L('等权','Equal weight')),('cap','full',10,L('市值','Cap weight'))]
    rr=[]
    for rule,period,bp,title in specs:
        v=[u.loc[(i,rule,period,bp),'cagr'] for i in ['middle','band']]
        rr.append([title,*map(f,v),f(v[0]-v[1])])
    put('robust',[L('检验','Case'),n['middle'],n['band'],L('差值 pp','Diff pp')],rr)
    expo=read('risk_exposures').iloc[:4]
    put('models',[L('模型','Model'),'α %','t(α)','β MKT','β LVOL','R²'],[[name,f(x.intercept,d=3),f(x.t_intercept,False),f(x.MKT if pd.notna(x.MKT) else x.CH_MKT,False),f(x.LVOL,False),f(x.R2,False)] for name,(_,x) in zip(['CAPM','FF3','FF3 + LVOL','CH-3'],expo.iterrows())])
    ai=read('ai_summary').query("panel=='composite'").set_index(['method','budget'])
    def aa(k,specs):
        put(k,[L('配置','Allocation'),'CAGR %',L('波动 %','SD %'),'Sharpe',L('回撤 %','DD %'),L('压力月 %','Stress %'),L('仓位 %','Equity %')],[[name,*[f(ai.loc[(m,b),c],c!='sharpe') for c in ['cagr','vol','sharpe','mdd','stress','equity']]] for m,b,name in specs])
    aa('ai',[(m,'full',m) for m in 'ABCD'])
    aa('budget',[('D','full',L('满仓','Full equity')),('D','alert',L('动态告警','Alert')),('D','constant',L('等均仓位','Constant'))])
    coverage=read('coverage_summary')
    put('coverage',[L('样本','Sample'),L('月数','Months'),L('去重股票','Distinct'),L('股票月','Stock-months'),L('最少','Min'),L('中位','Median'),L('最多','Max')],[[n0,*[f'{int(x[c]):,}' for c in ['months','unique_tickers','stock_months','min','median','max']]] for n0,(_,x) in zip([L('可排序','Eligible'),L('实际持有','Funded')],coverage.iterrows())])
    return T
