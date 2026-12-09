"""Bilingual slide deck and speaker scripts for the final course edition."""
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from final_data import ROOT
from final_story import numbers, snapshot_table, tables

INK, TEAL, GRAY, GOLD, RED, PALE, WHITE, BLUE = '183747', '007A71', '60737B', 'D28F37', 'AB463D', 'E8F1EE', 'FFFFFF', '2F6F9F'
TITLE = ('共同下跌风险与投资组合风险管理——基于中国 A 股的实证研究',
         'Co-distress Risk and Portfolio Risk Management: Evidence from the Chinese A-Share Market')


def build(results, lang):
    zh = lang == 'zh'
    L = lambda a, b: a if zh else b
    N, T = numbers(results, lang), tables(results, lang)
    out = ROOT / 'deliverables' / lang / 'course_final'
    name = '共同下跌风险与投资组合风险管理_课堂展示' if zh else 'Co-distress_Risk_and_Portfolio_Risk_Management_Presentation'
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    blank = deck.slide_layouts[6]
    face = L('微软雅黑', 'Calibri')
    scripts = []

    def text(s, x, y, w, h, txt, size=20, color=INK, bold=False, align=None, anchor=None):
        v = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = v.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = Inches(.03)
        tf.margin_top = tf.margin_bottom = Inches(.02)
        lines = txt.split('\n')
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            r = p.add_run()
            r.text = line
            r.font.name, r.font.size, r.font.bold = face, Pt(size), bold
            r.font.color.rgb = RGBColor.from_string(color)
            if align is not None:
                p.alignment = align
        if anchor is not None:
            tf.vertical_anchor = anchor
        return v

    def rect(s, x, y, w, h, color, line=None):
        z = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        z.fill.solid()
        z.fill.fore_color.rgb = RGBColor.from_string(color)
        if line:
            z.line.color.rgb = RGBColor.from_string(line)
            z.line.width = Pt(1.2)
        else:
            z.line.fill.background()
        z.shadow.inherit = False
        return z

    def base(kicker, title, note, backup=False):
        s = deck.slides.add_slide(blank)
        rect(s, .6, .44, .09, .38, GOLD if backup else TEAL)
        text(s, .8, .45, 11.6, .36, kicker, 13, GOLD if backup else TEAL, True)
        text(s, .63, .92, 12.1, .86, title, 28, INK, True)
        rect(s, .65, 7.02, 12, .014, 'BDD0CD')
        text(s, .65, 7.12, 10, .25, L('中国 A 股  ·  日线 2001–2024  /  PairMask 2024–2025', 'Chinese A shares  ·  daily 2001–2024  /  PairMask 2024–2025'), 10, GRAY)
        text(s, 12.12, 7.10, .5, .3, str(len(deck.slides)), 11, GRAY, align=PP_ALIGN.RIGHT)
        s.notes_slide.notes_text_frame.text = note
        scripts.append((title, note, backup))
        return s

    def picture(s, key, x, y, w, h):
        path = out / 'figures' / f'{key}.png'
        with Image.open(path) as im:
            ratio = im.width / im.height
        width = min(w, h * ratio)
        s.shapes.add_picture(str(path), Inches(x + (w - width) / 2), Inches(y + (h - width / ratio) / 2), width=Inches(width), height=Inches(width / ratio))

    def table(s, header, rows, x, y, w, h, size=13, first=.26, highlight=(), widths=None, align_left=(), margin=.05):
        shape = s.shapes.add_table(len(rows) + 1, len(header), Inches(x), Inches(y), Inches(w), Inches(h))
        t = shape.table
        shares = widths or [first] + [(1 - first) / (len(header) - 1)] * (len(header) - 1)
        for column, share in zip(t.columns, shares):
            column.width = Inches(w * share)
        for i, row in enumerate([header] + rows):
            for j, value in enumerate(row):
                c = t.cell(i, j)
                c.margin_left = c.margin_right = Inches(margin)
                c.margin_top = c.margin_bottom = 0
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
                c.fill.solid()
                c.fill.fore_color.rgb = RGBColor.from_string(INK if i == 0 else ('FBEFE0' if (i - 1) in highlight else (PALE if i % 2 else WHITE)))
                c.text = str(value)
                p = c.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.LEFT if (j == 0 or j in align_left) else PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.name, r.font.size = face, Pt(size)
                    r.font.bold = i == 0 or (i - 1) in highlight
                    r.font.color.rgb = RGBColor.from_string(WHITE if i == 0 else INK)
        return t

    def takeaway(s, txt):
        rect(s, .68, 6.18, .055, .62, TEAL)
        text(s, .89, 6.17, 11.7, .72, txt, 17, TEAL, True, anchor=MSO_ANCHOR.MIDDLE)

    def bullets(s, x, y, w, items, size=17, gap=1.12, color=INK):
        for i, (head, body) in enumerate(items):
            text(s, x, y + i * gap, w, .4, head, size, TEAL, True)
            text(s, x, y + i * gap + .38, w, gap - .4, body, size - 1, color)

    kicker = L('金融经济学  /  共同下跌风险与投资组合风险管理', 'FINANCIAL ECONOMICS  /  CO-DISTRESS RISK AND PORTFOLIO RISK MANAGEMENT')
    short_metrics = L(['年化 %', '波动 %', '下行 %', '回撤 %', 'ES95 %', 'Sharpe', 'Sortino', 'Calmar', '仓位 %', '换手 %'],
                      ['CAGR %', 'Vol %', 'Down %', 'MDD %', 'ES95 %', 'Sharpe', 'Sortino', 'Calmar', 'Eq. %', 'Turn %'])

    # 1 motivation
    s = base(TITLE[0] if zh else TITLE[1], L('多个低风险资产，为什么可能形成高风险组合？', 'Why can several low-risk assets form a high-risk portfolio?'),
             L('大家好，我们组的题目是《共同下跌风险与投资组合风险管理》。先从一个直觉问题开始：如果我持有四个行业的股票，每个行业自己都很稳定，我的组合是不是就很安全？这张图给出的答案是：不一定。图中假设钢铁、通信、医药、白酒各自的年化波动率都是 20%，各占 25%。如果它们互不相关，组合波动率只有 10%；但如果相关性高达 0.9，组合波动率会升到 19.2%，几乎等于没有分散。请强调一下，这是教学假设，不是真实数据。它只想说明一件事：分散化有没有用，取决于这些资产会不会在同一天一起下跌。我们把这种现象叫做共同下跌，它是整个项目的出发点。',
               'Hello. Our topic is co-distress risk and portfolio risk management. We start with a simple question: if we hold four sectors and each is stable on its own, is the portfolio safe? The chart says: not necessarily. Suppose steel, telecom, pharmaceuticals and spirits each have 20% annual volatility and we hold 25% of each. If they are uncorrelated, the portfolio volatility is only 10%. If the correlation is as high as 0.9, it rises to 19.2%, almost no diversification at all. This is a hypothetical teaching example, not real data. The point is a single one: whether diversification works depends on whether the assets fall on the same day. We call this co-distress, and it is where the project begins.'))
    picture(s, 'diversification', .7, 1.8, 12, 4.25)
    takeaway(s, L('分散化是否有效，取决于资产会不会同时下跌——这就是共同下跌风险', 'Diversification works only if the assets do not fall together: this is co-distress risk'))

    # 2 theory and the real sector examples
    s = base(kicker, L('金融理论：组合风险、协方差与风险分散', 'Portfolio theory: variance, covariance and diversification'),
             L(f'组合方差分成两部分：第一项加总每只股票自身波动，第二项是两两协方差。协方差说的就是“你跌的时候我也跌”。问题是，只看一只股票自己的波动率，看不出它会不会和别人一起跌。右边是 2024 年 11 月末的真实数据：贵州茅台和顺丰控股的日波动率几乎一样（{N["ex_600519_vol"]} 与 {N["ex_002352_vol"]}），都在最低波动层 V1，但 S 分别是 {N["ex_600519_s2"]} 和 {N["ex_002352_s2"]}。顺丰在自己的坏日里，大约三分之一的股票也在坏日；茅台只有约五分之一。同样的个体波动率，共同下跌风险可以差很多。最后一列是次月收益，单月噪声很大，不能用来证明策略有效。',
               f'Portfolio variance has two parts: own variances and pairwise covariances. Covariance is exactly “when you fall, I fall too”. The trouble is that a stock’s own volatility says nothing about whether it falls with others. The table uses real data from the end of November 2024: Kweichow Moutai and SF Holding have almost the same daily volatility ({N["ex_600519_vol"]} and {N["ex_002352_vol"]}) and both sit in band V1, yet their S is {N["ex_600519_s2"]} versus {N["ex_002352_s2"]}. On SF’s bad days about a third of the stocks are also in distress; for Moutai about a fifth. At the same own volatility, co-distress can differ a lot. The last column shows next-month returns; a single month is noisy and cannot prove a strategy works.'))
    rect(s, .7, 1.85, 5.9, 1.05, PALE)
    text(s, .85, 1.95, 5.6, .85, 'σₚ² = Σ wᵢ²σᵢ²  +  2 Σ wᵢwⱼ Cov(rᵢ, rⱼ)', 22, TEAL, True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, .75, 3.05, 5.8, .45, L('自身风险            共同变动的部分', 'Own risk              The part that moves together'), 15, GRAY, align=PP_ALIGN.CENTER)
    bullets(s, .75, 3.65, 5.8, [
        (L('风险厌恶', 'Risk aversion'), L('投资者最缺钱的时候，最不愿意再承受损失。', 'Investors dislike losses most when wealth is already low.')),
        (L('风险—收益权衡', 'Risk–return trade-off'), L('常与大家一起跌的股票，只有收益更高才值得持有。', 'A stock that falls with everyone is worth holding only if it earns more.'))], size=17, gap=1.2)
    table(s, *T['example'], x=6.55, y=1.88, w=6.3, h=3.45, size=10.5, first=.225, widths=[.23, .105, .095, .105, .07, .065, .115, .215], margin=.025)
    text(s, 6.75, 5.45, 6.0, .62, L('真实数据，2024 年 11 月末。S：自身坏日中同伴也在坏日的平均比例；V 为自身波动率五分层。', 'Real data, end of November 2024. S: average share of peers in distress on a stock’s own bad days; V is the volatility band.'), 11.5, GRAY)
    takeaway(s, L('低波动 ≠ 低共同下跌风险：S 衡量的是“下跌时有没有人分担”', 'Low volatility is not low co-distress risk: S measures whether anyone shares the loss'))

    # 3 the score
    s = base(kicker, L('核心排序指标 S 及通俗计算例子', 'The sorting score S and a simple example'),
             L('这就是我们的核心指标 S，计算分三步。第一步，看每只股票过去 252 个交易日，把收益最差的 10% 那些日子挑出来，叫做这只股票自己的坏日。第二步，在每个坏日，数一数当天有多大比例的其他股票也正处于它们各自的坏日。第三步，把这些比例取平均。图里是一个教学示意：通信股有三个坏日，第一天有七分之二的同伴也在坏日，第二天是七分之四，第三天是零，平均下来 S 大约是 29%。S 越高，说明这只股票下跌的时候越难指望别的股票站住。在真实数据里，S 的平均值大约是 36%，而且它和股票自身波动率几乎没有相关性，大约只有负 0.07，和市值是负相关的。也就是说，S 量的是“和谁一起跌”，而不是“自己跌多少”。',
               'This is our score S, computed in three steps. Step one: for each stock, look at the past 252 trading days and mark the worst 10% of returns as the stock’s own bad days. Step two: on each bad day, count the share of other stocks that are also in one of their own bad days. Step three: average those shares. The chart is a teaching illustration. The telecom stock has three bad days: on the first, two of seven peers are in distress; on the second, four of seven; on the third, none. The average is about 29%. A higher S means the stock can rely less on other stocks when it falls. In the real data S averages about 36%. It is almost uncorrelated with a stock’s own volatility, about minus 0.07, and negatively correlated with size. So S measures who falls together with whom, not how much a stock falls.'))
    picture(s, 'signal_example', .65, 1.82, 8.6, 4.25)
    rect(s, 9.45, 1.9, 3.3, 4.1, PALE)
    text(s, 9.65, 2.05, 2.95, 3.85, L('① 过去 252 个交易日\n收益最低的 10% 为坏日\n\n② 每个坏日，统计同伴\n也处于坏日的比例\n\n③ 对比例取平均 = S\n\nS 的公式：\nSᵢ = 平均(同伴承压比例)', '① Worst 10% of the past\n252 daily returns are bad days\n\n② On each bad day, count\nthe share of peers in distress\n\n③ Average the shares = S\n\nFormula:\nSᵢ = mean(peer distress share)'), 16, INK)
    takeaway(s, L(f'真实数据：S 均值 {N["s_mean"]}，中位数 {N["s_median"]}；与自身波动率几乎不相关（{N["corr_s_vol"]}）',
                  f'Real data: S averages {N["s_mean"]}, median {N["s_median"]}; almost uncorrelated with own volatility ({N["corr_s_vol"]})'))

    # 4 data
    s = base(kicker, L('数据来源及样本范围', 'Data and sample'),
             L('数据方面，我们用的是沪深 A 股的日线行情，包括收盘价、成交量、复权因子和总市值。股票池是主板、中小板、创业板和科创板的普通 A 股，要求过去一年里至少有 200 个有效交易日，并且月末能够交易，已经停止交易的股票的历史记录也保留在内。主样本是 2001 年 1 月到 2024 年 12 月，一共 288 个月，跨期去重后是 5333 只股票，64 万多个股票月。每个月符合条件的股票从最早的 884 只增加到最近的 5000 多只。定价用的市场、规模、价值因子由同一套行情构建，中国三因子 CH-3 来自 Liu、Stambaugh 和 Yuan 三位学者公布的数据库。2025 年我们单独拿出来作为扩展。',
               'Our data are daily records for Shanghai and Shenzhen A shares: closing price, volume, adjustment factor and total market capitalization. The universe covers ordinary A shares on the main, SME, ChiNext and STAR boards. A stock needs at least 200 valid trading days over the past year and must be tradable at month-end; stocks that later stopped trading stay in the history. The main sample runs from January 2001 to December 2024, 288 months, with 5,333 distinct stocks and about 644,000 stock-months. The number of eligible stocks grows from 884 in the first month to over 5,000 recently. The market, size and value factors are built from the same quotes; the Chinese three-factor CH-3 data come from the database published by Liu, Stambaugh and Yuan. Calendar 2025 is reported separately as an extension.'))
    for i, (big, small) in enumerate([(N['n_stocks'], L('只股票（跨期去重）', 'distinct stocks')), (N['n_months'], L('个月', 'months')), (N['n_stock_months'], L('个股票月', 'stock-months'))]):
        x = .75 + i * 4.15
        rect(s, x, 1.85, 3.85, 1.25, PALE)
        text(s, x + .1, 1.92, 3.65, .7, big, 36, TEAL, True, align=PP_ALIGN.CENTER)
        text(s, x + .1, 2.6, 3.65, .42, small, 15, GRAY, align=PP_ALIGN.CENTER)
    bullets(s, .8, 3.3, 11.8, [
        (L('时间与股票池', 'Sample and universe'), L(f'形成期 2000-12 至 2024-11，持有期 2001-01 至 2024-12；每月 {N["month_min"]}–{N["month_max"]} 只；2025 年单独报告',
                                                 f'Formation 2000-12 to 2024-11, holding 2001-01 to 2024-12; {N["month_min"]}–{N["month_max"]} stocks a month; 2025 separate')),
        (L('因子与估值', 'Factors and valuation'), L('市场、规模、价值由本地行情构建；RF 与 CH-3 来自作者数据库；定价用月度收益，组合风险用日度净值',
                                                 'RF, market, size and value from the same quotes; CH-3 from the authors; monthly returns for pricing, daily net value for risk'))], size=17, gap=1.3)
    steps = L(['① 组合理论', '② 指标 S', '③ 五分组定价', '④ 风险策略', '⑤ 下行保护', '⑥ PairMask'],
              ['① Portfolio theory', '② Score S', '③ Quintile pricing', '④ Risk rules', '⑤ Downside test', '⑥ PairMask'])
    for i, label in enumerate(steps):
        x = .7 + i * 1.98
        rect(s, x, 5.62, 1.82, .55, PALE if i != 5 else 'FBEFE0')
        text(s, x, 5.68, 1.82, .44, label, 13, TEAL if i != 5 else GOLD, True, align=PP_ALIGN.CENTER)
    takeaway(s, L('教学示意与真实数据严格区分；真实结果全部来自同一套行情与同一套估值规则',
                  'Teaching examples and real data are kept apart; every real result uses the same quotes and the same valuation rules'))

    # 5 and 6 descriptive statistics
    full = T['t1']
    s = base(kicker, L('完整描述性统计（一）：排序指标、个股收益与组合收益', 'Descriptive statistics (1): score, stock returns and portfolios'),
             L('这张表是描述性统计，数值都是百分数。请先看“观测”这一列，它区分两种数据：前三行是股票月层面的数据，每只股票每个月算一条记录；下面是组合的月度数据，每个月只有一条记录。先看 S：均值 36.2%，中位数 35.4%，10% 到 90% 分位大约在 22% 到 52% 之间。再看企业月收益：均值接近 1%，但中位数是负 0.23%，标准差高达 13.7%，说明 A 股个股收益是右偏的，少数大涨把平均值拉高了。分散之后，五个组合月收益的标准差降到了 6.8% 到 9.3%，并且从 Q1 到 Q5 逐组上升。',
               'This table is the descriptive statistics in percent. Look first at the “Unit” column. It separates two kinds of data. The first three rows are stock-month observations, one record per stock per month. The rows below are monthly portfolio observations, one per month. S averages 36.2% with a median of 35.4% and a 10th-to-90th percentile range of roughly 22% to 52%. The firm monthly return has a mean near 1% but a median of minus 0.23% and a standard deviation of 13.7%: individual A-share returns are right-skewed, with a few large gains pulling the mean up. After diversification, the standard deviation of the quintile returns falls to 6.8%–9.3% and rises from Q1 to Q5.'))
    table(s, full[0], full[1][:9], x=.62, y=1.85, w=12.1, h=4.0, size=13, first=.10, widths=[.10, .235, .085, .085, .11, .11, .11, .085, .085])
    takeaway(s, L(f'股票月观测 {N["n_stock_months"]} 个（S、波动率、企业收益）对比组合月度观测 288 个',
                  f'{N["n_stock_months"]} stock-month observations (S, volatility, firm returns) versus 288 monthly portfolio observations'))

    s = base(kicker, L('完整描述性统计（二）：风险因子', 'Descriptive statistics (2): risk factors'),
             L('这一页是风险因子和价差。无风险利率月均 0.18%，很稳定。市场因子月均 0.42%，但标准差有 7.3%，波动很大。规模因子 SMB 月均 0.48%，价值因子 HML 月均 0.33%，CH-3 的价值因子 VMG 月均 1.10%，是这几个因子里均值最高的。最后看 H−L 这一行：它的含义是，买入 S 最高的一组、卖出 S 最低的一组，每月的平均收益差是 0.45%，标准差 6.2%。接下来的资产定价检验要回答的就是：这 0.45% 能不能用上面这几个传统因子来解释。',
               'This page covers the risk factors and the spread. The risk-free rate averages 0.18% a month and is very stable. The market factor averages 0.42% but has a standard deviation of 7.3%, so it swings a lot. The size factor SMB averages 0.48%, the value factor HML 0.33%, and the CH-3 value factor VMG 1.10%, the highest mean of all. Now look at the H−L row. It means buying the highest-S group and selling the lowest-S group earns an average of 0.45% more a month, with a standard deviation of 6.2%. The pricing test asks exactly this: can the traditional factors above explain that 0.45%?'))
    table(s, full[0], full[1][9:], x=.62, y=1.85, w=12.1, h=3.55, size=13, first=.10,
          widths=[.10, .235, .085, .085, .11, .11, .11, .085, .085])
    rect(s, .7, 5.55, 11.9, .5, PALE)
    text(s, .85, 5.6, 11.6, .42, L('因子构造：每年 6 月按市值中位数、上年 12 月 P/B 倒数的 30/70 分位做 2×3 排序，市值加权持 12 个月；SMB = 小市值三组均值 − 大市值三组均值，HML = 高 B/M 两组均值 − 低 B/M 两组均值。', 'Factor construction: independent 2×3 sorts each June on the size median and prior-December inverse P/B at 30/70 breakpoints, value weighted and held twelve months; SMB is small minus big, HML high minus low B/M.'), 11, INK)
    takeaway(s, L(f'因子月均：RF {N["rf_mean"]}、MKT {N["mkt_mean"]}、SMB {N["smb_mean"]}、HML {N["hml_mean"]}、VMG {N["vmg_mean"]}',
                  f'Factor means: RF {N["rf_mean"]}, MKT {N["mkt_mean"]}, SMB {N["smb_mean"]}, HML {N["hml_mean"]}, VMG {N["vmg_mean"]}'))

    # 7 quintile sort
    s = base(kicker, L('Fama 风格五分组排序', 'Fama-style quintile sort'),
             L('这是老师要求的 Fama 风格排序，流程是这样的。每个月末，把所有符合条件的股票按 S 从低到高排队，等数量分成五组：Q1 是 S 最低的 20%，Q5 是 S 最高的 20%。用当月已经知道的信息确定名单和权重，主结果用市值加权，等权作为稳健性检验。然后持有一个月，计算下一月的实际收益。Q5 减 Q1 就是高减低组合 H−L。下个月再重复一遍。整个流程只使用形成月已经知道的信息，不会用到任何未来数据。还要说明一点：这里的 Q1 到 Q5 是全市场的单变量排序；我们之前做过的先按波动率分层、再按 S 分组的双重排序，在报告里单独叫 CD1 到 CD5，两者不混用。',
               'This is the Fama-style sort required by the course. At each month-end, rank all eligible stocks by S from low to high and split them into five equal groups: Q1 is the lowest 20%, Q5 the highest. Names and weights are fixed with information known in that month. The main result is value weighted, and equal weights serve as robustness. We then hold for one month and record the realized return. Q5 minus Q1 is the high-minus-low spread H−L. The next month we repeat. The procedure uses only information available at formation, never future data. Note that Q1 to Q5 here is the whole-market univariate sort. Our earlier double sort, volatility bands first and then S, is called CD1 to CD5 in the report and is kept separate.'))
    picture(s, 'sort_flow', .65, 1.82, 12.05, 3.6)
    bullets(s, .8, 5.45, 11.8, [(L('每月重复', 'Repeated every month'), L('Q1–Q5：全市场单变量排序；CD1–CD5：控制波动率后的双重排序；LV-CD：最低波动层内排序',
                                                       'Q1–Q5: whole-market sort; CD1–CD5: double sort controlling volatility; LV-CD: sort inside the calm band'))], size=16, gap=.7)
    takeaway(s, L('只用形成月已知的信息确定名单与权重，持有下一月', 'Names and weights use formation-month information only; hold for the next month'))

    # 8 raw returns
    s = base(kicker, L('五组原始月收益及 H−L：市值加权与等权', 'Raw monthly returns of the five groups and H−L: value weighted versus equal weighted'),
             L(f'结果是这张表和这张图。深色柱子是市值加权的主结果：Q1 到 Q5 的平均月收益分别是 {N["q1"]}、{N["q2"]}、{N["q3"]}、{N["q4"]} 和 {N["q5"]}，一组比一组高，是单调递增的。高减低价差是每月 {N["hl"]}，用 Newey–West 调整后的 t 值是 {N["hl_t"]}。灰色柱子是等权结果，价差更大，是每月 {N["ew_hl_raw"]}，t 值 {N["ew_hl_raw_t"]}。所以第一个结论是：S 高的股票平均收益确实更高，方向和我们讲的风险补偿是一致的。但市值加权的 t 值只有 1.4 左右，还达不到通常的显著水平，这一点我们要如实说明。',
               f'Here are the results. The dark bars are the value-weighted main result: mean monthly returns from Q1 to Q5 are {N["q1"]}, {N["q2"]}, {N["q3"]}, {N["q4"]} and {N["q5"]}, rising group by group. The high-minus-low spread is {N["hl"]} a month with a Newey–West t-statistic of {N["hl_t"]}. The grey bars are the equal-weighted results, with a larger spread of {N["ew_hl_raw"]} and a t-statistic of {N["ew_hl_raw_t"]}. So the first conclusion is that high-S stocks do earn more on average, in the direction predicted by risk compensation. But the value-weighted t-statistic is only about 1.4, below the usual significance level, and we state that honestly.'))
    picture(s, 'quintile_bars_weights', .55, 1.8, 7.75, 4.3)
    table(s, *T['t2'], x=8.4, y=2.15, w=4.3, h=3.3, size=14, first=.3, highlight=(5,))
    takeaway(s, L(f'收益随 S 单调上升：H−L 市值加权 {N["hl"]}（t = {N["hl_t"]}），等权 {N["ew_hl_raw"]}（t = {N["ew_hl_raw_t"]}）',
                  f'Returns rise with S: H−L {N["hl"]} value weighted (t = {N["hl_t"]}), {N["ew_hl_raw"]} equal weighted (t = {N["ew_hl_raw_t"]})'))

    # 9 abnormal returns
    s = base(kicker, L('CAPM、FF3 和 CH-3 异常收益与 t 值', 'CAPM, FF3 and CH-3 abnormal returns and t-statistics'),
             L(f'原始收益高，不等于就是异常收益。我们做了三个模型的时间序列回归，表里是每月的 α 和 t 值。CAPM 只调整市场风险，H−L 的 α 是 {N["hl_capm"]}，t 值 {N["hl_capm_t"]}。加入规模和价值因子以后，也就是本地的 FF3，α 变成了 {N["hl_ff3"]}。换成中国市场的 CH-3 模型，α 是 {N["hl_ch3"]}，t 值 {N["hl_ch3_t"]}，在 5% 水平显著。为什么换一个模型结论就变了？关键在于 H−L 这组多空组合暴露在什么风格上，请看下一页。',
               f'A high raw return is not automatically an abnormal return. We ran time-series regressions on three models; the table gives monthly alphas and t-statistics. Under the CAPM, which adjusts for market risk only, the H−L alpha is {N["hl_capm"]} with a t-statistic of {N["hl_capm_t"]}. After adding size and value, the local FF3 model gives {N["hl_ff3"]}. Under the CH-3 model for China the alpha is {N["hl_ch3"]} with a t-statistic of {N["hl_ch3_t"]}, significant at 5%. Why does the answer change with the model? It comes down to the style exposure of the long–short portfolio, which is the next slide.'))
    table(s, *T['t3'], x=.55, y=2.0, w=6.15, h=3.7, size=13.5, first=.15, widths=[.15, .16, .12, .16, .12, .16, .13], highlight=(5,), margin=.03)
    picture(s, 'alpha_forest_tall', 6.9, 1.8, 5.7, 3.95)
    takeaway(s, L(f'α 取决于定价基准：FF3 α {N["hl_ff3"]}（t = {N["hl_ff3_t"]}）对比 CH-3 α {N["hl_ch3"]}（t = {N["hl_ch3_t"]}）',
                  f'The alpha depends on the benchmark: FF3 alpha {N["hl_ff3"]} (t = {N["hl_ff3_t"]}) versus CH-3 alpha {N["hl_ch3"]} (t = {N["hl_ch3_t"]})'))

    # 10 calm-band gradient
    s = base(kicker, L('最低波动层内部：五组的收益与风险梯度', 'Inside the calm band: the return and risk gradient of five groups'),
             L(f'从资产定价走向策略之前，先看最低波动 20% 内部按 S 分组的真实表现。左上：净年化收益不是单调的——最低 S 组只有 {N["lv1_cagr"]}，最高 S 组 {N["lv5_cagr"]}，而第二组最高 {N["lv2_cagr"]}。右上：年化波动率从 {N["lv1_vol"]} 单调升到 {N["lv5_vol"]}。左下：日度 ES95 收益从 {N["lv1_es"]} 单调降到 {N["lv5_es"]}，也就是尾部损失一组比一组大。右下把收益和风险放在一起：最低 S 组风险最低但收益明显不足；最高 S 组风险最高却没有最高收益；中间组落在较有利的位置。这给出了探索中间三组的经济理由，但它不是中间三组最优性的证明，这条规则本身来自早期的历史探索。',
               f'Before turning to strategies, look at the five S groups inside the lowest-volatility 20%. Top left: net CAGR is not monotone—the lowest-S group earns only {N["lv1_cagr"]}, the highest {N["lv5_cagr"]}, and the second group the most, {N["lv2_cagr"]}. Top right: annualized volatility rises monotonically from {N["lv1_vol"]} to {N["lv5_vol"]}. Bottom left: the daily ES95 return falls monotonically from {N["lv1_es"]} to {N["lv5_es"]}, so tail losses grow group by group. Bottom right puts return against risk: the lowest-S group has the least risk but too little return, the highest-S group has the most risk without the highest return, and the middle groups sit at a more favorable point. This motivates exploring the middle three, but it is not a proof of optimality—the rule came from earlier historical exploration.'))
    picture(s, 'lv_gradient', .6, 1.8, 12.1, 4.35)
    takeaway(s, L(f'低 S 组风险最低但收益不足；高 S 组风险最高却非最高收益；中间组是权衡点，非最优性证明',
                  f'The low-S group is safest but earns too little; the high-S group is riskiest without the top return; the middle is a trade-off, not a proof of optimality'))

    # 10 from pricing to risk management
    s = base(kicker, L('从资产定价到风险管理的经济学逻辑', 'From asset pricing to risk management: the economic logic'),
             L(f'关键在于每一组装的是什么股票。右边的上图：Q1 这一组，也就是 S 最低的股票，平均占了全市场 {N["q1_cap"]} 的市值，而 Q5 只占 {N["q5_cap"]}。低 S 的股票很多是银行、公用事业这类大盘股，高 S 的股票偏向中小市值。所以 H−L 实际上带有“买小盘、卖大盘”的暴露。左边的瀑布图把 {N["hl"]} 的价差拆开：仅规模因子一项就贡献了 {N["d_size"]}，比整个价差还大，所以 FF3 下 α 只能是负的。CH-3 的规模因子在构造时剔除了最小的 30% 股票，所以还留得下 α。右边的下图换了一个角度：在市场最差的 10% 月份里，Q1 平均跌 {N["q1_stress"]}，Q5 跌 {N["q5_stress"]}。高 S 的股票平时多赚一点，是因为市场下跌时它们亏得更多。那么，知道了这一点，能不能用来保护组合？这就是第二部分要回答的问题。',
               f'The key is what each group holds. In the upper-right chart, Q1, the lowest-S group, contains {N["q1_cap"]} of total market capitalization on average, while Q5 holds only {N["q5_cap"]}. Low-S stocks are often large firms such as banks and utilities; high-S stocks are smaller. So H−L carries a long-small, short-large exposure. The waterfall on the left splits the {N["hl"]} spread: the size factor alone contributes {N["d_size"]}, more than the whole spread, which is why the FF3 alpha has to be negative. The CH-3 size factor excludes the smallest 30% of stocks, so an alpha remains. The lower-right chart takes another angle: in the worst tenth of market months, Q1 loses {N["q1_stress"]} and Q5 {N["q5_stress"]}. High-S stocks earn a little more because they lose more when the market falls. Can we use that knowledge to protect a portfolio? That is the question for the second part.'))
    picture(s, 'four_strategy', .5, 1.78, 12.3, 3.55)
    bullets(s, .8, 5.42, 11.8, [(L('两张机制', 'Two mechanisms'), L(f'左：选股改变收益（B 高于 A）；右：预算改变回撤（虚线更浅）。2008 年满仓约 −62%，预算约 −25%。',
                                                       f'Left: selection shifts the return (B above A); right: the budget shallows the drawdown (dashed). In 2008 about −62% fully invested versus −25% with the budget.'))], size=15.5, gap=.85)
    takeaway(s, L('被定价的风险 ≠ 可以直接规避的风险：规避它要放弃补偿', 'A priced risk is not a risk to simply avoid: avoiding it gives up the compensation'))

    # 11a what to buy
    s = base(kicker, L('策略第一步：决定买哪些股票', 'Step one: deciding what to buy'),
             L(f'选股分两步。第一步，把全市场股票按自身波动率排序，只保留最低的 20%。第二步，在这个低波动池里按 S 再分五组。策略 A 买整个池子；B 只买中间三组；C 保留整池，但把权重向低 S 股票倾斜。基础权重都是市值平方根。用 100 只股票举例：先保留 20 只低波动股票，再取其中中间 60%，大约 12 只。两次排序分别解决两件事：自身风险，以及共同下跌风险与收益补偿。注意，B 的中间三组是早期历史探索的结果，不是理论最优。',
               f'Selection has two steps. First, rank the market by own volatility and keep only the lowest 20%. Second, split that calm pool into five S groups. Strategy A buys the whole pool; B buys only the middle three; C keeps the pool but tilts weights toward low-S stocks. Base weights are square-root capitalization. With 100 stocks: keep 20 calm ones, then the middle 60% of them, about 12. The two sorts answer two different questions: own risk, and co-distress risk with its compensation. Note that B’s middle three came from earlier exploration, not from a proof of optimality.'))
    steps = L(['全市场股票', '按自身波动率排序', '保留最低 20%', '池内按 S 分五组', 'A：整池 / B：中间三组 / C：倾斜'],
              ['All stocks', 'Rank by own volatility', 'Keep lowest 20%', 'Five S groups', 'A: whole / B: middle / C: tilt'])
    for i, label in enumerate(steps):
        x = .55 + i * 2.45
        rect(s, x, 1.95, 2.2, 1.15, PALE if i < 4 else 'FBEFE0')
        text(s, x + .05, 2.02, 2.1, 1.0, label, 12.5 if i == 4 else 13.5, TEAL if i < 4 else GOLD, True, align=PP_ALIGN.CENTER)
        if i < 4:
            text(s, x + 2.21, 2.4, .22, .3, '→', 18, GRAY, align=PP_ALIGN.CENTER)
    text(s, .8, 3.4, 11.8, .45, L('100 只股票 → 20 只低波动 → 中间 60% ≈ 12 只', '100 stocks → 20 calm → middle 60% ≈ 12'), 16, INK, True)
    table(s, [L('策略', 'Strategy'), L('选股范围', 'Holdings'), L('权重', 'Weights')],
          [[L('A 传统低波动', 'A Traditional low-vol'), L('整个低波动池', 'Whole calm pool'), L('市值平方根', 'Square-root cap')],
           [L('B 中间三组', 'B Middle three'), L('池内五组中的第 2–4 组', 'Groups 2–4 of five'), L('市值平方根', 'Square-root cap')],
           [L('C S 风险倾斜', 'C S tilt'), L('整池，不删除股票', 'Whole pool, no deletions'), L('b × [1 + θ(1 − 2u)]，θ = 0.25 / 0.50', 'b × [1 + θ(1 − 2u)], θ = 0.25 / 0.50')]],
          x=1.2, y=4.0, w=10.9, h=1.5, size=13, first=.24)
    takeaway(s, L('两次排序：先控制自身风险，再处理共同下跌风险与收益补偿', 'Two sorts: own risk first, then co-distress risk and its compensation'))

    # 11b how much
    s = base(kicker, L('策略第二步：决定买多少钱', 'Step two: deciding how much to hold'),
             L(f'选完股票还不够。2008 年满仓低波动组合也跌了六成，说明系统性下跌时这些股票会一起跌。所以第二步是决定股票与现金的比例。规则很简单：目标股票仓位 = min(1, 15% ÷ 事前年化波动率)，其余持有现金，不加杠杆。事前波动率用该策略过去 12 个月的满仓模拟收益估计；历史不足 13 个月时默认满仓。以 100 万元为例：若事前波动率 20%，仓位 75%，即 75 万元股票、25 万元现金；若 19%，则是 79 万元股票。实际执行时，入场日没有有效报价的股票不买，资金留在现金，因此实际仓位会略低于目标。时间上，信号月末形成，隔一个月成交，再持有一个月。',
               f'Picking stocks is not enough. In 2008 a fully invested calm portfolio still lost about sixty percent, because in a systemic decline these stocks fall together. The second step sets the split between stocks and cash: target equity = min(1, 15% ÷ ex-ante annual volatility), the rest in cash, no leverage. Volatility is estimated from the strategy’s own trailing twelve monthly full-investment returns; with fewer than thirteen months of history the target is 100%. On 1m CNY, 20% volatility gives 75%, or 750k in stocks and 250k in cash; 19% gives 790k. At execution, stocks without a valid entry quote are not bought and stay in cash, so realized equity runs slightly below target. Timing: form at month-end, trade one month later, hold for one more month.'))
    picture(s, 'timeline', .6, 1.8, 12.1, 1.95)
    rect(s, .7, 4.0, 6.0, 1.9, PALE)
    text(s, .85, 4.06, 5.7, .32, L('100 万元如何分配', 'Allocating 1m CNY'), 13, TEAL, True)
    text(s, .85, 4.40, 5.7, .40, L(f'波动率 20% → 15%÷20% = 75%', f'Volatility 20% → 15%÷20% = 75%'), 12.5, INK)
    text(s, .85, 4.78, 5.7, .40, L('→ 75 万元股票 + 25 万元现金', '→ 750k stocks + 250k cash'), 12.5, INK)
    text(s, .85, 5.16, 5.7, .40, L('波动率 19% → 79 万元股票', 'Volatility 19% → 790k stocks'), 12.5, INK)
    text(s, .85, 5.52, 5.7, .34, L(f'全期平均目标 {N["uni_target"]}（A 的预算路径）', f'Average target {N["uni_target"]} (A’s path)'), 11.5, GRAY)
    table(s, [L('预算规则', 'Budget rule'), L('说明', 'Definition')],
          [[L('15% 风险预算', '15% budget'), L('目标 = min(1, 15% ÷ 事前波动率)，其余现金', 'Target = min(1, 15% ÷ ex-ante volatility), rest in cash')],
           [L('统一仓位路径', 'Unified path'), L('把 A 的逐月目标仓位固定，应用到 A、B、C', 'A’s monthly target applied to A, B and C')],
           [L('75% 恒定对照', 'Constant 75%'), L('所有股票池统一 75% 目标（预先指定）', 'One 75% target for every pool (pre-specified)')]],
          x=6.95, y=4.0, w=5.75, h=1.9, size=11, first=.28)
    takeaway(s, L('先决定买什么，再决定买多少；15% 是目标波动率，不是实现波动率', 'What to buy, then how much; 15% is a target, not realized volatility'))

    # 12 long-run returns
    s = base(kicker, L('长期收益与累计净值', 'Long-run returns and cumulative wealth'),
             L(f'先看收益有没有保住。这张图是 1 元钱的累计净值，对数刻度，扣掉了 10 个基点的成本。灰色是市场，24 年只涨到 {N["mkt_wealth"]} 倍，年化 {N["mkt_cagr"]}。深色实线是传统低波动，年化 {N["a_cagr"]}，期末 {N["a_wealth"]} 倍；中间三组稍高，年化 {N["b_cagr"]}。虚线是加了风险预算的版本：传统低波动加预算年化 {N["arb_cagr"]}，中间三组加预算 {N["brb_cagr"]}。也就是说，加了风险预算以后，年化收益少了大约 0.6 到 1.3 个百分点，但仍然远远高于市场。S 倾斜的金色线基本和传统低波动重合，没有带来额外的收益。',
               f'First, is the return preserved? The chart shows the wealth of one unit on a log scale, net of 10 basis points of costs. Grey is the market: over 24 years it grows to {N["mkt_wealth"]} times, {N["mkt_cagr"]} a year. The dark solid line is traditional low volatility at {N["a_cagr"]} a year, ending at {N["a_wealth"]} times; the middle three is slightly higher at {N["b_cagr"]}. The dashed lines add the risk budget: {N["arb_cagr"]} for traditional low volatility and {N["brb_cagr"]} for the middle three. So the budget costs roughly 0.6 to 1.3 percentage points of annual return, yet both remain far above the market. The gold S-tilt line overlaps traditional low volatility and adds no return.'))
    picture(s, 'nav', .6, 1.8, 8.5, 4.3)
    rect(s, 9.3, 1.95, 3.45, 4.0, PALE)
    text(s, 9.5, 2.05, 3.1, 3.85, L(f'净年化（2001–2024）\n\n市场  {N["mkt_cagr"]}\n传统低波动  {N["a_cagr"]}\n中间三组  {N["b_cagr"]}\n\n低波动 + 预算  {N["arb_cagr"]}\n中间三组 + 预算  {N["brb_cagr"]}',
                                    f'Net CAGR (2001–2024)\n\nMarket  {N["mkt_cagr"]}\nLow-vol  {N["a_cagr"]}\nMiddle three  {N["b_cagr"]}\n\nLow-vol + budget  {N["arb_cagr"]}\nMiddle three + budget  {N["brb_cagr"]}'), 16, INK)
    takeaway(s, L(f'最终策略保留传统低波动 {N["ret_ratio"]} 的正年化收益', f'The final strategy keeps {N["ret_ratio"]} of the traditional low-volatility return'))

    # 13 drawdown and tail protection
    s = base(kicker, L('最大回撤与极端损失保护', 'Maximum drawdown and protection against extreme losses'),
             L(f'更关键的是这张回撤图。市场最深跌过 {N["mkt_mdd"]}；传统低波动看起来稳健，但在 2008 年也跌了 {N["a_mdd"]} 左右，2015 年跌了约四成。低波动股票在系统性下跌里同样一起跌，这正是共同下跌风险，靠选股是躲不过去的。虚线的风险预算版本，最大回撤降到了 {N["arb_mdd"]} 和 {N["brb_mdd"]}。下面的图比的是日度指标：最差 5% 交易日的平均损失，传统低波动是 {N["a_es"]}，中间三组加预算改善到 {N["brb_es"]}；下行波动率从 {N["a_ds"]} 降到 {N["brb_ds"]}；Sortino 从 {N["a_so"]} 升到 {N["brb_so"]}。',
               f'More important is the drawdown chart. The market fell as much as {N["mkt_mdd"]}. Traditional low volatility looks robust, yet it lost about {N["a_mdd"]} in 2008 and around 40% in 2015. In a systemic decline, low-volatility stocks fall together as well. That is co-distress risk, and stock selection cannot dodge it. The dashed budget versions cut the maximum drawdown to {N["arb_mdd"]} and {N["brb_mdd"]}. The lower chart compares daily statistics. The average loss on the worst 5% of days is {N["a_es"]} for traditional low volatility and improves to {N["brb_es"]} for the middle three with budget; downside deviation falls from {N["a_ds"]} to {N["brb_ds"]}, and Sortino rises from {N["a_so"]} to {N["brb_so"]}.'))
    picture(s, 'drawdown', .55, 1.75, 8.0, 3.2)
    picture(s, 'tail_slide', 8.85, 1.72, 4.3, 4.05)
    takeaway(s, L(f'回撤 {N["a_mdd"]} → {N["brb_mdd"]}（改善 {N["mdd_gain"]} 个百分点）；ES95 改善 {N["es_gain"]}；Sortino {N["a_so"]} → {N["brb_so"]}',
                  f'Drawdown {N["a_mdd"]} → {N["brb_mdd"]} ({N["mdd_gain"]} points better); ES95 improved {N["es_gain"]}; Sortino {N["a_so"]} → {N["brb_so"]}'))

    # 14 performance table and robustness
    s = base(kicker, L('金融绩效总表与稳健性', 'Financial performance and robustness'),
             L('这张是整个项目最重要的一张表，所有指标都来自同一套日度净值。我们一行一行看。市场年化只有 4.2%，回撤负 70%。传统低波动满仓：年化 9.73%，回撤负 63.4%。中间三组满仓：收益更高，但回撤几乎没变。S 倾斜：收益略低，回撤也几乎没变，说明单纯调整权重并不能保护组合。传统低波动加预算：年化 8.45%，保留了基准的 87%，回撤降到负 48.9%。中间三组加预算：年化 9.12%，保留了 94%，回撤负 44.5%，ES 和下行波动都改善了四分之一以上，Sortino 和 Calmar 是全表最高的。右边是分时期和不同成本下的年化收益：后半段 2013 到 2024 年，两个预算策略的年化都在 11% 左右；成本从 0 提到 20 个基点，年化下降不到 1 个百分点。',
               'This is the project’s central table; every statistic comes from the same daily wealth paths. Let us go row by row. The market earns only 4.2% with a drawdown of minus 70%. Fully invested traditional low volatility earns 9.73% with a drawdown of minus 63.4%. The middle three earns more but with almost the same drawdown. The S tilt earns slightly less with almost the same drawdown, so reweighting alone does not protect the portfolio. Traditional low volatility with budget earns 8.45%, keeps 87% of the benchmark and cuts the drawdown to minus 48.9%. The middle three with budget earns 9.12%, keeps 94%, has a drawdown of minus 44.5%, improves ES and downside deviation by more than a quarter, and has the highest Sortino and Calmar. On the right are returns by sub-period and by cost: in 2013–2024 both budget strategies earn about 11%, and raising costs from 0 to 20 basis points lowers the annual return by less than one percentage point.'))
    header5 = ['策略' if zh else 'Strategy', *short_metrics]
    table(s, header5, [row[:1] + row[1:] for row in T['t5_main'][1]], x=.5, y=1.85, w=8.55, h=4.15, size=11,
          first=.19, widths=[.19, .085, .075, .075, .08, .085, .095, .095, .095, .075, .08], highlight=(5,))
    table(s, [L('策略', 'Strategy'), L('13–24 年化', '13–24 CAGR'), L('2025 年化', '2025 CAGR'), L('0bp', '0 bp'), L('20bp', '20 bp')],
          [[T['t6'][1][i][0], T['t6'][1][i][4], T['t6'][1][i][7], T['t7'][1][i][1], T['t7'][1][i][5]] for i in (1, 2, 4, 5)],
          x=9.3, y=2.05, w=3.55, h=2.7, size=11, first=.32, widths=[.30, .19, .18, .16, .17])
    text(s, 9.3, 4.85, 3.55, 1.15, L('右表：固定规则期与 2025 年净年化，以及 0 与 20 bp 成本下的全期年化。2013–2024 年：A+预算 11.27%（回撤 32.15%）、B+预算 10.95%（44.54%）、C0.50+预算 11.17%（28.63%）。',
                                     'Right: net CAGR in the fixed-rule period and 2025, and full-period CAGR at 0 and 20 bp. In 2013-2024, A + budget earns 11.27% with a 32.15% drawdown, B + budget 10.95% with 44.54%, and C0.50 + budget 11.17% with 28.63%.'), 12, GRAY)
    takeaway(s, L(f'中间三组 + 风险预算：净年化 {N["brb_cagr"]}，回撤 {N["brb_mdd"]}，Sharpe {N["brb_sh"]}，Sortino {N["brb_so"]}，Calmar {N["brb_ca"]}',
                  f'Middle three + risk budget: net CAGR {N["brb_cagr"]}, drawdown {N["brb_mdd"]}, Sharpe {N["brb_sh"]}, Sortino {N["brb_so"]}, Calmar {N["brb_ca"]}'))

    # 15 unified position
    s = base(kicker, L('统一仓位实验：把仓位路径固定后，S 还剩多少价值？', 'Unified position: what is left of S once the position is fixed?'),
             L(f'前面的 A + 预算与 B + 预算仓位并不相同（{N["arb_eq"]} 对 {N["brb_eq"]}），差异不能只归给选股。这个实验把 A 的逐月 15% 预算仓位固定成共同路径，再分别投资四个股票池，目标仓位、时点、费用完全相同；另设统一 75% 恒定对照。左图是四条净值：B 在相同仓位下年化 {N["bu_cagr"]}，A 是 {N["au_cagr"]}，财富从 {N["au_wealth"]} 升到 {N["bu_wealth"]}，比值 {N["uni_wealth_ratio"]}。但 B 的 ES95 是 {N["bu_es"]}，比 A 的 {N["au_es"]} 更差，下行波动也更差。C 倾斜相反：收益略降，ES 改善到 {N["c50u_es"]}。右图两根柱子分别是回撤和 ES。结论是：S 在选股上能提高收益，但不是免费的，它同时放大了尾部风险；真正压低回撤的仍是仓位。恒定 75% 的对照比动态预算略差，说明动态减仓有一点价值。',
               f'A + budget and B + budget do not hold the same position ({N["arb_eq"]} versus {N["brb_eq"]}), so their gap is not pure selection. This experiment fixes A’s monthly 15% budget as a common path and invests it in four stock pools with identical target equity, timing and costs, plus a constant 75% control. On the left, B earns {N["bu_cagr"]} at the same position against {N["au_cagr"]} for A, lifting wealth from {N["au_wealth"]} to {N["bu_wealth"]}, a ratio of {N["uni_wealth_ratio"]}. But B’s ES95 is {N["bu_es"]}, worse than A’s {N["au_es"]}, and its downside is worse too. The C tilt goes the other way: slightly lower return, ES improved to {N["c50u_es"]}. The right bars show drawdown and ES. S adds return through selection but not for free: it also enlarges tail risk, and the position still drives drawdowns. The constant 75% control is slightly worse than the dynamic budget, so de-risking adds a little value.'))
    picture(s, 'unified', .5, 1.78, 8.7, 3.7)
    rows15 = []
    for label15, tag in [('A', 'a'), ('B', 'b'), ('C0.25', 'c25'), ('C0.50', 'c50')]:
        rows15.append([label15, N[f'{tag}u_cagr'][:-1], N[f'{tag}u_mdd'][:-1], N[f'{tag}u_es'][:-1], N[f'{tag}u_so']])
    picture(s, 'unified_ci', 9.15, 1.95, 3.75, 2.75)
    text(s, 9.32, 4.5, 3.4, .35, L(f'目标仓位均值 {N["uni_target"]}', f'Target equity {N["uni_target"]}'), 11, GRAY)
    text(s, 9.32, 4.85, 3.4, .35, L(f'实际仓位均值 {N["uni_realized"]}', f'Realized equity {N["uni_realized"]}'), 11, GRAY)
    takeaway(s, L(f'同仓位下 B 年化 {N["bu_cagr"]} 但 ES 损失更差；C 倾斜 ES 损失减少 {N["c50_boot_es_gain"]}',
                  f'Same position: B earns {N["bu_cagr"]} but with a larger ES loss; the C tilt cuts the ES loss by {N["c50_boot_es_gain"]}'))

    # 16 PairMask (one page)
    s = base(kicker, L('PairMask：预测未来联合承压的拓展（不参与长期策略）', 'PairMask: forecasting joint stress (not part of the long-run strategy)'),
             L(f'历史 S 只能统计过去一年已经发生的共同坏日，相当于看后视镜。PairMask 是小组早期训练的模型，预测未来一小时内八个行业哪些会同时进入高波动，共 2⁸ = 256 种状态。边际概率回答单个行业承压的可能性；CB 在已知承压行业数的前提下按各行业倾向分配；PairMask 再考虑行业对的交互。注意它预测的是“共同高波动”，不是共同亏损；Z² 是承压资金比例的平方，不是财富损失。右图是 23 个共同持有月的真实配置：PairMask 把 Z² 从 {N["z_base"]} 降到 {N["z_pm"]}（−{N["z_gain"]}），但净年化 {N["law_pm_cagr"]} 低于历史法 {N["law_hist_cagr"]}。预测误差从历史法的 {N["brier_hist"]} 降到 {N["brier_pm"]}，与 CB 的 {N["brier_cb"]} 几乎相同，说明额外信息主要来自边际与承压行业数。PairMask 没有参与第六章任何策略，长期回撤改善不能归功于它。',
               f'Historical S only counts bad days that already happened, like driving by the rear-view mirror. PairMask, trained earlier by the group, predicts which of eight sectors enter a high-volatility state together within the next hour, with 2⁸ = 256 states. Marginals give the chance a single sector is stressed; CB allocates given the stressed count; PairMask adds pair interactions. It forecasts common high volatility, not common losses, and Z² is the squared share of stressed capital, not a wealth loss. The chart shows the 23 shared holding months: PairMask lowers Z² from {N["z_base"]} to {N["z_pm"]} (−{N["z_gain"]}), but net CAGR of {N["law_pm_cagr"]} trails the historical law’s {N["law_hist_cagr"]}. Forecast error falls from {N["brier_hist"]} to {N["brier_pm"]}, almost the same as CB’s {N["brier_cb"]}, so the extra information comes mainly from marginals and the stressed count. PairMask takes no part in any Chapter 6 strategy, so the long-run drawdown improvement cannot be credited to it.'))
    picture(s, 'pm_alloc', .55, 1.85, 7.3, 3.5)
    rect(s, 8.0, 1.9, 4.75, 3.4, PALE)
    text(s, 8.18, 1.98, 4.4, .4, L('三个层次的联合风险信息', 'Three layers of joint information'), 13, TEAL, True)
    text(s, 8.18, 2.45, 4.4, .34, L('① 边际：单个行业承压概率', '① Marginals: one sector'), 11.5, INK)
    text(s, 8.18, 2.82, 4.4, .34, L('② CB：已知行业数，按边际分配', '② CB: given the count, marginals'), 11.5, INK)
    text(s, 8.18, 3.19, 4.4, .34, L('③ PairMask：再刻画行业对交互', '③ PairMask: pair interactions'), 11.5, INK)
    text(s, 8.18, 3.56, 4.4, .34, L('八个行业 → 256 种状态', 'Eight sectors → 256 states'), 11.5, INK)
    text(s, 8.18, 4.0, 4.4, .34, L(f'Brier：历史 {N["brier_hist"]} → PM {N["brier_pm"]}', f'Brier: history {N["brier_hist"]} → PM {N["brier_pm"]}'), 11.5, INK)
    text(s, 8.18, 4.34, 4.4, .34, L(f'CB {N["brier_cb"]}，独立边际 {N["brier_ind"]}', f'CB {N["brier_cb"]}, independent {N["brier_ind"]}'), 11.5, INK)
    takeaway(s, L(f'承压集中度降 {N["z_gain"]}，但 23 个月年化 {N["law_pm_cagr"]} 低于历史法；不参与长期策略',
                  f'Concentration down {N["z_gain"]}, but 23-month CAGR {N["law_pm_cagr"]} trails history; not used in the long-run strategy'))

    # 17 conclusions
    s = base(kicker, L('最终研究结论', 'Conclusions'),
             L('最后总结四点。第一，共同下跌风险是有价格补偿的：S 从低到高，五组收益单调上升；但显著性有限，而且算不算异常收益，取决于用哪个规模因子。第二，用 S 来管理风险，能提高收益，但很难单独降低回撤：在同样的风险预算下，中间三组比传统低波动年化高 0.67 个百分点。第三，真正把回撤从负 63% 压到负 45% 的，主要是 15% 的风险预算，也就是少拿股票、多拿现金。回撤改善主要来自仓位下降，但两种顺序分解给出的贡献不同，不能当作固定比例。最终策略是中间三组加风险预算：保留 94% 的收益，回撤减少 19 个百分点。第四，PairMask 能降低行业承压资金的集中度，但还没有带来稳定的收益改善。这个研究也有局限：我们的样本期都参与过早期的分析，所以分期检验不是完全独立的确认性检验。谢谢大家。',
               'Four conclusions. First, co-distress risk is compensated: returns rise monotonically from the lowest to the highest S group, although significance is limited and whether the spread is “abnormal” depends on which size factor we use. Second, managing risk with S raises returns but hardly reduces drawdowns on its own: under the same risk budget, the middle three earns 0.67 percentage points more a year than traditional low volatility. Third, what really cuts the drawdown from minus 63% to minus 45% is mainly the 15% risk budget, in other words holding fewer stocks and more cash. Most of the drawdown improvement comes from the lower equity share, although the two orders split it differently and it is not a fixed share. The final strategy is the middle three plus the risk budget: it keeps 94% of the return and reduces the drawdown by 19 percentage points. Fourth, PairMask lowers the concentration of capital in jointly stressed sectors but has not yet produced a stable improvement in returns. The study has limits: all sample periods had been analyzed earlier, so the sub-period checks are not fully independent confirmation. Thank you.'))
    cards = [
        (L('① 定价', '① Pricing'), L(f'Q1 {N["q1"]} → Q5 {N["q5"]}；H−L {N["hl"]}（t = {N["hl_t"]}）；FF3 α {N["hl_ff3"]}，CH-3 α {N["hl_ch3"]}',
                                 f'Q1 {N["q1"]} → Q5 {N["q5"]}; H−L {N["hl"]} (t = {N["hl_t"]}); FF3 α {N["hl_ff3"]}, CH-3 α {N["hl_ch3"]}')),
        (L('② 选股', '② Selection'), L(f'统一仓位下 B 年化高约 0.8 个百分点，但 ES 损失更差；C 倾斜 ES 损失减少 {N["c50_boot_es_gain"]}',
                                    f'At the same position B earns about 0.8 pp more but with a larger ES loss; the C tilt cuts it by {N["c50_boot_es_gain"]}')),
        (L('③ 仓位', '③ Position'), L(f'最终候选：年化 {N["brb_cagr"]}（保留 {N["ret_ratio"]}），回撤 {N["brb_mdd"]}（改善 {N["mdd_gain"]} 个百分点），ES 改善 {N["es_gain"]}；累计财富 {N["wealth_final"]} 对 {N["wealth_a"]}（{N["wealth_ratio"]}）',
                                   f'Final candidate: CAGR {N["brb_cagr"]} (keeps {N["ret_ratio"]}), drawdown {N["brb_mdd"]} ({N["mdd_gain"]} pp better), ES improved {N["es_gain"]}; wealth {N["wealth_final"]} versus {N["wealth_a"]} ({N["wealth_ratio"]})')),
        (L('④ PairMask', '④ PairMask'), L(f'承压集中度降 {N["z_gain"]}，收益未稳定改善；高频被成本抵消', f'Concentration down {N["z_gain"]}, no stable return gain; high frequency absorbed by costs'))]
    for i, (head, body) in enumerate(cards):
        x, y = .68 + (i % 2) * 6.08, 1.85 + (i // 2) * 2.12
        rect(s, x, y, 5.85, 1.92, PALE if i != 2 else 'FBEFE0')
        text(s, x + .2, y + .12, 5.5, .42, head, 18, TEAL, True)
        text(s, x + .2, y + .58, 5.5, 1.25, body, 16, INK)
    takeaway(s, L('共同下跌风险有补偿，但抵御系统性下跌要靠仓位管理', 'Co-distress risk is compensated, but withstanding systemic declines depends on position sizing'))

    # ---- backup slides ---------------------------------------------------------------------
    def backup(title, note):
        return base(L('备用页', 'BACKUP'), title, note, backup=True)

    s = backup(L('双重排序：控制自身波动率后的 S 分组（CD1–CD5）', 'Double sort: S groups after controlling own volatility (CD1–CD5)'),
               L(f'如果担心高 S 只是高波动的另一种说法，可以看这张 5×5 的表。先按自身波动率把股票分成五层，再在每一层里面按 S 分五组。每一行从左到右，平均月收益基本上是上升的，CD5 减 CD1 在五个波动层里都是正的，数值在 {N["cd_low"]} 到 {N["cd_high"]} 之间，不过只有第 {N["cd_sig_bands"]} 层在 10% 水平显著。把五层汇总以后，CD 价差是每月 {N["cd_hl_raw"]}，t 值 {N["cd_hl_raw_t"]}；规模载荷是 {N["cd_size_load"]}。所以 S 的信息不等于自身波动率，但和规模有很大的关系。',
                 f'If high S were just another name for high volatility, this 5×5 table would show it. Stocks are first split into five own-volatility bands and then into five S groups inside each band. Along every row the mean return mostly rises from left to right, and CD5 minus CD1 is positive in all five bands, between {N["cd_low"]} and {N["cd_high"]}, though only bands {N["cd_sig_bands"]} are significant at 10%. Pooled over the bands, the CD spread is {N["cd_hl_raw"]} a month with a t-statistic of {N["cd_hl_raw_t"]} and a size loading of {N["cd_size_load"]}. So S is not the same as own volatility, but it is strongly related to size.'))
    picture(s, 'grid', .6, 1.85, 6.3, 4.15)
    table(s, *T['t4'], x=6.95, y=2.05, w=5.85, h=3.55, size=11.5, first=.16,
          widths=[.16, .13, .10, .13, .10, .13, .10, .15, .10], highlight=(5,))

    s = backup(L('等权稳健性检验', 'Equal-weighted robustness'),
               L(f'主结果用市值加权，因为大公司的价格更可靠。但小盘股数量更多，等权排序可以告诉我们结论是不是只由少数大盘股决定。左边是等权的原始收益：Q1 到 Q5 分别是 {N["ew_q1"]} 到 {N["ew_q5"]}，价差扩大到每月 {N["ew_hl_raw"]}，t 值 {N["ew_hl_raw_t"]}。右边是等权的异常收益：FF3 的 α 是 {N["ew_hl_ff3"]}，t 值 {N["ew_hl_ff3_t"]}；CH-3 的 α 是 {N["ew_hl_ch3"]}，t 值 {N["ew_hl_ch3_t"]}，都比市值加权更显著。所以结论的方向在两种加权方式下是一致的。',
                 f'The main test is value weighted because prices of large firms are more reliable. But small firms are more numerous, and an equal-weighted sort tells us whether the conclusion rests only on a few large caps. On the left, equal-weighted raw returns run from {N["ew_q1"]} to {N["ew_q5"]}, and the spread widens to {N["ew_hl_raw"]} a month with a t-statistic of {N["ew_hl_raw_t"]}. On the right, the equal-weighted FF3 alpha is {N["ew_hl_ff3"]} with a t-statistic of {N["ew_hl_ff3_t"]} and the CH-3 alpha {N["ew_hl_ch3"]} with {N["ew_hl_ch3_t"]}, both stronger than value weighting. The direction is the same under both schemes.'))
    table(s, *T['t2b'], x=.65, y=2.1, w=5.85, h=3.3, size=14, first=.25, highlight=(5,))
    table(s, *T['t3b'], x=6.85, y=2.1, w=5.85, h=3.3, size=14, first=.18, highlight=(5,))

    s = backup(L('共享压力窗口与归因', 'Shared stress windows and attribution'),
               L(f'压力时期用的是所有策略共享的市场定义：全部 A 股市值加权组合滚动一年亏损最深的四段窗口。满仓低波动在 2007 到 2008 年那一段跌了 {N["win_a"][2]}，只比市场好一点；风险预算把这段损失压到 {N["win_brb"][2]}。右边回答“风险改善从哪里来”：先降低仓位再调整持仓，{N["mdd_gain"]} 个百分点的回撤改善可以按两种顺序拆：先减仓为 {N["pos_first_a"]} + {N["pos_first_b"]} 个百分点，先选股为 {N["sel_first_a"]} + {N["sel_first_b"]} 个百分点，交互效应 {N["interaction"]}。两种顺序都是描述性分解，不是因果归因。',
                 f'Stress periods use one market definition shared by all strategies: the four deepest one-year windows of the capitalization-weighted all-A-share portfolio. Fully invested low volatility loses {N["win_a"][2]} in the 2007 to 2008 window, only a little better than the market; the budget cuts that loss to {N["win_brb"][2]}. The right-hand panel answers where the improvement comes fromTaking position first, the {N["mdd_gain"]}-point drawdown reduction splits into {N["pos_first_a"]} + {N["pos_first_b"]} points; taking selection first, into {N["sel_first_a"]} + {N["sel_first_b"]}, with an interaction of {N["interaction"]}. Both are descriptive decompositions, not causal attribution.'))
    picture(s, 'stress_windows', .55, 1.85, 7.3, 3.2)
    rect(s, 8.0, 1.9, 4.8, 3.1, PALE)
    text(s, 8.2, 2.0, 4.4, 1.0, L(f'回撤改善 {N["mdd_gain"]} 个百分点的两种顺序', f'Two orders for the {N["mdd_gain"]}-point gain'), 13, TEAL, True)
    text(s, 8.2, 2.5, 4.4, 1.2, L(f'先减仓：{N["pos_first_a"]} + {N["pos_first_b"]} 个百分点', f'Position first: {N["pos_first_a"]} + {N["pos_first_b"]} points'), 12, INK)
    text(s, 8.2, 3.15, 4.4, 1.2, L(f'先选股：{N["sel_first_a"]} + {N["sel_first_b"]} 个百分点', f'Selection first: {N["sel_first_a"]} + {N["sel_first_b"]} points'), 12, INK)
    text(s, 8.2, 3.8, 4.4, .8, L(f'交互效应 {N["interaction"]}；描述性分解，非因果', f'Interaction {N["interaction"]}; descriptive, not causal'), 11.5, GRAY)
    table(s, *T['t8'], x=.6, y=5.1, w=12.1, h=1.0, size=10, first=.2)

    s = backup(L('参考目标判定', 'Reference-target checks'),
               L(f'这张表对照事先给出的三项参考目标：保留 90% 以上的正年化收益，最大回撤至少减少 3 个百分点，ES 或下行波动率至少改善 5%。只有中间三组加风险预算，以及它的恒定仓位版本，三项全部达标。传统低波动加风险预算把回撤和尾部风险降得更多，但只保留了 {N["ret_ratio_arb"]} 的收益。S 倾斜的两个版本收益更低，也没有达标。',
                 f'This table checks the three pre-stated reference targets: keep at least 90% of the positive annual return, cut the maximum drawdown by at least 3 percentage points, and improve ES or downside deviation by at least 5%. Only the middle three with risk budget, and its constant-share version, meet all three. Traditional low volatility with budget cuts drawdown and tail risk further but keeps only {N["ret_ratio_arb"]} of the return. The two S-tilt versions earn less and also miss the targets.'))
    table(s, *T['t9'], x=.9, y=1.95, w=11.55, h=4.05, size=13, first=.3, highlight=(1, 7))

    s = backup(L('真实数据快照（15 行）', 'Actual data snapshot (15 rows)'),
               L(f'这是报告要求附上的真实数据：2024 年 11 月末形成、12 月持有的 15 行记录。每一行有股票代码、名称、排序变量 S、日波动率、全市场 S 分组 Q、波动率分组 V、总市值和下个月的收益。S 的范围大约是 {N["snap_s_min"]} 到 {N["snap_s_max"]}，分组是按 S 等数量切分的。',
                 f'These are the real records required by the course: fifteen rows formed at the end of November 2024 and held in December. Each row has the ticker, name, sorting variable S, daily volatility, whole-market S group, volatility band, market capitalization and the next-month return. S ranges from about {N["snap_s_min"]} to {N["snap_s_max"]}, and the groups are equal-sized cuts of S.'))
    table(s, *snapshot_table(results, lang), x=.7, y=1.9, w=11.95, h=4.1, size=12.5, first=.14, widths=[.12, .15, .1, .09, .11, .07, .07, .17, .12])

    s = backup(L('PairMask 行业配置：满仓、告警减仓与恒定仓位', 'PairMask sector allocation: full, alert and constant equity'),
               L(f'A 是按行业历史波动率的倒数配置，B 用边际压力调权，C 是条件伯努利，D 是 PairMask。满仓的时候，D 的年化和回撤与 C 几乎一样。用“至少四个行业承压”的概率来动态减仓，D 的波动从 {N["pm_d_vol"]} 降到 {N["pm_alert_vol"]}；但把仓位固定在同样的平均水平，波动和回撤反而更低。所以风险下降来自多拿现金，而不是 PairMask 的择时，而且告警概率 CB 和 PairMask 是共用的。',
                 f'A weights sectors by inverse historical volatility, B tilts by marginal stress, C is conditional Bernoulli and D is PairMask. Fully invested, D matches C in return and drawdown. Cutting equity by the probability that at least four sectors are stressed lowers the volatility of D from {N["pm_d_vol"]} to {N["pm_alert_vol"]}; yet fixing equity at the same average level gives even lower volatility and drawdown. The risk reduction comes from holding more cash, not from PairMask timing, and the alert probability is shared by CB and PairMask.'))
    table(s, *T['t10'], x=.7, y=2.0, w=11.95, h=2.9, size=14, first=.26, highlight=(3,))

    s = backup(L('备用：高频调仓的频率与成本', 'Backup: rebalancing frequency and costs'),
               L(f'32 只股票、2024–2025 年、五分钟连续账本，含 T+1、隔夜和制度费率。每月调仓一次净年化 {N["f0_real"]}，每日一次 {N["f1_real"]}，每日四次仅 {N["f2_real"]}；每日四次日均成交 {N["f2_turn"]}。更频繁的调仓没有带来足够高的净收益与夏普，因此最终选择低频风险管理路线。此页仅作研究依据，不参与主讲结论。',
                 f'Thirty-two stocks, 2024–2025, a continuous five-minute ledger with T+1, overnight returns and institutional fees. Monthly rebalancing earns {N["f0_real"]}, daily {N["f1_real"]}, four times a day only {N["f2_real"]}, with {N["f2_turn"]} daily turnover. Faster trading did not deliver a high enough net return or Sharpe ratio, which is why the low-frequency route was chosen. This page is supporting evidence only.'))
    table(s, *T['t12'], x=.9, y=2.1, w=11.5, h=1.4, size=13, first=.26, highlight=(2,))
    text(s, .95, 4.2, 11.4, .8, L('结论：预测期限对齐并没有抵消换手成本；高频结果不足以支撑独立策略。', 'Conclusion: aligning forecast horizons did not offset turnover costs; the intraday results do not support a standalone strategy.'), 14, INK)

    deck.save(out / f'{name}.pptx')
    head = L('# 逐页演讲稿：' + TITLE[0], '# Speaker notes: ' + TITLE[1])
    body = []
    for i, (title, note, backup) in enumerate(scripts, 1):
        body.append(f'## {"备用 " + str(i) if backup else i}. {title}\n\n{note}')
    (out / (L('逐页演讲稿.md', 'Speaker_Notes.md'))).write_text(head + '\n\n' + '\n\n'.join(body) + '\n', encoding='utf8')
    return out / f'{name}.pptx'


if __name__ == '__main__':
    from final_data import Results
    results = Results()
    for language in ('zh', 'en'):
        print(build(results, language))
