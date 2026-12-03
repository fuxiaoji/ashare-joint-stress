"""Economic interpretation shared between the report and speaker notes."""
prose = {'lit': {'zh': ['文献综述与竞争性假说',
                '分散化何时失灵',
                'Markowitz（1952）说明，组合方差取决于持仓之间的协方差。Longin 与 '
                'Solnik（2001）在国际股指中发现，下尾和上尾的极端相关性并不对称。这提出了比“波动大不大”更具体的问题：损失是否恰好出现在其他持仓也难以提供保险的日子？本研究把这一问题落实到一只股票与众多同伴的关系。',
                '谁的左尾决定观察窗口',
                'Ang、Chen 与 Xing（2006）研究股票在市场下行时的协动及其收益补偿。Bali、Cakici 与 '
                'Whitelaw（2014）转而以个股自身的左尾作为观察窗口。Chabi-Yo、Ruenzi 与 Weigert（2018）用 copula 刻画股票与市场的下尾依赖。Kelly 与 '
                'Jiang（2014）从股票横截面估计共同尾部风险。我们的指标接近第二种观察方式：先找个股的坏日子，再数有多少同伴也落在坏日子。有限样本中的条件频率直接对应一个投资组合问题。',
                '为什么还要控制波动率、规模和价值',
                'Frazzini 与 Pedersen（2014）从融资约束解释低 β 策略，Blitz、Hanauer 与 van Vliet（2021）直接记录中国 A '
                '股低波动效应。我们先按自身波动分层，再在层内比较联合暴露。Fama 与 French（1993）以及 Liu、Stambaugh 与 '
                'Yuan（2019）给出两套不同的风险调整基准。若 H−L 随规模载荷消失，应优先考虑风格暴露这一解释。',
                '个股与行业检验有同一个出发点：在自己承压的时候，还有多少持仓可能一起承压？在个股上，我们从交易日计算这个比例。在行业上，PairMask '
                '给出未来一小时的状态概率，可以计算哪些行业最难互相分散风险。'],
         'en': ['Literature and competing explanations',
                'When diversification weakens',
                'Markowitz (1952) makes covariance central to portfolio choice. Longin and Solnik (2001) '
                'find asymmetric extreme dependence in international equity indices. For a holder of many '
                'stocks, the economically relevant question is whether a loss arrives when other holdings '
                'also offer little insurance. We ask that question for one stock relative to a broad peer '
                'universe.',
                'Whose left tail defines a bad day?',
                'Ang, Chen and Xing (2006) study compensation for covariance in declining markets. Bali, '
                'Cakici and Whitelaw (2014) condition instead on the individual stock’s left tail. Chabi-Yo, '
                'Ruenzi and Weigert (2018) estimate stock–market lower-tail dependence with copulas. Kelly '
                'and Jiang (2014) use the cross section to infer common tail risk. Our measure starts with '
                'the stock’s own bad days and counts the fraction of peers also in distress. This '
                'finite-threshold frequency has a direct portfolio interpretation.',
                'Why control for volatility, size and value?',
                'Frazzini and Pedersen (2014) relate low-beta returns to funding constraints. Blitz, Hanauer '
                'and van Vliet (2021) document a volatility effect in Chinese A shares. We compare stocks '
                'within volatility bands. Fama and French (1993) and Liu, Stambaugh and Yuan (2019) motivate '
                'two pricing benchmarks. If size absorbs the spread, style exposure provides a competing '
                'explanation.',
                'Both analyses ask what fraction of peers come under stress when an asset does. For stocks '
                'we count joint downside days. For sectors our PairMask model assigns probabilities to '
                'combinations of next-hour volatility events. These are separate measurements of the '
                'diversification available across holdings.']},
 'data': {'zh': ['多头以 Rₚ−RF 回归，价差直接以 Q5−Q1 回归。CAPM 使用市场超额收益。自建 FF3 风格因子采用 6 月市值与前一年底正市净率倒数独立 2×3 排序。外部 CH-3 '
                 '使用明汯作者月度 MKT、SMB、VMG 和 RF。三因子回归截距即月度 α，所有长期 t 值采用 Newey–West（1987）六阶标准误。'],
          'en': ['Regress Rₚ−RF for long portfolios and Q5−Q1 for the spread. CAPM uses the market excess '
                 'return. Local FF3-style factors use independent June size and preceding December positive '
                 'inverse-P/B 2×3 sorts. External CH-3 factors and RF come from the Mingshi author database. '
                 'Monthly alpha is the intercept. Long-sample inference uses six-lag Newey–West (1987) '
                 'standard errors.']},
 'units': {'zh': '股票层面的统计按股票—月计算，组合及因子按持有月等权。主样本为 2001.01–2024.12，共 288 个月。S 为条件比例，σ '
                 '为日标准差；其他变量均为月收益。数值列以百分数表示。',
           'en': 'Stock-level statistics pool stock-months. Portfolio and factor statistics give each '
                 'holding month equal weight. The main sample covers January 2001 to December 2024, or 288 '
                 'months. S is a conditional share and σ a daily standard deviation. The remaining variables '
                 'are monthly returns. Numeric entries are percentages.'},
 'tradeoff': {'zh': '低波动层内，最低暴露的股票可提供一定的坏日保险，最高组在市场压力下又容易失去分散化。我们考察中间三组形成的宽篮子，对每一只股票按市值平方根加权。市值相差一百倍的两家公司，在组合中的权重相差十倍。对照组合使用完全相同的交易时点、权重函数与成本。',
              'en': 'The least exposed calm stocks offer some bad-day insurance. The most exposed surrender '
                    'diversification under stress. We hold the three middle groups together and weight each '
                    'name by the square root of capitalization. A hundredfold difference in market value '
                    'becomes a tenfold difference in position size. Benchmarks use the same trade dates, '
                    'weighting rule and costs.'},
 'sectors': {'zh': ['我们的 PairMask 模型为八个行业下一小时的 256 种压力组合分别赋予概率。在 14:00 的预测时点，对每个行业 i 汇总七个配对概率 '
                    'P(i,j)。在形成月内用它们的总和除以 7 倍行业 i '
                    '边际概率之和。所得比例回答：如果该行业进入高波动状态，其他七个行业平均有多大比例也会承压？即使预计承压的行业数相同，具体是哪些行业仍会改变组合的风险。',
                    '股票的坏日由负向尾部收益定义。行业压力由高波动定义，也能包含大涨。因此这张行业表检验的是高共同波动能否帮助配置，不能用它来估算个股共同下跌的风险价格。'],
             'en': ['At 14:00 PairMask assigns probabilities to 256 possible next-hour stress patterns '
                    'across eight sectors. For each sector i we sum its seven pair probabilities P(i,j). '
                    'Across the formation month, divide their sum by seven times the sum of i’s marginal '
                    'probabilities. This estimates the expected share of other sectors under stress '
                    'conditional on i being stressed. The calculation uses the model’s allocation across '
                    'sector identities.',
                    'The stock sort counts downside days. The sector event is high volatility and can '
                    'include large gains. The sector sort therefore tests the portfolio implications of '
                    'joint volatility. It measures a different risk from joint downside returns.']}}

