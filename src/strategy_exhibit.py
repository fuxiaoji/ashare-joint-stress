"""Tables shared by the print and projection versions of the strategy."""
from figures import RES
from portfolios import fit
import pandas as pd


def exhibits(zh):
    def L(a,b):
        return a if zh else b
    def pct(x):
        return f'{100*x:.2f}'
    summary = pd.read_csv(RES/'implementation_summary.csv').set_index(['portfolio','rule','period','bp'])
    price = pd.read_csv(RES/'implementation_pricing.csv').set_index(['portfolio','model'])
    slopes = pd.read_csv(RES/'cross_section.csv',index_col='month').loc['2001-01':'2024-12']
    fm = []
    for var, label in [('score',L('共同下跌暴露','Co-distress')),('vol',L('自身波动率','Own volatility')),('cap',L('总市值','Market cap'))]:
        coef,t,_ = fit(.8*slopes[var])
        fm.append([label,pct(coef[0]),f'{t[0]:.2f}'])
    names = [('middle','sqrt',L('中间三组 · 平方根','Middle three · sqrt')),
             ('band','sqrt',L('整层 · 平方根','Full band · sqrt')),
             ('middle','cap',L('中间三组 · 市值','Middle three · cap')),
             ('Q5','sqrt',L('高暴露 · 平方根','High · sqrt')),
             ('Q5','cap',L('高暴露 · 市值','High · cap')),
             ('middle','budget',L('中间三组 · 控仓','Middle three · risk cap'))]
    impl = []
    for portfolio,rule,label in names:
        s = summary.loc[(portfolio,rule,'full',10)]
        impl.append([label,f'{s.wealth:.2f}',pct(s.cagr),pct(-s.drawdown),f'{s.sharpe:.2f}'])
    windows = []
    for window, label in [('early','2001.02–2012.12'),('late','2013.01–2024.12'),('extension','2025.01–12')]:
        strat,ref = [summary.loc[(k,'sqrt',window,10)] for k in ['middle','band']]
        windows.append([label,int(strat.n),pct(strat.cagr),pct(ref.cagr),pct(-strat.drawdown)])
    prices = []
    for k in ['Q1','Q2','Q3','Q4','Q5','H-L','middle','middle-band']:
        label = {'middle':L('中间三组','Middle three'),'middle-band':L('策略−整层','Strategy − band')}.get(k,k)
        row = [label]
        for mod in ['mean','FF3','CH3']:
            s = price.loc[(k,mod)]
            row += [pct(s.estimate),f'{s.t:.2f}']
        prices.append(row)
    counts = pd.read_csv(RES/'coverage_summary.csv').set_index('sample')
    coverage = []
    for key, label in [('eligible',L('基础排序','Pricing universe')),('held',L('实际入选持仓','Executed holdings'))]:
        a = counts.loc[key]
        coverage.append([label, str(int(a.months)), *[f'{int(a[c]):,}' for c in ['unique_tickers','min','median','max']]])
    audit = pd.read_csv(RES/'course_evaluation.csv').set_index('portfolio')
    course = []
    for key, a in audit.iterrows():
        label = {'middle':L('中间三组','Middle three'),'band':L('整层','Full band'),'middle-band':L('策略−整层','Active')}.get(key,key)
        course.append([label,pct(a.gross_mean),pct(a.net_mean),*[f'{100*a[m]:.2f} ({a[m+"_t"]:.2f})' for m in ['CAPM','FF3','CH3']]])
    attribution = pd.read_csv(RES/'risk_exposures.csv')
    risk_rows = []
    for _,row in attribution.iterrows():
        label = 'FF3' if pd.isna(row.LVOL) else ('FF3 + LVOL' if pd.isna(row.A10) else L('含两项模型量','With both signals'))
        risk_rows.append([str(int(row.n)),label,f'{100*row.intercept:.3f}',f'{row.t_intercept:.2f}',f'{100*row.adj_R2:.2f}'])
    return dict(risk_rows=risk_rows,coverage=coverage,course=course,impl=impl,windows=windows,prices=prices,fm=fm)
