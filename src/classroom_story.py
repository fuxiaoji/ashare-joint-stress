"""One investment question followed from stock selection to sector forecasting."""
from classroom import read
from content import evidence

def story(lang,T):
    L=lambda z,e:z if lang=='zh' else e
    pages=[]
    def add(zt,et,zn,en,zl,el):
        pages.append((L(zt,et),L(zn,en),L(zl,el)))
    stock=read('snapshot').set_index('code')
    a,b=stock.loc['000001.SZ'],stock.loc['000008.SZ']
    d=read('table1').set_index('variable').loc['score']
    ret=read('table3').set_index('portfolio');hl=ret.loc['H-L']
    fit=read('table4').query("portfolio=='H-L'").set_index('model')
    perf=read('table5').set_index('name')
    lo,hi,mid,band=[perf.loc[k] for k in ['Q1','Q5','middle','band']]
    attrib=read('pricing_diagnostics').set_index('measure').estimate
    active=read('course_evaluation').set_index('portfolio')
    paired=read('ai_paired').query("panel=='composite' and budget=='full'").iloc[0]
    edges=read('network_example').set_index(['i','j'])
    mach,steel=edges.loc[(2,6)],edges.loc[(1,6)]
    add('低波动股票能在组合亏损时提供保护吗？','Which calm stock protects a falling portfolio?',
        '假设你已经持有一篮子股票，只能再买一只。图里的 A 和 B 每天都只涨跌一个百分点，自身波动完全一样。把它们分别加到第一行的已有持仓中，A 与已有持仓同日亏损，B 却能抵消损失。Markowitz 的组合方差把协方差也算进去，原因就在这里。沪深股票里能看到类似的差别吗？',
        'Suppose we can add just one stock to an existing position. In the illustration A and B each move one percentage point either way. Their individual volatility is identical. Read down a column: A shares the existing loss, while B offsets it. Covariance enters Markowitz’s portfolio variance for exactly this reason. Can we see differences in loss timing in actual A shares?',
        '同样的单股波动率，可以对应不同的组合损失。','The same stand-alone volatility can produce different portfolio losses.')
    add('两只股票，同在最低波动层','Two stocks from the same low-volatility band',
        f'把例子换成真实形成记录。2023 年 12 月末，000001.SZ 和 000008.SZ 的日波动率是 {a.vol:.2%} 和 {b.vol:.2%}，都在 V1。再看右图：在各自坏日，处于坏日的同伴平均占 {a.score:.2%} 和 {b.score:.2%}。自身波动较小的那只反而更常遇到同伴也亏损。两只股票只能说明指标可能遗漏什么。要比较整个市场，得先统一坏日的算法。',
        f'At end-December 2023 the two tickers in the left panel had daily volatility of {a.vol:.2%} and {b.vol:.2%}. Both belonged to V1. On their own bad days the mean fraction of peers also in distress was {a.score:.2%} and {b.score:.2%}. The calmer stock faced more shared distress. This pair illustrates what a volatility screen can miss. A market-wide test needs one consistent definition of a bad day.',
        '左图比较自身波动，右图比较坏日中还有多少股票一起跌。','The left panel measures individual volatility. The right counts peers in distress.')
    add('在一只股票的坏日数同伴','Count peers on a stock’s own bad days',
        '月末回看 252 个交易日，至少有 200 个有效收益，窗口最后一天也要有观测。每只股票单独取自身收益的第 10 百分位作门槛。沿着示意图的第一行，只看目标股的两次坏日：其他股票分别有 2/4 和 1/3 也遇到坏日，平均为 41.7%。S 是有限门槛下的条件同跌比例；自身下跌概率、全样本收益相关系数和阈值趋于极端时的尾部依赖系数各有不同定义。下一步要看有多少历史股票能这样测量。',
        'At month-end we look back 252 trading days. We require 200 valid returns and a valid final day. Each stock gets its own tenth-percentile cutoff. Follow the target across the illustration: on its two bad days the peer shares are 2/4 and 1/3, averaging 41.7%. S is a conditional peer share at a finite threshold. Own loss probability, full-sample correlation and limiting tail dependence measure different quantities. How broad a sample can we measure this way?',
        '每天排除目标股和缺失收益的同伴，再对目标股的坏日等权平均。','Exclude the target and missing peers each day, then average across its bad days.')
    cover=T['coverage'][1][0]
    add('24 年的沪深 A 股形成记录','Twenty-four years of A-share formation records',
        f'股票池逐月重建。表里 {cover[2]} 是跨月去重代码数，{cover[3]} 是可以参与排序的股票月数。一个公司出现十个月，就贡献十条记录。日收益按复权价计算，组合市值使用形成时点的信息。查看分布比只看一个典型股票更有意义：各个公司的坏日到底有多相似？',
        f'The universe is rebuilt monthly. The coverage exhibit counts {cover[2]} distinct tickers and {cover[3]} eligible stock-months. A firm observed for ten months contributes ten records. Daily returns use adjusted prices and portfolio weights use formation-date capitalization. With that coverage, we can ask how dispersed the signal is across firms.',
        '定价持有期为 2001 年 1 月至 2024 年 12 月，共 288 个月。','The pricing sample covers 288 holding months, January 2001 to December 2024.')
    add('典型股票的坏日，有三分之一同伴也在跌','How many peers share a stock’s bad days?',
        f'表中的 S 一行最值得先看。中位数 {d["median"]:.2%} 是目标股票已经遇到坏日时的同伴占比，第 10 和第 90 百分位分别为 {d.p10:.2%}、{d.p90:.2%}。个股行汇集股票月，组合和因子行按月份统计，不能把两种 N 混用。既然这个比例相差这么多，承担更高暴露的投资者是否获得了收益补偿？比较前，我们先让股票的自身波动尽量接近。',
        f'Start with S. At the median, {d["median"]:.2%} of peers are in distress conditional on the target being in distress. The tenth and ninetieth percentiles are {d.p10:.2%} and {d.p90:.2%}. Firm rows pool stock-months; portfolios and factors count months. Does the spread in exposure command compensation? To test that, first compare stocks of similar volatility.',
        'S 是比例，σ 是日标准差；收益及因子均按月报告。','S is a share, σ is daily standard deviation, and returns and factors are monthly.')
    add('先控制自身波动，再比较同跌暴露','Compare exposure within volatility bands',
        '如果只按 S 排序，高暴露组也可能恰好有更大的自身波动。热力图先按波动率从 V1 到 V5 分行，再在同一行内按 S 从左到右分五组。每格按形成月市值加权，计算次月收益。同一列的五个波动层各占两成。逐行比较左右端点，可以先看方向；跨行汇总后再问价差有多大。',
        'Sorting only on S might simply separate volatile stocks from calm ones. Read the heat map by row: V1 to V5 rank own volatility. Within each row the five columns rank S. A cell earns next-month returns weighted by formation cap. Each row then receives one fifth of a column portfolio. Compare endpoints within a row, then look at the size of the pooled spread.',
        '五行的右端点均高于左端点，行内中间各格仍有起伏。','All five rows end higher than they start; intermediate cells can reverse.')
    add('承担更多同跌风险，平均多赚多少？','How much does high co-distress earn?',
        f'五组等比例汇总后，平均月收益从 CD1 的 {ret.loc["CD1","monthly_mean"]:.2%} 升到 CD5 的 {ret.loc["CD5","monthly_mean"]:.2%}。持有高组、减去低组的毛价差为 {hl.monthly_mean:.3%}，考虑月度相关性的 t 值为 {hl.t:.2f}。方向与风险补偿相符，精度仍然有限。还有一种解释：两个端点持有的公司在规模或价值风格上就不一样。',
        f'After combining the bands, monthly means rise from {ret.loc["CD1","monthly_mean"]:.2%} for CD1 to {ret.loc["CD5","monthly_mean"]:.2%} for CD5. The gross high-minus-low spread is {hl.monthly_mean:.3%}, with a serial-dependence-adjusted t of {hl.t:.2f}. The direction fits compensation, but the estimate is imprecise. Perhaps the endpoints simply hold different size or value stocks.',
        'H−L 用于衡量价差；借券与保证金会影响实际多空收益。','H−L measures a pricing spread. Borrowing and margin affect implementation.')
    add('规模暴露吸收了大部分原始价差','Size absorbs most of the raw spread',
        f'先问这些股票通常赚什么风格的收益，再看截距。瀑布图从规模开始，它单独贡献每月 {100*attrib.size_contribution:.3f} 个百分点。自建 FF3 剩余 α 为 {fit.loc["FF3","monthly_alpha"]:.3%}；外部 CH-3 改用盈利价格比并改变股票筛选，α 为 {fit.loc["CH3","monthly_alpha"]:.3%}。是否异常取决于何为正常收益，这就是联合假设问题。即使独立溢价还不确定，持有人仍需决定愿意承担多少同跌风险。',
        f'First price familiar style exposures, then read the intercept. The waterfall starts with size, which contributes {100*attrib.size_contribution:.3f} percentage points per month. Local FF3 leaves {fit.loc["FF3","monthly_alpha"]:.3%} alpha; China CH-3 changes the universe and uses earnings-to-price, leaving {fit.loc["CH3","monthly_alpha"]:.3%}. Judging abnormal returns requires a normal-return model. Even with uncertainty about a separate premium, an investor must choose how much shared downside to hold.',
        '模型截距回答定价问题；持有哪一组还取决于坏月损失。','Model intercepts address pricing. A portfolio choice also depends on bad-month losses.')
    add('回到最低波动层：风险补偿的代价','Back to the calmest band: the price of compensation',
        f'请看红框里的 V1。现在把股票池固定在最低波动的五分之一，按一致的成交与扣费规则回看。最弱 29 个市场月份，低暴露组平均 {lo.stress:.2%}，高暴露组 {hi.stress:.2%}。其他月份两组分别为 {lo.ordinary:.2%} 和 {hi.ordinary:.2%}。中间三组在坏月也比整层亏得多。市场状态是事后标记，不能用来提前买卖；它帮我们理解为什么值得考察一个介于端点之间的持仓。',
        f'Focus on V1 in the outline. Inside this calmest fifth, use the same funded execution and fees. In the 29 weakest market months, low and high exposure returned {lo.stress:.2%} and {hi.stress:.2%}; in other months they earned {lo.ordinary:.2%} and {hi.ordinary:.2%}. The middle groups also lost more than the entire band in stress. These states are labeled after the fact. They illuminate the trade-off behind exploring an interior allocation.',
        '低暴露在坏月损失较轻，高暴露在普通月份收益较高。','Low exposure lost less in stress. High exposure earned more in ordinary months.')
    add('在同一低波动股票池里修改一条规则','Change one selection rule inside the same calm band',
        '沿着上轨，传统策略持有 V1 全部股票。沿着下轨，把 V1 按 S 分五组，合并第 2 至第 4 组。两轨都按形成月市值平方根加权，等一个月按可得收盘价入场，再持有一个月；未成交份额留现金，每元买卖额均扣 10 bp。中间三组是看过历史结果后探索的对称取舍。最直接的检验就是把两条规则投入同样的一元钱。',
        'Follow the upper track: the traditional strategy owns all of V1. On the lower track we sort V1 by S and pool groups two through four. Both use square-root cap weights, wait one month to enter, then hold for one month. Unfilled entries stay in cash and each unit bought or sold costs 10 bp. The middle rule was explored after observing history. Put one unit in each portfolio to see what the change bought.',
        '策略 1.0 持有整层；策略 2.0 在同一层中保留中间三组。','Strategy 1.0 owns the full band; Strategy 2.0 keeps its three middle groups.')
    add('同样一元本金，走出了两条净值曲线','One unit of capital, two wealth paths',
        f'上图看累积财富，下图看相对过去高点的损失。增强策略与整层最终分别达到 {mid.wealth:.2f} 和 {band.wealth:.2f}，净年化 {mid.cagr:.2%} 和 {band.cagr:.2%}。增强策略的年波动更高，最大回撤仍达 {mid.mdd:.2%}。市场毛收益曲线帮助判断环境；检验 S 的贡献要比较两条低波动曲线。全期的差距是否只是传统低波动风格带来的？',
        f'Read wealth above and drawdowns from running peaks below. Enhanced and traditional portfolios end at {mid.wealth:.2f} and {band.wealth:.2f}, compounding net at {mid.cagr:.2%} and {band.cagr:.2%}. Enhanced volatility is higher and its drawdown reaches {mid.mdd:.2%}. The gross market line gives context. The two calm portfolios isolate the selection change. How much of the full-period result reflects low-volatility style?',
        '比较基准与增强策略时，样本、交易时点、权重和收费口径一致。','Sample, trading dates, weighting and fees match across both funded portfolios.')
    mods=T['models'][1];sub=T['robust'][1][1]
    add('把低波动风格和选股收益分开','Separate the style return from the selection return',
        f'先看增强策略自身。加入低减高波动因子 LVOL 后，月 α 从 {mods[1][1]}% 降至 {mods[2][1]}%。再直接减去整层，主动 FF3 α 为 {active.loc["middle-band","FF3"]:.3%}。按课上 RAP 方法匹配基准波动率，月收益差为 {active.loc["middle","rap_minus_band"]:.3%}。2013–2024 年两者年化 {sub[1]}%、{sub[2]}%，整层略领先。用过去坏日选股有信息，但固定持仓无法随明天的压力变化。能否在压力到来前判断哪些持仓会一起波动？',
        f'Adding low-minus-high volatility, LVOL, cuts the strategy’s monthly alpha from {mods[1][1]}% to {mods[2][1]}%. Subtracting the full band directly leaves active FF3 alpha of {active.loc["middle-band","FF3"]:.3%}. The lecture’s volatility-matched RAP difference is {active.loc["middle","rap_minus_band"]:.3%} per month. In 2013–24 annual growth was {sub[1]}% versus {sub[2]}%, with the full band slightly ahead. Past bad days carry information, but the fixed rule cannot respond to tomorrow’s stress. Could we anticipate which holdings will be stressed together?',
        '历史增强收益有风格成分，且集中在较早时期。','Part of the historical gain reflects style, and the earlier period contributes more.')
    add('如果已经持有通信，再加哪个行业？','Which sector adds risk to a telecom holding?',
        f'现在把问题往前移。原来的 S 观察股票已经发生的下尾收益；行业实验则在 14:00 预测下一小时高波动。看三节点图：工程机械与钢铁自身承压概率是 {mach.pm_i:.1%}、{steel.pm_i:.1%}，与通信同时承压却是 {mach.pm:.1%}、{steel.pm:.1%}。相近的单项概率，对已有持仓意味着不同的风险搭配。要把这种区别扩展到八个行业，就得给各种组合分别分配概率。',
        f'Now move the question forward in time. Stock S counts historical lower-tail returns. The sector experiment forecasts next-hour high volatility at 14:00. The three-node diagram gives machinery and steel marginal risks of {mach.pm_i:.1%} and {steel.pm_i:.1%}, but joint risk with telecom is {mach.pm:.1%} and {steel.pm:.1%}. Similar stand-alone risks imply different partners for an existing position. Extending this comparison to eight sectors requires probabilities for combinations.',
        '两个研究共享条件同伴风险问题，股票池、风险事件和时间尺度各异。','Both ask about conditional peer stress, using different universes, events and horizons.')
    add('从一个行业对，到八个行业的联合分布','From one sector pair to a joint distribution',
        '先前的两条连线只是 28 对行业中的两对。这里节点表示边际压力概率，粗线表示较高的共同压力概率。PairMask 为八个行业的 256 种状态赋予概率，把含某两个行业的状态相加就得到连线。每月累加联合概率，再除以目标行业各日边际概率之和的七倍，得到有压力时同伴受波及的平均比例。这个预测用于下月配置。接下来要比较，它对组合有什么实际影响。',
        'The two links just shown are two of 28 pairs. Nodes carry marginal risk and thicker edges indicate higher joint risk. PairMask assigns probabilities to 256 states of eight sectors. Summing states containing a given pair gives its edge. Over a month we pool pair probabilities and divide by seven times summed target marginals. This estimates the fraction of stressed peers conditional on target stress. It informs next month’s allocation. Does using it improve investor outcomes?',
        '承压行业的数量相同，具体共同承压的行业仍可能不同。','The same number under stress can correspond to different sector combinations.')
    add('预测的联合结构能改善配置吗？','Does the joint forecast improve allocation?',
        f'A 按行业历史波动率倒数配置，B 用边际预测调整它；C 改按条件伯努利的共同压力调权，D 用 PairMask。在相同满仓、成本和行业池下比较 C 与 D，承压行业数分布相同，差异来自联合结构。D 的波动和回撤略低，月均净收益差为 {paired.D_minus_C*10000:+.2f} bp，95% 区间 [{paired.lo*10000:.2f}, {paired.hi*10000:.2f}]。两套面板共享 23 个月。我们可以说明风险搭配的不同，投资增量目前仍不够精确。',
        f'A allocates by inverse sector volatility; B tilts it by marginal stress. C tilts by conditional Bernoulli co-stress, D by PairMask. C and D share the stress-count distribution, universe, fees and full equity budget. D has slightly lower volatility and drawdown. Its net monthly edge is {paired.D_minus_C*10000:+.2f} bp, with a 95% interval of [{paired.lo*10000:.2f}, {paired.hi*10000:.2f}]. Both panels share 23 months. The joint structure describes risk pairings; its incremental payoff is imprecise.',
        '相同仓位下，D 的风险和收益均略低于 C。','At matched equity exposure, D has slightly lower risk and return than C.')
    add('再次面对那两只低波动股票','Return to the original stock choice',
        '如果重新做开场那道选股题，我会先看这只股票在已有持仓亏损时怎样表现。S 让这种差别可测。全市场的收益差随定价基准而变；回到最低波动层，端点之间存在收益与坏月损失的取舍，中间三组在整段历史上取得较高净值。行业实验再往前一步，量化哪两个持仓可能同时承压。对投资者而言，最重要的新增信息是风险发生在什么时候、又与谁重合。现有证据足以比较风险搭配，持续的投资增益还需要新的市场月份检验。',
        'Asked again to choose between the opening stocks, I would look at how each behaves when the existing portfolio loses. S makes that difference measurable. In the full market, the return spread depends on the pricing benchmark. Inside the calm band, endpoints exchange ordinary returns for stress losses, and the middle groups produced higher full-history wealth. Sector forecasts extend the same question to which holdings may be stressed together. The added information concerns when risk arrives and with whom. Persistent investment gains need fresh market months.',
        '同跌风险能改变对持仓的判断；承担多少风险，取决于已有组合。','Shared downside changes the assessment of a holding. The desired exposure depends on the existing portfolio.')
    return pages
