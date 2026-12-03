"""Build both paper and presentation editions from the same numerical tables."""
from figures import read,make,ROOT
from content import text
from strategy_exhibit import exhibits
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
    x = exhibits(Z)
    d=read('descriptive');e=read('regressions');snap=read('snapshot')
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
    title(L('2.1　样本与排序指标','2.1   Sample and sorting signal'),P[2][0]);par(P[2][1]);par('Sᵢ = E[ 同伴坏日占比 | 股票 i 处于自身左尾 ]' if Z else 'Sᵢ = E[ peer distress share | stock i in its lower decile ]',12,GREEN,True,False);par(P[2][2]);par(P[2][3]);par(P[2][4]);par(P[2][5])
    foot(L('计量细节：自建市场为上月正市值、形成日有交易的市值加权股票组合减 RF。6 月市值按中位数分组，市净率倒数按 30/70 分位分组，六个组合从 7 月持有并逐月按上月市值加权。SMB 为三个小盘组合均值减三个大盘组合均值；HML 为两高组均值减两低组均值。','Local factors: the market uses lagged-cap weights for active stocks, less RF. June size uses a median split; inverse P/B uses 30/70 breaks. Six groups retain membership from July and use lagged-cap weights each month. SMB averages three small minus three big portfolios; HML averages two high minus two low portfolios.'))
    title(L('2.2　组合形成与执行','2.2   Portfolio formation and execution'),L('从排序到一张可执行的持仓表','From the sort to a funded portfolio'))
    par(L('先用全市场的 5×5 排序识别风险补偿，再研究只做多的投资者能如何持有。实施组合限制在最低波动层，取共同下跌暴露的第 2、3、4 组，合并后按每只股票市值的平方根加权。全部持仓资金之和为一。整层基准购买同层全部股票，沿用相同权重公式。','The market-wide 5×5 sort identifies a return spread. The funded strategy starts in the lowest volatility band and pools its second, third and fourth exposure quintiles. Weight each stock by the square root of its capitalization and normalize to one. The full-band benchmark holds all five groups with the same weighting formula.'))
    tbl([L('时点','Date'),L('可用信息与交易','Information and transaction')],[[L('12 月末','December close'),L('用过去 252 个交易日及当日市值确定股票名单、组别和目标权重。','Use the prior 252 sessions and current cap to freeze names, groups and target weights.')],[L('1 月末','January close'),L('按上月名单调仓。该日无有效报价的目标权重留在现金。','Trade the December list. Target allocations without a valid close remain in cash.')],[L('2 月','February'),L('计入 1 月末至 2 月末的持有收益。现金按月度 RF 计息。','Book the January-to-February holding return. Cash earns monthly RF.')]], [.22,.78],10.2)
    par(L('基础定价检验从形成月末计价；实施检验让名单多等一个整月才成交。两套检验的首个持有月相差一个月，各自的对照组合与其逐月匹配。成本按目标权重与上期持仓漂移权重之差的绝对值之和计收，初次建仓也计费。10 bp 表示每成交一万元扣十元，买入和卖出各计一次。','The pricing test starts at the formation close. For implementation the list waits a full month before trading. Their first holding months differ by one month. Each benchmark matches its strategy month for month. Costs apply to total absolute changes from drifted equity weights, including initial purchases. Ten basis points costs ten currency units per ten thousand bought or sold.'))
    par(L('PairMask 在行业层面提供另一组可交易的排序。每天 14:00 记录八个行业未来一小时承压的联合概率；按月聚合后，于次月比较低、中、高暴露行业篮子。该模型覆盖 2024–2025 年，单独检验行业分散化。','At the sector level, PairMask estimates eight industries’ joint next-hour stress probabilities at 14:00 each day. Aggregate them monthly and compare low-, medium- and high-exposure baskets over the following month. The model supplies a separate diversification test in 2024–25.'))
    title(L('3　描述性统计','3   Summary statistics'),P[3][0]);par(P[3][1]);foot(L('表 1　股票—月与组合—月的描述统计','Table 1. Stock-month and portfolio-month summary statistics'));tbl(sh,stats(hist+factors),[.19,.16,.13,.13,.13,.13,.13],8.6);foot(P[3][2]);foot(L('股价取有效复权收盘。RF 为无风险利率；MKT、SMB、HML 分别为市场超额收益、规模和账面价值因子。CH 前缀与 VMG 指外部中国因子。','RF denotes the risk-free return. MKT, SMB and HML denote local excess market, size and book-to-market factors. CH prefixes and VMG denote the external Chinese factor series.'))
    fig('range',13.8);foot(L('图 2　各组持有月的收益分布。横线跨越第 10 至 90 分位，两个标记分别为中位数和均值。','Figure 2. Monthly portfolio return distributions. Bars run from the 10th to the 90th percentile. The two markers show the median and the mean.'))
    title(L('4　原始收益','4   Raw monthly returns'),P[4][0]);par(P[4][1]);foot(L('表 2　五组投资组合与 H−L 的原始月收益','Table 2. Monthly raw returns on five portfolios and H−L'));tbl(rh,raw);fig('grid',14);foot(L('图 3　25 个单元格的平均次月收益（%）。横向比较处于同一波动层；V1 自身波动最低。每列的五个单元格等权组成表中一个组合。','Figure 3. Mean next-month returns (%) for the 25 cells. Rows hold volatility band fixed; V1 is the least volatile. Each column contributes five equal sleeve weights to the portfolio above.'));par(P[4][2])
    title(L('5　异常收益','5   Abnormal monthly returns'),P[5][0]);foot(L('表 3　月度异常收益与六阶 HAC t 值','Table 3. Monthly abnormal returns and six-lag HAC t-statistics'));tbl(ah,alpha);foot(L('α 的单位为每月 %。所有组合采用相同 288 个持有月。价差直接回归因子，无须重复扣除 RF。','Alpha is in % per month; each regression uses the same 288 months. The spread regression uses H−L directly.'));fig('forest',15.7);foot(L('图 4　价差与异常收益的 95% 区间。圆点为层内市值加权，方点为等权。','Figure 4. Spread estimates and 95% intervals under value weighting (circles) and equal weighting (squares) within each sleeve.'));par(P[5][1]);par(P[5][2]);par(P[5][3])
    title(L('6.1　个股横截面检验','6.1   Cross-sectional evidence'),L('收益差能否在个股之间看到？','Does the premium appear across individual stocks?'))
    par(L('组合回归问的是收益差由哪些共同因子解释。我们进一步使用 Fama–MacBeth（1973）方法，逐月将个股次月收益对形成月的共同下跌暴露、自身波动和总市值的横截面百分位秩同时回归。每个月都有独立截距；最后在时间序列上平均斜率。表内将斜率乘以 0.8，读作同月从第 10 到第 90 百分位的预测收益差。','Following Fama and MacBeth (1973), regress individual next-month returns each month on the contemporaneous cross-sectional ranks of co-distress, volatility and capitalization measured at formation. Each monthly regression has its own intercept. Average slopes across the 288 cross sections. Multiplying each slope by 0.8 gives the predicted return difference between the 10th and 90th percentiles, holding the other two ranks fixed.'))
    foot(L('表 4　个股特征从 P10 到 P90 的收益差','Table 4. Stock-level return differences from P10 to P90'));tbl([L('形成月变量','Formation variable'),L('次月差异 %','Next-month gap %'),'HAC t'],x['fm'],[.44,.34,.22],11)
    par(L('持有其他特征不变，从低暴露移到高暴露对应次月收益提高 0.24 个百分点（t = 1.85）。规模与波动率的斜率均为负。共同下跌风险与收益之间存在正向联系，但市场对一单位风险给出多少补偿，估计误差仍大。这也解释了为什么实际配置要单独计算集中度、复利和成本。','Moving from low to high co-distress predicts 0.24 percentage points more next month (t = 1.85), conditional on size and volatility. Both control slopes are negative. The cross section associates shared downside with higher returns, but gives an imprecise price for that exposure. Concentration, compounding and turnover can change which portfolio an investor prefers.'))
    foot(L('每只股票在当月回归中等权，缺失次月收益剔除。因月内无风险收益对个股相同，含截距的原始收益和超额收益回归给出相同斜率。t 值采用月斜率序列的六阶 Newey–West 标准误。','Each stock has equal weight within its month; observations with missing outcomes are omitted. Subtracting the same monthly RF changes only the intercept. Inference uses six-lag Newey–West errors on the series of monthly slopes.'))
    title(L('6.2　多头策略回测','6.2   Long-only backtest'),L('每投入 1 元，扣费后留下多少？','What did one unit of capital earn after costs?'))
    par(P[6][1]);fig('wealth',15.8);foot(L('图 5　2001.02–2024.12，287 个持有月。每成交 1 元扣 10 bp。下图从历史净值高点计算回撤。','Figure 5. February 2001–December 2024, 287 holding months, at 10 bp per unit traded. Drawdown is relative to the historical net wealth peak.'))
    foot(L('表 5　相同成交条件下的多头组合','Table 5. Long portfolios with matched execution'));tbl([L('组合及权重','Portfolio and rule'),L('终值','Wealth'),L('年化 %','CAGR %'),L('最大回撤 %','Max DD %'),L('夏普','Sharpe')],x['impl'],[.38,.13,.16,.19,.14],9.4)
    par(P[6][2]);foot(L('夏普比率以扣费后月收益减 RF 计算并年化。交易成本加倍至 20 bp 时，中间三组终值为 10.29，年化 10.24%。','Sharpe ratios annualize monthly net excess returns over RF. At 20 bp the middle-three portfolio ends at 10.29, a 10.24% annualized return.'))
    title(L('6.3　归因与稳健性','6.3   Attribution and robustness'),L('选股、加权和控仓各自改变什么？','What changes with selection, weighting and risk limits?'))
    par(L('表中五组均属于最低波动层，同样延迟入场、平方根加权并扣除 10 bp。中间三组合并后重新按平方根分配，表底的策略减整层是同权重选股检验。H−L 是两条扣费后多头收益序列之差，未计融券费。','All five groups belong to the lowest volatility band, with the same entry lag, square-root weighting and 10 bp cost. The middle three are pooled and reweighted at the stock level. Strategy minus band isolates selection with the same weighting. H−L is a difference of two net long returns, before any stock-borrow fee.'))
    foot(L('表 6　实施组合的扣费后月收益与截距','Table 6. Implementation portfolios after costs'));tbl([L('组合','Portfolio'),L('月净 %','Net %'),'t','FF3 α %','t','CH-3 α %','t'],x['prices'],[.24,.13,.10,.16,.10,.17,.10],9)
    par(P[6][3]);foot(L('表 7　两段历史样本与 2025 年扩展期','Table 7. Two historical windows and the 2025 extension'));tbl([L('持有期','Window'),'N',L('策略年化 %','Strategy %'),L('整层年化 %','Band %'),L('策略回撤 %','Max DD %')],x['windows'],[.31,.08,.20,.20,.21],9)
    par(L('若更重视回撤，参考 Moreira 与 Muir（2017）的风险管理思路，将股票仓位设为 min(1, 15% / 过去 12 个月年化波动)，余额持有 RF。估计窗口截止信号月，记录不足时全仓。最大回撤从 59.93% 降至 39.21%，代价是年化收益由 10.84% 降到 9.13%。','For a drawdown-sensitive investor, a risk limit motivated by Moreira and Muir (2017) sets equity exposure to min(1, 15% / trailing 12-month annualized volatility), with the rest earning RF. The return window ends in the signal month. Before sufficient history accrues the portfolio stays fully invested. Maximum drawdown falls from 59.93% to 39.21%, while annualized return falls from 10.84% to 9.13%.'))
    title(L('6.4　行业联合压力检验','6.4   Sector stress'),P[7][0]);par(P[7][1]);par(P[7][2]);foot(L('表 8　按模型预测的共同行业压力分组','Table 8. Sector returns sorted on predicted joint stress'));tbl(seh,sr);fig('sector',14.2);foot(L('图 6　两组不同成分股中，低、中、高联合压力暴露行业的次月收益。','Figure 6. Next-month returns by sector co-stress exposure in two disjoint stock panels.'));foot(L('CB 为条件伯努利对照。单位为月均毛收益（%），持有期为 2024.02–2025.12。两个面板共享交易日期。','CB is the conditional Bernoulli reference. Entries are mean monthly gross returns (%), February 2024–December 2025. The panels share trading dates.'));par(P[7][3]);par(P[7][4])
    title(L('6.5　波动风险归因','6.5   Attributing volatility risk'),L('三因子截距中有多少是低波动暴露？','How much of three-factor alpha is low-volatility exposure?'))
    par(L('个股的 σ 是过去 252 个交易日的日收益标准差，决定股票进入哪个波动层。共同下跌比例 S 决定层内的排序。为了检验投资者获得的收益中有多少来自低波动风格，我们把最低与最高波动层各构造为一条多头收益序列，取两者之差，记作 LVOL。两端均按市值平方根加权，名单形成后等待一个整月执行。因子使用毛收益，策略使用扣除 10 bp 交易成本后的收益。','Each stock’s trailing 252-session daily return standard deviation determines its volatility band. Its co-distress share S determines its rank within the band. To measure the return to low-volatility exposure, construct a square-root-cap-weighted portfolio in each of the calmest and most volatile bands and subtract the latter return from the former. Both enter one month after signal formation. LVOL uses gross returns; the funded strategy deducts 10 bp per unit traded.'))
    par(L('287 个月的拟合方程（月收益均用百分数）','Fitted equation over 287 months (monthly returns in percent)'),12,GREEN,True,False)
    par('Rₚ − RF = 0.076% + 0.962 MKT + 0.495 SMB + 0.131 HML + 0.294 LVOL + ε',11)
    tbl([L('月数','Months'),L('解释变量','Specification'),L('截距 %','Intercept %'),'HAC t',L('调整 R² %','Adj. R² %')],x['risk_rows'],[.12,.31,.19,.16,.22],9.5)
    par(L('同一 287 个月内，低波动减高波动每取得 1 个百分点的额外收益，策略超额收益平均高 0.294 个百分点（t = 8.49）。引入 LVOL 后，截距由 0.295% 降至 0.076%（t = 0.82）。低波动暴露解释了先前三因子模型留在截距中的大部分收益。LVOL 的多头腿与策略共享低波动股票池；这项归因衡量风格重叠。','Within the same 287 months, one percentage point of low-minus-high volatility return accompanies 0.294 points more strategy excess return, conditional on FF3 (t = 8.49). Adding LVOL cuts monthly alpha from 0.295% to 0.076% (t = 0.82). The low-volatility leg shares the strategy’s stock universe by design, so the loading measures their style overlap.'))
    foot(L('前两行覆盖 2001.02–2024.12；后三行限定到共同有模型预测的 2024.02–2025.12。末行另含上月市场压力告警与当月行业压力组合价差，下页给出定义。','First two rows: February 2001–December 2024. Last three: February 2024–December 2025 with matched model coverage. The final row adds the prior-month alert and current sector spread, defined on the next page.'))
    title(L('6.6　市场与板块压力','6.6   Market and sector stress'),L('同一个联合分布怎样给出两种风险量？','Two risk measures from one joint distribution'))
    par(L('令 Yᵢ 表示行业 i 下一小时的实现波动超过该行业、同时段训练期的第 80 百分位，K 为八个行业中承压的个数。市场压力状态 A = P(K ≥ 4)：告警概率越高，越可能同时有至少一半行业承压。这里的“市场”指八行业面板。每天取 14:00 的预测，先在月内平均，再对两套面板等权。','Let Yᵢ indicate next-hour realized volatility above sector i’s training-period 80th percentile for that clock time. K counts stressed sectors. The broad-stress alert A = P(K ≥ 4) measures the chance that at least half the eight-sector panel is stressed. Use one 14:00 forecast per day, average within month and give each panel equal weight.'))
    fig('stress_factors',14.4)
    foot(L('上图为两面板平均告警概率，下图为各行业承压时其余七个行业的平均条件压力比例；横轴是形成月。','Top: mean panel alert probability. Bottom: each sector’s conditional share of peers under stress, averaged across panels. Dates are formation months.'))
    par(L('对每个板块，保留边际概率 pᵢ = P(Yᵢ = 1) 与配对概率 pᵢⱼ。行业暴露 Cᵢ = ∑日∑ⱼ≠ᵢ pᵢⱼ / (7 ∑日 pᵢ)。各面板月末按 Cᵢ 排序，用最高两行业减最低两行业的次月毛收益构造 SEC。两个面板等权。在 23 个重叠持有月内，控制 FF3 与 LVOL 后，上月 A 高 10 个百分点，策略当月超额收益平均低 0.312 个百分点；SEC 当月高 1 个百分点，策略超额收益平均高 0.152 个百分点。','For each sector retain its marginal pᵢ and pair probabilities pᵢⱼ. Define Cᵢ as the sum of all seven pair probabilities across formation days divided by seven times the sum of its own marginal. SEC is the next-month gross return of the two highest Cᵢ sectors minus the two lowest, averaged across panels. In 23 overlapping holding months, conditional on FF3 and LVOL, a ten-point rise in the prior alert corresponds to 0.312 percentage points less excess return. One point of concurrent SEC corresponds to 0.152 points more.'))
    foot(L('A 是事前概率，SEC 是按事前信号组建的组合在当月实现的价差。该短窗口有 6 个解释量、16 个残差自由度，仅作样本内归因。两个模型量均未用于改变长期多头策略持仓。','A is an ex-ante probability. SEC is a contemporaneous realized spread formed on prior information. With six regressors and 16 residual degrees of freedom this is in-sample attribution. Neither model measure drives the long-history stock positions.'))
    title(L('7　结论','7   Conclusions'),L('什么时候赚取这笔收益？','When did the spread pay?'));fig('years',16.25)
    foot(L('图 7　每格为该年 12 个 H−L 月收益的算术均值，以 % 表示。','Figure 7. Each cell is the arithmetic mean monthly H−L return in that calendar year (%).'))
    period=read('periods');foot(L('表 9　全市场基础排序的分期表现','Table 9. Subperiod results for the market-wide sort'));tbl([L('持有区间','Holding period'),'N','H−L %','t','Q1 %','Q5 %'],[[f'{a["from"]} / {a["to"]}',int(a.months),fmt(a['H-L']),f'{a.t:.2f}',fmt(a.Q1),fmt(a.Q5)] for _,a in period.iterrows()],[.28,.10,.17,.12,.16,.17])
    par(L('两个不重叠的十二年窗口中，平均收益差均为正，后半段较大。2025 年作为扩展单列；月数很少。风险厌恶者获得的是一种权衡：接受更强的共同下跌暴露，样本中能买到更高的平均收益，但资金曲线的回撤可能加深。','The spread is positive in both non-overlapping twelve-year windows and larger in the second. The 2025 extension adds only twelve observations. A risk-averse investor faces a trade-off: greater exposure to shared losses accompanies higher average returns in this sample and can deepen drawdowns.'))
    par(L('对多头投资者而言，价格补偿只回答了选择问题的一半。最低波动层中，极高暴露组扣费终值为 9.07，中间三组为 11.73。中间三组的波动风险预算版本终值降为 8.08，但最大回撤少了约 21 个百分点。收益、集中度和可承受损失共同决定了适合哪种持仓。','For a long-only investor, compensation for co-distress is only part of the decision. Within the calmest band the highest-exposure group ended at 9.07 after costs, versus 11.73 for the middle three. Applying the risk budget to the latter reduced terminal wealth to 8.08 and maximum drawdown by about 21 percentage points. The choice depends on both concentration and the losses the investor can bear.'))
    par(L('估值与交易假设','Valuation and trading assumptions'),13,GREEN,True,False);par(L('估值采用收盘成交近似，未计涨跌停排队、停牌退出延迟、融券及市场冲击，适合解释小额组合的历史模拟。中间三组规则来自组内历史比较。两个日内面板的行业篮子较小，行业高波动也可能伴随上涨。行业结果描述联合高波动的配置价值，股票收益结果描述共同下跌的风险补偿。','Close execution approximations omit price-limit queues, suspension lockups, borrow fees and impact. The middle-three screen was developed after comparing the constituent groups. The intraday panels use small sector baskets, and sector volatility also captures upside moves. Sector co-volatility and stock co-declines carry distinct economic meanings.'))
    title(L('参考资料','Sources'),L('参考文献与数据','References and data'))
    for k,b in enumerate(ref,1):par(f"{k:02d}   {b['authors']} ({b['year']}). {b['title'].replace('PORTFOLIO SELECTION*','Portfolio Selection')}. {b['journal']}.  https://doi.org/{b['doi']}",9.1)
    foot(L('课程资料：Qianqian Du，Financial Economics，Lectures 1–6。第 1 讲涉及指数权重与卖空，第 2 讲联合假设，第 3–4 讲期望效用与分散化，第 5–6 讲 CAPM、组合排序与因子模型。','Course materials: Qianqian Du, Financial Economics, Lectures 1–6. Lecture 1 covers weighting and short sales, Lecture 2 the joint hypothesis, Lectures 3–4 utility and diversification, and Lectures 5–6 CAPM, sorts and factor models.'))
    foot(L('研究资料：小组 PairMask 模型与逐时预测归档（Joint intraday stress forecasting with count-constrained masked generation）；沪深股票日线与复权因子。CH-3 和 RF 取自 https://en.mingshiim.com/database 。','Research materials: our PairMask model and forecast archive (Joint intraday stress forecasting with count-constrained masked generation); Shanghai and Shenzhen daily prices and adjustment factors. External CH-3 factors and RF: https://en.mingshiim.com/database .'))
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
    foot('implementation.py');code('implementation.py','                capital =','                # A failed entry')
    foot(L('程序节选。完整脚本另含组内持仓、换手及成本、所有种子回放、行业排序和双语图表。','Excerpts shown. Full scripts include sleeve holdings, turnover and costs, all-seed replay, sector sorts and bilingual figures.'))
    title(L('附录 C　样本与课程评估','Appendix C   Sample and course evaluation'),L('有多少只股票进入了检验？','How many stocks entered the tests?'))
    tbl([L('样本','Sample'),L('月数','Months'),L('不同代码','Distinct'),L('每月最少','Min/mo'),L('中位数','Median'),L('最多','Max/mo')],x['coverage'],[.25,.12,.18,.15,.15,.15],10)
    par(L('基础排序按形成日取可用股票，2001.01–2024.12 共 644,307 个股票—月。同一只股票跨月只计一个不同代码。最后一个定价月有 5,039 只。多头策略等待一个月执行，2001.02–2024.12 共 75,552 个已成交持仓记录，最后一个月持有 603 只。行业模型另用八个行业，每套 16 只、两套合计 32 只不同股票。其推断范围是这两个行业面板。','The pricing sort contains 644,307 stock-months over January 2001–December 2024. Distinct counts deduplicate tickers across months. Its final month has 5,039 names. The funded portfolio enters a month later and records 75,552 stock-month positions from February 2001 through December 2024, ending with 603 stocks. The eight-sector model uses two disjoint 16-stock panels. Its inference applies to those panels.'))
    par(L('第 4 讲第 47 页：在同样波动率下比较收益','Lecture 4, p. 47. Compare at equal volatility'),14,GREEN,True,False)
    par(L('以整个低波动层为基准，策略与基准扣费后年化波动为 25.28% 和 23.70%，课堂定义下年化夏普为 0.447 和 0.418。用课件的 Modigliani–Modigliani 方法，以无风险资产将策略缩放至基准波动，RAP = 平均 RF +（策略月均收益 − 平均 RF）× 基准月波动 / 策略月波动。策略的同风险月均收益为 1.063%，基准为 1.007%，差额为每月 0.056 个百分点。','Against the entire low-volatility band, net annualized volatility is 25.28% for the strategy and 23.70% for the benchmark. Annualized Sharpe ratios using the lecture convention are 0.447 and 0.418. The Modigliani–Modigliani risk-adjusted performance measure scales the strategy to benchmark risk using the risk-free asset. RAP = mean RF + (mean strategy return − mean RF) × benchmark SD / strategy SD. At equal risk the strategy earns 1.063% per month versus 1.007%, a gap of 0.056 percentage points.'))
    foot(L('以上基准、收益、波动与 RF 均对齐相同的 287 个持有月，按每笔成交额扣 10 bp。RAP 是算术平均月收益，年化复利 10.84% 属于另一项统计。','Returns, volatility and RF use the same 287 holding months and trading costs of 10 bp per unit traded. RAP is a monthly arithmetic mean. The strategy’s 10.84% CAGR measures compound growth.'))
    title(L('附录 C　课程评估（续）','Appendix C   Course evaluation, continued'),L('选股收益能通过几种风险调整？','How sensitive is stock selection to the pricing model?'))
    tbl([L('组合','Portfolio'),L('月毛 %','Gross %'),L('月净 %','Net %'),'CAPM α (t)','FF3 α (t)','CH-3 α (t)'],x['course'],[.20,.12,.12,.18,.19,.19],8.9)
    foot(L('第 5 讲第 14 页与第 6 讲第 5–7、15–17 页。每组均为最低波动层内分组，列中 α 单位为每月 %，括号为六阶 HAC t 值。多头回归扣 RF，H−L 和策略−整层直接回归收益差。H−L 的净值为两组各自扣费后的收益差，未计借券。','Lecture 5, p. 14 and Lecture 6, pp. 5–7 and 15–17. Quintiles are formed inside the calmest band. Alphas are monthly percentages with six-lag HAC t-statistics. Long portfolios use returns minus RF. H−L and active returns enter as differences. Net H−L subtracts two net long returns before borrow fees.'))
    par(L('策略市场 β 为 0.922。扣费后 CAPM 和自建 FF3 截距为正，在 5% 水平排除零；外部 CH-3 截距的 t 仅为 0.79。更直接的选股检验是减去整层：月均增量为 0.115 个百分点（t = 1.83），自建 FF3 下增量的 t 为 1.15，CH-3 下为 2.05。第 2 讲第 14 页指出，检验超额利润需要先指定正常收益模型。因此全期可以报告高于基准的复利和同风险收益，而独立选股 α 的显著性取决于模型。','The strategy’s market beta is 0.922. Its net CAPM and local FF3 intercepts clear the two-sided 5% threshold; the CH-3 intercept has t = 0.79. Relative to the full band, the mean active return is 0.115 percentage points per month (t = 1.83). The active alpha has t = 1.15 under local FF3 and 2.05 under CH-3. As Lecture 2, p. 14 emphasizes, assessing abnormal profit requires specifying normal returns. The strategy compounded faster and earned more at matched risk in this sample. The evidence for incremental alpha depends on the model.'))
    foot(L('扩展归因见正文 6.5–6.6：控制低波动风格后，长期月 α 为 0.076%（t = 0.82）。','Sections 6.5–6.6 add the volatility control. The long-sample monthly alpha falls to 0.076% (t = 0.82).'))
    doc.save(out/L('联合下跌与资产定价.docx','Co-distress and asset pricing.docx'))
    slides(lang,out,P,sh,stats,hist,factors,rh,raw,ah,alpha,seh,sr)

from slides import slides
if __name__=='__main__':
    for lang in ['zh','en']:
        make(lang)
        edition(lang)
