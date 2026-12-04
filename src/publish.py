"""Build both paper and presentation editions from the same numerical tables."""
from figures import read,make,ROOT
from content import prose, evidence
from classroom import materials
from classroom_story import story
from classroom_figures import draw
from narrative_figures import draw_sequence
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
    normal=doc.styles['Normal'];normal.paragraph_format.space_after=Pt(4.5);normal.paragraph_format.line_spacing=1.10
    def font(r,sz,col=INK,b=False,serif=False,mono=False):
        family='Consolas' if mono else (L('宋体','Georgia') if serif else L('微软雅黑','Calibri'))
        r.font.name=family;r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),family);r.font.size=Pt(sz);r.font.color.rgb=RGBColor.from_string(col);r.bold=b
    def par(s,sz=10.5,col=INK,b=False,serif=True):
        p=doc.add_paragraph();font(p.add_run(s),sz,col,b,serif);return p
    def foot(s):return par(s,9.3,MUT,False,False)
    running=L('金融经济学　 /　 联合下跌与资产定价','Financial Economics   /   Co-distress and asset pricing')
    font(sec.header.paragraphs[0].add_run(running),8,MUT)
    fp=sec.footer.paragraphs[0];fp.alignment=WD_ALIGN_PARAGRAPH.RIGHT;font(fp.add_run(L('西南财经大学　　','SWUFE     ')),8,MUT);fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');fp._p.append(fld)
    def title(k,txt,first=False):
        h=par(k+'   '+txt,16,INK,True,True)
        h.paragraph_format.keep_with_next=True
        h.paragraph_format.space_before=Pt(11)
    def fig(n,w=15.7):
        pp=doc.add_paragraph();pp.paragraph_format.keep_with_next=True;pp.alignment=WD_ALIGN_PARAGRAPH.CENTER;pp.add_run().add_picture(str(out/'figures'/(n+'.png')),width=Cm(w))
    def tbl(h,rows,widths=None,size=9.3):
        t=doc.add_table(rows=0,cols=len(h));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
        widths=widths or [1/len(h)]*len(h)
        for col,w in zip(t.columns,widths):col.width=Cm(16.9*w)
        for i,vs in enumerate([h]+rows):
            for j,(cell,s) in enumerate(zip(t.add_row().cells,vs)):
                cell.width=Cm(16.9*widths[j]);p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.LEFT if j==0 else WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_before=Pt(2.5);p.paragraph_format.space_after=Pt(2.5);p.paragraph_format.line_spacing=1
                font(p.add_run(str(s)),size,'FFFFFF' if i==0 else INK,i==0);sh=OxmlElement('w:shd');sh.set(qn('w:fill'),INK if i==0 else ('EFF4F2' if i%2 else 'FFFFFF'));cell._tc.get_or_add_tcPr().append(sh)
        for rowno,row in enumerate(t.rows):
            pr=row._tr.get_or_add_trPr()
            pr.append(OxmlElement('w:cantSplit'))
            if rowno==0:pr.append(OxmlElement('w:tblHeader'))
            for cell in row.cells:
                cell.paragraphs[0].paragraph_format.keep_with_next=rowno<len(t.rows)-1
    def table(key,size=10):
        tbl(*T[key],size=size)
    def section(number,heading,first=False):
        title(number,heading,first)
    def head(z,e):
        par(L(z,e),11,GREEN,True,False).paragraph_format.keep_with_next=True
    def note(z,e):
        par(L(z,e))
    def chart(name,z,e,width=15.7):
        fig(name,width);foot(L(z,e))
    par(L('金融经济学课程研究','Financial Economics'),9,GREEN,True,False)
    par(L('共同下跌风险与低波动投资策略','Co-distress Risk and Low-Volatility Investment Strategies'),22,INK,True)
    par(L('基于中国 A 股的实证研究','Evidence from the Chinese A-Share Market'),14,GREEN)
    section('1',L('传统低波动投资策略忽略了什么？','What does a low-volatility screen miss?'))
    note('投资者已经持有一篮子股票，又有两只波动率相近的股票可选。若第一只的损失通常能被其他持仓的盈利抵消，第二只却常在整个账户缩水时下跌，同样大小的单股波动就有不同的经济代价。按 Markowitz（1952），新持仓对组合方差的贡献取决于它与原有持仓的协方差。对于风险厌恶者，组合已经下跌时的一元额外损失尤其昂贵。','Consider an investor adding one of two calm stocks to an existing portfolio. Losses on the first tend to coincide with gains elsewhere; the second tends to fall when the account is already down. Equal stand-alone volatility can thus have different economic costs. In Markowitz (1952), the contribution to portfolio variance depends on covariance with existing holdings. For a risk-averse investor an additional loss is especially costly when portfolio wealth is already low.')
    chart('stock_pair','图 1　形成月真实记录。两只股票均属于 V1，左右图分别使用日收益标准差与条件同跌比例。','Figure 1. Actual formation records. Both stocks belong to V1. The panels measure daily return SD and conditional peer loss share.',15)
    note('2023 年 12 月末的这个例子给出了两种排序相反的情形。000008.SZ 自身更平稳，但它表现很差的日子有更多同伴也表现很差。一次横截面对比可以说明筛选规则遗漏了什么；判断这种差异有没有价格，需要先把它变成每个月都能用的指标。','The December 2023 example reverses the rankings. The calmer stock, 000008.SZ, has more peers in distress on its own bad days. This cross-sectional comparison illustrates an omission in the volatility screen. Pricing that omission requires a measure we can compute every month.')
    section('2',L('在个股坏日衡量共同下跌','Measuring co-distress on a stock’s bad days'))
    par(lit[2]);par(lit[4])
    note('月末回看 252 个市场交易日，保留至少 200 个有效日收益且窗口末日有效的股票。每只股票各有一个坏日门槛。目标股触及门槛时，我们数其余可观察股票中有多少也触及各自门槛，然后在目标股的所有坏日等权平均。','Each month-end we look back 252 trading days, requiring at least 200 valid returns and a valid final day. Each stock has its own threshold. When the target crosses its threshold, we count the share of observed peers crossing theirs, then average equally over the target’s bad days.')
    par('Iᵢd = 1{rᵢd ≤ qᵢ}     ·     Sᵢ = Σd Iᵢd [Σj≠i Iⱼd / max(1, Nᵈ − 1)] / Σd Iᵢd',13,GREEN,True)
    note('qᵢ 是过去 252 日中第 ⌈0.1 nᵢ⌉ 小的有效收益。Nᵈ 是通过历史长度与窗口末日筛选、且在 d 日有有效收益的股票数。缺失股票当日不记坏日，也不进分母。分组再要求形成市值为正。','The threshold is the ceiling of 0.1nᵢ in the ordered valid returns. Nᵈ counts eligible-window stocks observed on day d. Missing peers contribute to neither count. A positive formation-date market cap is required at portfolio sorting.')
    chart('signal_example','图 2　教学示意。两个坏日分别有 2/4 和 1/3 的有效同伴同跌。','Figure 2. Worked example. Two of four observed peers share one bad day and one of three shares the other.',12.5)
    note('S 的分母先限定在目标股已处于不利状态的日期，因此它衡量条件同跌暴露。自身下跌概率只计算目标股，普通收益相关系数使用上下行共同变动，渐近尾部依赖还要求阈值向极端移动。这里固定在 10% 门槛，保留了清楚的投资组合解释。衡量方法确定后，还须看它在现实股票间能区分多大差异。','S conditions on a bad day for the target. Own loss probability counts only the target, ordinary return correlation includes upside and downside, and asymptotic tail dependence takes a limiting threshold. The fixed 10% cutoff here gives a finite-threshold portfolio interpretation. Its usefulness depends on how much stocks actually differ.')
    section('3',L('数据与描述性统计','Data and summary statistics'))
    par(narrative['sample']);table('coverage',9);foot(L('实际持有一行是后文延迟成交规则的覆盖数，不作为形成月筛选条件。','The funded row counts eventual executed holdings; it does not restrict the formation universe.'))
    head('表 1　排序变量、收益和定价因子','Table 1. Sorting signals, returns and pricing factors');table('stats',8.8);foot(prose['units'][lang]);par(narrative['median'])
    note('信号是形成月可知的股票特征，组合和因子是之后实现的月收益。若同跌暴露较高的股票承担投资者不愿持有的坏日损失，它们理应提供较高的平均收益。要检验这个推论，先要控制自身波动。','Signals are stock characteristics known at formation. Portfolio and factor returns are realized outcomes. If higher exposure delivers losses precisely when investors dislike them most, it may command higher mean returns. Testing that implication requires holding own volatility roughly fixed.')
    section('4',L('共同下跌是否获得收益补偿？','Pricing co-distress within volatility bands'))
    note('高 S 可能伴随高波动率。为使高、低暴露组合具有相近的波动层构成，我们每月用形成日可得的信息先排波动率，再在每层内排 S。五层内同一暴露等级的组合各占 20%，层内按形成市值加权，持有次月。由此得到 CD1 至 CD5。','High S may accompany high volatility. To match the representation of volatility bands, we first rank volatility, then rank S within each band using only formation-date information. Within a given S rank, each of the five bands receives 20%. Cells are weighted by formation cap and earn the following month’s returns. This yields CD1 to CD5.')
    chart('grid_base','图 3　沪深 A 股，2001.01–2024.12。单元格是层内市值加权组合的月均收益（%）。','Figure 3. A shares, Jan 2001–Dec 2024. Each cell is a value-weighted mean monthly return (%).',13.5)
    head('表 2　五个波动层的月均收益、端点价差及 HAC t','Table 2. Cell means (%), endpoint spreads and HAC t');table('grid',9)
    head('表 3　跨波动层汇总后的月收益','Table 3. Monthly returns after combining volatility bands');table('raw',9)
    par(narrative['states']);par(S[6][1])
    section('5',L('传统风险因子能解释多少？','How much of the spread do familiar factors explain?'))
    par(lit[6]);par(prose['data'][lang][0].replace('Q5−Q1','CD5−CD1'))
    par('Rₚ − RF = α + βₘ MKT + βₛ SMB + βᵥ HML + ε',13,GREEN,True)
    note('单个多头组合以月超额收益为因变量；高减低直接回归价差。所有长期回归使用带有限样本修正的 Newey–West 六阶标准误。CAPM 只保留市场项。','Long portfolios enter as excess returns. Self-financing spreads enter directly. Long-history regressions use six-lag Newey–West errors with a finite-sample correction. CAPM retains the market term alone.')
    head('表 4　全部定价组合的月 α（%）与 HAC t','Table 4. Monthly alpha (%) and HAC t for every pricing portfolio');table('alpha',9)
    chart('ff3_waterfall','图 4　2001–2024。各项贡献为该因子载荷乘以样本月均因子收益，余数为截距。','Figure 4. 2001–24. Each contribution equals the loading times the mean factor return. The remaining term is the intercept.',14)
    par(narrative['attribution']);par(narrative['match'])
    note('定价检验问的是高暴露为什么多赚。选择持仓还要问这部分收益在哪些月份取得，以及投资者在最需要保护时承担了多少损失。','The pricing test asks why high exposure earns more. Choosing holdings also requires knowing when that return arrives and what investors lose when protection is most valuable.')
    section('6',L('回到最低波动层：承担同跌风险的代价','From pricing to portfolio choice inside the calmest band'))
    chart('v1_highlight','图 5　回看图 3 的第一行。之后的投资比较把候选范围限定在最低波动率 20%。','Figure 5. Return to the first row of Figure 3. The investment comparison now restricts eligible stocks to the calmest fifth.',12)
    note('全市场 CD5 含五个波动层。低波动投资者实际面对的是 V1 中的 LV-CD1 至 LV-CD5。我们让这些股票采用一致的延迟成交和费用规则，观察同一批市场月份。压力月为持有期内市场超额收益最低的一成；这个标签只能事后确定。','CD5 contains stocks from all five volatility bands. The relevant choices for a low-volatility investor are LV-CD1 to LV-CD5 within V1. We apply identical delayed execution and fees and compare the same calendar months. Stress denotes the weakest decile of market excess returns, labeled ex post.')
    chart('state_tradeoff','图 6　2001.02–2024.12，费后月收益。四组的压力月与普通月完全相同。','Figure 6. Feb 2001–Dec 2024. Net monthly returns use identical stress and ordinary months for all four portfolios.',15)
    par(S[8][1].replace('请看红框里的 V1。','').replace('Focus on V1 in the outline. ',''))
    section('7',L('从完整低波动层到中间暴露组合','An enhanced low-volatility strategy'))
    note('把资金全部放在最低暴露组，可以少承担一些共同下跌，代价是普通月份获得的收益也少。全部放在最高暴露组则牺牲了部分坏月保护。中间三组规则尝试同时避开这两个端点，保留足够多的公司以分散个股风险。是否值得筛选，仍须与持有整个最低波动层比较。','Holding only the lowest exposure buys some insurance but gives up ordinary-month returns. Owning only the highest exposure sacrifices protection in bad months. Pooling the middle three explores an interior trade-off while retaining many firms for diversification. Its merits depend on comparison with owning the entire calm band.')
    chart('formation','图 7　策略 1.0 与 2.0 的唯一区别在于是否筛去两个暴露端点。','Figure 7. The selection change removes the two co-distress endpoints from Strategy 2.0.',15)
    note('我们在观察历史分组后探索中间三组，并未求解一个理论最优权重。月末 t 冻结名单和形成市值，t+1 月末仅使用最后交易日有报价的股票成交，缺口留现金赚 RF，记录 t+2 月收益。两组均按每元买卖金额计费 10 bp；缺失的持有月收益以 RF 估值。这样，净值差有一个与筛选规则直接对应的基准。','The middle groups were explored after inspecting historical portfolios. No utility optimization selects this rule. At end-t we freeze membership and market caps. At end-(t+1) only stocks quoted on the final session trade; unfilled capital earns RF. We measure the return in t+2. Both portfolios pay 10 bp per unit bought or sold and value missing holding returns at RF. This gives the selection rule a matched benchmark.')
    section('8',L('净值、风险与风格归因','Performance, risk and style attribution'))
    chart('funded_nav','图 8　每投入 1 元的财富与历史高点回撤。市场为毛收益辅助参照。','Figure 8. Wealth per unit invested and drawdown from peak. The market is a gross reference.',15)
    head('表 5A　扣费后的多头组合与市场','Table 5A. Funded portfolios and the market');table('perf',9)
    head('表 5B　成交、净值和风险调整收益','Table 5B. Trading, wealth and risk-adjusted return');table('cost',9)
    foot(L('¹ 市场为当地市值加权市场毛收益，未模拟交易费用。2001.02–2024.12，287 个月。Sharpe 为月超额收益均值除以其标准差再乘 √12。成交额为买卖绝对金额之和占期初净值的比例。','¹ The local value-weighted market is a gross reference. Feb 2001–Dec 2024, 287 months. Sharpe uses mean monthly excess return divided by its SD, annualized by √12. Traded value includes buys and sells relative to opening wealth.'))
    par(S[10][1]);table('models',9)
    a=read('course_evaluation');active=a.loc['middle-band'];risk=a.loc['middle']
    par(L(f'策略相对完整低波动层的月主动收益为 {100*active.net_mean:.3f}%（t={active.net_t:.2f}）。主动 FF3 α 为 {100*active.FF3:.3f}%（t={active.FF3_t:.2f}），主动 CH-3 α 为 {100*active.CH3:.3f}%（t={active.CH3_t:.2f}）。按第 4 讲 RAP 方法，把策略缩放到基准波动率，同风险月收益差为 {100*risk.rap_minus_band:.3f} 个百分点。',f'Against the full band the strategy earns {100*active.net_mean:.3f}% per month (t={active.net_t:.2f}). Active FF3 alpha is {100*active.FF3:.3f}% (t={active.FF3_t:.2f}); active CH-3 alpha is {100*active.CH3:.3f}% (t={active.CH3_t:.2f}). At benchmark volatility the Lecture 4 RAP comparison gives {100*risk.rap_minus_band:.3f} percentage points per month.'))
    note('LVOL 是使用相同滞后和市值平方根权重产生的低波动层减高波动层的毛收益。策略持有低波动股票，因此去掉该风格溢价后，截距变小有明确的组合含义。','LVOL is the realized gross return on the lowest minus highest volatility band, using the same execution lag and square-root cap weights. The strategy owns low-volatility stocks, so controlling for this return reduces its intercept.')
    head('表 6　分期、费用与权重规则敏感性（净年化 %）','Table 6. Net annual growth by subperiod, fee and weighting rule (%)');table('robust',9)
    foot(L('分期行使用平方根市值和 10 bp。2013–2024 年参与过历史比较；2025 年单列扩展。','Period rows use square-root cap and 10 bp. The later historical half informed strategy comparisons; 2025 is a separate extension.'))
    note('历史排序能发现某只股票过去常与谁同跌，却无法让固定的筛选规则直接响应下一次压力。对持有多行业组合的人，接下来的问题是能不能在风险发生前识别容易同时承压的行业。','A historical sort can identify shared losses, but a fixed filter cannot directly respond to the next stress event. For a diversified investor, the next question is whether susceptible pairs can be identified before the event.')
    section('9',L('从观察共同坏日到预测共同压力','From historical measurement to forward-looking risk'))
    chart('bridge','图 9　研究设计示意。两条路径共享条件同伴暴露这个问题。','Figure 9. Research design schematic. Both paths ask about peer exposure conditional on target stress.',15)
    note('个股数据用日收益左尾定义坏日；行业实验预测未来一小时的高波动，上涨也可能触发。每个 14:00 的预测按月汇总，用于次月行业配置。资产、事件和持有样本发生变化，因此行业结果检验的是联合风险思路的前瞻用途，长期股票净值仍全部由历史 S 产生。','Stocks use the lower tail of daily returns; sectors use next-hour high volatility, which can include rallies. The 14:00 forecasts are aggregated over the month for next-month allocation. Assets, events and samples change. The sector experiment tests a forward-looking use of shared risk; historical S alone drives the long stock backtest.')
    chart('three_sectors','图 10　节点标边际概率、连线标与通信共同承压概率。2024 年原始面板。','Figure 10. Marginal probabilities at the nodes and joint probabilities with telecom on the links. Original panel, 2024.',14)
    par(S[12][1])
    section('10',L('联合风险预测与行业配置','PairMask and sector allocation'))
    par(narrative['train']);par(S[13][1]);par('Sᵢᴬᴵ = Σd Σj≠i Pᵈ(Xᵢ=1, Xⱼ=1) / [7 Σd Pᵈ(Xᵢ=1)]',12,GREEN,True)
    chart('joint_network','图 11　2024 年原始面板。连线给出平均联合概率最高的 12 对行业。','Figure 11. Original panel, 2024. Edges show the twelve largest mean joint probabilities.',12)
    note('A 为行业过去 12 个已完成月份波动率倒数，窗口截至形成月的前一月。B、C、D 分别乘以 1 减边际压力、条件伯努利条件暴露、PairMask 条件暴露，再归一。行业内两股各半，两个面板各半。2024.02–2025.12，按成交额扣 10 bp。','A uses inverse volatility of the prior twelve sector returns ending before the formation month. B, C and D multiply A by one minus marginal stress, conditional Bernoulli peer stress or PairMask peer stress, then normalize. Stocks split sector weight equally and panels split capital equally. Returns cover Feb 2024–Dec 2025 at 10 bp per unit traded.')
    head('表 7　同仓位行业配置实验','Table 7. Sector allocation at matched equity exposure');table('ai',9)
    foot(L('压力月为这 23 个持有月中市场超额收益最低的五分之一。收益均已扣费。','Stress months are the weakest market quintile among these 23 holding months. Portfolio returns are net of fees.'))
    par(S[14][1])
    section('11',L('共同下跌改变了哪些投资判断？','What changes for the investor?'))
    note('开篇两只股票的波动率几乎相同，但它们在同伴最脆弱时提供的保护并不相同。全市场五个波动层内，高暴露端点都有较高的平均收益；控制规模后，能否识别独立风险补偿取决于定价基准。投资者进一步面对的是收益出现在哪种市场状态。剔除低波动层两个极端暴露组提高了全期净值，同时提高了波动率，后半段整层略占优。行业预测则把同样的持仓问题转向未来：联合概率能区分与已有行业同时承压的风险，23 个持有月仍难确定这种区别能带来多大增量投资收益。','The opening pair had nearly identical volatility but offered different protection when peers were vulnerable. The high-exposure endpoint earned more in all five volatility bands. After accounting for size, evidence of a separate premium depended on the benchmark. An investor must also consider the state in which returns arrive. Removing the extreme exposures within the calm band increased full-history wealth and volatility; the full band led slightly in the later period. The sector forecast takes the same portfolio question forward. Joint probabilities distinguish the risk of stress alongside existing holdings, while 23 holding months leave the incremental investment payoff uncertain.')
    note('历史 ST/PT 标签、全部退市清算额及停牌时实际可成交价格尚不完整，以 RF 估值缺失收益可能低估损失。中间暴露组是在看到历史以后提出的规则。行业的两个面板又共享同一段市场时间。检验持续收益的下一份证据，应来自规则保持固定后的新月份。','Historical ST/PT flags, delisting proceeds and executable prices during suspensions are incomplete; imputing RF may understate losses. Historical results informed the middle-group rule. The two sector panels share the same market months. New months under frozen rules would provide the next test of persistent investment value.')
    section(L('补充分析','Supplement'),L('交易费用与市场广度','Trading costs and market breadth'))
    spread=read('funded_spreads').mean(numeric_only=True)*100
    par(L(f'最低波动层内的月均毛价差为 {spread.gross_HL:.3f}%。两个已扣费多头收益相减为 {spread.net_long_difference:.3f}%。若各做一个单位多头和空头，并按两侧实际成交额都扣费，理论价差为 {spread.theoretical_HL:.3f}%。借券费、保证金与融券可得性还需另行建模。',f'Within the calmest band the gross spread averages {spread.gross_HL:.3f}% per month. Subtracting two net long returns gives {spread.net_long_difference:.3f}%. Charging both traded legs of a unit-long/unit-short spread gives {spread.theoretical_HL:.3f}%. Borrow fees, margin and short availability are outside this calculation.'))
    par('Rᴺᴱᵀ = x(1 + Rᴳᴿᴼˢˢ) − 1     ·     x = 1 − c Σᵢ |x wᵢ − vᵢ|',12,GREEN)
    foot(L('v 为上期持仓按收益漂移后的期初权重，w 为费后目标权重。理论双腿价差 = 毛价差 − c ×（多侧成交额 + 空侧成交额）。','v is the drifted opening weight and w the post-cost target. The theoretical spread equals the gross spread less the fee times the sum of both sleeve trades.'))
    head('市场告警与同平均仓位对照','Market alerts and matched mean equity exposure');table('budget',9)
    note('动态告警把股票仓位设为 1 − P(K≥4)，其余赚 RF。恒定仓位取同期间平均值，仅用于归因。SEC 是按上月预测排序的高减低行业当月收益，属于事后归因。只有 23 个月的含 SEC 回归是探索性描述。','Alert equity equals one minus P(K≥4), with cash earning RF. Constant exposure matches the sample-average alert allocation and is a diagnostic. SEC is the realized high-minus-low sector return following a prior-month forecast sort. Regressions including SEC cover just 23 months.')
    extra=read('risk_exposures').iloc[-1]
    foot(L(f'23 个月探索性归因：将告警按 10 个百分点计量，系数 {extra.A10:.4f}，SEC 的系数 {extra.sector_HL:.3f}。同期实现的 SEC 仅在回归中使用。',f'Exploratory 23-month attribution: the alert coefficient per ten percentage points is {extra.A10:.4f}; the SEC loading is {extra.sector_HL:.3f}. Realized SEC enters only for attribution.'))

    if not Z:doc.add_page_break()
    section(L('参考文献','References'),L('研究与数据来源','Research and data sources'))
    for q in ref:foot(f"{q['authors']} ({q['year']}). {q['title'].strip('*')}. {q['journal']}. doi.org/{q['doi']}")
    foot(L('课程资料：金融经济学第 1–6 讲。行情：本地沪深 A 股历史报价档案。外部因子及 RF：Mingshi 中国股票因子数据库。行业预测：小组冻结的三种子行业压力实验。','Course materials: Financial Economics, Lectures 1–6. Quotes: local historical A-share archive. External factors and RF: Mingshi China equity factor database. Forecasts: the group’s frozen three-seed sector experiment.'))
    doc.add_page_break()
    section(L('附录 A','Appendix A'),L('真实形成记录与小组分工','Actual formation records and group contributions'))
    sn=read('snapshot');tbl([L('代码','Ticker'),'S %','σ %','V','CD',L('市值/万元','Cap / 10k CNY'),L('收益 %','Return %')],[[k,*[f'{100*x[c]:.2f}' for c in ['score','vol']],str(int(x.vbin)),str(int(x.group)),f'{x.cap:,.0f}',f'{100*x.raw:.2f}'] for k,x in sn.iterrows()],size=8.3)
    foot(L('2023 年 12 月末形成；收益是 2024 年 1 月实际复权收益。按代码顺序列出 12 行。','Formed at end-Dec 2023; the outcome is the Jan 2024 adjusted-price return. First twelve tickers in code order.'))
    head('成员实际贡献（提交前据实填写）','Group contributions (complete before submission)')
    tbl([L('姓名','Name'),L('学号','Student ID'),L('工作','Work'),L('编程负责人','Programming lead'),L('占比','Share %')],[[' ',' ',' ',' ',' '] for _ in range(5)],size=9)
    doc.add_page_break()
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
        draw_sequence(lang)
        edition(lang)
