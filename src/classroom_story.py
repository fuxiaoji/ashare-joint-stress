"""Classroom argument and speaking notes. All estimates come from public result files."""
from classroom import read
from content import prose, evidence

def story(lang,T):
    zh=lang=='zh'
    L=lambda z,e:z if zh else e
    narrative=evidence(lang)
    topics=[]
    def add(zt,et,zs,es,zl,el):
        topics.append((L(zt,et),L(zs,es),L(zl,el)))
    raw,alpha=T['raw'][1][-1],T['alpha'][1][-1]
    perf,cost=T['perf'][1],T['cost'][1]
    mid,band=perf[3],perf[0]
    m=T['models'][1]; robust=T['robust'][1]
    paired=read('ai_paired').query("panel=='composite' and budget=='full'").iloc[0]
    d=paired.D_minus_C*10000
    low,high=paired.lo*10000,paired.hi*10000
    add('共同下跌风险与低波动投资策略','Co-distress risk and low-volatility investing',
        f'我们研究沪深 A 股中两只自身波动相近的股票。如果一只总在其他股票也下跌时亏钱，投资者会要求多少补偿？先看全市场定价，再看真实资金多头组合，最后把同一问题带到行业预测。全市场高减低月均 {raw[1]}%，低波动中间三组与完整低波动层的净年化分别为 {mid[2]}% 和 {band[2]}%。',
        f'Consider two A shares with similar volatility. If one loses money exactly when the rest of a portfolio does, what compensation does its owner receive? We ask this of stocks first, then portfolios and finally sectors. The pricing spread averaged {raw[1]}% per month. In the funded comparison, the middle groups compounded at {mid[2]}% against {band[2]}% for the whole low-volatility band.',
        '在波动率相近的股票中，同跌时点能否解释收益、改善分散化？','Among similarly volatile stocks, does the timing of losses affect returns and diversification?')
    add('两只同样平稳的股票，谁能分担损失？','Which holding still diversifies a loss?',
        '想象两家公司，全年波动率一样。一家在我们的其余持仓上涨时也可能亏损，另一家几乎只在整个账户都缩水时亏损。后一种损失出现在资金最紧的时候。风险厌恶者可能要求补偿，也可能愿意少赚一点来换取前一种持仓。比较时要先排除小盘股或价值股风格。',
        'Imagine two firms with identical volatility. One can lose on a good day for our other holdings. The other tends to lose when our whole account shrinks. A loss then costs more in marginal utility. Investors may demand compensation, but a portfolio manager may still prefer some downside insurance. Size and value exposures offer competing explanations.',
        '同样的单股波动率可以对应不同的组合风险。','Identical stand-alone volatility can produce different portfolio risk.')
    cov=T['coverage'][1]
    add('股票样本覆盖多大？','How broad is the stock universe?',
        f'我们从本地沪深历史行情逐月重建可排序名单。全期有 {cov[0][2]} 个不同代码，真正进入中间三组持仓的有 {cov[1][2]} 个，典型月份持有 {cov[1][5]} 只。行业预测使用另行冻结的两套十六只股票面板。两种样本回答的问题和覆盖期都不同。',
        f'We reconstruct the eligible universe each month from Shanghai and Shenzhen quotes. Across the pricing sample there are {cov[0][2]} distinct tickers. Of these, {cov[1][2]} enter the middle strategy at some point, with {cov[1][5]} in a typical month. The industry forecast uses two separate fixed panels of sixteen stocks.',
        '定价有 288 个持有月；延迟入场的长期多头策略有 287 个月。','Pricing covers 288 holding months. Delayed execution leaves 287 funded months.')
    add('在目标股票的坏日，数一数同伴','Count the peers on the target stock’s bad days',
        '每只股票有自己的坏日门槛。回看 252 个交易日，要求至少 200 个有效日收益且最后一日可观察。图里只为演示列出五天。目标股第一天有四个有效同伴，其中两个也遇到坏日。第四天只剩三个同伴有效，其中一个遇到坏日。给这两天相同权重，得到 41.7%。',
        'Each stock has its own bad-day threshold. We look back 252 trading days and require 200 valid returns plus a valid last day. In the five-day illustration, two of four peers share the first loss. One of three shares the second. We weight the two target bad days equally, giving 41.7%.',
        '用当日有效同伴作分母，目标股本身从分子和分母中剔除。','The denominator counts observed peers that day and excludes the target stock.')
    add('两套组合共享一个排序变量','One signal, two portfolio designs',
        '先按自身波动率分五层，再在每一层按共同下跌暴露分五组。定价检验让五层各占五分之一，层内市值加权，得到 CD1 至 CD5。投资检验只取最低波动层，再将 LV-CD2 至 LV-CD4 合并，按形成市值平方根分配。两套组合的持有月和权重定义都要跟着研究问题走。',
        'We sort first by volatility and then by co-distress within each band. For pricing, each band receives one fifth of capital, with value weights inside cells. This gives CD1 through CD5. For investing, we keep only the calmest band and pool LV-CD2 through LV-CD4, with square-root capitalization weights.',
        'CD1–CD5 跨五层定价；LV-CD1–LV-CD5 只在最低波动层内分组。','CD1–CD5 span all bands. LV-CD1–LV-CD5 lie within the calmest band.')
    add('典型股票的坏日有多少同伴？','How many peers fall on a typical bad day?',narrative['median'],narrative['median'],L('S 中位数为 '+T['stats'][1][0][5]+'%；坏日的分散化价值在个股间差异很大。','Median S is '+T['stats'][1][0][5]+'%. The insurance a stock offers on bad days varies considerably.'),L('S 中位数为 '+T['stats'][1][0][5]+'%；坏日的分散化价值在个股间差异很大。','Median S is '+T['stats'][1][0][5]+'%. The insurance a stock offers on bad days varies considerably.'))
    add('五个波动层的端点价差均为正','The endpoint spread is positive in all five bands',
        f'把各层等权合并后，CD1 与 CD5 平均月收益是 {T["raw"][1][0][1]}% 和 {T["raw"][1][4][1]}%。价差的六阶 HAC t 值为 {raw[2]}。分层热力图中，每一行的最后一格都高于第一格，但中间各格会上下波动。',
        f'Across volatility bands, CD1 and CD5 average {T["raw"][1][0][1]}% and {T["raw"][1][4][1]}% per month. The spread has a six-lag HAC t-statistic of {raw[2]}. Every heat-map row ends higher than it starts, although the cells in between can move either way.',
        '价差的方向支持风险补偿，估计精度有限。','The spread points toward risk compensation, with limited precision.')
    add('规模暴露解释了多少价差？','How much of the spread loads on size?',narrative['attribution'],narrative['attribution'],
        f'高减低月 α：自建 FF3 {alpha[3]}%（t={alpha[4]}），CH-3 {alpha[5]}%（t={alpha[6]}）。',f'Monthly spread alpha is {alpha[3]}% under local FF3 (t={alpha[4]}) and {alpha[5]}% under CH-3 (t={alpha[6]}).')
    add('在最低波动层中，持有哪些股票？','Which calm stocks do we hold?',prose['tradeoff'][lang]+' 这个取舍是在比较历史组合后提出的。月末冻结名单，再等一个月成交，以整层作为直接对照。',prose['tradeoff'][lang]+' We proposed this compromise after examining historical portfolios. We freeze the list, wait a month to trade, and compare it with the whole band.',
        '中间三组是对坏日保险与收益补偿的探索性取舍。','The middle-three rule explores the trade-off between insurance and compensation.')
    add('扣费后，收益和回撤如何变化？','What remains after trading costs?',
        f'以一元起步，中间三组和完整低波动层分别达到 {cost[3][3]} 和 {cost[0][3]} 元。中间三组最大回撤 {mid[5]}%，压力月平均损失也比整层重。净值优势伴随着风险，不能把更高终值读成每次下跌都能避开。',
        f'One unit grows to {cost[3][3]} in the middle three and {cost[0][3]} in the full band. The strategy has a maximum drawdown of {mid[5]}% and loses more than the band in stress months. Higher final wealth coexists with substantial downside risk.',
        f'中间三组净年化 {mid[2]}%，整层 {band[2]}%；两者均按每元成交额扣 10 bp。',f'Net CAGR is {mid[2]}% versus {band[2]}%, both at 10 bp per unit traded.')
    add('低波动风格解释了一部分收益','Low-volatility exposure accounts for part of the return',
        f'加入低减高波动收益 LVOL，月截距从 {m[1][1]}% 降到 {m[2][1]}%，t 值降到 {m[2][2]}。后半段中间三组和整层年化分别为 {robust[1][1]}% 和 {robust[1][2]}%。因此整段历史适合用来理解策略，也提醒我们中间三组规则是探索性的。',
        f'Adding the low-minus-high volatility return reduces monthly alpha from {m[1][1]}% to {m[2][1]}%, with t={m[2][2]}. In 2013–24, the strategy and band compounded at {robust[1][1]}% and {robust[1][2]}%. The historical comparison helps interpret the rule but was already seen during its design.',
        '先问策略赚了什么风格收益，再问相对同风格基准还剩多少。','Measure style exposure first, then examine the return relative to the matched band.')
    add('哪些行业会在同一小时承压？','Which sectors may be stressed in the same hour?',' '.join(prose['sectors'][lang]),' '.join(prose['sectors'][lang]),
        '边际概率描述单个行业，联合概率决定哪些持仓可能同时失去分散作用。','Marginals describe individual sectors. Joint probabilities identify which holdings may lose diversification together.')
    add('行业配置中的联合信息值多少钱？','Does the joint forecast improve sector allocation?',
        f'四组都从历史低波动行业配置出发。B 用单行业概率调整，C 用条件伯努利联合预测，D 用 PairMask 联合预测。两套面板各占一半。满仓时 D 对 C 的月均净收益差是 {d:.2f} bp，95% 区间 [{low:.2f}, {high:.2f}] bp。两个面板共享 23 个市场月份。',
        f'All four methods start with inverse sector volatility. B tilts on marginal stress, C on conditional Bernoulli co-stress and D on PairMask co-stress. Each panel receives half the capital. At full equity, D minus C earns {d:.2f} bp per month, with a 95% interval of [{low:.2f}, {high:.2f}] bp. The panels share 23 calendar months.',
        'D 的风险略低，净收益也略低。这个样本未识别出联合模型的增量收益。','D has slightly lower risk and return. The sample does not identify incremental investment gains.')
    add('共同下跌有补偿，买入还要看价格','Compensation and portfolio choice answer different questions',
        '第一，五层端点收益差同向，风险补偿的判断却依赖定价基准。第二，中间三组的全期净收益较高，风格调整和分期使证据变弱。第三，联合行业预测让我们看到风险可能集中在哪里，经济增益仍需要更多独立市场月份来检验。长期个股收益来自历史信号和投资规则。',
        'First, the endpoint spreads agree in sign, but the pricing conclusion depends on the benchmark. Second, the middle groups do better over the full funded history, with weaker evidence after style and period controls. Third, sector forecasts locate shared stress; their incremental investment value needs more independent market months. Historical stock signals drive the long portfolio.',
        'H1 有方向性支持，H2 获得有限支持，H3 的投资增量尚未得到证实。','Directional support for H1, conditional support for H2 and unconfirmed investment value for H3.')
    return topics
