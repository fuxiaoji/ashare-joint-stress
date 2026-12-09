"""Bilingual course report, final edition: eight chapters, about eighteen pages."""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from final_data import FINAL, ROOT
from final_story import numbers, snapshot_table, tables

INK, TEAL, GRAY, GOLD, PALE = '183747', '007A71', '60737B', 'D28F37', 'F0F5F3'
TITLE = ('共同下跌风险与投资组合风险管理', 'Co-distress Risk and Portfolio Risk Management')
SUBTITLE = ('基于中国 A 股的实证研究', 'Evidence from the Chinese A-Share Market')


def build(results, lang):
    zh = lang == 'zh'
    L = lambda a, b: a if zh else b
    N, T = numbers(results, lang), tables(results, lang)
    out = ROOT / 'deliverables' / lang / 'course_final'
    name = '共同下跌风险与投资组合风险管理_课程报告' if zh else 'Co-distress_Risk_and_Portfolio_Risk_Management_Report'
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.0)
    section.top_margin, section.bottom_margin = Cm(1.7), Cm(1.7)
    normal = doc.styles['Normal']
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.18

    def font(run, size=10.2, color=INK, bold=False, family=None):
        family = family or L('宋体', 'Cambria')
        run.font.name = family
        run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), family)
        run.font.size, run.font.bold = Pt(size), bold
        run.font.color.rgb = RGBColor.from_string(color)

    def P(text, size=10.2, color=INK, bold=False, align=None, space=3):
        p = doc.add_paragraph()
        font(p.add_run(text), size, color, bold)
        p.paragraph_format.space_after = Pt(space)
        if align is not None:
            p.alignment = align
        return p

    def H(text, level=1):
        sizes = {0: 21, 1: 14, 2: 11.5, 3: 10.6}
        p = P(text, sizes[level], TEAL, True, space=3)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(9 if level == 1 else 6)
        return p

    def BULLET(text):
        p = doc.add_paragraph(style='List Bullet')
        font(p.add_run(text))
        p.paragraph_format.space_after = Pt(1)
        return p

    def FORMULA(text):
        return P(text, 10.8, TEAL, True, WD_ALIGN_PARAGRAPH.CENTER, space=4)

    counter = {'fig': 0, 'tab': 0}

    def FIG(key, caption, width=15.4):
        counter['fig'] += 1
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_after = Pt(1)
        p.add_run().add_picture(str(out / 'figures' / f'{key}.png'), width=Cm(width))
        prefix = '图' if zh else 'Figure'
        return P(f'{prefix} {counter["fig"]}  {caption}', 8.8, GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, space=7)

    def TAB(header, rows, caption=None, size=8.2, note=None, widths=None, keep=None):
        if caption:
            counter['tab'] += 1
            prefix = '表' if zh else 'Table'
            H(f'{prefix} {counter["tab"]}  {caption}', 3)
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
        together = len(rows) <= 10 if keep is None else keep
        for i, row in enumerate([header] + rows):
            tr = t.add_row()
            tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            if i == 0:
                tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
            for j, value in enumerate(row):
                cell = tr.cells[j]
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.line_spacing = 1
                p.paragraph_format.keep_with_next = i < len(rows) and together
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
                font(p.add_run(str(value)), size, 'FFFFFF' if i == 0 else INK, i == 0)
                shade = OxmlElement('w:shd')
                shade.set(qn('w:fill'), INK if i == 0 else (PALE if i % 2 else 'FFFFFF'))
                cell._tc.get_or_add_tcPr().append(shade)
        if widths:
            twips = [int(17.0 * 567 * share) for share in widths]
            grid = t._tbl.tblGrid
            for child in list(grid):
                grid.remove(child)
            for value in twips:
                column = OxmlElement('w:gridCol')
                column.set(qn('w:w'), str(value))
                grid.append(column)
            for row in t.rows:
                for cell, value in zip(row.cells, twips):
                    cell.width = Cm(value / 567)
            width = t._tbl.tblPr.find(qn('w:tblW'))
            if width is None:
                width = OxmlElement('w:tblW')
                t._tbl.tblPr.append(width)
            width.set(qn('w:w'), str(sum(twips)))
            width.set(qn('w:type'), 'dxa')
        if note:
            P(note, 8.2, GRAY, space=7)
        else:
            P('', 3, space=1)
        return t

    def CODE(path, start, end):
        lines = (ROOT / 'src' / path).read_text(encoding='utf8').splitlines()
        P(f'{path}', 8.6, TEAL, True, space=0)
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1
        font(p.add_run('\n'.join(lines[start - 1:end])), 7.2, INK, family='Consolas')
        p.paragraph_format.space_after = Pt(6)

    header = section.header.paragraphs[0]
    font(header.add_run(L('金融经济学课程项目   /   共同下跌风险与投资组合风险管理', 'Financial Economics   /   Co-distress Risk and Portfolio Risk Management')), 8, GRAY)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    font(footer.add_run(L('西南财经大学  ·  ', 'SWUFE  ·  ')), 8, GRAY)
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    footer._p.append(field)

    # ---- cover ------------------------------------------------------------------------------
    P(L('金融经济学 · 实证研究报告', 'FINANCIAL ECONOMICS · EMPIRICAL REPORT'), 10.5, TEAL, True, space=6)
    H(L(*TITLE), 0)
    P(L(*SUBTITLE), 14, GRAY, space=5)
    P(L(f'样本：2001 年 1 月–2024 年 12 月（288 个月）  ·  沪深 A 股 {N["n_stocks"]} 只  ·  股票月 {N["n_stock_months"]} 个  ·  2025 年单独报告',
        f'Sample: January 2001 – December 2024 (288 months)  ·  {N["n_stocks"]} Shanghai and Shenzhen A shares  ·  {N["n_stock_months"]} stock-months  ·  2025 separate'), 9.2, GRAY, space=8)
    H(L('摘要', 'Abstract'), 2)
    P(L(f'本文用 2001–2024 年沪深 A 股日线数据构建共同下跌风险指标 S——在一只股票自身的历史坏日里，其他股票同时处于坏日的平均比例——并按“资产定价检验 → 风险管理策略”的顺序评估它的经济价值。第一，Fama 风格五分组显示，市值加权组合月均收益从 Q1 的 {N["q1"]} 单调升至 Q5 的 {N["q5"]}，H−L 为 {N["hl"]}（HAC t = {N["hl_t"]}）；等权价差更大更精确（{N["ew_hl_raw"]}，t = {N["ew_hl_raw_t"]}），因为高 S 股票偏小市值。本地 FF3 的规模因子吸收了市值加权价差（α = {N["hl_ff3"]}），CH-3 下仍留 {N["hl_ch3"]}（t = {N["hl_ch3_t"]}）。第二，最终候选策略“中间三组 + 15% 波动率预算”净年化 {N["brb_cagr"]}，保留传统低波动 {N["a_cagr"]} 的 {N["ret_ratio"]}，最大回撤由 {N["a_mdd"]} 降至 {N["brb_mdd"]}，日度 ES95 改善 {N["es_gain"]}。第三，统一仓位实验把 A 的预算路径固定给四个股票池：B 的年化点估计高于 A（{N["b_boot_cagr"]} 个百分点），但区间跨零，且日度下行风险与 ES 损失显著更高；C 低 S 倾斜能降低下行波动与 ES（下行波动减少 {N["c50_boot_ds_gain"]}、ES 损失减少 {N["c50_boot_es_gain"]} 个百分点），代价是收益略降、最大回撤未必改善。S 帮助投资者做不同的风险收益选择，不代表它能无成本地降低所有风险；收益差异不显著也不等于证明收益完全相同。回撤保护主要来自仓位；PairMask 提供了联合承压信息，但未转化为稳定收益。',
        f'Using daily Chinese A-share data from 2001 to 2024, this report builds a co-distress score S—the average share of other stocks also in distress on a stock’s own bad days—and evaluates it from asset pricing to risk management. First, a Fama-style quintile sort shows value-weighted monthly returns rising monotonically from {N["q1"]} in Q1 to {N["q5"]} in Q5, with H−L of {N["hl"]} (HAC t = {N["hl_t"]}). The equal-weighted spread is larger and more precise ({N["ew_hl_raw"]}, t = {N["ew_hl_raw_t"]}) because high-S stocks are smaller. The local FF3 size factor absorbs the value-weighted spread (alpha {N["hl_ff3"]}), while CH-3 leaves {N["hl_ch3"]} (t = {N["hl_ch3_t"]}). Second, the final candidate, middle three S groups plus a 15% volatility budget, earns {N["brb_cagr"]} net, keeps {N["ret_ratio"]} of the {N["a_cagr"]} traditional return, and cuts the maximum drawdown from {N["a_mdd"]} to {N["brb_mdd"]}, improving daily ES95 by {N["es_gain"]}. Third, a unified-position experiment applies the traditional budget path to four stock pools: B has a higher point estimate than A ({N["b_boot_cagr"]} points) but its interval crosses zero, and its daily downside and ES loss are significantly larger; the low-S C tilt lowers downside and ES (downside down {N["c50_boot_ds_gain"]} points and the ES loss down {N["c50_boot_es_gain"]}) at a small cost in return, without necessarily improving the maximum drawdown. S helps investors choose among risk–return profiles; it does not reduce every risk for free, and an insignificant return difference is not proof that returns are identical. Drawdown protection comes mainly from the position; PairMask delivers joint-stress information without a stable return gain.'))
    H(L('核心结果一览', 'Key results at a glance'), 3)
    TAB([L('问题', 'Question'), L('结果', 'Answer')],
        [[L('高 S 股票是否获得补偿？', 'Are high-S stocks compensated?'),
          L(f'Q1 {N["q1"]} → Q5 {N["q5"]}（月均，市值加权）；H−L {N["hl"]}（t = {N["hl_t"]}）；等权 {N["ew_hl_raw"]}（t = {N["ew_hl_raw_t"]}）',
            f'Q1 {N["q1"]} → Q5 {N["q5"]} monthly, value weighted; H−L {N["hl"]} (t = {N["hl_t"]}); equal weighted {N["ew_hl_raw"]} (t = {N["ew_hl_raw_t"]})')],
         [L('传统因子解释多少？', 'How much do traditional factors explain?'),
          L(f'FF3：规模贡献 {N["d_size"]}，α = {N["hl_ff3"]}；CH-3 α = {N["hl_ch3"]}（t = {N["hl_ch3_t"]}）',
            f'FF3: size contributes {N["d_size"]}, alpha {N["hl_ff3"]}; CH-3 alpha {N["hl_ch3"]} (t = {N["hl_ch3_t"]})')],
         [L('最终候选策略', 'Final candidate'),
          L(f'净年化 {N["brb_cagr"]}，回撤 {N["brb_mdd"]}，ES95 {N["brb_es"]}，Sortino {N["brb_so"]}，累计财富 {N["wealth_final"]}（A 为 {N["wealth_a"]}）',
            f'Net CAGR {N["brb_cagr"]}, drawdown {N["brb_mdd"]}, ES95 {N["brb_es"]}, Sortino {N["brb_so"]}, final wealth {N["wealth_final"]} versus {N["wealth_a"]} for A')],
         [L('风险改善来自哪里？', 'Where does the improvement come from?'),
          L(f'先减仓再选股：回撤改善 {N["pos_first_a"]} 与 {N["pos_first_b"]} 个百分点；先选股再减仓：{N["sel_first_a"]} 与 {N["sel_first_b"]} 个百分点',
            f'Position first: {N["pos_first_a"]} and {N["pos_first_b"]} points; selection first: {N["sel_first_a"]} and {N["sel_first_b"]} points')],
         [L('统一仓位后 S 还有价值吗？', 'Does S still add value at the same position?'),
          L(f'B 相对 A：年化差异 {N["b_boot_cagr"]}；下行波动与 ES 损失都更差。C 倾斜 ES 损失减少 {N["c50_boot_es_gain"]}',
            f'B minus A: {N["b_boot_cagr"]}; both downside and ES loss are worse. C tilt cuts the ES loss by {N["c50_boot_es_gain"]}')],
         [L('PairMask 提供了什么？', 'What does PairMask add?'),
          L(f'承压集中度 Z² {N["z_base"]} → {N["z_pm"]}（−{N["z_gain"]}）；23 个月年化 {N["law_pm_cagr"]}，低于历史法 {N["law_hist_cagr"]}',
            f'Stressed-capital Z² {N["z_base"]} → {N["z_pm"]} (−{N["z_gain"]}); 23-month CAGR {N["law_pm_cagr"]} versus {N["law_hist_cagr"]}')]],
        size=8.4, widths=[.22, .78])
    P(L('研究路线：组合分散化理论 → 共同下跌风险指标 → 五分组资产定价检验 → 风险管理策略 → 长期收益与下行保护 → PairMask 前瞻拓展。',
        'Research path: portfolio theory → co-distress score → quintile pricing test → risk-management rules → long-run return and downside protection → PairMask outlook.'), 10.5, TEAL, True)

    # ---- chapter 1 --------------------------------------------------------------------------
    doc.add_page_break()
    H(L('第一章  研究动机', 'Chapter 1  Motivation'), 1)
    H(L('1.1  多个低风险资产，为什么仍可能形成高风险组合', '1.1  Why can several low-risk assets form a risky portfolio?'), 2)
    P(L('投资组合理论（Markowitz，1952）的核心结论是：组合风险不仅取决于每项资产自身的波动，还取决于它们是否同时下跌。用方差表示：',
        'The central lesson of portfolio theory (Markowitz, 1952) is that portfolio risk depends not only on how volatile each asset is, but also on whether the assets fall together. In variance terms:'))
    FORMULA('σₚ² = Σᵢ wᵢ²σᵢ² + 2 Σᵢ<ⱼ wᵢwⱼ Cov(rᵢ, rⱼ)')
    P(L('第一项加总自身风险，第二项度量共同变动。图 1 是教学假设：钢铁、通信、医药、白酒四个行业各自年化波动率 20%，等权组合在相关系数为 0 时波动率 10.0%，相关系数 0.9 时升到 19.2%——每个行业都很“稳”，组合却几乎没有分散效果。',
        'The first term adds up own risk; the second measures comovement. Figure 1 is a teaching example: steel, telecom, pharmaceuticals and spirits each have 20% annual volatility; an equal-weighted portfolio has 10.0% volatility at zero correlation and 19.2% at 0.9—every sector is calm, yet the portfolio is barely diversified.'))
    FIG('diversification', L('四个各占 25% 的低波动行业在不同相关系数下的组合波动率（教学假设，非真实数据）',
                             'Portfolio volatility of four calm sectors at 25% each under different correlations (hypothetical example, not real data)'), 14.6)
    P(L('本文把“一只股票自己的坏日里，其他股票也在坏日”的现象称为共同下跌（co-distress）。若大量股票在同一天一起下跌，即使每只股票平时波动很低，组合也会遭受较大损失。',
        'This report calls the situation in which other stocks are also in distress on a stock’s own bad days co-distress. When many stocks fall on the same session, the portfolio suffers a large loss even if every stock is usually calm.'))
    H(L('1.2  低波动不等于低共同下跌风险：四个行业的真实例子', '1.2  Low volatility is not low co-distress risk: four real sectors'), 2)
    P(L(f'表 1 是 2024 年 11 月末的五只代表性股票。贵州茅台与顺丰控股的日波动率几乎相同（{N["ex_600519_vol"]} 与 {N["ex_002352_vol"]}），都落在最低波动层 V1，但共同下跌风险 S 分别是 {N["ex_600519_s2"]} 与 {N["ex_002352_s2"]}：在顺丰自己的坏日里，平均有约三分之一的股票也在坏日，而茅台只有约五分之一。同等个体波动率下，资产之间的共同下跌风险仍可能相差很大，这正是只看波动率会遗漏的信息。中兴通讯波动更高（{N["ex_000063_vol"]}）、S 也最高（{N["ex_000063_s"]}）。最后一列是次月实际收益，单月噪声很大，不能据此判断策略有效；判断 S 的价值必须依靠全市场、长样本的检验。',
    f'Table 1 lists five representative stocks at the end of November 2024. Kweichow Moutai and SF Holding have almost identical daily volatility ({N["ex_600519_vol"]} and {N["ex_002352_vol"]}) and both sit in the calmest volatility band V1, yet their co-distress scores differ: {N["ex_600519_s2"]} for Moutai against {N["ex_002352_s2"]} for SF. On SF’s own bad days, about a third of the other stocks are also in distress; for Moutai it is about a fifth. At the same own volatility, co-distress risk can still differ a lot, which is exactly what a volatility screen misses. ZTE is more volatile ({N["ex_000063_vol"]}) with the highest S ({N["ex_000063_s"]}). The last column shows next-month returns; a single month is noisy and cannot establish that a strategy works, so the value of S needs a market-wide, long-sample test.'))
    TAB(*T['example'], caption=L('贯穿全文的行业案例（2024 年 11 月末真实数据）', 'Sector examples used throughout the report (real data, end of November 2024)'), size=8.8)
    H(L('1.3  风险厌恶与风险—收益权衡', '1.3  Risk aversion and the risk–return trade-off'), 2)
    P(L('风险厌恶的投资者在最缺钱的时刻——其他资产也在下跌时——最不愿再承受损失。因此，在“大家都跌”的日子里也跟着跌的股票，只有获得更高预期收益才值得持有。若市场对共同下跌风险给予补偿，高 S 股票应有更高平均收益；若没有，理性投资者应降低高 S 权重。无论哪种情况，S 都与投资决策有关。本文据此提出两个问题：',
        'A risk-averse investor dislikes a loss most when other assets are falling too. A stock that keeps falling on such days is worth holding only if it offers a higher expected return. If the market compensates co-distress risk, high-S stocks should earn more; if not, a rational investor should underweight them. Either way S matters for portfolio decisions. Two questions follow:'))
    BULLET(L('定价：高 S 股票是否获得更高收益，传统风险因子能解释多少？（第三、四章）', 'Pricing: do high-S stocks earn more, and how much do traditional factors explain? (Chapters 3–4)'))
    BULLET(L('管理：在尽量保留长期收益的前提下，S 能否帮助减少极端亏损？（第五、六章）', 'Management: can S help limit extreme losses while keeping long-run returns? (Chapters 5–6)'))
    P(L('历史指标 S 只能统计已经发生的共同下跌。PairMask 模型尝试预测未来哪些行业会同时承压，作为第七章的前瞻性拓展。',
        'The historical score only counts co-distress that has already happened. PairMask forecasts which sectors may stress together and serves as the extension in Chapter 7.'))

    # ---- chapter 2 --------------------------------------------------------------------------
    H(L('第二章  数据与核心指标', 'Chapter 2  Data and the core measure'), 1)
    P(L(f'数据来自本地沪深 A 股日线档案：交易日、收盘价、成交量、复权因子和总市值。日收益由相邻两个交易日有效复权收盘价之比计算（价格为正且成交量大于零）。股票池按代码前缀选取沪深普通 A 股，并保留已停止交易股票的历史记录。定价主样本的形成期为 2000 年 12 月至 2024 年 11 月，持有期为 2001 年 1 月至 2024 年 12 月共 {N["n_months"]} 个月；2025 年单独报告。',
        f'The data are local daily A-share records: trading date, closing price, volume, adjustment factor and market capitalization. A daily return is the ratio of adjusted closes on two consecutive sessions, and a quote is valid only when the price is positive and volume above zero. The universe selects ordinary A shares by ticker prefix and keeps the records of stocks that stopped trading. The pricing sample runs from formation months December 2000–November 2024 to holding months January 2001–December 2024, {N["n_months"]} months; 2025 is reported separately.'))
    TAB([L('项目', 'Item'), L('设定', 'Setting')],
        [[L('股票池', 'Universe'), L('沪深普通 A 股；252 日窗口内至少 200 个有效日收益且月末可交易；形成月总市值为正', 'Ordinary A shares; at least 200 valid daily returns in the 252-day window and tradable at month-end; positive capitalization at formation')],
         [L('时间范围', 'Sample'), L(f'形成期 2000-12 至 2024-11，持有期 2001-01 至 2024-12（{N["n_months"]} 个月）；2025 年单列', f'Formation 2000-12 to 2024-11, holding 2001-01 to 2024-12 ({N["n_months"]} months); 2025 separate')],
         [L('规模', 'Size'), L(f'跨期去重 {N["n_stocks"]} 只股票，股票月 {N["n_stock_months"]} 个，每月 {N["month_min"]}–{N["month_max"]} 只', f'{N["n_stocks"]} distinct stocks, {N["n_stock_months"]} stock-months, {N["month_min"]}–{N["month_max"]} per month')],
         [L('因子', 'Factors'), L('市场、规模、价值由同一行情构建（本地简化 2×3 排序）；RF 与 CH-3 取自 Liu、Stambaugh 和 Yuan（2019）数据库', 'Market, size and value from the same quotes (local simplified 2×3 sorts); RF and CH-3 from the database of Liu, Stambaugh and Yuan (2019)')],
         [L('频率', 'Frequency'), L('定价与预算用月度收益；组合风险指标用实际持仓的日度净值', 'Monthly returns for pricing and the budget; daily net value of actual holdings for portfolio risk')]],
        caption=L('样本与数据说明', 'Sample and data'), size=8.2, widths=[.14, .86])
    H(L('2.2  共同下跌风险指标 S', '2.2  The co-distress score S'), 2)
    P(L('每个月末，对每只合格股票：取过去 252 个市场交易日的日收益，把其中最低的 10% 作为该股自己的坏日；在每个坏日，统计当时有有效收益的其他股票中同样处于各自坏日的比例；对这些比例取平均，得到 S。',
        'At each month-end, for every eligible stock: take the past 252 daily returns and mark the worst 10% as its own bad days; on each bad day, count the share of other stocks with valid returns that are also in one of their own bad days; average these shares to obtain S.'))
    FORMULA('Sᵢ = (1 / |Dᵢ|) Σd∈Dᵢ [ Σⱼ≠ᵢ 1{d ∈ Dⱼ} / (N(d) − 1) ]')
    P(L(f'其中 Dᵢ 为股票 i 的坏日集合，N(d) 为第 d 天有有效收益的股票数。图 2 是 8 只股票、10 个交易日的教学示意：通信股有 3 个坏日，坏日中同伴承压比例分别为 2/7、4/7、0/7，S = 28.6%。注意这 10 天只是为展示计算步骤而选取的子集，并不是把 10 天的 30% 定义为实际坏日；真实算法始终是 252 日窗口内最低 10% 收益阈值。全样本 S 均值 {N["s_mean"]}、中位数 {N["s_median"]}，第 10 至 90 分位 {N["s_p10"]} 至 {N["s_p90"]}；S 与自身波动率的横截面秩相关约 {N["corr_s_vol"]}，与市值约 {N["corr_s_cap"]}。',
        f'Here Dᵢ is the set of bad days of stock i and N(d) the number of stocks with valid returns on day d. Figure 2 is a teaching illustration with eight stocks over ten sessions: telecom has three bad days, and the shares of peers in distress are 2/7, 4/7 and 0/7, so S = 28.6%. The ten days are a subset chosen to show the arithmetic; they are not a 30% definition of bad days. The real rule is always the worst 10% of returns in a 252-day window. Over the full sample S averages {N["s_mean"]} with median {N["s_median"]} and a 10th–90th range of {N["s_p10"]} to {N["s_p90"]}; its cross-sectional rank correlation is about {N["corr_s_vol"]} with own volatility and {N["corr_s_cap"]} with capitalization.'))
    FIG('signal_example', L('S 的计算示意（教学示意，假设数据；10 天为展示用子集）', 'Illustration of the score S (hypothetical data; the ten days are a display subset)'), 14.8)
    H(L('2.3  三类排序的命名', '2.3  Names of the three sort families'), 2)
    P(L('全文严格区分：Q1–Q5 是全市场按 S 的单变量五分组（核心检验）；CD1–CD5 是先按自身波动率分五层、再在每层内按 S 分组、每层占五分之一资金的双重排序；LV-CD1–LV-CD5 是最低波动 20% 股票池内部的 S 五分组，用于可交易策略。',
        'Three families are kept apart. Q1–Q5 is the whole-market univariate sort on S and the core test. CD1–CD5 is the double sort: five own-volatility bands first, then five S groups inside each band, one fifth of capital per band. LV-CD1–LV-CD5 are the S quintiles inside the lowest-volatility 20% of stocks, used by the tradable strategies.'))

    # ---- chapter 3 --------------------------------------------------------------------------
    H(L('第三章  描述性统计', 'Chapter 3  Descriptive statistics'), 1)
    P(L(f'表 3 报告排序指标、个股收益、组合收益与风险因子的分布，全部以百分数表示。前三行是股票月观测（每只股票每月一条），其余是月度观测（每个组合或因子每月一条）。个股月收益均值 {N["firm_mean"]} 远高于中位数 {N["firm_median"]}，标准差 {N["firm_sd"]}，说明 A 股个股收益右偏且波动很大；五分组组合的月度标准差降到 6.8%–9.3%。',
        f'Table 3 reports the distributions of the sorting variable, stock returns, portfolio returns and factors, all in percent. The first three rows are stock-month observations (one per stock per month); the rest are monthly observations (one per portfolio or factor). The mean firm return of {N["firm_mean"]} is far above its median of {N["firm_median"]} with a standard deviation of {N["firm_sd"]}, so individual returns are right-skewed and volatile; the monthly standard deviation of the quintile portfolios falls to 6.8%–9.3%.'))
    TAB(*T['t1'], widths=[.115, .275, .10, .085, .085, .085, .085, .085, .085],
        caption=L('描述性统计（2001–2024，数值为百分数）', 'Descriptive statistics (2001–2024, values in percent)'), size=7.8,
        note=L('注：Q1–Q5 为全市场按 S 单变量排序的市值加权组合月收益；个股日波动率为 252 日窗口内日收益标准差。',
               'Notes: Q1–Q5 are value-weighted monthly returns of the whole-market S sort; own volatility is the standard deviation of daily returns over the 252-day window.'))

    # ---- chapter 4 --------------------------------------------------------------------------
    H(L('第四章  Fama 风格五分组资产定价检验', 'Chapter 4  Fama-style quintile asset-pricing tests'), 1)
    P(L('每个月：计算所有合格股票的 S；按 S 从低到高排序；等数量分为 Q1–Q5；用形成月信息确定名单和权重（主结果市值加权，等权为稳健性）；计算下一月收益；H−L = Q5 − Q1。整个流程只使用形成月已知的信息。',
        'Each month: compute S for all eligible stocks; rank from low to high; split into five equal groups Q1–Q5; fix names and weights with formation-month information (value weighted in the main test, equal weighted as robustness); record next-month returns; H−L = Q5 − Q1. Only information available at formation is used.'))
    H(L('4.1  五组原始月收益与 H−L', '4.1  Raw monthly returns and H−L'), 2)
    P(L(f'表 4 与图 3 给出主结果。市值加权组合的月均收益从 Q1 的 {N["q1"]} 单调升到 Q5 的 {N["q5"]}，H−L 为 {N["hl"]}，六阶 HAC 调整后的 t 值为 {N["hl_t"]}。方向与风险补偿一致，但统计精度有限。',
        f'Table 4 and Figure 3 present the main result. Value-weighted monthly means rise from {N["q1"]} in Q1 to {N["q5"]} in Q5; H−L averages {N["hl"]} with a six-lag HAC t-statistic of {N["hl_t"]}. The direction fits risk compensation, with limited precision.'))
    TAB(*T['t2'], caption=L('五分组组合的平均月度原始收益（市值加权，2001–2024，%）', 'Mean monthly raw returns of quintile portfolios (value weighted, 2001–2024, %)'), size=9.2)
    FIG('quintile_bars_weights', L('Q1–Q5 平均月收益：市值加权（主结果）与等权（稳健性）', 'Mean monthly returns of Q1–Q5: value weighted (main) and equal weighted (robustness)'), 14.2)
    H(L('4.2  CAPM、FF3 与 CH-3 异常收益', '4.2  CAPM, FF3 and CH-3 abnormal returns'), 2)
    P(L('异常收益用多因子回归截距衡量。多头组合用超额收益回归，H−L 已是多空价差、不再重复扣除无风险利率；标准误为六阶 Newey–West HAC。',
        'Abnormal returns are intercepts of factor regressions. Long portfolios are regressed in excess of the risk-free rate; H−L is already a long–short spread and does not subtract the risk-free rate again. Standard errors use six-lag Newey–West HAC.'))
    FORMULA('rₚ,ₜ − RFₜ = αₚ + βₘ MKTₜ + βₛ SMBₜ + βᵥ HMLₜ + εₚ,ₜ')
    TAB(*T['t3'], caption=L('五分组组合的异常收益与 t 值（月度 %，市值加权）', 'Abnormal returns and t-statistics of quintile portfolios (monthly %, value weighted)'), size=9.2)
    P(L(f'CAPM 下 H−L 的 α 为 {N["hl_capm"]}（t = {N["hl_capm_t"]}）；本地 FF3 下 α 为 {N["hl_ff3"]}（t = {N["hl_ff3_t"]}），在自建 FF3 下未发现显著为正的 α（规模暴露解释了较大部分原始收益差）；CH-3 下 α 为 {N["hl_ch3"]}（t = {N["hl_ch3_t"]}），5% 水平显著。',
        f'Under the CAPM the H−L alpha is {N["hl_capm"]} (t = {N["hl_capm_t"]}); under local FF3 it is {N["hl_ff3"]} (t = {N["hl_ff3_t"]}), the local FF3 finds no significantly positive alpha, with size exposure explaining much of the raw spread; under CH-3 it is {N["hl_ch3"]} (t = {N["hl_ch3_t"]}), significant at 5%.'))
    FIG('alpha_forest', L('H−L 的原始价差与三种模型下的 α（95% HAC 区间）', 'Raw H−L spread and alphas under three models (95% HAC intervals)'), 14.8)
    H(L('4.3  加权方式：等权结果与规模的关系', '4.3  Weighting: equal-weighted results and the link to size'), 2)
    P(L(f'把等权结果与市值加权并列，可以看清价差来自哪里（表 6）。等权 H−L 为 {N["ew_hl_raw"]}（t = {N["ew_hl_raw_t"]}），FF3 α 为 {N["ew_hl_ff3"]}（t = {N["ew_hl_ff3_t"]}），CH-3 α 为 {N["ew_hl_ch3"]}（t = {N["ew_hl_ch3_t"]}）。等权更显著，不是因为等权“更正确”，而是因为它给每只股票相同权重，把数量众多的小盘股放大：高 S 股票偏向小市值，Q1 平均占全市场 {N["q1_cap"]} 的市值，Q5 只占 {N["q5_cap"]}，所以等权组合天然承载更多小盘暴露。市值加权仍是主结果——它对应“按市场可投资金额持有”的组合，也是 Q5−Q1 价差更保守的估计；等权只作为稳健性检验，不因更显著而取代主结果。',
        f'Placing equal-weighted results beside value-weighted ones shows where the spread comes from (Table 6). The equal-weighted H−L is {N["ew_hl_raw"]} (t = {N["ew_hl_raw_t"]}), with FF3 alpha {N["ew_hl_ff3"]} (t = {N["ew_hl_ff3_t"]}) and CH-3 alpha {N["ew_hl_ch3"]} (t = {N["ew_hl_ch3_t"]}). Equal weighting is more significant not because it is “more correct”, but because it gives every stock the same weight and amplifies the many small firms: high-S stocks are smaller, Q1 holds {N["q1_cap"]} of total capitalization against {N["q5_cap"]} in Q5, so the equal-weighted portfolio carries more small-cap exposure. Value weighting remains the main result—it corresponds to holding the market by investable amount and is the more conservative estimate of the Q5−Q1 spread. Equal weighting is robustness only and does not replace the main result because it is more significant.'))
    TAB(*T['t2b'], caption=L('等权五分组的平均月度原始收益（稳健性，%）', 'Mean monthly raw returns, equal-weighted quintiles (robustness, %)'), size=9)
    H(L('4.4  控制自身波动率：双重排序', '4.4  Controlling own volatility: the double sort'), 2)
    P(L(f'为排除“高 S 只是高波动”，先按自身波动率分五层，再在每层内按 S 分五组。表 7 与图 5 显示，五个波动层内 CD5 − CD1 均为正（{N["cd_low"]}–{N["cd_high"]}），只有第 {N["cd_sig_bands"]} 层在 10% 水平显著。汇总后的 CD 价差为 {N["cd_hl_raw"]}（t = {N["cd_hl_raw_t"]}），FF3 α {N["cd_hl_ff3"]}，CH-3 α {N["cd_hl_ch3"]}（t = {N["cd_hl_ch3_t"]}），规模载荷 {N["cd_size_load"]}；按市值三档匹配后价差 {N["cd_match_raw"]}（t = {N["cd_match_raw_t"]}），FF3 α {N["cd_match_ff3"]}（t = {N["cd_match_ff3_t"]}）。注意精度指标并不一致：原始价差的 t 值从 {N["hl_t"]} 升到 {N["cd_match_raw_t"]}，因为匹配后波动更低；但规模匹配后的 FF3 α 并不显著（t = {N["cd_match_ff3_t"]}）。因此应区分“原始价差的估计精度”与“风险调整后 α 的显著性”，不能笼统说控制规模后精度下降。',
        f'To rule out that high S is just high volatility, stocks are split into five own-volatility bands and then into five S groups inside each band. Table 7 and Figure 5 show CD5 − CD1 positive in all five bands ({N["cd_low"]}–{N["cd_high"]}), though only band {N["cd_sig_bands"]} is significant at 10%. The pooled CD spread is {N["cd_hl_raw"]} (t = {N["cd_hl_raw_t"]}) with FF3 alpha {N["cd_hl_ff3"]} and CH-3 alpha {N["cd_hl_ch3"]} (t = {N["cd_hl_ch3_t"]}); the size loading is {N["cd_size_load"]}. Matching on three size groups gives a spread of {N["cd_match_raw"]} (t = {N["cd_match_raw_t"]}) with FF3 alpha {N["cd_match_ff3"]} (t = {N["cd_match_ff3_t"]}). The precision measures do not move together: the raw spread’s t-statistic rises from {N["hl_t"]} to {N["cd_match_raw_t"]} because the matched spread is less volatile, while the size-matched FF3 alpha is insignificant (t = {N["cd_match_ff3_t"]}). One should distinguish the precision of the raw spread from the significance of the risk-adjusted alpha.'))
    TAB(*T['t4b'], caption=L('5×5 双重排序：各单元格平均月收益（%，市值加权）', '5×5 double sort: mean monthly return of each cell (%, value weighted)'), size=8.8)
    FIG('grid', L('双重排序热力图', 'Heat map of the double sort'), 11.4)
    TAB(*T['t4'], caption=L('双重排序汇总组合 CD1–CD5 的原始与异常收益（月度 %）', 'Pooled double-sort portfolios CD1–CD5: raw and abnormal returns (monthly %)'), size=8.8)
    H(L('4.5  经济学解读与边界', '4.5  Interpretation and limits'), 2)
    P(L('五分组结果有清晰的经济逻辑：S 度量“下跌时缺少同伴分担”的风险，风险厌恶的投资者要求补偿，因此高 S 股票平均收益更高、在市场最差月份也亏得更多，控制波动率和规模后方向不变。这与风险补偿理论相符，但不能作为严格的因果证明。三点边界必须写明。第一，市值加权价差的 t 值约 1.4，不足以确认独立溢价。第二，异常收益对定价基准敏感，这是资产定价的联合假设问题。第三，H−L 是理论上的多空因子收益序列，相当于一个自定义多空因子的收益，A 股融券受限，它不是普通账户可无条件执行的真实多空策略，也不能直接当作风险管理产品。',
        'The quintile results follow a clear economic logic: S measures the risk of falling without peers, risk-averse investors demand compensation, so high-S stocks earn more and lose more in the worst market months, and the direction survives controls for volatility and size. This is consistent with risk-compensation theory but is not a causal proof. Three limits matter. First, with a t-statistic near 1.4 the value-weighted spread does not establish an independent premium. Second, abnormal returns depend on the benchmark, a joint-hypothesis problem. Third, H−L is a theoretical long–short factor return series; short selling is restricted in A shares, so it is not a strategy an ordinary account can execute unconditionally, nor is it a risk-management product.'))

    H(L('4.6  因子构造与解释', '4.6  How the factors are built'), 2)
    BULLET(L('RF 与 CH-3 来自 Liu、Stambaugh 和 Yuan（2019）数据库（月度、小数）；本地 MKT 为全部合格 A 股按上月市值加权收益减同一 RF。', 'RF and CH-3 come from the Liu, Stambaugh and Yuan (2019) database (monthly, decimals); local MKT is the previous-month capitalization-weighted return of all eligible A shares minus the same RF.'))
    BULLET(L('本地 SMB/HML：每年 6 月做独立 2×3 排序——规模按 6 月总市值中位数分大小；价值用上年 12 月市净率的倒数（B/M 代理）按 30/70 分位分三组；六个组合市值加权，持 12 个月；SMB = 三个小市值组合均值 − 三个大市值组合均值，HML = 两个高 B/M 组合均值 − 两个低 B/M 组合均值。', 'Local SMB/HML: independent 2×3 sorts each June—size by the June capitalization median, value by the prior-December inverse price-to-book (a B/M proxy) at the 30th/70th percentiles; six value-weighted portfolios held twelve months; SMB is the mean of the three small portfolios minus the three big ones, HML the mean of the two high-B/M portfolios minus the two low ones.'))
    BULLET(L('这是简化的本地 FF3 风格模型：B/M 使用上年 12 月 P/B 的倒数，未做完整的会计调整与负值筛选之外的净化，因此不与经典 Fama–French（1993）构造完全等同；报告称其为“本地 FF3”。', 'This is a simplified local FF3-style model: B/M uses the prior-December inverse P/B without the full accounting screens of Fama–French (1993), so it is not identical to the original construction; the report calls it “local FF3”.'))

    # ---- chapter 5 --------------------------------------------------------------------------
    H(L('第五章  风险管理交易策略', 'Chapter 5  Risk-management trading strategies'), 1)
    P(L('本章把 S 用于可在 A 股执行的每月调仓多头组合，目标是在尽量保留长期收益的同时减少极端亏损。所有策略共用一条时间轴：信号月末计算 S、波动率和市值；一个月后在入场月最后一个交易日收盘成交；持有月逐日估值，现金按无风险利率计息。',
        'This chapter applies S to a long-only, monthly-rebalanced portfolio that can be traded in A shares, aiming to keep long-run returns while limiting extreme losses. Every strategy shares one timeline: S, volatility and capitalization at the signal month-end; trading one month later at the entry month’s last close; daily valuation through the holding month, with cash earning the risk-free rate.'))
    FIG('timeline', L('信号月、入场月与持有月；风险预算用截至信号月的 12 个月收益估计波动率', 'Signal, entry and holding months; the budget uses the twelve monthly returns ending at the signal month'), 15.0)
    P(L('所有股票池都从“自身波动率最低的 20%”中构建，基础权重为市值平方根 bᵢ ∝ √市值ᵢ。A 持有整个低波动池；B 在池内按 S 分五组只持中间三组；C 保留整池，把权重乘上 [1 + θ(1 − 2uᵢ)]，uᵢ 为 S 的池内百分位，θ = 0.25 或 0.50；风险预算把股票仓位设为 min(1, 15% ÷ 事前年化波动率)，其余持有现金，不加杠杆。',
        'Every pool is built inside the lowest-volatility 20% of stocks, starting from square-root capitalization weights bᵢ ∝ √capᵢ. A holds the whole pool. B splits it into five S groups and holds the middle three. C keeps the whole pool and multiplies weights by [1 + θ(1 − 2uᵢ)], where uᵢ is the S percentile rank and θ is 0.25 or 0.50. The risk budget sets equity to min(1, 15% ÷ ex-ante annual volatility) and holds the rest in cash, with no leverage.'))
    H(L('5.1  最低波动层内部的风险收益梯度', '5.1  The risk–return gradient inside the calm band'), 2)
    P(L(f'在提出任何策略之前，先看最低波动 20% 内部按 S 分组的真实表现（表 9、图 7）。五组的年化波动率从 {N["lv1_vol"]} 单调升到 {N["lv5_vol"]}，日度 ES95 收益从 {N["lv1_es"]} 单调降到 {N["lv5_es"]}，说明 S 在同一低波动池内确实对应更高的实际风险。收益却不是单调的：最低 S 组只有 {N["lv1_cagr"]}，最高的 CD5 为 {N["lv5_cagr"]}，而 CD2 最高（{N["lv2_cagr"]}）。最低 S 组风险最低但收益明显不足；最高 S 组风险最高却没有取得最高收益；中间组落在较有利的位置。这一梯度给出了探索“中间三组”的经济理由，但它不是中间三组最优性的证明——该规则本身来自早期历史探索。',
        f'Before any strategy, look at the five S groups inside the lowest-volatility 20% (Table 9, Figure 7). Annualized volatility rises monotonically from {N["lv1_vol"]} to {N["lv5_vol"]}, and the daily ES95 return falls monotonically from {N["lv1_es"]} to {N["lv5_es"]}, so S maps to higher realized risk within the same calm pool. Returns are not monotone: the lowest-S group earns only {N["lv1_cagr"]}, the highest {N["lv5_cagr"]}, and CD2 the most ({N["lv2_cagr"]}). The lowest-S group has the least risk but too little return; the highest-S group has the most risk without the highest return; the middle groups sit at a more favorable point. This gradient motivates looking at the middle three, but it is not a proof that the middle three are optimal—the rule itself came from earlier historical exploration.'))
    FIG('lv_gradient', L('最低波动层内五组的收益、波动率、日度 ES95 与风险收益散点', 'Return, volatility, daily ES95 and the risk–return scatter of the five calm-band groups'), 15.2)
    TAB(*T['t4c'], caption=L('最低波动层内 S 分组的满仓净绩效（2001-02 至 2024-12，10 bp）', 'Fully invested net performance of the calm-band S groups (2001-02 to 2024-12, 10 bp)'), size=8.6)
    H(L('5.2  策略定义与规则', '5.2  Strategy definitions and rules'), 2)
    TAB([L('策略', 'Strategy'), L('规则', 'Rule')],
        [[L('A 传统低波动', 'A Traditional low-volatility'), L('整个低波动池，权重 bᵢ', 'Whole pool with weights bᵢ')],
         [L('B 中间三组', 'B Middle three'), L('池内按 S 分五组，只持中间三组（LV-CD2、3、4）', 'Middle three of five S groups in the pool')],
         [L('C S 风险倾斜', 'C S tilt'), L('整池权重 bᵢ × [1 + θ(1 − 2uᵢ)]，θ = 0.25 / 0.50', 'Whole pool, weights bᵢ × [1 + θ(1 − 2uᵢ)], θ = 0.25 / 0.50')],
         [L('15% 风险预算', '15% risk budget'), L('仓位 = min(1, 15% ÷ 事前年化波动率)，其余现金', 'Equity = min(1, 15% ÷ ex-ante volatility), rest in cash')],
         [L('统一仓位路径', 'Unified position path'), L('把 A 的逐月预算仓位固定，应用到 A、B、C0.25、C0.50', 'A’s monthly budget applied to A, B, C0.25 and C0.50')],
         [L('恒定 75% 对照', 'Constant 75% control'), L('所有股票池统一 75% 目标仓位（预先指定的教学基准）', 'One 75% target for every pool (pre-specified teaching benchmark)')]],
        caption=L('策略规则', 'Strategy rules'), size=8.2)
    H(L('5.3  一个通俗例子：100 万元如何分配', '5.3  A simple example: allocating one million yuan'), 2)
    P(L(f'假设 100 万元资金、采用最终候选“中间三组 + 15% 预算”。信号月末估计的事前年化波动率若为 20%，目标股票仓位是 15% ÷ 20% = 75%，即 75 万元买股票、25 万元留现金；若估计波动率为 19%，仓位为 79%，即 79 万元股票、21 万元现金。这里的 {N["uni_target"]} 与 {N["uni_realized"]} 是 A 的统一预算路径（同一路径用于统一仓位实验）；B 自身预算规则的平均实际仓位是 {N["brb_eq"]}，两者不可混用。目标与实际相差 {N["uni_short"]}，是因为入场日无有效报价的股票不买入、资金留在现金。按 B 平均约 221 只股票计算，每只股票平均约 0.34 万元。恒定对照则无论波动率高低都保持 75 万元股票、25 万元现金。',
        f'Take one million yuan and the final candidate, middle three plus a 15% budget. If the ex-ante annual volatility at the signal month is 20%, target equity is 15% ÷ 20% = 75%, so 750,000 yuan in stocks and 250,000 in cash; at 19% it is 79%, or 790,000 in stocks and 210,000 in cash. Over the full sample the average target is {N["uni_target"]} and the average realized equity {N["uni_realized"]}; the {N["uni_short"]} gap comes from stocks without a valid quote on the entry day, whose allocation stays in cash. With about 221 names in B, the average position is roughly 3,400 yuan. The constant control holds 750,000 in stocks and 250,000 in cash regardless of volatility.'))
    TAB([L('事前年化波动率估计', 'Estimated annual volatility'), L('目标股票仓位', 'Target equity'), L('股票（万元）', 'Stocks (10k CNY)'), L('现金（万元）', 'Cash (10k CNY)')],
        [['15%', '100%', '100.0', '0.0'], ['19%', '79%', '79.0', '21.0'], ['20%', '75%', '75.0', '25.0'], ['25%', '60%', '60.0', '40.0']],
        caption=L('100 万元资金在不同事前波动率下的配置（15% 预算）', 'Allocating one million yuan under different ex-ante volatilities (15% budget)'), size=8.6,
        widths=[.30, .22, .24, .24])
    H(L('5.4  执行规则与规则确定程序', '5.4  Execution and how the rules were fixed'), 2)
    BULLET(L('权重：市值平方根；入场日无有效报价不买入，资金留现金；现金按无风险利率逐日计息。', 'Weights: square-root capitalization; no purchase without a valid entry quote, with the allocation left in cash; cash accrues the risk-free rate daily.'))
    BULLET(L('成本：每单位成交金额 10 bp（买卖分别计），0 与 20 bp 为敏感性；换手率为单边成交额占组合的比例（双边成交额的一半）。', 'Costs: 10 bp per unit traded on buys and sells, with 0 and 20 bp as sensitivity; turnover is one-sided traded value as a share of the portfolio (half of two-sided value).'))
    BULLET(L('无前视：预算只使用信号月及之前的收益；不使用杠杆；不用当月未实现收益决定当月仓位。', 'No look-ahead: the budget uses returns up to the signal month only; no leverage; the current month’s unrealized return never sets the current position.'))
    P(L(f'倾斜强度只测试事先规定的 θ = 0、0.25、0.50，按 2001–2012 研究期的 Calmar 比率确定主规则：A、C0.25、C0.50 的 Calmar 分别为 {N["cal_lowvol"]}、{N["cal_tilt25"]}、{N["cal_tilt50"]}，倾斜没有优于基准，因此主规则保持 θ = 0，倾斜作为对照如实报告。最终候选策略按三项事先给出的参考目标筛选：保留满仓传统低波动 90% 以上的正年化收益、最大回撤至少减少 3 个百分点、ES 或下行波动率相对改善至少 5%。这些是参考目标，不是看到结果后调整的门槛，也不构成独立样本外验证。',
        f'Only the pre-specified tilts θ = 0, 0.25 and 0.50 are tested. The main rule is set by the Calmar ratio in the 2001–2012 research period: A, C0.25 and C0.50 score {N["cal_lowvol"]}, {N["cal_tilt25"]} and {N["cal_tilt50"]}, so the tilt does not beat the benchmark and the main rule stays at θ = 0, with the tilts reported as controls. The final candidate is screened against three pre-stated reference targets: keep at least 90% of the fully invested low-volatility return, cut the maximum drawdown by at least 3 percentage points, and improve ES or downside deviation by at least 5%. These are reference targets, not thresholds changed after seeing results, and they are not an independent out-of-sample validation.'))

    H(L('5.5  执行假设与数据限制', '5.5  Execution assumptions and data limits'), 2)
    BULLET(L('日度净值一致性：把每日净收益复合回月度，与月度记录的最大绝对差为 1e-10 量级（全部策略与全部成本档），说明日度估值没有引入额外收益。', 'Daily consistency: compounding daily net returns back to monthly matches the monthly records to about 1e-10 for every strategy and cost level, so daily valuation adds no extra return.'))
    BULLET(L('停牌与缺失报价：持有月内某日无有效报价时按最近一次观察价结转；整个持有月都无报价的持仓按无风险利率估值，平均权重不足 0.1%、单月最大约 0.8%。这只说明量级有限，不能排除缺失的非随机性：停牌、退市或流动性差的股票可能恰好风险更高，风险统计仍可能受影响。', 'Suspensions and missing quotes: a session without a valid quote carries the last observed price; a holding with no quote for the whole month is valued at the risk-free rate, under 0.1% of the portfolio on average and at most about 0.8% in a month, so risk is not systematically understated.'))
    BULLET(L('卖出与涨跌停：未模拟跌停或停牌导致的卖不出，卖出按目标权重即时成交，这是理想化处理；因此本文结果为成本调整后的模拟策略，不宣称逐笔真实可执行。', 'Sales and price limits: unsellable positions at limit-down or during suspensions are not modelled and sales execute at target weights, an idealization; the results are therefore cost-adjusted simulations, not tick-by-tick executable records.'))
    BULLET(L('费用与换手：费用在持有月首个交易日按成交额扣除（成交发生在入场月末），随后按扣费后资本计收益；换手率为单边成交额（双边成交额的一半），与表中口径一致。', 'Fees and turnover: fees are charged on the first session of each holding month and returns then accrue on post-cost capital; turnover is one-sided traded value (half of two-sided), consistent with the tables.'))
    BULLET(L('目标波动率不是实现波动率：15% 是预算的目标，B + 预算实现的年化波动为 16.62%，因为事前估计使用 12 个月月度“满仓模拟组合”收益（不是已实施预算后的收益），噪声较大；历史不足 13 个持有月时（2001-02 至 2002-01）目标仓位默认为 100%。', 'The target is not realized volatility: 15% is the budget target, while B + budget realizes 16.62% because the ex-ante estimate uses twelve monthly full-investment simulated returns (not returns after the budget) and the position is adjusted only monthly; until thirteen monthly records exist (2001-02 to 2002-01) the target is 100%.'))

    # ---- chapter 6 --------------------------------------------------------------------------
    H(L('第六章  投资组合绩效', 'Chapter 6  Portfolio performance'), 1)
    P(L('表 12 是核心绩效表。所有策略使用相同的日度估值规则：由实际持仓的日收益构建净值，再计算年化波动率、下行波动率（目标 0）、日度 ES95（最差 5% 交易日平均收益）、最大回撤、Sharpe、Sortino 与 Calmar；年化按样本实际年均约 243 个交易日折算。',
        'Table 12 is the central performance table. Every strategy uses the same daily valuation: net returns of actual holdings build the wealth path, from which annualized volatility, downside deviation (target zero), daily ES95 (mean of the worst 5% of days), maximum drawdown, Sharpe, Sortino and Calmar are computed. Returns are annualized with the sample’s own average of about 243 sessions a year.'))
    header = ['策略' if zh else 'Strategy', '净年化 %' if zh else 'CAGR %', '波动 %' if zh else 'Vol %', '下行 %' if zh else 'Down %',
              '回撤 %' if zh else 'MDD %', 'ES95 收益 %' if zh else 'ES95 ret. %', 'Sharpe', 'Sortino', 'Calmar', '仓位 %' if zh else 'Equity %', '换手 %' if zh else 'Turn %']
    labels = {('market', 'full'): ('市场', 'Market'), ('lowvol', 'full'): ('A 传统低波动', 'A Low-volatility'),
              ('middle', 'full'): ('B 中间三组', 'B Middle three'), ('tilt25', 'full'): ('C 倾斜 θ=0.25', 'C Tilt θ=0.25'),
              ('tilt50', 'full'): ('C 倾斜 θ=0.50', 'C Tilt θ=0.50'), ('lowvol', 'budget'): ('A + 风险预算', 'A + budget'),
              ('middle', 'budget'): ('B + 风险预算', 'B + budget'), ('tilt50', 'budget'): ('C0.50 + 风险预算', 'C0.50 + budget'),
              ('lowvol', 'constant'): ('A + 恒定仓位', 'A + constant'), ('middle', 'constant'): ('B + 恒定仓位', 'B + constant')}
    rows = []
    for key in labels:
        row = results.perf(*key)
        rows.append([labels[key][0 if zh else 1]] +
                    [f'{100 * row[m]:.2f}' if m not in ('sharpe', 'sortino', 'calmar') else f'{row[m]:.2f}'
                     for m in ('cagr', 'vol', 'downside', 'mdd', 'es95', 'sharpe', 'sortino', 'calmar', 'equity', 'turnover')])
    TAB(header, rows, caption=L('金融绩效总表（2001 年 2 月–2024 年 12 月，净收益，10 bp；日度指标）',
                                'Financial performance (February 2001 – December 2024, net of 10 bp; daily statistics)'), size=7.4,
        widths=[.235, .072, .072, .072, .075, .072, .066, .066, .066, .068, .074],
        note=L('注：持有自 2001 年 2 月起，共 287 个月；市场为全部 A 股市值加权毛收益；换手为月度单边成交额占比；“恒定仓位”是 2001–2012 平均仓位的事后校准，不是 2001 年即可知的配置。ES95 以收益表示，负值即损失；损失口径为 −ES95 收益。',
               'Notes: holdings start in February 2001 (287 months); the market is the gross capitalization-weighted return of all A shares; turnover is one-sided monthly traded value; the constant share is calibrated ex post to the 2001–2012 mean and was not known in 2001. ES95 is a return; negative values are losses, and the loss convention is −ES95.'))
    P(L(f'三点观察。第一，满仓时 B 把净年化从 {N["a_cagr"]} 提高到 {N["b_cagr"]}，但回撤几乎不变（{N["a_mdd"]} 与 {N["b_mdd"]}）；S 倾斜 C 不改变回撤，还略降收益。第二，15% 风险预算是唯一明显压低回撤的工具：A + 预算降到 {N["arb_mdd"]}，B + 预算降到 {N["brb_mdd"]}，平均股票仓位约 75%–78%。第三，B + 预算与 A + 预算的仓位并不相同（{N["brb_eq"]} 对 {N["arb_eq"]}），因此两者的差异同时包含选股与仓位，不能当作“同一仓位下的选股效应”；6.5 节的统一仓位实验才回答后者。',
        f'Three observations. First, at full equity B raises the net CAGR from {N["a_cagr"]} to {N["b_cagr"]} with almost the same drawdown ({N["a_mdd"]} versus {N["b_mdd"]}); the S tilt C leaves the drawdown unchanged and gives up return. Second, the 15% budget is the only tool that clearly cuts drawdowns: A + budget falls to {N["arb_mdd"]} and B + budget to {N["brb_mdd"]}, with average equity around 75%–78%. Third, B + budget and A + budget do not hold the same position ({N["brb_eq"]} versus {N["arb_eq"]}), so their difference mixes selection with position and is not a “selection effect at the same position”; only the unified experiment in Section 6.5 answers that question.'))
    FIG('four_strategy', L('四策略核心对照：选股改变收益水平（左），风险预算改变回撤深度（右）', 'Four strategies: selection shifts the return level (left), the budget shifts drawdown depth (right)'), 15.6)
    P(L('图 8 把两条机制分开：左图四条净值的排序由选股决定，B 高于 A；右图回撤曲线的深浅由仓位决定，带预算的两条明显更浅。S 负责研究风险补偿与选股，风险预算负责减少系统性下跌中的财富损失，两者不应混为一谈。',
        'Figure 8 separates the two mechanisms. On the left the ordering of wealth is set by selection, with B above A; on the right the depth of drawdowns is set by the position, with the two budget lines clearly shallower. S contributes to risk compensation and stock selection; the budget limits wealth losses in systemic declines. The two should not be conflated.'))
    H(L('6.2  极端损失与分期稳定性', '6.2  Extreme losses and sub-period stability'), 2)
    P(L(f'图 9 给出日度尾部与风险调整收益。B + 预算的 ES95 为 {N["brb_es"]}，A 为 {N["a_es"]}；下行波动率从 {N["a_ds"]} 降到 {N["brb_ds"]}；Sortino 从 {N["a_so"]} 升到 {N["brb_so"]}。表 13 把样本分为 2001–2012、2013–2024 和 2025 年。',
        f'Figure 9 reports daily tail risk and risk-adjusted returns. B + budget has ES95 of {N["brb_es"]} against {N["a_es"]} for A; downside deviation falls from {N["a_ds"]} to {N["brb_ds"]}, and Sortino rises from {N["a_so"]} to {N["brb_so"]}. Table 13 splits the sample into 2001–2012, 2013–2024 and 2025.'))
    FIG('tail', L('极端损失、下行波动率与风险调整收益对照', 'Tail loss, downside deviation and risk-adjusted return'), 15.4)
    TAB(*T['t6'], caption=L('分期绩效（净年化 %、最大回撤 %、日度 ES95 %）', 'Performance by sub-period (net CAGR %, max drawdown %, daily ES95 %)'), size=7.8)
    FIG('subperiod', L('研究期与固定规则期的年化收益与最大回撤', 'Annual return and maximum drawdown in the research and fixed-rule periods'), 14.6)
    P(L(f'分期结果需要如实说明。2013–2024 年，A + 预算年化 {N["late_arb_cagr"]}、回撤 {N["late_arb_mdd"]}、ES95 {N["late_arb_es"]}；C0.50 + 预算年化 {N["late_c50_cagr"]}、回撤 {N["late_c50_mdd"]}、ES95 {N["late_c50_es"]}——温和的低 S 倾斜在这一段有风险保护价值。但该规则没有通过早期主规则选择程序（研究期 Calmar 更低），因此只能表述为探索性分期发现，不能宣称获得独立样本外成功。同期 B + 预算年化 {N["late_brb_cagr"]}、回撤 −44.54%，明显落后于 A + 预算，这与第四章“S 的补偿在早期更强”一致；小盘股活跃或市场结构变化只是可能的经济解释，本文没有做机制识别。2025 年所有低波动策略都落后于上涨的市场，属于风格不利年份。',
        f'The sub-periods must be stated plainly. In 2013–2024, A + budget earns {N["late_arb_cagr"]} with a drawdown of {N["late_arb_mdd"]} and ES95 of {N["late_arb_es"]}; C0.50 + budget earns {N["late_c50_cagr"]} with {N["late_c50_mdd"]} and {N["late_c50_es"]}—the mild low-S tilt has risk-protection value in this window. But the rule did not pass the earlier main-rule selection (lower research-period Calmar), so it is an exploratory sub-period finding, not independent out-of-sample success. Over the same window B + budget earns {N["late_brb_cagr"]} with a drawdown of −44.54%, clearly behind A + budget, consistent with the pricing evidence that the compensation for S was stronger early on; small-cap activity or structural change is only a possible explanation, not an identified mechanism. In 2025 every low-volatility strategy trailed a rising market, an unfavorable year for the style.'))
    H(L('6.3  交易成本与共享压力时期', '6.3  Transaction costs and shared stress periods'), 2)
    P(L('表 14 把单边成本设为 0、10、20 bp。低波动策略月换手率在 9%–23% 之间，成本每增加 10 bp，年化下降约 0.2–0.6 个百分点；提高成本缩小 B 相对 A 的优势，但不改变“预算显著降低回撤”的结论。表 15 使用所有策略共享的市场压力定义：全部 A 股市值加权组合滚动一年（250 个交易日）亏损最深的四段互不重叠窗口。满仓低波动在 2007–2008 年窗口下跌约 58%，只比市场的 −69% 好一点；风险预算把该窗口损失压到 −22% 左右——系统性下跌中低波动股票同样一起下跌，这正是共同下跌风险。',
        'Table 14 sets the per-side cost at 0, 10 and 20 bp. Monthly turnover ranges from 9% to 23%; each extra 10 bp lowers the annual return by roughly 0.2–0.6 points and narrows B’s edge over A without changing the conclusion that the budget cuts drawdowns. Table 15 uses one market stress definition shared by all strategies: the four deepest non-overlapping one-year (250-session) losses of the capitalization-weighted all-A-share portfolio. Fully invested low volatility loses about 58% in the 2007–2008 window, only a little better than the market’s −69%; the budget cuts that loss to about −22%. In a systemic decline low-volatility stocks fall together, which is exactly co-distress risk.'))
    TAB(*T['t7'], caption=L('成本敏感性（净年化 % 与最大回撤 %）', 'Cost sensitivity (net CAGR % and max drawdown %)'), size=8)
    TAB(*T['t8'], caption=L('共享压力窗口内的累计收益与区间内回撤（%）', 'Return and drawdown inside the shared stress windows (%)'), size=7.8,
        note=L('注：窗口依次为 ' + '；'.join(N['windows']) + '。', 'Notes: windows in order: ' + '; '.join(N['windows']) + '.'))
    FIG('stress_windows', L('四段共享市场压力窗口内的累计收益', 'Cumulative return inside four shared stress windows'), 14.8)
    H(L('6.4  统一仓位实验：把仓位路径固定后，S 还剩多少价值', '6.4  The unified-position experiment: what is left of S?'), 2)
    P(L(f'前面 A + 预算与 B + 预算的仓位不同（{N["arb_eq"]} 对 {N["brb_eq"]}），差异无法只归给选股。本轮唯一新增实验把 A 的逐月 15% 预算仓位序列固定为共同路径，再用它分别投资 A、B、C0.25、C0.50，四个股票池的目标仓位、交易时点、费用和可成交规则完全相同；另设统一 75% 恒定目标作为简单对照。表 16 与图 12 报告全期结果。',
        f'Because A + budget and B + budget hold different positions ({N["arb_eq"]} versus {N["brb_eq"]}), their gap cannot be attributed to selection alone. The only new experiment of this round fixes the traditional strategy’s monthly 15% budget as a common path and applies it to A, B, C0.25 and C0.50, with identical target equity, timing, costs and tradeability rules; a constant 75% target serves as a simple control. Table 16 and Figure 12 report the full period.'))
    uni_rows = []
    for tag, key in [('A', ('lowvol', 'unified')), ('B', ('middle', 'unified')), ('C0.25', ('tilt25', 'unified')), ('C0.50', ('tilt50', 'unified')),
                     ('A 75%', ('lowvol', 'fixed')), ('B 75%', ('middle', 'fixed')), ('C0.50 75%', ('tilt50', 'fixed'))]:
        row = results.perf(*key)
        uni_rows.append([tag, *[f'{100 * row[m]:.2f}' if m not in ('sharpe', 'sortino', 'calmar') else f'{row[m]:.2f}'
                                for m in ('cagr', 'vol', 'downside', 'mdd', 'es95', 'sharpe', 'sortino', 'calmar')],
                         f'{row.wealth:.2f}', f'{100 * row.equity:.1f}', f'{100 * row.turnover:.1f}'])
    TAB(['策略' if zh else 'Strategy', '年化 %' if zh else 'CAGR %', '波动 %' if zh else 'Vol %', '下行 %' if zh else 'Down %',
         '回撤 %' if zh else 'MDD %', 'ES95 收益 %' if zh else 'ES95 ret. %', 'Sharpe', 'Sortino', 'Calmar', '财富' if zh else 'Wealth',
         '仓位 %' if zh else 'Equity %', '换手 %' if zh else 'Turn %'], uni_rows,
        caption=L('统一仓位实验（同一 15% 预算路径与 75% 恒定对照，2001–2024，10 bp）',
                  'Unified-position experiment (same 15% budget path and a 75% constant control, 2001–2024, 10 bp)'), size=7.8,
        widths=[.10, .082, .074, .074, .080, .074, .078, .080, .078, .078, .086, .086],
        note=L(f'注：统一路径的平均目标仓位 {N["uni_target"]}，平均实际仓位 {N["uni_realized"]}，平均缺口 {N["uni_short"]}（最大 {N["uni_short_max"]}），{N["uni_short_months"]} 个月出现缺口，均因入场日无可成交报价。恒定 75% 的平均实际仓位为 {N["fixed_realized"]}。',
               f'Notes: the unified path targets {N["uni_target"]} on average and realizes {N["uni_realized"]}, a mean gap of {N["uni_short"]} (maximum {N["uni_short_max"]}) in {N["uni_short_months"]} months, all from stocks without an executable entry quote. The constant 75% control realizes {N["fixed_realized"]} on average.'))
    FIG('unified', L('同一仓位路径下的净值、最大回撤与日度 ES95', 'Wealth, maximum drawdown and daily ES95 on the same equity path'), 15.6)
    P(L(f'结果把两件事分开。收益上，B 在相同仓位下年化 {N["bu_cagr"]}，A 为 {N["au_cagr"]}，差 {N["b_boot_mean"]} 个百分点；财富从 {N["au_wealth"]} 升到 {N["bu_wealth"]}（比值 {N["uni_wealth_ratio"]}）。但风险上，B 的下行波动 ({N["bu_ds"]}) 和 ES95（{N["bu_es"]}）都更差，配对区块 bootstrap 显示下行波动差 {N["b_boot_ds"]} 个百分点、ES 损失差 {N["b_boot_es"]}，两个区间都不含零。C 倾斜方向相反：收益略降（C0.50 为 {N["c50u_cagr"]}，相对 A 的差异 {N["c50_boot_cagr"]}，区间含零），但下行波动减少 {N["c50_boot_ds_gain"]} 个百分点、ES 损失减少 {N["c50_boot_es_gain"]} 个百分点，两个区间均不含零。恒定 75% 对照的收益与回撤都略差于动态预算，但两者的实际平均仓位并不相同（约 74% 对 78%），因此这一比较只是描述性诊断，不能严格证明动态减仓的择时价值。',
        f'The results separate two things. On return, B earns {N["bu_cagr"]} at the same position against {N["au_cagr"]} for A, a difference of {N["b_boot_mean"]} points, and wealth rises from {N["au_wealth"]} to {N["bu_wealth"]} (ratio {N["uni_wealth_ratio"]}). On risk, however, B has worse downside ({N["bu_ds"]}) and ES95 ({N["bu_es"]}); the paired block bootstrap gives a downside difference of {N["b_boot_ds"]} points and an ES-loss difference of {N["b_boot_es"]}, both excluding zero. The C tilt goes the other way: return is slightly lower (C0.50 at {N["c50u_cagr"]}, a difference of {N["c50_boot_cagr"]} whose interval includes zero), while downside falls by {N["c50_boot_ds_gain"]} and the ES loss by {N["c50_boot_es_gain"]}, both excluding zero. The constant 75% control earns and draws down slightly worse than the dynamic budget, but their average realized positions differ (about 74% versus 78%), so this is a descriptive diagnostic and does not prove the timing value of dynamic de-risking.'))
    FIG('unified_equity', L('统一路径下的目标与实际仓位，以及成交缺口分布', 'Target and realized equity under the unified path, and the distribution of execution gaps'), 15.4)
    rows = []
    for tag, key in [('A', ('lowvol', 'unified')), ('B', ('middle', 'unified')), ('C0.25', ('tilt25', 'unified')), ('C0.50', ('tilt50', 'unified'))]:
        cells = [tag]
        for period in ('full', 'early', 'late', 'extension'):
            row = results.perf(*key, period)
            cells += [f'{100 * row.cagr:.1f} / {100 * row.mdd:.1f}']
        rows.append(cells)
    TAB(['策略' if zh else 'Strategy', L('2001–2024 年化/回撤', '2001–2024 CAGR/DD'), L('2001–2012', '2001–2012'),
         L('2013–2024', '2013–2024'), L('2025', '2025')], rows,
        caption=L('统一仓位实验的分期结果（净年化 % / 最大回撤 %）', 'Unified-position experiment by sub-period (net CAGR % / max drawdown %)'), size=8.4,
        widths=[.16, .21, .21, .21, .21],
        note=L(f'注：2025 年仅 12 个月；统一路径的平均目标仓位 {N["uni_target"]}。', f'Notes: 2025 covers twelve months; the unified path targets {N["uni_target"]} on average.'))
    rows = []
    for tag, key in [('B − A', ('middle', 'unified')), ('C0.25 − A', ('tilt25', 'unified')), ('C0.50 − A', ('tilt50', 'unified'))]:
        code = {"B − A": "b", "C0.25 − A": "c25", "C0.50 − A": "c50"}[tag]
        rows.append([tag, N[f'{code}_boot_cagr'], N[f'{code}_boot_ds'], N[f'{code}_boot_es']])
    TAB(['对比 ' + ('Contrast' if not zh else ''), L('CAGR 差（百分点）', 'CAGR difference (pp)'), L('下行波动差（百分点）', 'Downside difference (pp)'),
         L('ES 损失差（百分点）', 'ES-loss difference (pp)')], rows,
        caption=L('统一仓位下的配对区块 bootstrap（6 个月区块，5,000 次，固定种子）', 'Paired block bootstrap at the same position (6-month blocks, 5,000 draws, fixed seed)'), size=7.8,
        widths=[.14, .32, .27, .27],
        note=L('注：日度净收益，6 个自然月区块，5,000 次，固定种子；区间为百分位 95% 区间。正的年化差表示该策略更高，正的下行或 ES 损失差表示风险更高（更差）。点估计与表 16 完全一致，区间来自重抽样。',
               'Notes: daily net returns, six-calendar-month blocks, 5,000 draws, fixed seed; percentile 95% intervals. A positive CAGR difference favours the strategy; a positive downside or ES-loss difference means more risk. Point estimates equal Table 15 exactly and intervals come from the resampling.'))
    H(L('6.5  风险改善的两种分解', '6.5  Two decompositions of the risk improvement'), 2)
    P(L(f'把“先减仓再选股”和“先选股再减仓”两种顺序都算一遍，可以看清交互作用（表 19）。两种顺序的总改善相同（18.83 个百分点），但分配不同：先减仓时，仓位贡献 14.45、选股贡献 4.38；先选股时，选股只贡献 0.38、仓位贡献 18.45。差额 {N["interaction"]} 个百分点就是两因素的交互效应——选股只有在仓位被压低之后才明显减少回撤。两种分解都是描述性比较，不是严格的因果归因。',
        f'Computing both orders, position first and selection first, shows the interaction (Table 19). The total gain is the same, 18.83 points, but the split differs: taking position first, position contributes 14.45 and selection 4.38; taking selection first, selection contributes only 0.38 and position 18.45. The {N["interaction"]}-point difference is the interaction—selection only reduces drawdowns materially once the position is already lower. Both decompositions are descriptive, not strict causal attribution.'))
    TAB(['顺序 ' + ('Order' if not zh else ''), '步骤 ' + ('Step' if not zh else ''), '回撤改善（百分点）' if zh else 'Drawdown gain (pp)'],
        [[L('先减仓', 'Position first'), L(f'A 满仓 {N["a_mdd"]} → A + 预算 {N["arb_mdd"]}', f'A full {N["a_mdd"]} → A + budget {N["arb_mdd"]}'), N['pos_first_a']],
         ['', L(f'A + 预算 → B + 预算 {N["brb_mdd"]}', f'A + budget → B + budget {N["brb_mdd"]}'), N['pos_first_b']],
         [L('小计', 'Subtotal'), '', f'{float(N["pos_first_a"]) + float(N["pos_first_b"]):.2f}'],
         [L('先选股', 'Selection first'), L(f'A 满仓 {N["a_mdd"]} → B 满仓 {N["b_mdd"]}', f'A full {N["a_mdd"]} → B full {N["b_mdd"]}'), N['sel_first_a']],
         ['', L(f'B 满仓 → B + 预算 {N["brb_mdd"]}', f'B full → B + budget {N["brb_mdd"]}'), N['sel_first_b']],
         [L('小计', 'Subtotal'), '', f'{float(N["sel_first_a"]) + float(N["sel_first_b"]):.2f}'],
         [L('交互效应', 'Interaction'), L('两种顺序的选股项之差', 'Difference of the selection steps'), N['interaction']]],
        caption=L('回撤改善的两种分解（2001–2024，百分点）', 'Two decompositions of the drawdown improvement (2001–2024, points)'), size=8.6,
        widths=[.16, .62, .22],
        note=L('注：两行“小计”均为 18.83 个百分点；分解为描述性比较。恒定仓位对照以 2001–2012 平均仓位校准，早期与全期结果属于事后诊断。',
               'Notes: both subtotals equal 18.83 points; the decomposition is descriptive. The constant-share control is calibrated to the 2001–2012 mean, so its early and full-sample results are ex-post diagnostics.'))
    H(L('6.6  最终候选策略与财富保留', '6.6  The final candidate and wealth retention'), 2)
    P(L(f'按事先给出的筛选程序，最终候选是“中间三组 + 15% 风险预算”。它保留传统低波动基准 {N["ret_ratio"]} 的净年化收益（{N["brb_cagr"]} 对 {N["a_cagr"]}），最大回撤减少 {N["mdd_gain"]} 个百分点（{N["brb_mdd"]} 对 {N["a_mdd"]}），ES95 改善 {N["es_gain"]}、下行波动率改善 {N["ds_gain"]}，三项参考目标全部达到。需要强调，{N["ret_ratio"]} 是“年化收益率”的保留比例，不等于期末财富的保留比例：全期累计财富为 {N["wealth_final"]} 对 {N["wealth_a"]}，比值 {N["wealth_ratio"]}。年化差异在 23 年半的复利下会被放大，这是收益率指标与财富指标的区别。该策略是全期历史结果中达到参考目标的候选，并未经过完全独立时期的验证；它在 2013–2024 年落后于 A + 预算，在 2015 年股灾中的回撤也更深。',
        f'Following the pre-stated procedure, the final candidate is middle three plus a 15% risk budget. It keeps {N["ret_ratio"]} of the traditional benchmark’s net CAGR ({N["brb_cagr"]} versus {N["a_cagr"]}), cuts the maximum drawdown by {N["mdd_gain"]} points ({N["brb_mdd"]} versus {N["a_mdd"]}), and improves ES95 by {N["es_gain"]} and downside deviation by {N["ds_gain"]}, meeting all three reference targets. Note that {N["ret_ratio"]} is the share of the annualized return, not of terminal wealth: cumulative wealth is {N["wealth_final"]} against {N["wealth_a"]}, a ratio of {N["wealth_ratio"]}. A small annual gap compounds over twenty-three and a half years, which is the difference between a rate and a wealth ratio. The rule is a candidate that met the reference targets in full-sample history; it has not been validated on a fully independent period, it trails A + budget in 2013–2024, and its drawdown in the 2015 crash was deeper.'))
    P(L('作为补充诊断，最终候选策略的月度净收益在 FF3 下的 α 约为 0.27%（t = 1.74），在 CH-3 下约为 0.12%（t = 0.62）：风险调整后仍为正，但精度不足以宣称显著的超额收益；这与“低波动 + 适度选股”而非“新因子”的解释一致。',
        'As a supplementary diagnostic, the final candidate’s monthly net returns have an FF3 alpha of about 0.27% (t = 1.74) and a CH-3 alpha of about 0.12% (t = 0.62): positive after risk adjustment, but not precise enough to claim significant outperformance, consistent with a low-volatility plus modest-selection interpretation rather than a new factor.'))
    # ---- chapter 7 --------------------------------------------------------------------------
    H(L('第七章  PairMask 前瞻性联合风险预测（拓展）', 'Chapter 7  PairMask: forward-looking joint risk forecasts (extension)'), 1)
    P(L('S 只能统计过去一年的共同坏日，默认过去的搭配会延续。PairMask 是小组早期训练的模型，预测未来一小时内八个行业（石油石化、钢铁、工程机械、家电、白酒、医药、通信、电力）中哪些会同时进入高波动状态；八个行业各有承压与未承压两种状态，共 2⁸ = 256 种联合状态。边际概率回答“单个行业承压的可能性”；CB（条件伯努利）在知道预计承压行业数的前提下按各行业倾向分配；PairMask 进一步考虑特定行业对的交互：P(X = x | h) = P(K = |x| | h) × P(X = x | K = |x|, h)。',
        'S only counts bad days over the past year and assumes pairings persist. PairMask, trained earlier by the group, predicts which of eight sectors (oil, steel, machinery, appliances, spirits, pharmaceuticals, telecom, power) enter a high-volatility state together within the next hour; each sector is stressed or calm, giving 2⁸ = 256 states. Marginal probabilities give the chance a single sector is stressed; conditional Bernoulli (CB) allocates probabilities given the expected number of stressed sectors; PairMask adds interactions between particular pairs: P(X = x | h) = P(K = |x| | h) × P(X = x | K = |x|, h).'))
    P(L(f'既有结果全部复用，未重新训练。预测层面，2024–2025 年 968 个面板日上“半数资金承压”事件的 Brier 误差由历史法的 {N["brier_hist"]} 降到 PairMask 的 {N["brier_pm"]}，但 CB（{N["brier_cb"]}）与独立边际（{N["brier_ind"]}）达到同一水平，说明金融风险信息主要来自边际与承压行业数，行业对交互的额外贡献很小。配置层面（表 20），按联合分布优化行业权重把实际承压资金集中度 Z² 从 {N["z_base"]} 降到 {N["z_pm"]}（−{N["z_gain"]}）；但 23 个共同持有月净年化 {N["law_pm_cagr"]} 低于历史法 {N["law_hist_cagr"]}，回撤 {N["law_pm_mdd"]} 对 {N["law_hist_mdd"]}。需要明确：PairMask 预测的是“共同高波动”，不是共同亏损；Z 是承压资金比例，Z² 是它的平方，二者都不是财富损失。因此 {N["z_gain"]} 是相对原逆波动基准的承压集中度下降，既不是实际财富损失下降，也不是 PairMask 相对 CB 的独立贡献。CB 在给定承压行业数后按各行业风险倾向分配状态概率，PairMask 额外考虑行业对交互。更早的 A–D 对照中，D（PairMask）与 C（条件伯努利）的月均净收益差仅 {N["pm_dc"]} 个基点，95% 区间 [{N["pm_dc_lo"]}, {N["pm_dc_hi"]}]，统计上无法区分；大部分承压改善也能由简单联合优化取得。高频实验在附录 C，仅作备用。',
        f'All results are reused; no model was retrained. For forecasting, over 968 panel-days in 2024–2025 the Brier error of the half-capital stress event falls from {N["brier_hist"]} under the historical law to {N["brier_pm"]} under PairMask, but CB ({N["brier_cb"]}) and independent marginals ({N["brier_ind"]}) reach the same level, so the financial information comes mainly from marginals and the stressed count, with little extra from pair interactions. For allocation (Table 20), optimizing sector weights on the joint law lowers realized stressed-capital Z² from {N["z_base"]} to {N["z_pm"]} (−{N["z_gain"]}); over the 23 shared holding months, however, net CAGR of {N["law_pm_cagr"]} trails the historical law’s {N["law_hist_cagr"]}, with drawdown {N["law_pm_mdd"]} versus {N["law_hist_mdd"]}. Two clarifications: PairMask forecasts common high volatility, not common losses; Z is the share of stressed capital and Z² its square, neither a wealth loss. The {N["z_gain"]} is a fall in concentration relative to the inverse-volatility baseline, not a fall in wealth losses and not PairMask’s incremental contribution over CB. CB allocates state probabilities given the stressed count using each sector’s risk tendency; PairMask adds pair interactions. In the earlier A–D comparison the monthly net difference between D (PairMask) and C (conditional Bernoulli) is only {N["pm_dc"]} basis points with a 95% interval of [{N["pm_dc_lo"]}, {N["pm_dc_hi"]}], statistically indistinguishable; most of the concentration gain is also attainable with simple joint optimization. The intraday experiment is in Appendix C as a backup.'))
    TAB(*T['t11'], caption=L('四种联合分布的行业配置结果（23 个共同持有月，10 bp）', 'Sector allocation under four joint laws (23 shared holding months, 10 bp)'), size=7.8)
    FIG('pm_alloc', L('行业配置：实际承压集中度与 23 个持有月的收益、回撤', 'Sector allocation: realized stress concentration and 23-month return and drawdown'), 14.6)
    P(L('范围说明：5,333 只股票的 24 年回测与 32 只股票的 PairMask 短期实验分别报告；PairMask 没有参与第六章任何主策略，长期主策略的风险改善不能归功于它。',
        'Scope: the 24-year backtest of 5,333 stocks and the 32-stock PairMask experiment are reported separately. PairMask takes no part in any main strategy of Chapter 6, so the long-run risk improvement cannot be credited to it.'))

    # ---- chapter 8 --------------------------------------------------------------------------
    H(L('第八章  结论与局限', 'Chapter 8  Conclusions and limitations'), 1)
    P(L(f'共同下跌指标有资产定价意义，但证据有条件。五组收益单调上升，高 S 股票在最差月份亏得更多，控制波动率与规模后方向不变；但市值加权价差 t 值约 {N["hl_t"]}，等权更显著说明价差与规模高度相关，“是否异常”取决于规模因子如何构造（FF3 α {N["hl_ff3"]}，CH-3 α {N["hl_ch3"]}）。',
        f'The co-distress score carries asset-pricing information, with conditions. Returns rise monotonically across quintiles, high-S stocks lose more in the worst months, and the direction survives controls for volatility and size; but the value-weighted t-statistic is about {N["hl_t"]}, and the stronger equal-weighted result shows the spread is closely tied to size, so whether it is “abnormal” depends on how the size factor is built (FF3 alpha {N["hl_ff3"]}, CH-3 alpha {N["hl_ch3"]}).'))
    P(L(f'它能否改善组合管理要分开看。统一仓位下，B 的年化点估计比 A 高约 0.8 个百分点，但 95% 区间跨零，同时日度下行波动与 ES 损失显著更高；C 低 S 倾斜降低下行与 ES，代价是收益略降、最大回撤未必改善。S 提供的是可选择的收益—尾部权衡，而不是无成本的风险削减；收益差异不显著也不能解释为收益相同。最终候选“中间三组 + 15% 风险预算”保留 {N["ret_ratio"]} 的年化、回撤减少 {N["mdd_gain"]} 个百分点、ES 改善 {N["es_gain"]}，仓位对回撤改善发挥主要作用（两种顺序分解的贡献不同），且 2013–2024 年落后于 A + 预算。',
        f'Whether it improves portfolio management depends on the margin. At the same position, B’s point estimate is about 0.8 points higher than A but its 95% interval crosses zero, and its daily downside and ES loss are significantly larger; the low-S C tilt lowers downside and ES at a small cost in return without necessarily improving the maximum drawdown. S offers a choice over return–tail trade-offs, not a free reduction in risk, and an insignificant return difference is not evidence that returns are identical. The final candidate keeps {N["ret_ratio"]} of the annual return, cuts the drawdown by {N["mdd_gain"]} points and improves ES by {N["es_gain"]}, but the position drives most of the drawdown gain (the two orders split it differently, so it is not a fixed share), and it trails A + budget in 2013–2024.'))
    P(L(f'PairMask 提供“哪些行业可能同时承压”的信息，但没有稳定的投资收益；高频调仓被成本抵消。局限包括：样本期都曾在项目早期分析过，分期不是完全独立的确认；行情缺少完整的历史 ST、退市回收与停牌成交信息，卖出可成交性未逐一核实；风险预算只使用 12 个月月度收益估计波动率，噪声较大；15% 是目标波动率而非实现波动率；本报告描述的是成本调整后的模拟策略，不宣称逐笔真实可执行；PairMask 实验只有 32 只股票、23 个共同持有月。',
        f'PairMask provides information about which sectors may stress together but no stable investment payoff, and faster intraday trading is absorbed by costs. Limitations: every period had been analysed earlier in the project, so sub-periods are not fully independent confirmation; the archive lacks complete historical ST flags, delisting recoveries and suspension fills, and sale execution was not verified case by case; the budget estimates volatility from twelve monthly returns, a noisy input; 15% is a target, not realized volatility; the report describes cost-adjusted simulated strategies and does not claim tick-by-tick executability; and the PairMask experiment covers 32 stocks and 23 shared holding months.'))

    # ---- appendices -------------------------------------------------------------------------
    H(L('参考文献', 'References'), 1)
    for entry in [
        'Markowitz, H. (1952). Portfolio Selection. The Journal of Finance, 7(1), 77–91. doi:10.1111/j.1540-6261.1952.tb01525.x',
        'Fama, E. F., and French, K. R. (1993). Common Risk Factors in the Returns on Stocks and Bonds. Journal of Financial Economics, 33(1), 3–56. doi:10.1016/0304-405X(93)90023-5',
        'Longin, F., and Solnik, B. (2001). Extreme Correlation of International Equity Markets. The Journal of Finance, 56(2), 649–676. doi:10.1111/0022-1082.00340',
        'Ang, A., Chen, J., and Xing, Y. (2006). Downside Risk. Review of Financial Studies, 19(4), 1191–1239. doi:10.1093/rfs/hhj035',
        'Bali, T. G., Cakici, N., and Whitelaw, R. F. (2014). Hybrid Tail Risk and Expected Stock Returns: When Does the Tail Wag the Dog? Review of Asset Pricing Studies, 4(2), 206–246. doi:10.1093/rapstu/rau006',
        'Kelly, B., and Jiang, H. (2014). Tail Risk and Asset Prices. The Review of Financial Studies, 27(10), 2841–2871. doi:10.1093/rfs/hhu039',
        'Frazzini, A., and Pedersen, L. H. (2014). Betting Against Beta. Journal of Financial Economics, 111(1), 1–25. doi:10.1016/j.jfineco.2013.10.005',
        'Liu, J., Stambaugh, R. F., and Yuan, Y. (2019). Size and Value in China. Journal of Financial Economics, 134(1), 48–69. doi:10.1016/j.jfineco.2019.03.008',
        'Blitz, D., Hanauer, J., and van Vliet, P. (2021). The Volatility Effect in China. Journal of Asset Management, 22, 338–349. doi:10.1057/s41260-021-00218-0',
        'Newey, W. K., and West, K. D. (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica, 55(3), 703–708. doi:10.2307/1913610']:
        P(entry, 7.9, INK, space=0)
    H(L('附录 A  真实数据与组员贡献', 'Appendix A  Actual data and contributions'), 1)
    P(L('下表为 2024 年 11 月末形成、12 月持有的 15 行真实数据，含列名、排序变量与收益率。Q 为全市场按 S 的五分组，V 为按自身波动率的五分层；末列为 2024 年 12 月复权收益。',
        'Fifteen real records formed at the end of November 2024 and held in December 2024, with column names, the sorting variable and realized returns. Q is the whole-market S quintile, V the volatility band, and the last column the adjusted December 2024 return.'))
    TAB(*snapshot_table(results, lang), size=8.0, widths=[.11, .16, .08, .075, .09, .055, .055, .155, .11])
    P(L('小组成员与分工（请如实填写，贡献比例合计 100%；名单须于 2026 年 12 月 10 日前报助教）。',
        'Group members and contributions (complete truthfully; shares must sum to 100%; the roster is due to the TA by December 10, 2026).'))
    TAB([L('姓名', 'Name'), L('学号', 'Student ID'), L('任务分工', 'Tasks'), L('编程负责人', 'Programming lead'), L('贡献 %', 'Share %')],
        [['', '', '', '', ''] for _ in range(4)], size=8.6)
    H(L('附录 B  核心分析代码', 'Appendix B  Core analysis code'), 1)
    P(L('摘录自仓库 src 目录：指标 S 的计算、单变量五分组、风险预算与统一仓位、绩效指标。完整代码与复现步骤见 README。',
        'Excerpts from the src folder: the score S, the univariate quintiles, the risk budget with the unified path, and the performance statistics. Full code and replication steps are in the README.'))
    CODE('daily_signal.py', 20, 28)
    CODE('univariate_sort.py', 28, 56)
    CODE('risk_strategies.py', 155, 172)
    CODE('final_bootstrap.py', 30, 45)
    H(L('附录 C  高频交易验收摘要（备用页）', 'Appendix C  Intraday acceptance summary (backup page)'), 1)
    P(L(f'32 只股票（两套互不重叠的八行业面板）、2024–2025 年、五分钟连续账本，含 T+1、隔夜与费用。制度费率下每月调仓一次净年化 {N["f0_real"]}，每日一次 {N["f1_real"]}，每日四次仅 {N["f2_real"]}；每日四次日均成交 {N["f2_turn"]}，零成本也不优于低频。更频繁的调仓没有带来足够高的净收益与夏普比率。',
        f'Thirty-two stocks in two disjoint eight-sector panels, 2024–2025, a continuous five-minute ledger with T+1, overnight returns and fees. Under institutional fees, monthly rebalancing earns {N["f0_real"]}, daily {N["f1_real"]} and four times a day only {N["f2_real"]}; the last turns over {N["f2_turn"]} a day and is no better than the low-frequency rules even at zero cost. Faster trading did not deliver a high enough net return or Sharpe ratio.'))
    TAB(*T['t12'], caption=L('调仓频率与交易成本（PairMask 混合配置，T+1，净年化 %）', 'Rebalancing frequency and transaction costs (PairMask hybrid, T+1, net CAGR %)'), size=8.4)
    H(L('附录 D  补充表格', 'Appendix D  Supplementary tables'), 1)
    TAB(*T['t3b'], caption=L('等权五分组的异常收益与 t 值（稳健性，月度 %）', 'Abnormal returns, equal-weighted quintiles (robustness, monthly %)'), size=8.4)
    TAB(*T['t9'], caption=L('参考目标判定（相对满仓传统低波动）', 'Reference-target checks (relative to fully invested low-volatility)'), size=7.6)
    H(L('附录 E  复现说明与数据可得性', 'Appendix E  Replication and data availability'), 1)
    P(L('全部结果由仓库 src 目录的脚本生成：univariate_sort.py（五分组与定价表）、risk_strategies.py（策略与日度净值）、risk_performance.py（绩效、分期、成本与压力窗口）、final_bootstrap.py（配对区块 bootstrap）、final_data.py（交付表格）、final_figures.py（图）、final_report.py 与 final_slides.py（文档）。日线行情为本地授权档案，只读使用，不随项目分发；运行前用环境变量 ASHARE_DAILY_CACHE 指向标准化日线目录。PDF 由 LibreOffice 从 DOCX/PPTX 转换。',
        'Every result is produced by scripts in the repository’s src folder: univariate_sort.py (quintiles and pricing tables), risk_strategies.py (strategies and daily net value), risk_performance.py (performance, sub-periods, costs, stress windows), final_bootstrap.py (paired block bootstrap), final_data.py (delivery tables), final_figures.py (figures), and final_report.py / final_slides.py (documents). The daily quotes are a licensed local archive, read only and not redistributed; set ASHARE_DAILY_CACHE to the standardized daily folder before running. PDFs are converted from DOCX/PPTX with LibreOffice.'))
    P(L('数据限制：行情档案缺少完整的历史 ST 标记、退市回收值与停牌期间的成交信息；行业分类与 PairMask 面板为小组早期冻结的研究资产。本文所有收益均为成本调整后的模拟结果。',
        'Data limits: the archive lacks complete historical ST flags, delisting recoveries and trading records during suspensions; the sector classification and PairMask panels are frozen research assets from earlier in the project. All returns here are cost-adjusted simulations.'))
    doc.save(out / f'{name}.docx')
    return out / f'{name}.docx'


if __name__ == '__main__':
    from final_data import Results
    results = Results()
    for language in ('zh', 'en'):
        print(build(results, language))
