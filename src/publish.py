"""Build both paper and presentation editions from the same numerical tables."""
from figures import read,make,ROOT
from content import prose, evidence
from classroom import materials
from classroom_story import story
from classroom_figures import draw
from slides import slides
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
    Z=lang=='zh'
    L=lambda a,b:a if Z else b
    out=ROOT/'deliverables'/lang
    T=materials(lang)
    S=story(lang,T)
    lit=prose['lit'][lang]
    narrative=evidence(lang)
    ref=json.loads((ROOT/'literature/sources.json').read_text(encoding='utf8'))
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
    def table(key,size=10):
        tbl(*T[key],size=size)
    def section(number,heading,first=False):
        title(number,heading,first)
    def head(z,e):
        par(L(z,e),13,GREEN,True,False)
    def note(z,e):
        par(L(z,e))
    def now(i):
        par(S[i][1])
    def chart(name,z,e,width=15.7):
        fig(name,width);foot(L(z,e))
    title(L('金融经济学课程报告　｜　中国 A 股','Financial Economics   /   China A shares'),L('共同下跌风险与低波动投资策略','Co-distress Risk and Low-Volatility Investment Strategies'),True)
    par(L('基于中国 A 股的实证研究','Evidence from the Chinese A-Share Market'),16,GREEN,True)
    head('1　引言与研究动机','1   Introduction and Motivation')
    now(0);now(1)
    head('三个可检验的假说','Three testable hypotheses')
    for z,e in [('H1　在相近的自身波动率下，高共同下跌暴露股票具有较高平均收益。','H1   Among stocks with similar volatility, high co-distress exposure predicts higher mean returns.'),('H2　在低波动股票中考虑共同下跌暴露，可以改善组合的风险收益表现。','H2   Accounting for co-distress within calm stocks can improve the risk–return trade-off.'),('H3　行业联合概率在边际概率及承压行业数之外，为配置提供额外风险信息。','H3   Sector joint probabilities can inform allocation beyond marginal probabilities and the stress-count distribution.')]:note(z,e)
    section('1.1',lit[0])
    for k in [1,3,5]:
        par(lit[k],13,GREEN,True);par(lit[k+1])
    par(lit[7])
    section('2',L('数据与变量构造','Data and Variable Construction'))
    now(2);table('coverage')
    par(narrative['sample']);par(prose['data'][lang][0])
    head('变量的单位与用途','Units and roles')
    tbl([L('变量','Variable'),L('作用','Role')],[
        ['σ, S',L('形成月已知。自身日波动率与条件同跌比例，决定个股分组。','Observed at formation. Daily return volatility and conditional peer loss share rank stocks.')],
        ['MKT, SMB, HML / CH-3',L('当月实现的风险溢价，用于解释收益；CH-3 以 VMG 度量价值。','Realized monthly factor returns for attribution. CH-3 measures value with VMG.')],
        ['LVOL, SEC',L('事后收益。低减高波动股票组合；上月联合压力高减低行业组合。','Realized returns on calm minus volatile stocks and high minus low prior-stress sectors.')],
        ['pᵢ, Sᵢᴬᴵ, P(K≥4)',L('事前信号。边际行业压力、条件共同压力、市场广度告警。','Forecasts of individual sector stress, conditional peer stress and market breadth.')]],widths=[.29,.71],size=10)
    section('2.1',S[3][0]);now(3)
    par('Iᵢd = 1{rᵢd ≤ qᵢ}     ·     Sᵢ = Σd Iᵢd [Σj≠i Iⱼd / max(1, Nᵈ − 1)] / Σd Iᵢd',13,GREEN,True)
    note('qᵢ 是过去 252 日中第 ⌈0.1 nᵢ⌉ 小的有效收益。Nᵈ 是通过历史长度与窗口末日筛选、且在 d 日有有效收益的股票数。缺失股票当日不记坏日，也不进分母。分组再要求形成市值为正。','The threshold is the ceiling of 0.1nᵢ in the ordered valid returns. Nᵈ counts eligible-window stocks observed on day d. Missing peers contribute to neither count. A positive formation-date market cap is required at portfolio sorting.')
    chart('signal_example','图 1　计算示意。方框标出目标股触及自身左尾的两天。','Figure 1. Worked illustration. Outlines mark the target’s two lower-tail days.')
    section('3',L('组合形成与成交时点','Portfolio Formation'));now(4)
    tbl([L('步骤','Step'),L('全市场定价','Full-market pricing'),L('低波动投资','Funded low-volatility strategy')],[
        [L('月末 t','End of t'),L('分五个波动层，每层再分五组。','Form five volatility bands and five exposure groups within each.'),L('最低层冻结名单及市值平方根目标权重。','Freeze the names and square-root cap weights in the calmest band.')],
        [L('月末 t+1','End of t+1'),L('记录第一个月收益。','Record the first holding return.'),L('有当月最后交易日报价才买入，未成交份额留现金。','Trade only if the last session has a quote. Failed entries stay in cash.')],
        [L('月末 t+2','End of t+2'),L('继续滚动排序。','Roll the pricing sort.'),L('记录一个月实际持有收益，现金赚取 RF。','Record the funded return; cash earns RF.')]],widths=[.19,.38,.43],size=10)
    note('每个股票代码在一个月只进入一个单元格。定价组合层内按形成市值加权，五层各占 20%。实际策略直接合并 LV-CD2、3、4，再按形成市值平方根给每只股票加权。整层对照共用交易日、估值、权重函数及收费标准。','Each ticker belongs to one cell per month. Pricing uses formation cap weights within cells and 20% across bands. The funded strategy pools LV-CD2, 3 and 4 before weighting stocks. Its full-band control uses identical dates, valuation, weights and costs.')
    section('4',L('描述性统计','Descriptive Statistics'));par(S[5][1]);head('表 1　变量与持有月收益','Table 1. Signals and holding-month returns');table('stats',9)
    foot(prose['units'][lang]);foot(L('S 为比例 ×100，σ 为日收益标准差 ×100。个股收益只计实际观察，组合中缺失收益以 RF 估值。','S is a percentage share; σ is daily return SD in percent. The stock return row uses observed outcomes; portfolios value missing returns at RF.'))
    section('5',L('原始收益与双重排序','Raw Portfolio Returns'));head('表 2　各层的平均月收益（%）','Table 2. Mean monthly return by volatility band and co-distress (%)')
    table('grid',9);chart('grid','图 2　全市场，2001.01–2024.12；V1 是最低波动层，H−L 等于该行 CD5 减 CD1。','Figure 2. Full market, Jan 2001–Dec 2024. V1 is the calmest band. H−L compares the two endpoints in each row.',14.5);now(6)
    section('5.1',L('从 25 个单元格到五个组合','From 25 cells to five portfolios'));head('表 3　全市场定价组合月收益','Table 3. Monthly pricing portfolio returns')
    table('raw');chart('pricing_bars','图 3　每组持有五个波动层，各层等权。t 值按六阶 HAC 计算。','Figure 3. Each portfolio spans five equally weighted bands. Mean-return t-statistics use six HAC lags.')
    par(narrative['states'])
    section('6',L('风险调整收益','Risk-adjusted Returns'));head('表 4　定价组合月 α（%）及 t 值','Table 4. Monthly pricing alpha (%) and t-statistics');table('alpha',10)
    par('Rₚ − RF = α + βₘ MKT + βₛ SMB + βᵥ HML + ε',13,GREEN,True)
    note('单个多头组合以月超额收益为因变量；高减低直接回归价差。所有长期回归使用带有限样本修正的 Newey–West 六阶标准误。CAPM 只保留市场项。','Long portfolios enter as excess returns. Self-financing spreads enter directly. Long-history regressions use six-lag Newey–West errors with a finite-sample correction. CAPM retains the market term alone.')
    now(7);par(narrative['match']);chart('forest','图 4　2001–2024 全市场高减低价差的月均及各模型 α，误差棒为 95% HAC 区间。','Figure 4. Monthly spread and model alpha, full market 2001–24. Bars show 95% HAC intervals.',12)
    section('7',L('低波动投资策略与表现','Trading Strategy and Performance'));now(8)
    head('表 5A　扣费后的多头组合与市场','Table 5A. Funded portfolios and the market');table('perf',9)
    head('表 5B　成交、净值和风险调整收益','Table 5B. Trading, wealth and risk-adjusted return');table('cost',9)
    foot(L('¹ 市场为当地市值加权市场毛收益，未模拟交易费用。2001.02–2024.12，287 个月。Sharpe 为月超额收益均值除以其标准差再乘 √12。成交额为买卖绝对金额之和占期初净值的比例。','¹ The local value-weighted market is a gross reference. Feb 2001–Dec 2024, 287 months. Sharpe uses mean monthly excess return divided by its SD, annualized by √12. Traded value includes buys and sells relative to opening wealth.'))
    section('7.1',S[9][0]);chart('funded_nav','图 5　一期前净值为 1，回撤相对含初始值的历史最高点计算。','Figure 5. Wealth starts at one. Drawdowns use the running peak including initial wealth.');now(9)
    spread=read('funded_spreads').mean(numeric_only=True)*100
    par(L(f'最低波动层内的月均毛价差为 {spread.gross_HL:.3f}%。两个已扣费多头收益相减为 {spread.net_long_difference:.3f}%。若各做一个单位多头和空头，并按两侧实际成交额都扣费，理论价差为 {spread.theoretical_HL:.3f}%。借券费、保证金与融券可得性还需另行建模。',f'Within the calmest band the gross spread averages {spread.gross_HL:.3f}% per month. Subtracting two net long returns gives {spread.net_long_difference:.3f}%. Charging both traded legs of a unit-long/unit-short spread gives {spread.theoretical_HL:.3f}%. Borrow fees, margin and short availability are outside this calculation.'))
    par('Rᴺᴱᵀ = x(1 + Rᴳᴿᴼˢˢ) − 1     ·     x = 1 − c Σᵢ |x wᵢ − vᵢ|',12,GREEN)
    foot(L('v 为上期持仓按收益漂移后的期初权重，w 为费后目标权重。理论双腿价差 = 毛价差 − c ×（多侧成交额 + 空侧成交额）。','v is the drifted opening weight and w the post-cost target. The theoretical spread equals the gross spread less the fee times the sum of both sleeve trades.'))
    section('8',L('稳健性与经济解释','Robustness and Economic Interpretation'));head('表 6　分期、成本及权重敏感性（年化复利 %）','Table 6. Geometric annual returns by period, fee and weighting (%)');table('robust',9)
    foot(L('分期及成本行采用市值平方根；权重行按 10 bp。2025 年为单列扩展。后半段已用于历史策略比较。','Period and fee rows use square-root cap; weight rows assume 10 bp. The 2025 extension is shown separately. The later historical half was visible during strategy selection.'))
    head('表 7　市场状态与月均收益（%）','Table 7. Mean monthly returns by market state (%)');table('stress',9)
    foot(L('压力是这 287 个月内 MKT 最差的十分位数，共 29 个月，属于事后诊断。','Stress is the bottom market-excess-return decile in these 287 months, giving 29 months. It is an ex-post diagnostic.'))
    section('8.1',S[10][0]);table('models');now(10)
    a=read('course_evaluation');active=a.loc['middle-band'];risk=a.loc['middle']
    par(L(f'策略相对完整低波动层的月主动收益为 {100*active.net_mean:.3f}%（t={active.net_t:.2f}）。主动 FF3 α 为 {100*active.FF3:.3f}%（t={active.FF3_t:.2f}），主动 CH-3 α 为 {100*active.CH3:.3f}%（t={active.CH3_t:.2f}）。按第 4 讲 RAP 方法，把策略缩放到基准波动率，同风险月收益差为 {100*risk.rap_minus_band:.3f} 个百分点。',f'Against the full band the strategy earns {100*active.net_mean:.3f}% per month (t={active.net_t:.2f}). Active FF3 alpha is {100*active.FF3:.3f}% (t={active.FF3_t:.2f}); active CH-3 alpha is {100*active.CH3:.3f}% (t={active.CH3_t:.2f}). At benchmark volatility the Lecture 4 RAP comparison gives {100*risk.rap_minus_band:.3f} percentage points per month.'))
    note('LVOL 是使用相同滞后和市值平方根权重产生的低波动层减高波动层的毛收益。策略持有低波动股票，因此去掉该风格溢价后，截距变小有明确的组合含义。','LVOL is the realized gross return on the lowest minus highest volatility band, using the same execution lag and square-root cap weights. The strategy owns low-volatility stocks, so controlling for this return reduces its intercept.')
    section('9',L('拓展：行业联合压力预测','Extension: PairMask and Joint Sector Stress'));now(11);par(narrative['train'])
    par('Sᵢᴬᴵ = Σd Σj≠i Pᵈ(Xᵢ=1, Xⱼ=1) / [7 Σd Pᵈ(Xᵢ=1)]',13,GREEN,True)
    chart('joint_network','图 6　2024 年原始面板。节点旁标注边际概率，线宽表示行业对的平均联合概率。','Figure 6. Original panel, 2024. Labels give marginal probabilities; edge width shows mean pair probability.',14)
    net=read('network_example'); edges=net.reset_index()
    example=[]
    for center in range(8):
        edges2=[(int(x.j if x.i==center else x.i),x.pm_j if x.i==center else x.pm_i,x.pm) for x in edges.itertuples() if center in (x.i,x.j)]
        example.extend((abs(a[2]-b[2]),center,a,b) for i,a in enumerate(edges2) for b in edges2[:i] if abs(a[1]-b[1])<.01)
    _,ctr,a0,b0=max(example);sectors=L(['石油','钢铁','工程机械','家电','白酒','医药','通信','电力'],['Oil','Steel','Machinery','Appliances','Spirits','Pharma','Telecom','Power'])
    foot(L(f'{sectors[a0[0]]}与{sectors[b0[0]]}压力概率相近（{a0[1]:.1%}、{b0[1]:.1%}），与{sectors[ctr]}同受压力的概率却为 {a0[2]:.1%}、{b0[2]:.1%}。',f'{sectors[a0[0]]} and {sectors[b0[0]]} have similar marginals ({a0[1]:.1%}, {b0[1]:.1%}), yet their joint probabilities with {sectors[ctr]} are {a0[2]:.1%} and {b0[2]:.1%}.'))
    section('9.1',S[12][0]);now(12)
    note('A 为行业过去 12 个已完成月份波动率倒数，窗口截至形成月的前一月。B、C、D 分别乘以 1 减边际压力、条件伯努利条件暴露、PairMask 条件暴露，再归一。行业内两股各半，两个面板各半。2024.02–2025.12，按成交额扣 10 bp。','A uses inverse volatility of the prior twelve sector returns ending before the formation month. B, C and D multiply A by one minus marginal stress, conditional Bernoulli peer stress or PairMask peer stress, then normalize. Stocks split sector weight equally and panels split capital equally. Returns cover Feb 2024–Dec 2025 at 10 bp per unit traded.')
    table('ai',9);foot(L('压力月取同期市场最弱五分之一。C 保持承压行业数分布，是检验联合身份信息的直接对照。','Stress months are the weakest market quintile. C retains the count distribution and controls for the breadth of stress.'))
    panelrows=read('ai_paired').reset_index().query("budget=='full' and panel!='composite'")
    foot(L('分面板 D−C 月均（bp）：','Panel-specific monthly D−C (bp): ')+', '.join(f'{k.panel} {k.D_minus_C*10000:+.2f}' for k in panelrows.itertuples()))
    head('市场告警与同平均仓位对照','Market alerts and matched mean equity exposure');table('budget',9)
    note('动态告警把股票仓位设为 1 − P(K≥4)，其余赚 RF。恒定仓位取同期间平均值，仅用于归因。SEC 是按上月预测排序的高减低行业当月收益，属于事后归因。只有 23 个月的含 SEC 回归是探索性描述。','Alert equity equals one minus P(K≥4), with cash earning RF. Constant exposure matches the sample-average alert allocation and is a diagnostic. SEC is the realized high-minus-low sector return following a prior-month forecast sort. Regressions including SEC cover just 23 months.')
    extra=read('risk_exposures').iloc[-1]
    foot(L(f'23 个月探索性归因：将告警按 10 个百分点计量，系数 {extra.A10:.4f}，SEC 的系数 {extra.sector_HL:.3f}。同期实现的 SEC 仅在回归中使用。',f'Exploratory 23-month attribution: the alert coefficient per ten percentage points is {extra.A10:.4f}; the SEC loading is {extra.sector_HL:.3f}. Realized SEC enters only for attribution.'))
    section('10',L('结论与研究局限','Conclusion and Limitations'));now(13);par(S[10][1])
    note('入场报价和月末估值无法重建逐笔可成交性。历史 ST/PT 标签、完整退市处置及退市回收额未获验证；长期结果可能受行情档案覆盖影响。缺失行情按 RF 处理会低估某些损失。限价、冲击成本、个股印花税率变化及融券约束可能改变实际净收益。','Closing quotes approximate execution. Historical ST/PT flags, exhaustive delisting coverage and recoveries are unverified. Pricing missing holding returns at RF may understate losses. Price limits, market impact, historical stamp-duty changes and stock borrowing can affect realized results.')
    note('研究设计把长期资产定价、可投资多头规则与行业预测放在不同样本上检验。持续检验中间三组和行业配置需要未来月份，同时冻结选股、费用和风险预算。','The long stock sort, the funded rule and the sector extension answer related questions on different samples. New calendar months with frozen selection, costs and risk budgets would test whether the observed differences persist.')
    section(L('参考文献','References'),L('研究与数据来源','Research and data sources'))
    for q in ref:foot(f"{q['authors']} ({q['year']}). {q['title'].strip('*')}. {q['journal']}. doi.org/{q['doi']}")
    foot(L('课程资料：金融经济学第 1–6 讲。行情：本地沪深 A 股历史报价档案。外部因子及 RF：Mingshi 中国股票因子数据库。行业预测：小组冻结的三种子行业压力实验。','Course materials: Financial Economics, Lectures 1–6. Quotes: local historical A-share archive. External factors and RF: Mingshi China equity factor database. Forecasts: the group’s frozen three-seed sector experiment.'))
    section(L('附录 A','Appendix A'),L('真实形成记录与小组分工','Actual formation records and group contributions'))
    sn=read('snapshot');tbl([L('代码','Ticker'),'S %','σ %','V','CD',L('市值/万元','Cap / 10k CNY'),L('收益 %','Return %')],[[k,*[f'{100*x[c]:.2f}' for c in ['score','vol']],str(int(x.vbin)),str(int(x.group)),f'{x.cap:,.0f}',f'{100*x.raw:.2f}'] for k,x in sn.iterrows()],size=8.3)
    foot(L('2023 年 12 月末形成；收益是 2024 年 1 月实际复权收益。按代码顺序列出 12 行。','Formed at end-Dec 2023; the outcome is the Jan 2024 adjusted-price return. First twelve tickers in code order.'))
    head('成员实际贡献（提交前据实填写）','Group contributions (complete before submission)')
    tbl([L('姓名','Name'),L('学号','Student ID'),L('工作','Work'),L('编程负责人','Programming lead'),L('占比','Share %')],[[' ',' ',' ',' ',' '] for _ in range(5)],size=9)
    section(L('附录 B','Appendix B'),L('主要分析程序节选','Main analysis code'))
    for filename,start,end in [('daily_signal.py','        x=x[:,keep]','        rows.append'),('portfolios.py',"        d['vbin']","        if hold<="),('execution.py','def settle_arrays','def cost_columns'),('portfolios.py','def fit','def bins')]:
        foot(filename)
        src=(ROOT/'src'/filename).read_text(encoding='utf8')
        excerpt=src[src.index(start):src.index(end,src.index(start))].strip('\n')
        pp=doc.add_paragraph();pp.paragraph_format.line_spacing=1.;font(pp.add_run(excerpt),7.3,INK,False,False,True)
    doc.save(out/L('联合下跌与资产定价.docx','Co-distress and asset pricing.docx'))
    slides(lang,out,S,T)

if __name__=='__main__':
    for lang in ['zh','en']:
        draw(lang)
        edition(lang)