def evidence(lang):
    from classroom import read
    L=lambda z,e:z if lang=='zh' else e
    diag=read('pricing_diagnostics').set_index('measure').estimate
    des=read('table1').set_index('variable')
    score=des.loc['score']
    n=int(score.N); missing=n-int(des.loc['raw','N'])
    states=read('market_states').set_index('group')
    hi,lo,delta=[states.loc[k] for k in ['Q5','Q1','H-L']]
    fit=read('table4').query("portfolio=='H-L'").set_index('model')
    ch=fit.loc['CH3']
    return {
        'median':L(f'典型股票在自己的坏日，平均有 {score["median"]:.2%} 的同伴也遇到坏日。跨股票月观察，第 10 与第 90 分位为 {score.p10:.2%} 和 {score.p90:.2%}。在自身波动相近时，这个差异仍可能改变组合在坏日的损失。',f'For the median stock-month, {score["median"]:.2%} of peers share the stock’s own bad days. The 10th and 90th percentiles are {score.p10:.2%} and {score.p90:.2%}. Even among similarly volatile stocks this difference can affect portfolio losses.'),
        'sample':L(f'行情包含沪深普通 A 股的价格、复权因子、成交量和形成月市值。按历史代码前缀纳入可观测股票，未核实历史 ST/PT 身份及退市清算价。持有月按当月末次有效报价估值，{n:,} 条定价股票月中有 {missing:,} 条缺少次月收益，在组合中以 RF 估值。',f'Historical Shanghai and Shenzhen quotes supply prices, adjustment factors, volume and formation-month market cap. Eligibility follows ticker prefixes. Historical ST/PT status and delisting proceeds are unverified. Holdings use the month’s last valid quote. Of {n:,} pricing stock-months, {missing:,} lack next-month returns and are valued at RF in portfolios.'),
        'states':L(f'在 MKT 最弱的一成月份，CD5 和 CD1 月均收益为 {hi.bad:.2%}、{lo.bad:.2%}。其他月份价差为 {delta.other:.2%}。两种状态的价差对比 t={delta.t:.2f}，难以精确断定补偿是否集中在特定市场状态。',f'In the bottom market decile, CD5 and CD1 average {hi.bad:.2%} and {lo.bad:.2%}. The spread averages {delta.other:.2%} in other months. The state contrast has t={delta.t:.2f}, leaving its magnitude imprecisely estimated.'),
        'attribution':L(f'把每个载荷乘以相应因子的平均收益，自建 FF3 的规模、价值、市场三项分别贡献每月 {100*diag.size_contribution:+.3f}、{100*diag.value_contribution:+.3f}、{100*diag.market_contribution:+.3f} 个百分点。规模载荷为 {diag.size_loading:.3f}。CH-3 改变股票筛选、规模构造与价值度量，以盈利价格比衡量价值；月截距为 {ch.monthly_alpha:.3%}（t={ch.t:.2f}）。按第 2 讲的联合假设检验，同一组收益是否异常，取决于正常收益基准。',f'Multiplying each exposure by its mean factor return, size, value and market contribute {100*diag.size_contribution:+.3f}, {100*diag.value_contribution:+.3f} and {100*diag.market_contribution:+.3f} percentage points per month under local FF3. The size loading is {diag.size_loading:.3f}. CH-3 changes the universe, size construction and value metric, using earnings-to-price. Its monthly intercept is {ch.monthly_alpha:.3%} (t={ch.t:.2f}). This illustrates Lecture 2’s joint-hypothesis problem: abnormal performance depends on the normal-return benchmark.'),
        'match':L(f'在五个波动层中再各分三个市值层，对 15 层等权后，高减低月均 {diag.matched_raw:.2%}（t={diag.matched_raw_t:.2f}），自建 FF3 α 为 {diag.matched_FF3:.2%}（t={diag.matched_FF3_t:.2f}）。在形成时匹配市值和在收益回归中控制风格载荷，回答两个不同问题。',f'Splitting each volatility band again into three size strata yields 15 equally weighted strata. The spread averages {diag.matched_raw:.2%} (t={diag.matched_raw_t:.2f}) and earns local FF3 alpha of {diag.matched_FF3:.2%} (t={diag.matched_FF3_t:.2f}). Matching firm size at formation and controlling return loadings answer different questions.'),
        'train':L('同八个行业构建原始与替换两套互不重叠的股票面板，各 16 只。各面板用 2019–2022 年训练、2023 年验证选定两步模型。2024–2025 年每面板有 484 个 14:00 预测时点；按归档核对逐种子的已实现状态评分，三种子全部用于回放。','The original and replacement panels cover the same eight sectors with sixteen nonoverlapping stocks each. Each model trains in 2019–22 and selects two steps on 2023 validation data. In 2024–25 each panel supplies 484 forecasts at 14:00. The replay checks archived realized-state scores by seed and uses all three seeds.')
    }
