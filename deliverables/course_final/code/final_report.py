"""Bilingual course report (DOCX) for the final edition: eight chapters plus appendices."""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from final_data import EXAMPLES, FINAL, ROOT, STRATEGIES
from final_story import numbers, snapshot_table, tables

INK, TEAL, GRAY, GOLD, PALE = '183747', '007A71', '60737B', 'D28F37', 'F0F5F3'
TITLE = ('共同下跌风险与投资组合风险管理', 'Co-distress Risk and Portfolio Risk Management')
SUBTITLE = ('基于中国 A 股的实证研究', 'Evidence from the Chinese A-Share Market')
SHORT = {('market', 'full'): ('市场', 'Market'), ('lowvol', 'full'): ('A 传统低波动', 'A Low-volatility'),
         ('middle', 'full'): ('B 中间三组', 'B Middle three'), ('tilt25', 'full'): ('C 倾斜 θ=0.25', 'C Tilt θ=0.25'),
         ('tilt50', 'full'): ('C 倾斜 θ=0.50', 'C Tilt θ=0.50'), ('lowvol', 'budget'): ('A + 风险预算', 'A + risk budget'),
         ('middle', 'budget'): ('B + 风险预算', 'B + risk budget'), ('tilt25', 'budget'): ('C0.25 + 风险预算', 'C0.25 + risk budget'),
         ('tilt50', 'budget'): ('C0.50 + 风险预算', 'C0.50 + risk budget'), ('lowvol', 'constant'): ('A + 恒定仓位', 'A + constant share'),
         ('middle', 'constant'): ('B + 恒定仓位', 'B + constant share'), ('tilt25', 'constant'): ('C0.25 + 恒定仓位', 'C0.25 + constant share'),
         ('tilt50', 'constant'): ('C0.50 + 恒定仓位', 'C0.50 + constant share')}
METRIC_NAMES = [('cagr', '净年化收益 %', 'Net CAGR %'), ('vol', '年化波动率 %', 'Ann. volatility %'), ('downside', '下行波动率 %', 'Downside deviation %'),
                ('mdd', '最大回撤 %', 'Max drawdown %'), ('es95', 'ES95%（日）', 'ES95% (daily)'), ('sharpe', 'Sharpe', 'Sharpe'),
                ('sortino', 'Sortino', 'Sortino'), ('calmar', 'Calmar', 'Calmar'), ('equity', '平均股票仓位 %', 'Average equity %'),
                ('turnover', '月换手率 %', 'Monthly turnover %')]


