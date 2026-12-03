"""Build both paper and presentation editions from the same numerical tables."""
from figures import read,make,ROOT
from content import text
from pathlib import Path
import pandas as pd,numpy as np,json
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches,Pt as PS
from pptx.dml.color import RGBColor as PC
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
INK='173541';GREEN='006F65';RUST='A8482F';MUT='526872';PAPER='F9F6EE';PALE='E6EFEC'
def edition(lang):
    Z=lang=='zh';L=lambda a,b:a if Z else b
    out=ROOT/'deliverables'/lang;fmt=lambda x:f'{x*100:.2f}';P=[v[lang] for v in text]
    d=read('descriptive');e=read('regressions');snap=read('snapshot');markets=read('monthly').iloc[:288]
    ref=json.loads((ROOT/'literature/sources.json').read_text(encoding='utf8'))
    def estimates(group,model,weight='vw'):
        return e.query('portfolio==@group and model==@model and weight==@weight').iloc[0]
    keys=['Q1','Q2','Q3','Q4','Q5','H-L']
    names={'score':'S','vol':'σ','raw':L('个股收益','Stock return'),'rf':'RF'}
    stats=lambda keys:[[names.get(k,k),f'{int(d.loc[k,"N"]):,}',*[fmt(d.loc[k,v]) for v in ['mean','sd','p10','median','p90']]] for k in keys]
    sh=[L('变量','Variable'),'N',L('均值','Mean'),'SD','P10','P50','P90']
    rh=[L('组合','Portfolio'),L('月均 %','Mean %'),'t',L('月波动 %','SD %'),L('最差月 %','Worst %')]
    raw=[[k,fmt(estimates(k,'raw').estimate),f"{estimates(k,'raw').t:.2f}",fmt(d.loc[k,'sd']),fmt(read('wealth_inputs')[k].min())] for k in keys]
    ah=[L('组合','Portfolio'),'CAPM α','t','FF3 α','t','CH-3 α','t']
    alpha=[[k,*[value for model in ['CAPM','FF3','CH3'] for value in [fmt(estimates(k,model).estimate),f"{estimates(k,model).t:.2f}"]]] for k in keys]
    ch=[L('每元成本','Cost per unit'),L('倾斜终值','Tilt wealth'),L('基准终值','Band wealth'),L('倾斜年化 %','Tilt CAGR %'),L('基准年化 %','Band CAGR %')]
    cost=[]
    for c in [0,.001,.002]:
        ends=[(1+markets[k]-c*markets[k+'_trade']).prod() for k in ['quiet_high','quiet']]
        cost.append([f'{c*10000:.0f} bp',*[f'{v:.2f}' for v in ends],*[fmt(v**(1/24)-1) for v in ends]])
    sectors=read('sector_portfolios').groupby(['panel','model'])[['low','middle','high']].mean()
    sr=[[L('原始','Original') if p=='original' else L('替换','Replacement'),'PairMask' if model=='pm' else 'CB',*[fmt(a[k]) for k in ['low','middle','high']],fmt(a.low-a.high)] for (p,model),a in sectors.iterrows()]
    seh=[L('面板','Panel'),L('模型','Model'),L('低 %','Low %'),L('中 %','Mid %'),L('高 %','High %'),'L−H %']
    hist=['score','vol','raw',*keys];factors=['rf','MKT','SMB','HML','CH_MKT','CH_SMB','VMG']
    doc=Document();sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=sec.right_margin=Cm(1.95);sec.top_margin=Cm(1.75);sec.bottom_margin=Cm(1.65)
    normal=doc.styles['Normal'];normal.paragraph_format.space_after=Pt(7);normal.paragraph_format.line_spacing=1.17
    def font(r,sz,col=INK,b=False,serif=False,mono=False):
        family='Consolas' if mono else (L('宋体','Georgia') if serif else L('微软雅黑','Calibri'))
        r.font.name=family;r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),family);r.font.size=Pt(sz);r.font.color.rgb=RGBColor.from_string(col);r.bold=b
    def par(s,sz=12,col=INK,b=False,serif=True):
        p=doc.add_paragraph();font(p.add_run(s),sz,col,b,serif);return p
    def foot(s):return par(s,9.3,MUT,False,False)
    running=L('金融经济学　 /　 联合下跌与资产定价','Financial Economics   /   Co-distress and asset pricing')
    font(sec.header.paragraphs[0].add_run(running),8,MUT)
    fp=sec.footer.paragraphs[0];fp.alignment=WD_ALIGN_PARAGRAPH.RIGHT;font(fp.add_run(L('西南财经大学　　','SWUFE     ')),8,MUT);fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');fp._p.append(fld)
    def title(k,txt,first=False):
        if not first:doc.add_page_break()
        par(k,9,GREEN,True,False);par(txt,22,INK,True,True)
    def fig(n,w=15.7):
        pp=doc.add_paragraph();pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;pp.add_run().add_picture(str(out/'figures'/(n+'.png')),width=Cm(w))
    def tbl(h,rows,widths=None,size=9.3):
        t=doc.add_table(rows=0,cols=len(h));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
        widths=widths or [1/len(h)]*len(h)
        for col,w in zip(t.columns,widths):col.width=Cm(16.9*w)
        for i,vs in enumerate([h]+rows):
            for j,(cell,s) in enumerate(zip(t.add_row().cells,vs)):
                cell.width=Cm(16.9*widths[j]);p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.LEFT if j==0 else WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_before=Pt(2.5);p.paragraph_format.space_after=Pt(2.5);p.paragraph_format.line_spacing=1
                font(p.add_run(str(s)),size,'FFFFFF' if i==0 else INK,i==0);sh=OxmlElement('w:shd');sh.set(qn('w:fill'),INK if i==0 else ('EFF4F2' if i%2 else 'FFFFFF'));cell._tc.get_or_add_tcPr().append(sh)
    ncap=L('图 1　原始面板。每年仅画模型平均联合概率最高的 8 条边（共 28 条），线宽与概率成正比，两年比例尺相同。','Figure 1. Original panel. Each network shows the eight highest annual mean pair probabilities of 28. Width uses the same linear probability scale in both years.')
    title(L('1　研究动机','1   Motivation'),P[0][0],True);par(P[0][1],13,GREEN,False,False);par(P[0][2]);fig('network',14);foot(ncap);par(P[0][3]);par(P[0][4])
    title(L('1　研究动机 · 文献综述','1   Motivation · Literature'),P[1][0])
    for i in [1,3,5]:par(P[1][i],13,GREEN,True,False);par(P[1][i+1])
    par(P[1][7])
    title(L('2　策略构建','2   Strategy construction'),P[2][0]);par(P[2][1]);par('Sᵢ = E[ peer distress share | stock i in its lower decile ]',12,GREEN,True,False);par(P[2][2]);par(P[2][3]);par(P[2][4]);par(P[2][5])
    foot(L('计量细节：自建市场为上月正市值、形成日有交易的市值加权股票组合减 RF。6 月市值按中位数分组，市净率倒数按 30/70 分位分组，六个组合从 7 月持有并逐月按上月市值加权。SMB 为三个小盘组合均值减三个大盘组合均值；HML 为两高组均值减两低组均值。','Local factors: the market uses lagged-cap weights for active stocks, less RF. June size uses a median split; inverse P/B uses 30/70 breaks. Six groups retain membership from July and use lagged-cap weights each month. SMB averages three small minus three big portfolios; HML averages two high minus two low portfolios.'))
    title(L('3　描述性统计','3   Summary statistics'),P[3][0]);par(P[3][1]);tbl(sh,stats(hist+factors),[.19,.16,.13,.13,.13,.13,.13],8.6);foot(P[3][2]);foot(L('股价取有效复权收盘。RF 为无风险利率；MKT、SMB、HML 分别为市场超额收益、规模和账面价值因子。CH 前缀与 VMG 指外部中国因子。','RF denotes the risk-free return. MKT, SMB and HML denote local excess market, size and book-to-market factors. CH prefixes and VMG denote the external Chinese factor series.'))
    fig('range',15.4);foot(L('图 2　各组持有月的收益分布。横线跨越第 10 至 90 分位，两个标记分别为中位数和均值。','Figure 2. Monthly portfolio return distributions. Bars run from the 10th to the 90th percentile. The two markers show the median and the mean.'))
    title(L('4　原始收益','4   Raw monthly returns'),P[4][0]);par(P[4][1]);tbl(rh,raw);fig('grid',14);foot(L('图 3　25 个单元格的平均次月收益（%）。横向比较处于同一波动层；V1 自身波动最低。每列的五个单元格等权组成表中一个组合。','Figure 3. Mean next-month returns (%) for the 25 cells. Rows hold volatility band fixed; V1 is the least volatile. Each column contributes five equal sleeve weights to the portfolio above.'));par(P[4][2])
    title(L('5　异常收益','5   Abnormal monthly returns'),P[5][0]);tbl(ah,alpha);foot(L('α 的单位为每月 %。所有组合采用相同 288 个持有月。价差直接回归因子，无须重复扣除 RF。','Alpha is in % per month; each regression uses the same 288 months. The spread regression uses H−L directly.'));fig('forest',15.7);foot(L('图 4　价差与异常收益的 95% 区间。圆点为层内市值加权，方点为等权。','Figure 4. Spread estimates and 95% intervals under value weighting (circles) and equal weighting (squares) within each sleeve.'));par(P[5][1]);par(P[5][2]);par(P[5][3])
    title(L('6　进一步分析 · 实施','6   Further analysis · Implementation'),P[6][0]);par(P[6][1]);fig('wealth',16.1);foot(L('图 5　每月调仓的毛净值，以及相对历史高点的回撤。下表按双向成交额扣除成本。','Figure 5. Gross wealth and drawdown from the prior peak. The table deducts costs on both purchases and sales.'));tbl(ch,cost);par(P[6][2]);par(P[6][3])
    title(L('6　进一步分析 · 原论文','6   Further analysis · Original paper'),P[7][0]);par(P[7][1]);par(P[7][2]);tbl(seh,sr);fig('sector',14.2);foot(L('图 6　两组不同成分股中，低、中、高联合压力暴露行业的次月收益。','Figure 6. Next-month returns by sector co-stress exposure in two disjoint stock panels.'));foot(L('CB 为条件伯努利对照。单位为月均毛收益（%），持有期为 2024.02–2025.12。两个面板共享交易日期。','CB is the conditional Bernoulli reference. Entries are mean monthly gross returns (%), February 2024–December 2025. The panels share trading dates.'));par(P[7][3]);par(P[7][4])
    title(L('6　进一步分析 · 结论','6   Further analysis · Interpretation'),L('什么时候赚取这笔收益？','When did the spread pay?'));fig('years',16.25)
    foot(L('图 7　每格为该年 12 个 H−L 月收益的算术均值，以 % 表示。','Figure 7. Each cell is the arithmetic mean monthly H−L return in that calendar year (%).'))
    period=read('periods');tbl([L('持有区间','Holding period'),'N','H−L %','t','Q1 %','Q5 %'],[[f'{a["from"]} / {a["to"]}',int(a.months),fmt(a['H-L']),f'{a.t:.2f}',fmt(a.Q1),fmt(a.Q5)] for _,a in period.iterrows()],[.28,.10,.17,.12,.16,.17])
    par(L('两个不重叠的十二年窗口中，平均收益差均为正，后半段较大。2025 年作为扩展单列；月数很少。风险厌恶者获得的是一种权衡：接受更强的共同下跌暴露，样本中能买到更高的平均收益，但资金曲线的回撤可能加深。','The spread is positive in both non-overlapping twelve-year windows and larger in the second. The 2025 extension adds only twelve observations. A risk-averse investor faces a trade-off: greater exposure to shared losses accompanies higher average returns in this sample and can deepen drawdowns.'))
    par(L('外推边界','Limits of inference'),13,GREEN,True,False);par(L('估值采用收盘成交近似，未建模涨跌停排队、停牌资金锁定、融券成本与交易冲击。低波动层内的倾斜规则属于探索性选择。两个日内面板的行业篮子较小，行业高波动也可能伴随上涨。原论文提升风险预测精度的结论，须与课程回测的收益证据分别解读。','Close execution approximations omit price-limit queues, suspension lockups, borrow fees and impact. The calm-stock tilt is exploratory. The intraday panels use small sector baskets, and sector volatility also captures upside moves. The original gains in forecast accuracy and the course portfolio evidence address distinct outcomes.'))
    title(L('参考资料','Sources'),L('参考文献与数据','References and data'))
    for k,b in enumerate(ref,1):par(f"{k:02d}   {b['authors']} ({b['year']}). {b['title'].replace('PORTFOLIO SELECTION*','Portfolio Selection')}. {b['journal']}.  https://doi.org/{b['doi']}",9.1)
    foot(L('课程资料：Qianqian Du，Financial Economics，Lectures 1–6。第 1 讲涉及指数权重与卖空，第 2 讲联合假设，第 3–4 讲期望效用与分散化，第 5–6 讲 CAPM、组合排序与因子模型。','Course materials: Qianqian Du, Financial Economics, Lectures 1–6. Lecture 1 covers weighting and short sales, Lecture 2 the joint hypothesis, Lectures 3–4 utility and diversification, and Lectures 5–6 CAPM, sorts and factor models.'))
    foot(L('原论文与数据：Joint intraday stress forecasting with count-constrained masked generation，用户提供 ESWA 投稿稿及预测归档。沪深日线来自用户行情档案，CH-3 和 RF 取自 https://en.mingshiim.com/database 。','Research sources: Joint intraday stress forecasting with count-constrained masked generation, supplied ESWA manuscript and forecast archive. Daily returns use the supplied Shanghai–Shenzhen archive. External CH-3 factors and RF: https://en.mingshiim.com/database .'))
    title(L('附录 A','Appendix A'),L('数据快照与小组分工','Data excerpt and group contributions'))
    foot(L('形成月为 2023.12，持有月为 2024.01。按代码升序列出首 12 行。波动以日为单位，市值为亿元。','Formation: December 2023. Holding: January 2024. First twelve rows by ticker. Volatility is daily. Cap is in RMB 100 million.'))
    tbl([L('代码','Ticker'),'S %','σ %',L('波动层','Vol band'),'Q',L('市值','Cap'),L('次月 %','Next %')],[[k,fmt(a.score),fmt(a.vol),int(a.vbin),int(a.group),f'{a.cap/10000:.1f}',fmt(a.raw)] for k,a in snap.iterrows()],[.19,.13,.13,.12,.09,.16,.18],9)
    par(L('组员实际贡献','Actual contributions'),13,GREEN,True,False)
    tbl([L('姓名','Name'),L('学号','Student ID'),L('具体任务与编程负责人','Tasks and programming responsibility'),L('占比 %','Weight %')],[[' ',' ',' ',' '] for _ in range(5)],[.17,.22,.45,.16]);foot(L('由小组按真实分工填写，标明编程负责人，比例合计 100%。','Complete with actual contributions, identify the programmer and ensure weights sum to 100%.'))
    title(L('附录 B','Appendix B'),L('从指标构造到因子回归的主要代码','Main code for signal formation and pricing tests'))
    def code(src,start,end):
        content=(ROOT/'src'/src).read_text(encoding='utf8');piece=content[content.index(start):content.index(end,content.index(start))].strip('\n')
        p=doc.add_paragraph();p.paragraph_format.line_spacing=1.0;font(p.add_run(piece),7.8,INK,False,False,True)
    foot('daily_signal.py');code('daily_signal.py','        x=x[:,keep]','        rows.append')
    foot('portfolios.py');code('portfolios.py',"        d['vbin']","        if hold<=");code('portfolios.py','def fit','def bins')
    foot(L('程序节选。完整脚本另含组内持仓、换手及成本、所有种子回放、行业排序和双语图表。','Excerpts shown. Full scripts include sleeve holdings, turnover and costs, all-seed replay, sector sorts and bilingual figures.'))
    doc.save(out/L('联合下跌与资产定价.docx','Co-distress and asset pricing.docx'))
    slides(lang,out,P,sh,stats,hist,factors,rh,raw,ah,alpha,ch,cost,seh,sr)

from slides import slides
if __name__=='__main__':
    for lang in ['zh','en']:
        make(lang)
        edition(lang)