def build(results, lang):
    zh = lang == 'zh'
    L = lambda a, b: a if zh else b
    N, T = numbers(results), tables(results, lang)
    out = ROOT / 'deliverables' / lang / 'course_final'
    name = '共同下跌风险与投资组合风险管理_课程报告' if zh else 'Co-distress_Risk_and_Portfolio_Risk_Management_Report'
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.0)
    section.top_margin, section.bottom_margin = Cm(1.8), Cm(1.8)
    normal = doc.styles['Normal']
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.22

    def font(run, size=10.5, color=INK, bold=False, family=None):
        family = family or L('宋体', 'Cambria')
        run.font.name = family
        run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), family)
        run.font.size, run.font.bold = Pt(size), bold
        run.font.color.rgb = RGBColor.from_string(color)

    def P(text, size=10.5, color=INK, bold=False, align=None, space=4, family=None):
        p = doc.add_paragraph()
        font(p.add_run(text), size, color, bold, family)
        p.paragraph_format.space_after = Pt(space)
        if align is not None:
            p.alignment = align
        return p

    def H(text, level=1):
        sizes = {0: 22, 1: 15, 2: 12, 3: 11}
        p = P(text, sizes[level], TEAL, True, space=4)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(12 if level == 1 else 7)
        return p

    def BULLET(text):
        p = doc.add_paragraph(style='List Bullet')
        font(p.add_run(text))
        p.paragraph_format.space_after = Pt(2)
        return p

    def FORMULA(text):
        return P(text, 11, TEAL, True, WD_ALIGN_PARAGRAPH.CENTER, space=6)

    def FIG(key, caption, width=15.8):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(str(out / 'figures' / f'{key}.png'), width=Cm(width))
        return P(caption, 9, GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, space=9)

    def TAB(header, rows, caption=None, size=8.5, note=None, widths=None):
        if caption:
            H(caption, 3)
        t = doc.add_table(rows=0, cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        margins = OxmlElement('w:tblCellMar')
        for side, width in (('top', '0'), ('left', '45'), ('bottom', '0'), ('right', '45')):
            element = OxmlElement(f'w:{side}')
            element.set(qn('w:w'), width)
            element.set(qn('w:type'), 'dxa')
            margins.append(element)
        t._tbl.tblPr.append(margins)
        for i, row in enumerate([header] + rows):
            tr = t.add_row()
            properties = tr._tr.get_or_add_trPr()
            properties.append(OxmlElement('w:cantSplit'))
            if i == 0:
                properties.append(OxmlElement('w:tblHeader'))
            for j, value in enumerate(row):
                cell = tr.cells[j]
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.line_spacing = 1
                p.paragraph_format.keep_with_next = i < len(rows) and len(rows) <= 10
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
                font(p.add_run(str(value)), size, 'FFFFFF' if i == 0 else INK, i == 0)
                shade = OxmlElement('w:shd')
                shade.set(qn('w:fill'), INK if i == 0 else (PALE if i % 2 else 'FFFFFF'))
                cell._tc.get_or_add_tcPr().append(shade)
        if widths:
            for row in t.rows:
                for cell, share in zip(row.cells, widths):
                    cell.width = Cm(17.0 * share)
        if note:
            P(note, 8.5, GRAY, space=8)
        else:
            P('', 4, space=2)
        return t

    def gap(metric, left, right, period='full'):
        return f'{100 * (results.perf(*left, period)[metric] - results.perf(*right, period)[metric]):+.2f}'

    def CODE(path, start, end):
        lines = (ROOT / 'src' / path).read_text(encoding='utf8').splitlines()
        P(f'{path}', 9, TEAL, True, space=1)
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1
        font(p.add_run('\n'.join(lines[start - 1:end])), 7.4, INK, family='Consolas')
        p.paragraph_format.space_after = Pt(8)

    header = section.header.paragraphs[0]
    font(header.add_run(L('金融经济学课程项目   /   共同下跌风险与投资组合风险管理', 'Financial Economics   /   Co-distress Risk and Portfolio Risk Management')), 8, GRAY)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    font(footer.add_run(L('西南财经大学  ·  ', 'SWUFE  ·  ')), 8, GRAY)
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    footer._p.append(field)

    # ---- cover and abstract ---------------------------------------------------------------
    P(L('金融经济学 · 实证研究报告', 'FINANCIAL ECONOMICS · EMPIRICAL REPORT'), 11, TEAL, True, space=8)
    H(L(*TITLE), 0)
    P(L(*SUBTITLE), 15, GRAY, space=6)
    P(L(f'样本：2001 年 1 月–2024 年 12 月（288 个月）  ·  沪深 A 股 {N["n_stocks"]} 只  ·  股票月 {N["n_stock_months"]} 个  ·  2025 年单独报告',
           f'Sample: January 2001 – December 2024 (288 months)  ·  {N["n_stocks"]} Shanghai and Shenzhen A shares  ·  {N["n_stock_months"]} stock-months  ·  2025 reported separately'), 9.5, GRAY, space=10)
    H(L('摘要', 'Abstract'), 2)
    P(L(f'本文用 2001–2024 年沪深 A 股日线数据构建共同下跌风险指标 S——在一只股票自身的历史坏日里，其他股票同时处于坏日的平均比例——并沿着“资产定价检验 → 风险管理策略”的顺序研究它的经济价值。第一，Fama 风格五分组显示，按 S 排序的市值加权组合月均收益从 Q1 的 {N["q1"]} 单调升至 Q5 的 {N["q5"]}，高减低价差为 {N["hl"]}（Newey–West t = {N["hl_t"]}），方向与风险补偿一致；本地 FF3 的规模因子解释了全部价差（α = {N["hl_ff3"]}），CH-3 下仍留有 {N["hl_ch3"]}（t = {N["hl_ch3_t"]}），因此“异常收益”取决于定价基准。第二，在最低波动 20% 的股票池内，单纯按 S 倾斜权重几乎不改变回撤；“中间三组 + 15% 波动率预算”策略净年化 {N["brb_cagr"]}，保留传统低波动基准 {N["a_cagr"]} 的 {N["ret_ratio"]}，日度最大回撤由 {N["a_mdd"]} 降至 {N["brb_mdd"]}，ES95 改善 {N["es_gain"]}。回撤下降约 {N["share_of_dd_position"]}% 来自股票仓位下降，共同下跌信息的作用体现在同等仓位下约 {N["rb_vs_arb_cagr"]} 个百分点的年化增量，且主要集中在 2001–2012 年。第三，PairMask 联合预测把行业承压资金集中度降低 {N["z_gain"]}，但没有带来稳定的收益或回撤改善。本文的结论是：共同下跌风险有价格补偿，但靠选股难以抵御系统性下跌，仓位管理才是回撤保护的主要来源。',
           f'Using daily data for Chinese A shares from 2001 to 2024, this report builds a co-distress score S—the average share of other stocks that are also in distress on a stock’s own historical bad days—and studies its economic value from asset pricing to risk management. First, a Fama-style quintile sort shows that value-weighted monthly returns rise monotonically from {N["q1"]} in Q1 to {N["q5"]} in Q5, with a high-minus-low spread of {N["hl"]} (Newey–West t = {N["hl_t"]}). The direction fits risk compensation. The size factor of the local FF3 model absorbs the whole spread (alpha = {N["hl_ff3"]}), whereas CH-3 leaves {N["hl_ch3"]} (t = {N["hl_ch3_t"]}), so what counts as an abnormal return depends on the benchmark. Second, inside the lowest-volatility fifth of stocks, tilting weights by S alone barely changes drawdowns. A “middle three S groups + 15% volatility budget” rule earns a net {N["brb_cagr"]} a year, keeps {N["ret_ratio"]} of the traditional low-volatility return of {N["a_cagr"]}, and cuts the daily maximum drawdown from {N["a_mdd"]} to {N["brb_mdd"]} while improving ES95 by {N["es_gain"]}. About {N["share_of_dd_position"]}% of the drawdown reduction comes from holding less equity; the co-distress information adds roughly {N["rb_vs_arb_cagr"]} percentage points of annual return at a comparable equity share, mainly in 2001–2012. Third, PairMask joint forecasts lower the concentration of stressed sector capital by {N["z_gain"]} but do not deliver a stable improvement in return or drawdown. Co-distress risk is compensated, yet stock selection alone cannot offset systemic declines; position sizing is the main source of drawdown protection.'))
    H(L('核心结果一览', 'Key results at a glance'), 3)
    TAB([L('问题', 'Question'), L('结果', 'Answer')],
        [[L('高 S 股票是否获得更高收益？', 'Do high-S stocks earn more?'),
          L(f'Q1 {N["q1"]} → Q5 {N["q5"]}（月均，市值加权）；H−L {N["hl"]}，t = {N["hl_t"]}', f'Q1 {N["q1"]} → Q5 {N["q5"]} monthly, value weighted; H−L {N["hl"]}, t = {N["hl_t"]}')],
         [L('传统风险因子能解释多少？', 'How much do traditional factors explain?'),
          L(f'FF3：规模因子 {N["d_size"]}，α = {N["hl_ff3"]}（t = {N["hl_ff3_t"]}）；CH-3 α = {N["hl_ch3"]}（t = {N["hl_ch3_t"]}）',
            f'FF3: size {N["d_size"]}, alpha {N["hl_ff3"]} (t = {N["hl_ff3_t"]}); CH-3 alpha {N["hl_ch3"]} (t = {N["hl_ch3_t"]})')],
         [L('最终策略表现如何？', 'How does the final strategy perform?'),
          L(f'净年化 {N["brb_cagr"]}，最大回撤 {N["brb_mdd"]}，ES95 {N["brb_es"]}，Sortino {N["brb_so"]}',
            f'Net CAGR {N["brb_cagr"]}, max drawdown {N["brb_mdd"]}, ES95 {N["brb_es"]}, Sortino {N["brb_so"]}')],
         [L('风险改善来自哪里？', 'Where does the risk improvement come from?'),
          L(f'约 {N["share_of_dd_position"]}% 来自降低股票仓位，{N["share_of_dd_selection"]}% 来自基于 S 的持仓调整',
            f'About {N["share_of_dd_position"]}% from holding less equity, {N["share_of_dd_selection"]}% from the S-based holdings')],
         [L('PairMask 提供了什么？', 'What does PairMask add?'),
          L(f'承压资金集中度 Z² 由 {N["z_base"]} 降至 {N["z_pm"]}；23 个月年化 {N["law_pm_cagr"]}，低于历史法 {N["law_hist_cagr"]}',
            f'Stressed-capital concentration Z² falls from {N["z_base"]} to {N["z_pm"]}; 23-month CAGR {N["law_pm_cagr"]} versus {N["law_hist_cagr"]} for the historical law')]],
        size=9)
    P(L('研究路线：组合分散化理论 → 共同下跌风险指标 → 五分组资产定价检验 → 风险管理策略 → 长期收益与下行保护 → PairMask 前瞻拓展。',
        'Research path: portfolio theory → co-distress score → quintile pricing test → risk-management rules → long-run return and downside protection → PairMask outlook.'), 11, TEAL, True)

    # ---- chapter 1 -------------------------------------------------------------------------
    doc.add_page_break()
    H(L('第一章  研究动机', 'Chapter 1  Motivation'), 1)
    H(L('1.1  多个低风险资产，为什么仍可能形成高风险组合', '1.1  Why can several low-risk assets form a risky portfolio?'), 2)
    P(L('投资组合理论（Markowitz，1952）的核心结论是：组合风险不仅取决于每项资产自身的波动，还取决于它们是否同时下跌。用方差表示：',
        'The central lesson of portfolio theory (Markowitz, 1952) is that portfolio risk depends not only on how volatile each asset is on its own, but also on whether the assets fall together. In variance terms:'))
    FORMULA('σₚ² = Σᵢ wᵢ²σᵢ² + 2 Σᵢ<ⱼ wᵢwⱼ Cov(rᵢ, rⱼ)')
    P(L('第一项是各资产自身风险的加总，第二项是共同变动的部分。当资产之间的协方差很高时，第二项占主导，分散化几乎不起作用。图 2 是一个教学假设：钢铁、通信、医药、白酒四个行业各自的年化波动率都是 20%，等权持有的组合在相关系数为 0 时波动率只有 10.0%，在相关系数为 0.9 时升至 19.2%——每个行业都很“稳”，组合却几乎没有任何分散效果。',
        'The first term adds up own risk; the second is the part that moves together. When covariances are high, the second term dominates and diversification fails. Figure 2 is a hypothetical teaching example: steel, telecom, pharmaceuticals and spirits each have 20% annual volatility. An equal-weighted portfolio has a volatility of only 10.0% when the pairwise correlation is zero, but 19.2% when it is 0.9—every sector is “calm”, yet the portfolio gains almost no diversification.'))
    FIG('diversification', L('图 2  四个各占 25% 的低波动行业在不同相关系数下的组合波动率（教学假设，非真实数据）',
                             'Figure 2  Portfolio volatility of four calm sectors at 25% each under different correlations (hypothetical teaching example, not real data)'), 15.2)
    P(L('本文把“一只股票自己的坏日里，其他股票也在坏日”的现象称为共同下跌（co-distress）。如果大量股票在同一个交易日一起下跌，即使每只股票平时的波动率很低，投资组合也会遭受较大损失。',
        'This report calls the situation in which other stocks are also in distress on a stock’s own bad days co-distress. When many stocks fall on the same session, the portfolio suffers a large loss even if every stock is usually calm.'))
    H(L('1.2  低波动不等于低共同下跌风险：四个行业的真实例子', '1.2  Low volatility is not low co-distress risk: four real sectors'), 2)
    P(L(f'表 1 列出 2024 年 11 月末的四只代表性股票：宝钢股份（钢铁）、中兴通讯（通信）、恒瑞医药（医药）和贵州茅台（白酒）。贵州茅台与宝钢股份的日波动率相近（{N["ex_600519_vol"]} 与 {N["ex_600019_vol"]}），共同下跌风险 S 也都很低（{N["ex_600519_s"]} 与 {N["ex_600019_s"]}）；中兴通讯的波动率更高（{N["ex_000063_vol"]}），S 也最高（{N["ex_000063_s"]}）——在它自己的坏日里，平均有 {N["ex_000063_s"]} 的其他股票也处于坏日。最后一列是下一个月的实际收益，它提醒我们单月收益噪声很大，判断 S 是否有用必须依靠全市场、长样本的统计检验。',
        f'Table 1 lists four representative stocks at the end of November 2024: Baosteel (steel), ZTE (telecom), Hengrui Medicine (pharmaceuticals) and Kweichow Moutai (spirits). Moutai and Baosteel have similar daily volatility ({N["ex_600519_vol"]} and {N["ex_600019_vol"]}) and similarly low co-distress scores S ({N["ex_600519_s"]} and {N["ex_600019_s"]}). ZTE is more volatile ({N["ex_000063_vol"]}) and has the highest S ({N["ex_000063_s"]}): on its own bad days, {N["ex_000063_s"]} of the other stocks are in distress on average. The last column shows next-month returns, which reminds us that a single month is noisy; whether S is useful must be judged with a market-wide, long-sample test.'))
    TAB(*T['example'], caption=L('表 1  贯穿全文的行业案例（2024 年 11 月末真实数据）', 'Table 1  Sector examples used throughout the report (real data, end of November 2024)'), size=9)
    H(L('1.3  风险厌恶与风险—收益权衡', '1.3  Risk aversion and the risk–return trade-off'), 2)
    P(L('风险厌恶的投资者在最缺钱的时刻——也就是其他资产也在下跌的时候——最不愿意再承受损失。因此，一只股票如果在“大家都跌”的日子里也跟着跌，投资者只有在获得更高预期收益作为补偿时才愿意持有它。这带来两种可能：若市场对共同下跌风险给予补偿，高 S 股票应有更高的平均收益，S 是一种被定价的风险；若没有补偿，理性的投资者应当降低高 S 股票的权重。无论哪种情况，S 都与投资决策有关。本文据此提出两个问题：',
        'A risk-averse investor dislikes a loss most exactly when other assets are also falling. A stock that keeps falling on “everyone falls” days is therefore worth holding only if it offers a higher expected return. Two outcomes are possible. If the market compensates co-distress risk, high-S stocks should earn more and S is a priced risk. If it does not, a rational investor should underweight high-S stocks. Either way S matters for portfolio decisions. This leads to two questions:'))
    BULLET(L('定价问题：高 S 股票是否获得更高的收益？传统风险因子能解释多少？（第三、四章）',
              'Pricing: do high-S stocks earn higher returns, and how much of it do traditional factors explain? (Chapters 3 and 4)'))
    BULLET(L('管理问题：在尽量保留长期收益的前提下，S 能否帮助减少组合的极端亏损？（第五、六章）',
              'Management: can S help limit extreme portfolio losses while keeping long-run returns? (Chapters 5 and 6)'))
    P(L('历史指标 S 只能统计已经发生的共同下跌。项目早期训练的 PairMask 模型尝试预测未来哪些行业会同时承压，作为第七章的前瞻性拓展。',
        'The historical score S only counts co-distress that has already happened. The PairMask model trained earlier in the project tries to predict which sectors will fall under stress together; it serves as the forward-looking extension in Chapter 7.'))

    # ---- chapter 2 -------------------------------------------------------------------------
    H(L('第二章  数据与核心指标', 'Chapter 2  Data and the core measure'), 1)
    H(L('2.1  数据来源与样本', '2.1  Data and sample'), 2)
    P(L(f'数据来自本地沪深 A 股日线行情档案，包括交易日、收盘价、成交量、复权因子和总市值。日收益用相邻两个交易日有效复权收盘价之比计算（收盘价为正且成交量大于零才视为有效）。股票池按代码前缀选取沪深普通 A 股（主板、中小板、创业板、科创板），并保留已停止交易的股票的历史记录。定价主样本的形成期为 2000 年 12 月至 2024 年 11 月，持有期为 2001 年 1 月至 2024 年 12 月共 {N["n_months"]} 个月；2025 年作为扩展单独报告。',
        f'The data come from a local archive of daily Shanghai and Shenzhen A-share records: trading date, closing price, volume, adjustment factor and total market capitalization. A daily return is the ratio of adjusted closes on two consecutive trading sessions, and a price is valid only when it is positive and volume is above zero. The universe selects ordinary A shares on the main, SME, ChiNext and STAR boards by ticker prefix and keeps the records of stocks that later stopped trading. The pricing sample runs from formation months December 2000 to November 2024 and holding months January 2001 to December 2024, {N["n_months"]} months in total; calendar 2025 is reported separately as an extension.'))
    TAB([L('项目', 'Item'), L('设定', 'Setting')],
        [[L('股票池', 'Universe'), L('沪深普通 A 股；252 日窗口内至少 200 个有效日收益且月末可交易；形成月总市值为正', 'Ordinary Shanghai and Shenzhen A shares; at least 200 valid daily returns in the 252-day window and tradable at month-end; positive market capitalization at formation')],
         [L('时间范围', 'Sample'), L(f'形成期 2000-12 至 2024-11，持有期 2001-01 至 2024-12（{N["n_months"]} 个月）；2025 年单列', f'Formation 2000-12 to 2024-11, holding 2001-01 to 2024-12 ({N["n_months"]} months); 2025 separate')],
         [L('规模', 'Size'), L(f'跨期去重 {N["n_stocks"]} 只股票，股票月 {N["n_stock_months"]} 个，每月 {N["month_min"]}–{N["month_max"]} 只', f'{N["n_stocks"]} distinct stocks, {N["n_stock_months"]} stock-months, {N["month_min"]}–{N["month_max"]} stocks per month')],
         [L('定价因子', 'Pricing factors'), L('RF、市场、规模、价值由同一行情构建（六月规模 × 账面市值比代理的 2×3 排序）；外部 CH-3 因子来自 Liu、Stambaugh 和 Yuan（2019）的作者数据库', 'RF, market, size and value built from the same quotes (June size × book-to-market proxy 2×3 sorts); external CH-3 factors from the authors’ database of Liu, Stambaugh and Yuan (2019)')],
         [L('观测频率', 'Frequency'), L('定价检验与风险预算用月度收益；组合风险指标用实际持仓的日度净值', 'Monthly returns for pricing and the risk budget; daily net value of actual holdings for portfolio risk statistics')]],
        caption=L('表 2  样本与数据说明', 'Table 2  Sample and data'), size=8.5)
    H(L('2.2  共同下跌风险指标 S', '2.2  The co-distress score S'), 2)
    P(L('每个月末，对每只合格股票：', 'At each month-end, for every eligible stock:'))
    BULLET(L('取过去 252 个市场交易日的日收益，找出其中收益最低的 10% 的交易日，作为该股自己的“坏日”；',
              'take daily returns over the past 252 market sessions and mark the worst 10% as the stock’s own “bad days”;'))
    BULLET(L('在每个坏日，统计当时有有效收益的其他股票中，同样处于各自坏日的比例；',
              'on each bad day, count the share of other stocks with valid returns that are also in one of their own bad days;'))
    BULLET(L('对这些比例取平均，得到 S。S 越高，该股在下跌时越难得到其他股票的“分担”。',
              'average these shares to obtain S. A higher S means less diversification from other stocks when this stock falls.'))
    FORMULA('Sᵢ = (1 / |Dᵢ|) Σd∈Dᵢ [ Σⱼ≠ᵢ 1{d ∈ Dⱼ} / (N(d) − 1) ]')
    P(L(f'其中 Dᵢ 为股票 i 在过去 252 日中的坏日集合，N(d) 为第 d 天有有效收益的股票数。同一窗口内的日收益标准差作为个股自身波动率。图 3 用 8 只股票、10 个交易日的假设数据演示计算：通信股有 3 个坏日，坏日中同伴同时承压的比例分别为 2/7、4/7 和 0/7，S = 28.6%。全样本 S 的均值为 {N["s_mean"]}、中位数 {N["s_median"]}，第 10 至 90 分位为 {N["s_p10"]} 至 {N["s_p90"]}。S 与自身波动率的横截面秩相关均值仅约 {N["corr_s_vol"]}，与市值的秩相关约 {N["corr_s_cap"]}：S 度量的主要是“与谁一起跌”，而不是“自身跌多少”，低 S 公司偏向大盘股。',
        f'Here Dᵢ is the set of bad days of stock i over the past 252 sessions and N(d) is the number of stocks with valid returns on day d. The standard deviation of daily returns over the same window measures own volatility. Figure 3 illustrates the calculation with hypothetical data for eight stocks over ten sessions: the telecom stock has three bad days, and the shares of peers also in distress are 2/7, 4/7 and 0/7, so S = 28.6%. Over the full sample S averages {N["s_mean"]} with a median of {N["s_median"]} and a 10th–90th percentile range of {N["s_p10"]} to {N["s_p90"]}. The average cross-sectional rank correlation of S with own volatility is only about {N["corr_s_vol"]} and with market capitalization about {N["corr_s_cap"]}: S mainly measures who falls together with whom, not how much a stock falls, and low-S firms tend to be large.'))
    FIG('signal_example', L('图 3  S 的计算示意（教学示意，假设数据）', 'Figure 3  Illustration of the score S (hypothetical data)'), 16)
    H(L('2.3  三类排序的命名', '2.3  Names of the three sort families'), 2)
    P(L('为避免混淆，全文严格区分三类组合：Q1–Q5 是全市场按 S 的单变量五分组（本文核心检验）；CD1–CD5 是先按自身波动率分五层、再在每层内按 S 分组，每层占五分之一资金的双重排序；LV-CD1–LV-CD5 是最低波动 20% 股票池内部的 S 五分组，用于可交易策略。',
        'The report keeps three families strictly apart. Q1–Q5 is the whole-market univariate quintile sort on S and the core test. CD1–CD5 is the double sort that first splits stocks into five own-volatility bands and then by S inside each band, with one fifth of capital per band. LV-CD1–LV-CD5 are the S quintiles inside the lowest-volatility 20% of stocks, used for the tradable strategies.'))

    # ---- chapter 3 -------------------------------------------------------------------------
    H(L('第三章  描述性统计', 'Chapter 3  Descriptive statistics'), 1)
    P(L(f'表 3 报告排序指标、个股收益、组合收益与风险因子的分布，所有数值以百分数表示。前三行是股票月层面的观测（每只股票每个月一条记录），其余各行是月度观测（每个组合或因子每月一条收益）。个股月收益的均值（{N["firm_mean"]}）远高于中位数（{N["firm_median"]}），标准差达 {N["firm_sd"]}，说明 A 股个股收益右偏且波动很大；相比之下，五分组组合的波动率在 6.8%–9.3% 之间，分散化显著降低了波动。',
        f'Table 3 reports the distributions of the sorting variable, stock returns, portfolio returns and risk factors; all values are in percent. The first three rows are stock-month observations (one record per stock per month); the remaining rows are monthly observations (one return per portfolio or factor per month). The mean firm monthly return ({N["firm_mean"]}) is far above its median ({N["firm_median"]}) with a standard deviation of {N["firm_sd"]}, so individual A-share returns are right-skewed and highly volatile. The quintile portfolios, by contrast, have monthly standard deviations of 6.8%–9.3%: diversification materially reduces volatility.'))
    TAB(*T['t1'], widths=[.115, .275, .10, .085, .085, .085, .085, .085, .085],
        caption=L('表 3  描述性统计（2001–2024，数值为百分数）', 'Table 3  Descriptive statistics (2001–2024, values in percent)'), size=8,
        note=L('注：Q1–Q5 为全市场按 S 单变量排序的市值加权组合月收益；RF、MKT、SMB、HML 为月度收益，MKT、SMB、HML、CH_MKT、CH_SMB、VMG 为超额收益或因子收益；个股日波动率为 252 日窗口内日收益标准差。',
               'Notes: Q1–Q5 are value-weighted monthly returns of the whole-market S sort; MKT, SMB, HML, CH_MKT, CH_SMB and VMG are excess or factor returns; own volatility is the standard deviation of daily returns over the 252-day window.'))

    # ---- chapter 4 -------------------------------------------------------------------------
    H(L('第四章  Fama 风格五分组资产定价检验', 'Chapter 4  Fama-style quintile asset-pricing tests'), 1)
    H(L('4.1  排序流程', '4.1  Formation'), 2)
    P(L('每个月重复以下步骤：（1）计算所有合格股票的 S；（2）按 S 从低到高排序；（3）等数量划分为 Q1 至 Q5 五组；（4）用形成月的信息确定名单和权重，主结果按形成月总市值加权，等权结果作为稳健性检验；（5）计算下一月的组合收益；（6）H−L = Q5 − Q1 为高减低组合的收益价差。图 4 展示了这一流程。',
        'Every month: (1) compute S for all eligible stocks; (2) rank them from low to high; (3) split them into five equal-sized groups Q1–Q5; (4) fix names and weights using formation-month information, value weighted in the main test and equal weighted as robustness; (5) record next-month portfolio returns; (6) H−L = Q5 − Q1 is the high-minus-low return spread. Figure 4 shows the flow.'))
    FIG('sort_flow', L('图 4  月度五分组流程', 'Figure 4  Monthly quintile formation'), 16)
    H(L('4.2  五组原始月收益与 H−L', '4.2  Raw monthly returns and H−L'), 2)
    P(L(f'表 4 与图 5 给出主结果。五组市值加权组合的平均月收益从 Q1 的 {N["q1"]} 单调上升到 Q5 的 {N["q5"]}，标准差也从 {N["q1_sd"]} 升到 {N["q5_sd"]}。H−L 的月均价差为 {N["hl"]}，Newey–West 六阶 HAC 调整后的 t 值为 {N["hl_t"]}。收益模式与“高共同下跌风险获得更高补偿”的解释一致，但价差的统计精度有限。',
        f'Table 4 and Figure 5 present the main result. Mean monthly value-weighted returns rise monotonically from {N["q1"]} in Q1 to {N["q5"]} in Q5, and the standard deviation rises from {N["q1_sd"]} to {N["q5_sd"]}. The H−L spread averages {N["hl"]} a month with a Newey–West (six-lag HAC) t-statistic of {N["hl_t"]}. The pattern is consistent with compensation for higher co-distress risk, but the spread is estimated with limited precision.'))
    TAB(*T['t2'], caption=L('表 4  五分组组合的平均月度原始收益（市值加权，2001–2024，%）',
                            'Table 4  Mean monthly raw returns of quintile portfolios (value weighted, 2001–2024, %)'), size=9.5)
    FIG('quintile_bars', L('图 5  Q1–Q5 与 H−L 的平均月收益', 'Figure 5  Mean monthly returns of Q1–Q5 and H−L'), 14.5)
    H(L('4.3  CAPM、FF3 与 CH-3 异常收益', '4.3  CAPM, FF3 and CH-3 abnormal returns'), 2)
    P(L('异常收益用多因子时间序列回归的截距衡量。多头组合以扣除无风险利率后的超额收益作为被解释变量，H−L 价差本身已是多头减空头、不再重复扣除无风险利率；标准误沿用六阶 Newey–West HAC。',
        'Abnormal returns are the intercepts of factor time-series regressions. Long portfolios are regressed in excess of the risk-free rate; the H−L spread is already long minus short and does not subtract the risk-free rate again. Standard errors use six-lag Newey–West HAC correction.'))
    FORMULA('rₚ,ₜ − RFₜ = αₚ + βₘ MKTₜ + βₛ SMBₜ + βᵥ HMLₜ + εₚ,ₜ')
    TAB(*T['t3'], caption=L('表 5  五分组组合的异常收益与 t 值（月度 %，市值加权，2001–2024）',
                            'Table 5  Abnormal returns and t-statistics of quintile portfolios (monthly %, value weighted, 2001–2024)'), size=9.5)
    P(L(f'CAPM 只调整市场风险，H−L 的 α 为 {N["hl_capm"]}（t = {N["hl_capm_t"]}）。加入规模与价值因子后，本地 FF3 的 α 变为 {N["hl_ff3"]}（t = {N["hl_ff3_t"]}）：价差被传统因子完全解释。改用针对中国市场的 CH-3 模型，α 为 {N["hl_ch3"]}（t = {N["hl_ch3_t"]}），在 5% 水平显著。等权排序的价差更大、更精确：H−L 为 {N["ew_hl_raw"]}（t = {N["ew_hl_raw_t"]}），FF3 α 为 {N["ew_hl_ff3"]}（t = {N["ew_hl_ff3_t"]}），CH-3 α 为 {N["ew_hl_ch3"]}（t = {N["ew_hl_ch3_t"]}）（附录 D）。',
        f'Under the CAPM, which adjusts for market risk only, the H−L alpha is {N["hl_capm"]} (t = {N["hl_capm_t"]}). Adding size and value turns the local FF3 alpha into {N["hl_ff3"]} (t = {N["hl_ff3_t"]}): traditional factors fully explain the spread. Under the CH-3 model built for China, the alpha is {N["hl_ch3"]} (t = {N["hl_ch3_t"]}), significant at 5%. The equal-weighted spread is larger and more precise: H−L is {N["ew_hl_raw"]} (t = {N["ew_hl_raw_t"]}), with FF3 alpha {N["ew_hl_ff3"]} (t = {N["ew_hl_ff3_t"]}) and CH-3 alpha {N["ew_hl_ch3"]} (t = {N["ew_hl_ch3_t"]}); see Appendix D.'))
    FIG('alpha_forest', L('图 6  H−L 的原始价差与三种模型下的 α（95% HAC 区间）', 'Figure 6  Raw H−L spread and alphas under three models (95% HAC intervals)'), 15.5)
    H(L('4.4  传统风险因子能解释多少收益差', '4.4  How much of the spread do traditional factors explain?'), 2)
    P(L(f'原因在于各组的构成（图 7、图 8）。Q1 平均持有全市场 {N["q1_cap"]} 的市值，Q5 只有 {N["q5_cap"]}：S 低的股票多是大盘蓝筹（银行、公用事业、消费龙头），S 高的股票偏向中小市值。因此 H−L 本质上带有“多小盘、空大盘”的暴露。FF3 分解显示，H−L = α + β×因子均值，规模因子每月贡献 {N["d_size"]}，市场贡献 {N["d_mkt"]}，价值贡献 {N["d_value"]}，三者之和已超过原始价差 {N["hl"]}，α 只能是负的。CH-3 的规模因子在构造时剔除了市值最小的 30% 股票，对这部分的补偿不同，于是留下正的 α。',
        f'The reason lies in what each group holds (Figures 7 and 8). Q1 contains {N["q1_cap"]} of total market capitalization on average, Q5 only {N["q5_cap"]}: low-S stocks are mostly large blue chips (banks, utilities, consumer leaders), while high-S stocks are smaller. H−L therefore carries a long-small, short-large exposure. Under FF3, H−L = alpha + beta × factor mean; size contributes {N["d_size"]} a month, the market {N["d_mkt"]} and value {N["d_value"]}. Their sum exceeds the raw spread of {N["hl"]}, so the alpha must be negative. The CH-3 size factor excludes the smallest 30% of stocks when it is built, prices this exposure differently and leaves a positive alpha.'))
    FIG('waterfall', L('图 7  H−L 价差的因子分解（FF3）', 'Figure 7  Factor decomposition of the H−L spread (FF3)'), 15.8)
    FIG('quintile_traits', L('图 8  各组构成与市场下跌时的表现', 'Figure 8  Group composition and performance when the market falls'), 15.8)
    P(L(f'共同下跌的风险特征也直接体现在损失上。以市场因子最差的 10% 月份（共 {N["stress_n"]} 个月）为共同压力期，Q1 平均下跌 {N["q1_stress"]}，Q5 下跌 {N["q5_stress"]}；其余月份两者分别为 {N["q1_other"]} 与 {N["q5_other"]}。高 S 股票在市场下跌时确实亏得更多，平时的收益也更高。',
        f'The risk shows up directly in losses. In the worst tenth of market months ({N["stress_n"]} months), Q1 loses {N["q1_stress"]} on average and Q5 {N["q5_stress"]}; in other months they earn {N["q1_other"]} and {N["q5_other"]}. High-S stocks do lose more when the market falls, and they earn more the rest of the time.'))
    H(L('4.5  控制自身波动率：双重排序与规模匹配', '4.5  Controlling own volatility: double sort and size matching'), 2)
    P(L(f'为排除“高 S 只是高波动”的解释，保留此前的 5×5 双重排序：先按自身波动率分五层，再在每层内按 S 分五组。表 6 与图 9 显示，五个波动层内 CD5 − CD1 均为正（0.18%–0.58%），但只有第 {N["cd_sig_bands"]} 层在 10% 水平显著。汇总后的 CD 价差为 {N["cd_hl_raw"]}（t = {N["cd_hl_raw_t"]}），FF3 α {N["cd_hl_ff3"]}，CH-3 α {N["cd_hl_ch3"]}（t = {N["cd_hl_ch3_t"]}），规模载荷 {N["cd_size_load"]}。进一步在每个波动层内按市值分三档、再按 S 分组，规模匹配后的价差为 {N["cd_match_raw"]}（t = {N["cd_match_raw_t"]}），FF3 α 为 {N["cd_match_ff3"]}（t = {N["cd_match_ff3_t"]}）：控制规模后仍有正的补偿，但精度下降。',
        f'To rule out that high S simply means high volatility, the report keeps the earlier 5×5 double sort: five own-volatility bands first, then five S groups within each band. Table 6 and Figure 9 show that CD5 − CD1 is positive in all five bands (0.18%–0.58%), though only bands {N["cd_sig_bands"]} are significant at 10%. The pooled CD spread is {N["cd_hl_raw"]} (t = {N["cd_hl_raw_t"]}) with FF3 alpha {N["cd_hl_ff3"]} and CH-3 alpha {N["cd_hl_ch3"]} (t = {N["cd_hl_ch3_t"]}); the size loading is {N["cd_size_load"]}. Splitting each band into three size groups before sorting by S gives a size-matched spread of {N["cd_match_raw"]} (t = {N["cd_match_raw_t"]}) with FF3 alpha {N["cd_match_ff3"]} (t = {N["cd_match_ff3_t"]}). A positive compensation survives, with less precision.'))
    TAB(*T['t4b'], caption=L('表 6  5×5 双重排序：各单元格平均月收益（%，市值加权）', 'Table 6  5×5 double sort: mean monthly return of each cell (%, value weighted)'), size=9)
    FIG('grid', L('图 9  双重排序热力图', 'Figure 9  Heat map of the double sort'), 12.5)
    TAB(*T['t4'], caption=L('表 7  双重排序汇总组合 CD1–CD5 的原始收益与异常收益（月度 %）', 'Table 7  Pooled double-sort portfolios CD1–CD5: raw and abnormal returns (monthly %)'), size=9)
    H(L('4.6  经济学解读与边界', '4.6  Interpretation and limits'), 2)
    P(L('五分组结果具有清晰的经济学逻辑：S 度量的是“下跌时缺少同伴分担”的风险，风险厌恶的投资者要求补偿，因此高 S 股票平均收益更高，在市场最差的月份也亏得更多；控制自身波动率和规模后方向不变。但需要明确三点边界。第一，市值加权价差的 t 值约 1.4，不足以在统计上确认一个独立的溢价。第二，异常收益对定价基准敏感：是否“异常”取决于规模因子如何构造，这是资产定价的联合假设问题。第三，H−L 是理论上的收益价差，相当于一个自定义的多空因子收益序列；A 股融券卖空受限，它不是普通账户可以无条件执行的真实多空策略。',
        'The quintile results follow a clear economic logic. S measures the risk of falling without peers sharing the loss; risk-averse investors demand compensation, so high-S stocks earn more on average and lose more in the worst market months, and the direction survives controls for own volatility and size. Three limits matter. First, with a t-statistic near 1.4, the value-weighted spread is not strong enough to establish an independent premium. Second, abnormal returns are sensitive to the benchmark: whether they are “abnormal” depends on how the size factor is built, a joint-hypothesis problem in asset pricing. Third, H−L is a theoretical return spread, equivalent to the return series of a custom long–short factor; short selling is restricted for A shares, so it is not a strategy an ordinary account can execute unconditionally.'))

    # ---- chapter 5 -------------------------------------------------------------------------
    H(L('第五章  风险管理交易策略', 'Chapter 5  Risk-management trading strategies'), 1)
    H(L('5.1  目标与时间安排', '5.1  Objective and timeline'), 2)
    P(L('资产定价检验回答“高 S 是否有补偿”，但没有回答“投资者应当怎么做”。本章把 S 用于一个可在 A 股执行的每月调仓多头组合，目标是在尽可能保留长期收益的同时减少极端亏损。图 10 是所有策略共用的月度流程：信号月末计算 S、波动率和市值；一个月后才在入场月最后一个交易日收盘成交；持有月逐日估值，现金按无风险利率计息。',
        'The pricing test asks whether high S is compensated; it does not say what an investor should do. This chapter applies S to a long-only, monthly-rebalanced portfolio that can be traded in the A-share market, aiming to keep long-run returns while limiting extreme losses. Figure 10 shows the shared monthly timeline: S, volatility and capitalization are measured at the signal month-end; trading happens one month later at the closing prices of the entry month’s last session; wealth is valued daily through the holding month and cash earns the risk-free rate.'))
    FIG('timeline', L('图 10  信号月、入场月与持有月', 'Figure 10  Signal month, entry month and holding month'), 16)
    H(L('5.2  策略定义', '5.2  Strategy definitions'), 2)
    P(L('所有策略都在“自身波动率最低的 20% 股票”这一低波动股票池内构建，权重基础为市值平方根 bᵢ ∝ √市值ᵢ。',
        'All strategies are built inside the low-volatility pool, the 20% of stocks with the lowest own volatility, and start from square-root capitalization weights bᵢ ∝ √capᵢ.'))
    TAB([L('策略', 'Strategy'), L('规则', 'Rule')],
        [[L('A 传统低波动（基准）', 'A Traditional low-volatility (benchmark)'), L('持有整个低波动股票池，权重 bᵢ', 'Hold the whole low-volatility pool with weights bᵢ')],
         [L('B 原增强：中间三组', 'B Original enhanced: middle three'), L('在低波动池内按 S 分五组，只持有中间三组（LV-CD2、3、4）', 'Split the pool into five S groups and hold only the middle three (LV-CD2, 3 and 4)')],
         [L('C S 风险倾斜', 'C S tilt'), L('保留完整股票池，wᵢ ∝ bᵢ × [1 + θ(1 − 2uᵢ)]，uᵢ 为 S 在池内的百分位；θ = 0 时退化为 A', 'Keep the whole pool with wᵢ ∝ bᵢ × [1 + θ(1 − 2uᵢ)], where uᵢ is the S percentile rank; θ = 0 reduces to A')],
         [L('风险预算', 'Risk budget'), L('股票仓位 = min(1, 15% ÷ 事前年化波动率)，其余持有现金；波动率用截至信号月的 12 个月收益估计', 'Equity share = min(1, 15% ÷ ex-ante annual volatility), remainder in cash; volatility is estimated from the twelve monthly returns ending at the signal month')],
         [L('恒定仓位对照', 'Constant-share control'), L('股票仓位固定为对应风险预算策略在 2001–2012 年的平均仓位', 'Equity share fixed at the 2001–2012 average of the matching budget strategy')]],
        caption=L('表 8  策略规则', 'Table 8  Strategy rules'), size=8.5)
    P(L('倾斜规则的经济含义：θ 越大，低 S 股票权重越高、高 S 股票权重越低，但不删除任何股票，θ = 0.25 或 0.50 时单只股票的权重乘数在 0.75–1.25 或 0.50–1.50 之间。这样既降低共同下跌暴露，又不完全放弃高 S 股票可能的收益补偿。',
        'The tilt lowers exposure to high-S stocks without removing any stock: at θ = 0.25 or 0.50 the weight multiplier ranges from 0.75–1.25 or 0.50–1.50. It reduces co-distress exposure while keeping some of the compensation that high-S stocks may offer.'))
    H(L('5.3  执行规则', '5.3  Execution'), 2)
    BULLET(L('权重：市值平方根加权；入场月最后一个交易日无有效报价的股票不买入，资金留在现金。',
              'Weights: square-root capitalization; a stock without a valid quote at the entry close is not bought and its allocation stays in cash.'))
    BULLET(L('成本：每单位成交金额（买和卖分别计）10 bp，0 bp 与 20 bp 作为敏感性；成交额按目标权重与上月末漂移后权重之差的绝对值加总。',
              'Costs: 10 bp per unit traded on buys and on sells, with 0 bp and 20 bp as sensitivity; traded value is the sum of absolute differences between target weights and last month’s drifted weights.'))
    BULLET(L('现金与缺失：现金按月度无风险利率逐日计息；整个持有月都没有有效报价的持仓按无风险利率估值，与月度定价检验的处理一致（平均占比不足 0.1%）。',
              'Cash and missing quotes: cash accrues the monthly risk-free rate daily; a holding with no valid quote in the whole month is valued at the risk-free rate, consistent with the monthly pricing study (under 0.1% of the portfolio on average).'))
    BULLET(L('无前视：风险预算只使用信号月及之前的收益；不使用杠杆；不用当月尚未实现的收益决定当月仓位。',
              'No look-ahead: the budget uses returns up to the signal month only; no leverage; the position of a month never depends on that month’s unrealized return.'))
    H(L('5.4  规则确定程序', '5.4  How the rules were fixed'), 2)
    P(L(f'倾斜强度只测试事先规定的 θ = 0、0.25、0.50，按 2001–2012 研究期的 Calmar 比率（净年化收益 ÷ 最大回撤）确定主规则：A、C0.25、C0.50 的 Calmar 分别为 {N["cal_lowvol"]}、{N["cal_tilt25"]}、{N["cal_tilt50"]}，研究期内倾斜没有优于基准，因此主规则保持 θ = 0，倾斜结果作为对照如实报告。最终策略的筛选参考三项事先给出的经济目标：相对满仓传统低波动基准保留 90% 以上的正年化收益、最大回撤至少减少 3 个百分点、ES 或下行波动率相对改善至少 5%。这些目标不是必须达到的结果，也不在看到结果后调整。2013–2024 年为固定规则后的分期检验；由于这些时期此前都参与过项目分析，本文不把它们当作完全独立的确认性样本。',
        f'Only the pre-specified tilts θ = 0, 0.25 and 0.50 are tested. The main rule is set by the Calmar ratio (net CAGR divided by maximum drawdown) in the 2001–2012 research period: A, C0.25 and C0.50 score {N["cal_lowvol"]}, {N["cal_tilt25"]} and {N["cal_tilt50"]}, so the tilt does not beat the benchmark in the research period, the main rule stays at θ = 0 and the tilt results are reported as a control. The final strategy is screened against three pre-stated economic targets relative to the fully invested low-volatility benchmark: keep at least 90% of the positive annual return, cut the maximum drawdown by at least 3 percentage points, and improve ES or downside volatility by at least 5%. These are reference targets, not required outcomes, and they are not changed after seeing results. The 2013–2024 period is a fixed-rule check. All these periods had been examined earlier in the project, so none is treated as a fully independent confirmation sample.'))

    # ---- chapter 6 -------------------------------------------------------------------------
    H(L('第六章  投资组合绩效', 'Chapter 6  Portfolio performance'), 1)
    H(L('6.1  全期绩效总表', '6.1  Full-period performance'), 2)
    P(L('表 9 是本课程项目最重要的结果表。所有策略使用相同的日度估值规则：由实际持仓的日收益计算净值，再由日收益计算年化波动率、下行波动率（目标收益率为 0）、日度 ES95%（最差 5% 交易日的平均收益）、最大回撤（日度净值相对此前高点）以及 Sharpe、Sortino 和 Calmar 比率；年化按样本实际年均约 243 个交易日折算。',
        'Table 9 is the project’s central results table. Every strategy is valued the same way: daily net returns of actual holdings build the wealth path, from which the report calculates annualized volatility, downside deviation (target return zero), daily ES95% (mean return of the worst 5% of days), maximum drawdown (daily net value from its running peak) and the Sharpe, Sortino and Calmar ratios. Returns are annualized with the sample’s own average of about 243 sessions a year.'))
    header, rows = T['t5']
    rows = [[SHORT[(s, r)][0 if zh else 1], *row[1:]] for (s, r), row in zip([(s, r) for s, r, *_ in STRATEGIES], rows)]
    TAB(header, rows, widths=[.215, .075, .075, .075, .078, .075, .072, .072, .072, .072, .078],
        caption=L('表 9  金融绩效总表（2001 年 2 月–2024 年 12 月，净收益，10 bp 成本；日度指标）',
                   'Table 9  Financial performance (February 2001 – December 2024, net of 10 bp; daily statistics)'), size=7.4,
        note=L('注：策略回测从 2001 年 2 月开始持有，共 287 个月；市场为全部 A 股市值加权的毛收益参考；换手率为月度单边成交额占组合的比例；“恒定仓位”的固定比例为风险预算策略 2001–2012 年的平均仓位。',
               'Notes: funded holding starts in February 2001 (287 months); the market is the gross capitalization-weighted return of all A shares; turnover is one-sided monthly traded value as a share of the portfolio; the constant share equals the matching budget strategy’s 2001–2012 average.'))
    P(L(f'三点观察。第一，满仓状态下，B 把净年化从 {N["a_cagr"]} 提高到 {N["b_cagr"]}，但最大回撤几乎不变（{N["a_mdd"]} 与 {N["b_mdd"]}）；S 倾斜 C 把回撤变化控制在 0.2 个百分点以内，同时损失了收益。第二，15% 风险预算是唯一明显压低回撤的工具：A + 预算的回撤降至 {N["arb_mdd"]}，B + 预算降至 {N["brb_mdd"]}，平均股票仓位降到 {N["brb_eq"]}–{N["arb_eq"]}。第三，在同样的预算规则下，基于 S 的持仓（B + 预算）比传统持仓（A + 预算）年化高 {N["rb_vs_arb_cagr"]} 个百分点，回撤低 {N["rb_vs_arb_mdd"]} 个百分点，Sortino 与 Calmar 都是全表最高。',
        f'Three observations. First, at full equity B raises the net CAGR from {N["a_cagr"]} to {N["b_cagr"]} while the maximum drawdown is almost unchanged ({N["a_mdd"]} versus {N["b_mdd"]}); the S tilt C moves the drawdown by less than 0.2 percentage points and gives up return. Second, the 15% risk budget is the only tool that clearly cuts drawdowns: A + budget falls to {N["arb_mdd"]} and B + budget to {N["brb_mdd"]}, with average equity of {N["brb_eq"]}–{N["arb_eq"]}. Third, under the same budget rule, the S-based holdings (B + budget) earn {N["rb_vs_arb_cagr"]} percentage points more a year than the traditional holdings (A + budget) with a drawdown {N["rb_vs_arb_mdd"]} percentage points smaller, and they have the highest Sortino and Calmar ratios in the table.'))
    H(L('6.2  四张核心金融图', '6.2  Four core financial exhibits'), 2)
    FIG('nav', L('图 11  各策略累计净值（对数刻度）', 'Figure 11  Cumulative net wealth of the strategies (log scale)'), 16)
    FIG('drawdown', L('图 12  各策略最大回撤曲线', 'Figure 12  Drawdown curves of the strategies'), 16)
    FIG('scatter', L('图 13  年化收益与最大回撤', 'Figure 13  Annual return against maximum drawdown'), 14.2)
    FIG('tail', L('图 14  极端损失、下行波动率与风险调整收益对照', 'Figure 14  Tail loss, downside volatility and risk-adjusted return'), 16)
    H(L('6.3  分期检验', '6.3  Sub-periods'), 2)
    P(L('表 10 把样本分为 2001–2012 研究期、2013–2024 固定规则期和 2025 年扩展期。',
        'Table 10 splits the sample into the 2001–2012 research period, the 2013–2024 fixed-rule period and the 2025 extension.'))
    TAB(*T['t6'], caption=L('表 10  分期绩效（净年化 %、最大回撤 %、日度 ES95 %）', 'Table 10  Performance by sub-period (net CAGR %, max drawdown %, daily ES95 %)'), size=7.6)
    FIG('subperiod', L('图 15  研究期与固定规则期的年化收益与回撤', 'Figure 15  Annual return and drawdown in the research and fixed-rule periods'), 15.8)
    P(L(f'风险预算的效果在两段都成立：A + 预算在 2013–2024 年取得 {N["arb_late_cagr"]} 的净年化和 {N["arb_late_mdd"]} 的回撤（满仓 A 为 {N["a_late_cagr"]}、{N["a_late_mdd"]}）。但基于 S 的持仓调整并不稳定：研究期内 B + 预算比 A + 预算年化高 {N["rb_vs_arb_cagr_early"]} 个百分点，固定规则期反而低 {N["rb_vs_arb_cagr_late"]} 个百分点，回撤也更深（{N["late_brb_mdd"]} 对 {N["late_arb_mdd"]}，主要来自 2015 年股灾）。这与第四章一致——S 的补偿集中在小盘股活跃的早期。2025 年所有低波动策略都落后于上涨 {N["mkt_ext_cagr"]} 的市场，属于风格不利的年份。',
        f'The budget works in both halves: in 2013–2024, A + budget earns {N["arb_late_cagr"]} with a drawdown of {N["arb_late_mdd"]} (fully invested A: {N["a_late_cagr"]} and {N["a_late_mdd"]}). The S-based holdings are less stable: B + budget beats A + budget by {N["rb_vs_arb_cagr_early"]} percentage points a year in the research period but trails by {N["rb_vs_arb_cagr_late"]} points in the fixed-rule period, with a deeper drawdown ({N["late_brb_mdd"]} versus {N["late_arb_mdd"]}, mainly the 2015 crash). This matches Chapter 4: the compensation for S was concentrated in the early years when small caps were strong. In 2025 every low-volatility strategy trailed a market that gained {N["mkt_ext_cagr"]}; it was an unfavorable year for the style.'))
    FIG('equity_share', L('图 16  风险预算策略的股票仓位', 'Figure 16  Equity share of the budget strategies'), 16)
    H(L('6.4  交易成本敏感性', '6.4  Transaction costs'), 2)
    P(L('表 11 把单边成本设为 0、10、20 bp。低波动策略月换手率在 9%–23% 之间，成本每增加 10 bp，年化收益下降约 0.2–0.6 个百分点；提高成本会缩小 B 相对 A 的优势，但不改变“预算显著降低回撤”的结论。',
        'Table 11 sets the per-side cost at 0, 10 and 20 bp. Monthly turnover ranges from 9% to 23%; each extra 10 bp lowers the annual return by roughly 0.2–0.6 percentage points. Higher costs narrow B’s edge over A but do not change the conclusion that the budget materially reduces drawdowns.'))
    TAB(*T['t7'], caption=L('表 11  成本敏感性（净年化 % 与最大回撤 %）', 'Table 11  Cost sensitivity (net CAGR % and max drawdown %)'), size=8)
    H(L('6.5  压力时期', '6.5  Stress periods'), 2)
    P(L(f'压力时期采用所有策略共享的市场定义：以全部 A 股市值加权组合滚动一年（250 个交易日）累计收益衡量，取最深的四段互不重叠的窗口（图 17、表 12）。满仓低波动组合在 2007–2008 年窗口下跌约 58%，仅略好于市场的 −69%：系统性下跌中，低波动股票同样一起下跌，这正是共同下跌风险。风险预算把该窗口的损失压到 {N["win_brb"][2]} 至 {N["win_arb"][2]}，恒定仓位约为 {N["win_bc"][2]} 至 {N["win_ac"][2]}。',
        f'Stress periods use one market definition shared by all strategies: the four deepest non-overlapping one-year (250-session) windows of the capitalization-weighted all-A-share portfolio (Figure 17 and Table 12). Fully invested low-volatility portfolios lose about 58% in the 2007–2008 window, only slightly better than the market’s −69%: in a systemic decline low-volatility stocks fall together as well, which is exactly co-distress risk. The budget cuts the loss in that window to {N["win_brb"][2]}–{N["win_arb"][2]}, versus {N["win_bc"]}–{N["win_ac"]} for the constant share.'))
    FIG('stress_windows', L('图 17  四段共享市场压力窗口内的累计收益', 'Figure 17  Cumulative return inside four shared stress windows'), 16)
    TAB(*T['t8'], caption=L('表 12  压力窗口内的累计收益与区间内回撤（%）。①–④ 依次为：' + '；'.join(N['windows']),
                            'Table 12  Return and drawdown inside the stress windows (%). Windows ①–④: ' + '; '.join(N['windows'])), size=8)
    P(L(f'按“市场最差 10% 月份”的月度定义，满仓 A 在压力月平均下跌 {N["a_stress"]}，B 下跌 {N["b_stress"]}；A + 预算下跌 {N["arb_stress"]}，B + 预算下跌 {N["brb_stress"]}。',
        f'By the monthly definition of the worst tenth of market months, fully invested A loses {N["a_stress"]} on average in stress months and B {N["b_stress"]}; A + budget loses {N["arb_stress"]} and B + budget {N["brb_stress"]}.'))
    H(L('6.6  风险改善来自共同下跌指标，还是仅仅来自降低仓位', '6.6  Is the improvement due to the co-distress score or to holding less equity?'), 2)
    TAB([L('比较', 'Comparison'), L('年化差（百分点）', 'CAGR gap (pp)'), L('回撤差（百分点，正值为改善）', 'Drawdown gap (pp, positive is better)')],
        [[L('① 仅调整持仓（满仓）：B − A', 'Holdings only, fully invested: B − A'), gap('cagr', ('middle', 'full'), ('lowvol', 'full')), gap('mdd', ('middle', 'full'), ('lowvol', 'full'))],
         [L('② 仅降低仓位（持仓不变）：A + 预算 − A', 'Position only, same holdings: A + budget − A'), gap('cagr', ('lowvol', 'budget'), ('lowvol', 'full')), gap('mdd', ('lowvol', 'budget'), ('lowvol', 'full'))],
         [L('③ 两者同时：B + 预算 − A', 'Both: B + budget − A'), gap('cagr', ('middle', 'budget'), ('lowvol', 'full')), gap('mdd', ('middle', 'budget'), ('lowvol', 'full'))],
         [L('④ 同一预算规则下调整持仓：B + 预算 − A + 预算', 'Holdings under the same budget: B + budget − A + budget'), gap('cagr', ('middle', 'budget'), ('lowvol', 'budget')), gap('mdd', ('middle', 'budget'), ('lowvol', 'budget'))],
         [L('⑤ 动态预算对比恒定仓位（A）', 'Dynamic budget versus constant share (A)'), gap('cagr', ('lowvol', 'budget'), ('lowvol', 'constant')), gap('mdd', ('lowvol', 'budget'), ('lowvol', 'constant'))],
         [L('⑥ 动态预算对比恒定仓位（B）', 'Dynamic budget versus constant share (B)'), gap('cagr', ('middle', 'budget'), ('middle', 'constant')), gap('mdd', ('middle', 'budget'), ('middle', 'constant'))],
         [L('⑦ 事后同平均仓位诊断：B + 预算 − A@同仓位', 'Ex-post matched-equity diagnostic: B + budget − A at the same equity share'), f'{float(N["post_vs_cagr"]):+.2f}', f'{float(N["post_vs_mdd"]):+.1f}']],
        caption=L('表 13  风险改善的来源分解（2001–2024）', 'Table 13  Where the risk improvement comes from (2001–2024)'), size=8.5,
        note=L('注：第 ⑦ 行把传统低波动策略事后缩放到与 B + 预算相同的全期平均仓位，仅用于归因诊断，不是事前可交易的策略。',
               'Note: row ⑦ rescales the traditional strategy after the fact to the same full-period average equity share as B + budget; it is an attribution diagnostic, not a tradable ex-ante rule.'))
    P(L(f'分解的结论很清楚。若先降低仓位再调整持仓，{N["mdd_gain"]} 个百分点的回撤改善中约 {N["share_of_dd_position"]}% 来自股票仓位下降（第②行），约 {N["share_of_dd_selection"]}% 来自基于 S 的持仓调整（第④行）；若反过来先在满仓状态下调整持仓，回撤几乎不变（第①行仅改善 {N["selection_alone_mdd"][1:]} 个百分点）。动态预算相对恒定仓位只有小幅增量（第⑤⑥行：年化约 +0.2 个百分点，回撤多降 1–4 个百分点），而恒定仓位策略本身就已把回撤降低 {N["const_cut_a"]}–{N["const_cut_b"]} 个百分点。因此，回撤保护主要来自“少持有股票”，S 信息的经济价值主要体现在同等仓位下更高的收益：在相同预算规则下年化高 {N["rb_vs_arb_cagr"]} 个百分点，事后同平均仓位的诊断也给出 {N["post_vs_cagr"]} 个百分点的差距。这一收益增量集中在 2001–2012 年。',
        f'The decomposition is clear. Taking position first, about {N["share_of_dd_position"]}% of the {N["mdd_gain"]}-point drawdown reduction comes from holding less equity (row ②) and about {N["share_of_dd_selection"]}% from the S-based holdings (row ④). Taking holdings first at full equity, the drawdown barely moves (row ① improves by only {N["selection_alone_mdd"][1:]} points). The dynamic budget adds only a little to a constant equity share (rows ⑤ and ⑥: about +0.2 percentage points of annual return and 1–4 points more drawdown reduction), while the constant-share strategies alone already cut the drawdown by {N["const_cut_a"]}–{N["const_cut_b"]} points. Drawdown protection therefore comes mainly from holding less equity, and the economic value of the S information shows up mainly as a higher return at a comparable equity share: {N["rb_vs_arb_cagr"]} percentage points a year under the same budget rule and a {N["post_vs_cagr"]}-point gap in the ex-post matched-equity diagnostic. This return gain is concentrated in 2001–2012.'))
    H(L('6.7  最终策略', '6.7  Final strategy'), 2)
    P(L(f'按 5.4 节事先给出的筛选程序和参考目标，最终选择“B + 15% 风险预算”。它保留传统低波动基准 {N["ret_ratio"]} 的正年化收益（{N["brb_cagr"]} 对 {N["a_cagr"]}），最大回撤减少 {N["mdd_gain"]} 个百分点（{N["brb_mdd"]} 对 {N["a_mdd"]}），ES95 改善 {N["es_gain"]}、下行波动率改善 {N["ds_gain"]}，三项参考目标全部达到；同一预算规则下的传统低波动策略只保留 {N["ret_ratio_arb"]} 的基准收益，未达到 90% 的目标。它的不足同样需要说明：月换手率较高（{N["brb_to"]}），2013–2024 年的增量不如研究期，2015 年股灾中的回撤（{N["late_brb_mdd"]}）深于同期 A + 预算（{N["late_arb_mdd"]}）。',
        f'Following the procedure and reference targets fixed in Section 5.4, the final choice is B + 15% risk budget. It keeps {N["ret_ratio"]} of the traditional low-volatility return ({N["brb_cagr"]} versus {N["a_cagr"]}), reduces the maximum drawdown by {N["mdd_gain"]} percentage points ({N["brb_mdd"]} versus {N["a_mdd"]}), improves ES95 by {N["es_gain"]} and downside deviation by {N["ds_gain"]}, and meets all three reference targets; the traditional strategy under the same budget keeps only {N["ret_ratio_arb"]} of the benchmark return and misses the 90% target. Its weaknesses are equally clear: turnover is high ({N["brb_to"]} a month), the gain after 2012 is smaller than in the research period, and its drawdown in the 2015 crash ({N["late_brb_mdd"]} in the 2013–2024 period) is deeper than A + budget ({N["late_arb_mdd"]}).'))

    # ---- chapter 7 -------------------------------------------------------------------------
    H(L('第七章  PairMask 前瞻性联合风险预测（拓展）', 'Chapter 7  PairMask: forward-looking joint risk forecasts (extension)'), 1)
    H(L('7.1  从历史统计到前瞻预测', '7.1  From historical counts to forecasts'), 2)
    P(L('指标 S 只能统计过去一年的共同坏日，它默认“过去的搭配会延续到下个月”。PairMask 是小组早期训练的神经网络模型，尝试预测未来一小时内八个行业（石油石化、钢铁、工程机械、家电、白酒、医药、通信、电力）中哪些会同时进入高波动状态。八个行业各有“承压”和“未承压”两种状态，共 2⁸ = 256 种联合状态。',
        'The score S only counts bad days over the past year and assumes that yesterday’s pairings persist into next month. PairMask, a neural model trained earlier by the group, tries to predict which of eight sectors (oil, steel, machinery, appliances, spirits, pharmaceuticals, telecom, power) will enter a high-volatility state together within the next hour. Each sector can be stressed or calm, giving 2⁸ = 256 joint states.'))
    FIG('pm_path', L('图 18  历史指标与前瞻预测', 'Figure 18  Historical score and forward-looking forecast'), 16)
    P(L('理解 PairMask 的作用需要三个层次。边际概率回答“单个行业承压的可能性”；CB（条件伯努利）在知道预计有多少个行业同时承压的前提下，按各行业自身倾向分配概率；PairMask 进一步考虑特定行业对之间的交互（例如通信与家电是否倾向于一起承压）。用公式表示：',
        'Three layers explain what PairMask adds. Marginal probabilities give the chance that a single sector is stressed. Conditional Bernoulli (CB) allocates probabilities given how many sectors are expected to be stressed at once, following each sector’s own tendency. PairMask further accounts for interactions between particular pairs of sectors, such as telecom and appliances. In symbols:'))
    FORMULA('P(X = x | h) = P(K = |x| | h) × P(X = x | K = |x|, h)')
    P(L('CB 与 PairMask 共享承压行业数 K 的分布，区别只在于第二项。完整联合概率可以用来判断组合资金是否集中在“会同时承压”的行业上：若资金等权分布在四个行业，而这四个行业总是同时承压，组合的承压资金集中度 Z² = Σwᵢ²Xᵢ 就很高。需要强调，实际承压 Z² 度量的是同时进入高波动的资金比例，不是实际亏损。',
        'CB and PairMask share the distribution of the stressed count K and differ only in the second term. The full joint probability tells whether capital is concentrated in sectors that stress together: if capital is spread equally over four sectors that always stress together, the stressed-capital concentration Z² = Σwᵢ²Xᵢ is high. Realized Z² measures the share of capital in jointly high-volatility sectors; it is not a realized loss.'))
    H(L('7.2  既有结果', '7.2  Existing results'), 2)
    P(L(f'本节全部复用项目已完成的结果，没有重新训练模型。预测层面（图 19、表 14），在 2024–2025 年 968 个面板日上，“半数资金承压”事件的 Brier 误差由历史经验法的 {N["brier_hist"]} 降至 PairMask 的 {N["brier_pm"]}，但独立边际（{N["brier_ind"]}）与 CB（{N["brier_cb"]}）达到同样的水平：金融风险信息主要来自边际概率与承压行业数，行业对交互的额外贡献很小。',
        f'This section reuses results already completed in the project; no model was retrained. For forecasting (Figure 19 and Table 14), over 968 panel-days in 2024–2025 the Brier error of the half-capital stress event falls from {N["brier_hist"]} under the historical law to {N["brier_pm"]} under PairMask, but independent marginals ({N["brier_ind"]}) and CB ({N["brier_cb"]}) reach the same level: the financial risk information comes mainly from marginals and the stressed count, with little extra from pair interactions.'))
    FIG('pm_scores', L('图 19  “半数资金承压”概率的预测误差', 'Figure 19  Forecast error for the half-capital stress event'), 12.8)
    FIG('pm_alloc', L('图 20  行业配置：实际承压集中度与 23 个月的收益、回撤', 'Figure 20  Sector allocation: realized stress concentration and 23-month return and drawdown'), 15.8)
    P(L(f'配置层面（图 20、表 14），直接按 PairMask 联合分布优化行业权重，把实际承压资金集中度 Z² 由逆波动基准的 {N["z_base"]} 降到 {N["z_pm"]}（−{N["z_gain"]}）；但在相同的 23 个共同持有月内，净年化 {N["law_pm_cagr"]} 低于历史法 {N["law_hist_cagr"]}，波动 {N["law_pm_vol"]} 对 {N["law_hist_vol"]}，最大回撤 {N["law_pm_mdd"]} 对 {N["law_hist_mdd"]}。更早的 A–D 行业策略（表 15）结论相同：PairMask 调权（D）与条件伯努利调权（C）满仓年化分别为 {N["pm_d_cagr"]} 与 {N["pm_c_cagr"]}，D − C 的月均差为 {N["pm_dc"]} 个基点，95% 区间 [{N["pm_dc_lo"]}, {N["pm_dc_hi"]}]，统计上无法区分。',
        f'For allocation (Figure 20 and Table 14), optimizing sector weights directly on the PairMask joint law lowers realized Z² from {N["z_base"]} under the inverse-volatility benchmark to {N["z_pm"]} (−{N["z_gain"]}). Over the same 23 holding months, however, its net CAGR of {N["law_pm_cagr"]} trails the historical law’s {N["law_hist_cagr"]}, with volatility {N["law_pm_vol"]} versus {N["law_hist_vol"]} and maximum drawdown {N["law_pm_mdd"]} versus {N["law_hist_mdd"]}. The earlier A–D sector strategies (Table 15) agree: fully invested PairMask tilting (D) and CB tilting (C) earn {N["pm_d_cagr"]} and {N["pm_c_cagr"]}; the D − C difference is {N["pm_dc"]} basis points a month with a 95% interval of [{N["pm_dc_lo"]}, {N["pm_dc_hi"]}], statistically indistinguishable.'))
    TAB(*T['t11'], caption=L('表 14  四种联合分布的行业配置结果（两套面板合并，23 个共同持有月，10 bp 成本）',
                             'Table 14  Sector allocation under four joint laws (two panels combined, 23 shared holding months, 10 bp costs)'), size=8)
    TAB(*T['t10'], caption=L('表 15  A–D 行业策略：满仓、告警减仓与恒定仓位', 'Table 15  A–D sector strategies: full equity, alert budget and constant share'), size=8,
        note=L('注：A 按行业历史波动率倒数配置；B 用边际压力调权；C 用条件伯努利；D 用 PairMask。告警减仓把“至少四个行业承压”的概率作为减仓比例。',
               'Notes: A weights sectors by inverse historical volatility; B tilts by marginal stress; C uses conditional Bernoulli; D uses PairMask. The alert budget cuts equity by the probability that at least four sectors are stressed.'))
    P(L(f'PairMask 能否用于事件驱动的风险保护？既有实验把“至少四个行业同时承压”的预测概率直接作为减仓比例（表 15 的“告警减仓”列）：D 的波动率由满仓的 {N["pm_d_vol"]} 降到 {N["pm_alert_vol"]}，回撤由 {N["pm_d_mdd"]} 降到 {N["pm_alert_mdd"]}。但把仓位固定在告警策略的平均仓位（{N["pm_alert_eq"]}），波动和回撤进一步降到 {N["pm_const_vol"]} 与 {N["pm_const_mdd"]}。也就是说，风险下降来自持有更多现金，而不是 PairMask 的择时；并且 CB 与 PairMask 共享告警概率，这一结果不能归功于行业对交互。鉴于此，本轮没有新增 PairMask 风险保护实验。',
        f'Can PairMask drive event-driven risk protection? An existing experiment converts the predicted probability that at least four sectors stress together into a proportional cut in equity (the alert columns of Table 15). D’s volatility falls from {N["pm_d_vol"]} fully invested to {N["pm_alert_vol"]}, and its drawdown from {N["pm_d_mdd"]} to {N["pm_alert_mdd"]}. Yet fixing the equity share at the alert strategy’s average ({N["pm_alert_eq"]}) lowers volatility and drawdown further, to {N["pm_const_vol"]} and {N["pm_const_mdd"]}. The risk reduction comes from holding more cash, not from PairMask timing, and because CB shares the alert probability with PairMask the result cannot be credited to pair interactions. For this reason no new PairMask protection experiment was run in this round.'))
    H(L('7.3  高频交易的局限', '7.3  Limits of high-frequency trading'), 2)
    P(L(f'高频验收实验（32 只股票、2024–2025 年、五分钟账本）给出了选择低频路线的直接理由。在包含佣金、印花税、过户费和滑点的制度费率下，每月调仓一次净年化 {N["f0_real"]}，每日一次 {N["f1_real"]}，每日四次仅 {N["f2_real"]}；每日四次的日均成交额高达 {N["f2_turn"]}，即使零成本也不比低频好。传统逆波动配置在同一账本下年化 {N["hf_inverse"]}（Sharpe {N["hf_inverse_sh"]}），高于 PairMask 混合配置的 {N["hf_pm"]}（Sharpe {N["hf_pm_sh"]}）。更频繁的调仓没有带来足够高的净收益和夏普比率，因此高频结果只保留一页备用（附录 C）。',
        f'The intraday acceptance study (32 stocks, 2024–2025, five-minute ledger) gives the direct reason for choosing a low-frequency route. Under institutional fees that include commission, stamp duty, transfer fees and slippage, rebalancing once a month earns {N["f0_real"]}, once a day {N["f1_real"]} and four times a day only {N["f2_real"]}; the last turns over {N["f2_turn"]} of the portfolio a day and is no better than the low-frequency rules even at zero cost. In the same ledger the traditional inverse-volatility rule earns {N["hf_inverse"]} (Sharpe {N["hf_inverse_sh"]}) against {N["hf_pm"]} for the PairMask hybrid (Sharpe {N["hf_pm_sh"]}). Faster trading did not deliver a high enough net return or Sharpe ratio, so the intraday results are kept to one backup page (Appendix C).'))
    P(L('范围说明：5,333 只股票的 24 年回测与 32 只股票的 PairMask 短期实验分别报告。PairMask 没有参与第六章任何主策略，长期主策略的风险改善不能归功于 PairMask；其真实金融收益、波动和回撤没有稳定改善。',
        'Scope: the 24-year backtest of 5,333 stocks and the short PairMask experiment on 32 stocks are reported separately. PairMask takes no part in any main strategy of Chapter 6, so the long-run risk improvement cannot be credited to it, and its own financial returns, volatility and drawdowns show no stable improvement.'))

    # ---- chapter 8 -------------------------------------------------------------------------
    H(L('第八章  结论与局限', 'Chapter 8  Conclusions and limitations'), 1)
    H(L('共同下跌指标是否具有资产定价意义？', 'Is the co-distress score priced?'), 2)
    P(L(f'有，但证据有条件。按 S 的五分组收益单调上升，高 S 股票在市场最差月份亏得更多，控制波动率和规模后方向不变，这与风险补偿的解释一致。不过市值加权价差的 t 值只有 {N["hl_t"]}，是否构成“异常收益”取决于规模因子的构造：本地 FF3 下 α 为 {N["hl_ff3"]}，CH-3 下为 {N["hl_ch3"]}（t = {N["hl_ch3_t"]}）。',
        f'Yes, with conditions. Returns rise monotonically across the S quintiles, high-S stocks lose more in the worst market months, and the direction survives controls for volatility and size, all consistent with risk compensation. The value-weighted spread has a t-statistic of only {N["hl_t"]}, however, and whether it is “abnormal” depends on how the size factor is built: the alpha is {N["hl_ff3"]} under local FF3 and {N["hl_ch3"]} under CH-3 (t = {N["hl_ch3_t"]}).'))
    H(L('它能否改善投资组合管理？', 'Does it improve portfolio management?'), 2)
    P(L(f'能改善收益，难以单独提供回撤保护。基于 S 的中间三组持仓在同等风险预算下把年化提高约 {N["rb_vs_arb_cagr"]} 个百分点；最终策略“中间三组 + 15% 风险预算”保留 {N["ret_ratio"]} 的基准收益，最大回撤减少 {N["mdd_gain"]} 个百分点，ES95 改善 {N["es_gain"]}。但约 {N["share_of_dd_position"]}% 的回撤改善来自股票仓位下降，按 S 倾斜权重本身几乎不改变回撤；系统性下跌时低波动股票同样一起下跌，仓位管理才是回撤保护的主要来源。',
        f'It improves returns but offers little drawdown protection on its own. Under the same risk budget, the S-based middle-three holdings add about {N["rb_vs_arb_cagr"]} percentage points of annual return. The final rule, middle three plus a 15% volatility budget, keeps {N["ret_ratio"]} of the benchmark return, cuts the maximum drawdown by {N["mdd_gain"]} points and improves ES95 by {N["es_gain"]}. About {N["share_of_dd_position"]}% of the drawdown reduction nevertheless comes from holding less equity, and tilting by S alone barely moves the drawdown. In systemic declines low-volatility stocks fall together; position sizing is the main source of protection.'))
    H(L('PairMask 是否具有额外投资价值？', 'Does PairMask add investment value?'), 2)
    P(L(f'目前没有稳定证据。PairMask 把行业承压资金集中度降低 {N["z_gain"]}，预测误差明显低于历史经验法，但与条件伯努利、独立边际相当；23 个月的净年化 {N["law_pm_cagr"]} 低于传统基准，高频调仓又被交易成本抵消。它提供的是关于“哪些行业可能同时承压”的信息，而不是可直接兑现的收益。',
        f'There is no stable evidence so far. PairMask lowers the stressed-capital concentration by {N["z_gain"]} and forecasts far better than the historical law, but it matches conditional Bernoulli and independent marginals. Its 23-month net CAGR of {N["law_pm_cagr"]} trails the traditional benchmark, and faster trading is absorbed by transaction costs. It offers information about which sectors may stress together, not a return that can be harvested directly.'))
    H(L('局限', 'Limitations'), 2)
    BULLET(L('样本期都曾在项目早期被分析过，分期检验不是完全独立的确认性测试；中间三组规则也来自早期探索。',
              'Every period had been analyzed earlier in the project, so the sub-period checks are not fully independent confirmation, and the middle-three rule itself came from early exploration.'))
    BULLET(L('行情档案缺少历史 ST 标记和退市回收值；停牌整月的持仓按无风险利率估值，卖出的可成交性未逐一核实。',
              'The price archive lacks historical ST flags and delisting recoveries; holdings suspended for a whole month are valued at the risk-free rate, and the tradability of sales was not verified case by case.'))
    BULLET(L('风险预算用 12 个月月度收益估计波动率，样本少、噪声大；15% 的目标波动率是事先给定的，未做参数搜索。',
              'The risk budget estimates volatility from twelve monthly returns, a small and noisy sample; the 15% target is pre-specified and was not tuned.'))
    BULLET(L('H−L 是理论价差，未考虑融券成本与可行性；PairMask 实验只有 32 只股票、23 个共同持有月。',
              'H−L is a theoretical spread that ignores short-borrowing cost and availability; the PairMask experiment covers 32 stocks and 23 shared holding months.'))

    # ---- appendices ------------------------------------------------------------------------
    H(L('附录 A  真实数据与组员贡献', 'Appendix A  Actual data and contributions'), 1)
    P(L('下表为 2024 年 11 月末形成、2024 年 12 月持有的 15 行真实数据，包含列名、排序变量和收益率。S 与日波动率由 2023-11 至 2024-11 的日线计算；Q 为全市场按 S 的五分组，V 为按自身波动率的五分层；次月收益为 2024 年 12 月的复权收益。',
        'The table shows fifteen real records formed at the end of November 2024 and held in December 2024, with column names, the sorting variable and realized returns. S and daily volatility use daily data from November 2023 to November 2024; Q is the whole-market S quintile and V the own-volatility band; the last column is the adjusted return of December 2024.'))
    TAB(*snapshot_table(results, lang), size=8.5, widths=[.11, .16, .08, .075, .09, .055, .055, .155, .11])
    P(L('小组成员与分工（请如实填写，贡献比例合计 100%；名单须于 2026 年 12 月 10 日前报助教）。',
        'Group members and contributions (complete truthfully; shares must sum to 100%; the roster is due to the TA by December 10, 2026).'))
    TAB([L('姓名', 'Name'), L('学号', 'Student ID'), L('任务分工', 'Tasks'), L('编程负责人', 'Programming lead'), L('贡献 %', 'Share %')],
        [['', '', '', '', ''] for _ in range(5)], size=9)
    H(L('附录 B  核心分析代码', 'Appendix B  Core analysis code'), 1)
    P(L('以下摘录自仓库 src 目录：指标 S 的计算、单变量五分组的形成、风险预算与逐日估值、绩效指标计算。完整代码、数据说明与复现步骤见仓库 README。',
        'Excerpts from the src folder of the repository: computing the score S, forming the univariate quintiles, the risk budget with daily valuation, and the performance statistics. Full code, data notes and replication steps are in the repository README.'))
    CODE('daily_signal.py', 20, 28)
    CODE('univariate_sort.py', 64, 80)
    CODE('risk_strategies.py', 98, 106)
    CODE('risk_strategies.py', 142, 157)
    CODE('risk_performance.py', 19, 33)
    H(L('附录 C  高频交易验收摘要（备用页）', 'Appendix C  Intraday acceptance summary (backup page)'), 1)
    P(L(f'32 只股票（两套互不重叠的八行业面板）、2024–2025 年、五分钟连续账本，含 T+1、隔夜和费用。每日一次调仓时，传统逆波动配置净年化 {N["hf_inverse"]}（Sharpe {N["hf_inverse_sh"]}，ES95 {N["hf_inverse_es"]}），传统 Markowitz {N["hf_markowitz"]}（{N["hf_markowitz_sh"]}），历史联合 {N["hf_hist"]}，CB {N["hf_cb"]}，PairMask {N["hf_pm"]}（{N["hf_pm_sh"]}，ES95 {N["hf_pm_es"]}）。',
        f'Thirty-two stocks in two disjoint eight-sector panels, 2024–2025, a continuous five-minute ledger with T+1, overnight returns and fees. With one rebalance a day, the traditional inverse-volatility rule earns {N["hf_inverse"]} (Sharpe {N["hf_inverse_sh"]}, ES95 {N["hf_inverse_es"]}), traditional Markowitz {N["hf_markowitz"]} ({N["hf_markowitz_sh"]}), the historical joint law {N["hf_hist"]}, CB {N["hf_cb"]} and PairMask {N["hf_pm"]} ({N["hf_pm_sh"]}, ES95 {N["hf_pm_es"]}).'))
    TAB(*T['t12'], caption=L('表 C1  调仓频率与交易成本（PairMask 混合配置，T+1，净年化 %）',
                              'Table C1  Rebalancing frequency and transaction costs (PairMask hybrid, T+1, net CAGR %)'), size=9)
    FIG('pm_frequency', L('图 C1  调仓越频繁，交易成本越高', 'Figure C1  Faster rebalancing, higher trading costs'), 14.5)
    H(L('附录 D  补充表格', 'Appendix D  Supplementary tables'), 1)
    TAB(*T['t2b'], caption=L('表 D1  等权五分组的平均月度原始收益（稳健性检验，%）', 'Table D1  Mean monthly raw returns, equal-weighted quintiles (robustness, %)'), size=9.5)
    TAB(*T['t3b'], caption=L('表 D2  等权五分组的异常收益与 t 值（稳健性检验，月度 %）', 'Table D2  Abnormal returns, equal-weighted quintiles (robustness, monthly %)'), size=9.5)
    TAB(*T['t4c'], caption=L('表 D3  最低波动层内 S 分组（LV-CD）的满仓净绩效，2001-02 至 2024-12，10 bp', 'Table D3  Fully invested net performance of the calm-band S groups (LV-CD), 2001-02 to 2024-12, 10 bp)'), size=9)
    TAB(*T['t9'], caption=L('表 D4  参考目标判定（相对满仓传统低波动基准）', 'Table D4  Reference-target checks (relative to the fully invested low-volatility benchmark)'), size=8)
    doc.save(out / f'{name}.docx')
    return out / f'{name}.docx'


if __name__ == '__main__':
    from final_data import Results
    results = Results()
    for language in ('zh', 'en'):
        print(build(results, language))
