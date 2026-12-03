from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from figures import read
from strategy_exhibit import exhibits
from PIL import Image
INK='173541';GREEN='006F65';RUST='A8482F';MUT='506774';PALE='ECF3EE';WHITE='FFFFFF'
def slides(lang,out,P,sh,stats,hist,factors,rh,raw,ah,alpha,seh,sr):
    zh=lang=='zh';L=lambda a,b:a if zh else b
    ex=exhibits(zh)
    d=Presentation();d.slide_width=Inches(13.333);d.slide_height=Inches(7.5)
    def shape(s,x,y,w,h,c):
        v=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));v.fill.solid();v.fill.fore_color.rgb=RGBColor.from_string(c);v.line.fill.background()
    def tx(s,x,y,w,h,t,sz=18,col=INK,bold=False,serif=False):
        v=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=v.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.01);tf.margin_top=Inches(.01)
        p=tf.paragraphs[0];r=p.add_run();r.text=t;r.font.name=(L('宋体','Georgia') if serif else L('微软雅黑','Calibri'));r.font.size=Pt(sz);r.font.bold=bold;r.font.color.rgb=RGBColor.from_string(col)
    def base(k,t,speech):
        s=d.slides.add_slide(d.slide_layouts[6]);tx(s,.65,.35,12,.32,k,14,GREEN,True);tx(s,.64,.86,12.1,.82,t,31,INK,True,True)
        shape(s,.66,7.00,12,.019,'BFCFCB');tx(s,.66,7.10,11,.23,L('金融经济学  /  联合下跌与资产定价','Financial Economics  /  Co-distress and asset pricing'),10,MUT);tx(s,12.08,7.10,.57,.23,str(len(d.slides)),10,MUT);s.notes_slide.notes_text_frame.text=speech;return s
    def img(s,n,x,y,w,h):
        path=out/'figures'/(n+'.png');im=Image.open(path);ratio=im.width/im.height;im.close();aw=min(w,h*ratio);ah=aw/ratio
        s.shapes.add_picture(str(path),Inches(x+(w-aw)/2),Inches(y+(h-ah)/2),width=Inches(aw),height=Inches(ah))
    def tab(s,headers,rows,x,y,w,h,sz=15,widths=None):
        tb=s.shapes.add_table(len(rows)+1,len(headers),Inches(x),Inches(y),Inches(w),Inches(h)).table
        if widths:
            for col,p in zip(tb.columns,widths):col.width=Inches(w*p)
        for i,row in enumerate([headers]+rows):
            for j,val in enumerate(row):
                cell=tb.cell(i,j);cell.margin_left=cell.margin_right=Inches(.03);cell.margin_top=cell.margin_bottom=0;cell.vertical_anchor=MSO_ANCHOR.MIDDLE;cell.fill.solid();cell.fill.fore_color.rgb=RGBColor.from_string(INK if i==0 else (PALE if i%2 else WHITE));cell.text=str(val)
                p=cell.text_frame.paragraphs[0];p.alignment=PP_ALIGN.CENTER
                for r in p.runs:r.font.name=L('微软雅黑','Calibri');r.font.size=Pt(sz);r.font.bold=i==0;r.font.color.rgb=RGBColor.from_string(WHITE if i==0 else INK)
    def takeaway(s,t):
        shape(s,.68,6.04,.055,.62,GREEN);tx(s,.89,6.05,11.7,.69,t,17,GREEN,True)
    def panel(s,x,y,w,h,headline,body):
        shape(s,x,y,w,h,PALE);tx(s,x+.20,y+.22,w-.40,.55,headline,20,GREEN,True);tx(s,x+.20,y+.92,w-.40,h-1.03,body,17)
    s=base(L('1　研究动机','1   Motivation'),P[0][0],P[0][2]+'\n'+P[0][3])
    tx(s,.75,1.86,4.45,1.30,P[0][1],22,GREEN,False,True);tx(s,.75,3.56,4.25,1.58,L('同为低波动股票，一只遇到坏日时约 14% 的同伴也在下跌，另一只约 26%。','Two calm stocks: on their own bad days, 14% versus 26% of peers are also in distress.'),19)
    img(s,'network',5.18,2.00,7.65,3.12);tx(s,5.46,5.32,7.0,.54,L('模型预测的八行业共同压力：原始面板，每年最强八对。','Model-implied joint stress: eight strongest pairs, original panel.'),12,MUT)
    takeaway(s,L('持有一只股票时，投资者放弃了多少分散化保护？','How much diversification does an investor give up by holding the stock?'))
    s=base(L('1　经济直觉与文献','1   Motivation and literature'),L('坏日由谁决定？','Whose bad days count?'),P[1][2]+'\n'+P[1][4]+'\n'+P[1][6])
    for x,h,b in [(0.68,L('市场先跌','Market falls first'),L('下行 β 与崩盘敏感度把市场状态放在前面。\n\nAng et al., 2006\nChabi-Yo et al., 2018','Downside beta and crash sensitivity start from a bad market state.\n\nAng et al., 2006\nChabi-Yo et al., 2018')),(4.83,L('股票先跌','Stock falls first'),L('从个股的左尾出发，观察同伴是否也在承受损失。\n\nBali et al., 2014','Condition on the stock’s own lower tail and then examine its peers.\n\nBali et al., 2014')),(8.98,L('中国市场','China benchmark'),L('低波动与规模、价值风格均可能解释收益差。\n\nBlitz et al., 2021\nLiu et al., 2019','Low volatility, size and value offer competing explanations.\n\nBlitz et al., 2021\nLiu et al., 2019'))]:panel(s,x,2.05,3.66,3.56,h,b)
    takeaway(s,L('可检验预测：在同一波动层内，高共同下跌暴露应获得较高平均收益。','Prediction: within a volatility band, greater co-distress exposure earns higher average returns.'))
    s=base(L('2　策略构建','2   Strategy construction'),L('每次调仓只使用当月末已知数据','Each rebalance uses information available at month-end'),P[2][1]+'\n'+P[2][3]+'\n'+P[2][5])
    for x,h,b in [(.68,L('过去 252 天','Prior 252 days'),L('用个股最差 10% 的日期，计算其同伴也在坏日的平均比例 S。至少有 200 个有效日收益。','On each stock’s worst 10% of days, measure its peers’ distress share. Require 200 valid returns.')),(4.83,L('形成月末','Formation close'),L('先按自身波动分五层，再在层内按 S 划五组。每层占 20%，层内市值加权。','Sort on volatility, then on S within each band. Give each band 20%; use cap weights within cells.')),(8.98,L('持有下一月','Following month'),L('记录 Q1–Q5 与 H−L，之后再平衡。用 CAPM、自建 FF3 和 CH-3 估计月度 α。','Record Q1–Q5 and H−L. Rebalance monthly. Estimate CAPM, local FF3 and CH-3 alphas.'))]:panel(s,x,2.03,3.66,3.58,h,b)
    takeaway(s,L('沪深 A 股，2001.01–2024.12，288 个持有月；H−L = Q5−Q1。','Shanghai and Shenzhen A shares, Jan 2001–Dec 2024, 288 months; H−L = Q5−Q1.'))
    s=base(L('2.2　策略实施','2.2   Portfolio execution'),L('一张名单，隔月成交，持有一个月','Freeze the list, wait one month, then invest'),P[6][1])
    for pos,head,body in [(.68,L('12 月末 · 选股','Dec · Select'),L('最低波动层内取共同下跌暴露 Q2、Q3、Q4。合并股票，按市值平方根给权重。','Pool the middle three exposure quintiles in the calmest band. Weight each stock by square-root cap.')),(4.83,L('1 月末 · 调仓','Jan · Trade'),L('按已知名单在月末收盘调仓。无有效报价的目标资金留现金。每一笔买卖支付 10 bp。','Trade the frozen weights at the next month-end close. Unfilled targets stay in cash. Charge 10 bp per unit traded.')),(8.98,L('2 月 · 持有','Feb · Hold'),L('现金按 RF 计息。与同一日期、同一加权方法的整个低波动层逐月比较。','Cash earns RF. Compare each month with the full low-volatility band under the same weighting rule.'))]:
        panel(s,pos,2.04,3.66,3.58,head,body)
    takeaway(s,L('定价排序有 288 个月；多等一个月执行的持仓回测有 287 个月。','The pricing sort spans 288 months. The delayed execution backtest spans 287.'))
    s=base(L('3　描述性统计','3   Summary statistics'),P[3][0],P[3][1]+'\n'+P[3][2])
    tab(s,sh,stats(hist),.6,1.95,7.4,3.55,14);img(s,'range',8.05,2.48,4.82,2.52)
    takeaway(s,L('644,307 条股票—月排序记录；S 为条件百分比，σ 为日波动，组合统计按月计算。','644,307 stock-month signals. S is a conditional share, σ is daily volatility, portfolio returns are monthly.'))
    s=base(L('3　描述性统计 · 定价基准','3   Summary statistics · Pricing benchmarks'),L('同一策略，两套中国市场因子','Two Chinese benchmarks for the same portfolios'),P[2][5])
    tab(s,sh,stats(factors),.74,1.95,8.18,3.48,15);tx(s,9.30,2.18,3.17,2.54,L('自建价值因子 HML 按账面市值比构造。CH-3 的 VMG 按盈利价格比构造。','Local HML uses book-to-market. China CH-3 uses earnings-to-price for VMG.'),19)
    takeaway(s,L('因子样本和持有月一一对应，单位为每月 %。','Factor months match holding months exactly. Entries are % per month.'))
    s=base(L('4　原始收益','4   Raw monthly returns'),P[4][0],P[4][1]+'\n'+P[4][2]);tab(s,rh,raw,.62,2.0,5.56,3.45,14);img(s,'grid',6.43,1.88,6.28,3.91)
    takeaway(s,L('高减低月均 0.46 个百分点，t = 1.73。热图每格为月均收益（%）。','H−L averages 0.46 percentage points per month (t = 1.73). Heatmap cells show mean monthly returns (%).'))
    s=base(L('5　异常收益','5   Abnormal monthly returns'),P[5][0],P[5][1]+'\n'+P[5][2]);tab(s,ah,alpha,.74,1.91,11.85,3.30,16)
    takeaway(s,L('自建 FF3 的规模项贡献 +0.413 个百分点/月，H−L 剩余 α 为 −0.021%。','Local FF3 assigns +0.413 percentage points/month to size. The remaining H−L alpha is −0.021%.'))
    s=base(L('6　进一步分析 · 暴露匹配','6   Further analysis · Exposure controls'),L('先匹配规模，再比较共同下跌','Match on size before comparing co-distress'),P[5][3]);img(s,'forest',.62,1.97,7.45,3.65);panel(s,8.35,2.03,4.24,3.37,L('15 个层','15 strata'),L('5 个波动层 × 3 个市值层。月均 H−L 为 0.35%（t = 2.56）；自建 FF3 α 为 0.14%（t = 1.13）。','Five volatility bands × three size bands. Mean H−L is 0.35% (t = 2.56); local FF3 alpha is 0.14% (t = 1.13).'))
    takeaway(s,L('图中为主排序的月收益或截距及 95% HAC 区间，点形分别表示市值与等权。','Intervals show 95% HAC uncertainty for baseline sorts; marker shapes distinguish weighting schemes.'))
    s=base(L('6.1　Fama–MacBeth 横截面','6.1   Cross-sectional pricing'),L('个股之间也能看到共同下跌的价格','Pricing co-distress across individual stocks'),L('逐月回归次月个股收益。解释变量全是形成月排名。三项变量同时进入，斜率乘以 0.8 表示横跨第 10 到第 90 百分位。对月斜率做六阶 HAC 推断。','Regress stock returns each month on three formation-date ranks. Scale each slope by 0.8 to compare the 10th and 90th percentiles. Average monthly slopes with six-lag HAC inference.'))
    tab(s,[L('形成月变量','Formation variable'),L('次月差异 %','Next-month gap %'),'HAC t'],ex['fm'],.75,2.05,7.1,3.12,18,[.47,.32,.21])
    panel(s,8.25,2.05,4.28,3.12,L('控制规模与波动','Size and volatility'),L('暴露由 P10 升到 P90，次月收益相差 +0.24 个百分点。','Moving from P10 to P90 exposure predicts +0.24 percentage points next month.'))
    takeaway(s,L('控制两项股票特征后方向仍为正，估计的 t 值为 1.85。','The estimated co-distress slope remains positive after both controls (t = 1.85).'))
    s=base(L('6.2　多头策略','6.2   Long-only portfolio'),L('中间三组扣费后，1 元增至 11.73 元','One unit grew to 11.73 after trading costs'),P[6][2]+'\n'+P[6][3]);img(s,'wealth',.60,1.83,7.70,3.93)
    tx(s,8.55,2.02,4.10,.78,'10.84%  /  9.73%',27,GREEN,True);tx(s,8.56,3.05,3.90,1.96,L('策略与整层的年化净收益。两者使用相同的平方根权重、入场时点与 10 bp 成本。','Net CAGR for the strategy and full band. Both use square-root weights, identical entry dates and 10 bp costs.'),18)
    takeaway(s,L('典型月份持有 219 只股票；成交成本加倍至 20 bp 后年化仍为 10.24%。','Median holdings: 219 stocks. Net CAGR was 10.24% when the cost doubled to 20 bp.'))
    s=base(L('6.3　稳健性与风险预算','6.3   Robustness and risk budget'),L('分期表现与回撤的代价','Subperiod returns and the cost of limiting losses'),P[6][3]+'\n'+L('风险预算把股票仓位限制在 15% 除以历史年化波动，上限一。资金暂留 RF。','The risk budget scales stock exposure by 15% divided by trailing annualized volatility, capped at one. Cash earns RF.'))
    tab(s,[L('持有期','Window'),'N',L('策略 %','Strategy %'),L('整层 %','Band %'),L('回撤 %','Max DD %')],ex['windows'],.62,2.08,7.54,2.75,15,[.32,.08,.19,.19,.22]);panel(s,8.40,1.96,4.25,3.48,L('15% 风险预算','15% risk budget'),L('最大回撤从 59.93% 降至 39.21%。年化收益由 10.84% 降至 9.13%。','Maximum drawdown falls from 59.93% to 39.21%. Annualized return falls from 10.84% to 9.13%.'))
    takeaway(s,L('前段贡献较大。2013–2024 年策略年化 12.40%，整层为 12.59%。','Most of the advantage accrued earlier. In 2013–24 net CAGR was 12.40% versus 12.59%.'))
    s=base(L('6.3　净收益归因','6.3   Net return attribution'),L('对照组合解释了多少收益？','How much return survives the matched benchmark?'),L('平方根加权、相同延迟成交和相同交易费。中间三组单独对自建三因子的截距显著，减去整层后的增量要小得多。','Holding weighting, execution lag and costs fixed, the middle-three portfolio earns a positive local three-factor intercept. Much of that intercept is shared with the full low-volatility band.'))
    tab(s,[L('组合','Portfolio'),L('净月均 %','Net %'),'t','FF3 α %','t','CH-3 α %','t'],ex['prices'],.70,1.83,11.95,3.87,14,[.24,.13,.10,.16,.10,.17,.10])
    takeaway(s,L('策略的 FF3 月 α 为 +0.30%（t = 2.76）；相对整层的 FF3 月 α 为 +0.07%（t = 1.15）。','Local FF3 alpha is +0.30% per month (t = 2.76), or +0.07% relative to the full band (t = 1.15).'))
    s=base(L('6.4　行业联合压力','6.4   Sector stress'),L('联合概率如何进入持仓？','How do joint probabilities enter the portfolio?'),P[7][1]+'\n'+P[7][2]);img(s,'network',.62,2.0,7.30,3.0)
    tx(s,8.10,1.95,4.42,2.95,L('每天 14:00 枚举 256 个状态。按月汇总每个行业的七个配对概率，再以自身边际概率归一化。按暴露将八个行业分成 2 / 4 / 2。','At 14:00 enumerate 256 states. Aggregate seven pair probabilities per sector over the month and normalize by its own marginal probability. Sort eight sectors into 2 / 4 / 2.'),19)
    takeaway(s,L('原始与替换面板分别训练，共享八个行业类别，各用 16 只不同股票。','The two separately trained panels span the same eight sectors with disjoint sets of sixteen stocks.'))
    s=base(L('6　进一步分析 · 样本外组合','6   Further analysis · Sector portfolios'),L('行业排序能区分收益，模型增量因面板而异','Sector returns separate; model increments depend on the panel'),P[7][3]+'\n'+P[7][4]);img(s,'sector',.65,1.9,7.03,3.3);tab(s,seh,sr,7.7,2.18,5.08,2.55,12)
    takeaway(s,L('每面板 23 个持有月。相对同广度对照，PairMask 低组月均差为 +0.10 / −0.02 个百分点。','23 months per panel. PairMask’s low group gains +0.10 / −0.02 percentage points per month versus matched count.'))
    s=base(L('6.5　波动因子','6.5   Volatility factor'),L('把低波动风格加入收益方程','Add low-volatility exposure to the return model'),L('σ 是个股特征，LVOL 是可计算收益的组合价差。使用相同执行滞后与平方根权重。287 个月的低波动因子载荷为 0.294，六阶 HAC t 为 8.49。','Sigma is a stock characteristic. LVOL is a gross low-minus-high volatility portfolio spread. Match the execution lag and square-root weights. Its 287-month loading is 0.294, with six-lag HAC t = 8.49.'))
    tab(s,[L('月数','Months'),L('解释变量','Specification'),L('截距 %','Intercept %'),'HAC t',L('调整 R² %','Adj. R² %')],ex['risk_rows'],.8,1.95,11.65,3.10,16,[.12,.31,.19,.16,.22])
    takeaway(s,L('同一 287 个月加入 LVOL 后，月 α 从 0.295% 降至 0.076%，t 从 2.76 降至 0.82。','Over the same 287 months LVOL reduces monthly alpha from 0.295% to 0.076% and t from 2.76 to 0.82.'))
    s=base(L('6.6　市场与板块风险','6.6   Market and sector risk'),L('压力有多广？哪些行业一起承压？','How broad is stress, and which sectors share it?'),L('市场告警概率是至少 4 个行业承压的概率。行业暴露取七个同伴的条件概率。SEC 用上月风险暴露排序，在当月取高组减低组的毛收益。只用 23 个持有月做归因。','The alert is the probability that at least four sectors enter high volatility. Each sector’s exposure averages conditional peer probabilities. SEC is the realized high-minus-low gross return on the previous month’s sort. Attribution covers 23 holding months.'))
    img(s,'stress_factors',.54,1.71,7.75,4.08);panel(s,8.54,1.98,4.08,3.52,L('23 个月的暴露','23-month exposures'),L('上月告警概率 +10 个百分点：当月超额收益 −0.312 个百分点。行业价差 +1 个百分点：+0.152 个百分点。','Prior alert +10 percentage points: −0.312 points of monthly excess return. Sector spread +1 point: +0.152 points.'))
    takeaway(s,L('八行业模型覆盖 2024–2025 年。长期股票组合仍用历史波动和共同下跌暴露选股。','The eight-sector model spans 2024–25. The long stock strategy uses trailing volatility and co-distress.'))
    s=base(L('7　结论','7   Conclusions'),L('共同下跌有价格，投资还要考虑集中度','Shared downside and concentration both matter'),L('个股分析使用长期共同下跌数据，行业检验使用小组 PairMask 的联合波动预测。长期价差大多可以被规模暴露解释。行业联合概率可以生成可交易的排序，稳定择时和模型附加收益仍需更长记录。','The long stock sort and the sector forecasts use different information. Size absorbs most of the long-sample spread. The industry joint law yields a feasible ranking; incremental model returns need longer records.'));img(s,'years',.65,1.9,7.49,3.36);panel(s,8.38,1.95,4.22,3.5,L('经济含义','Interpretation'),L('同样波动的股票，可能在完全不同的时刻损失。所有者能要求多大补偿，取决于这些损失与已有持仓、规模及价值风格的关系。','Equally volatile stocks can lose money at different times. Compensation depends on how those losses align with existing holdings, size and value.'))
    takeaway(s,L('按风险暴露要补偿，按实际复利选持仓。中间三组全样本年化 10.84%，最大回撤 59.93%。','The middle-three portfolio compounded at 10.84% annually with a 59.93% maximum drawdown.'))
    s=base(L('备用页　样本口径','Backup   Sample coverage'),L('主策略有多少只股票？','How broad is the stock sample?'),L('基础排序按代码跨月去重。最终持仓还经过低波动分层、中间暴露筛选和入场时可交易筛选。不同样本量对应不同问题。','Deduplicate tickers over time. Funded holdings also pass the calm-stock and middle-exposure filters and require an available entry close. Each count refers to a different stage.'))
    tab(s,[L('样本','Sample'),L('月数','Months'),L('不同代码','Distinct'),L('每月最少','Min/mo'),L('中位数','Median'),L('最多','Max/mo')],ex['coverage'],.75,2.05,11.8,2.0,17,[.25,.12,.18,.15,.15,.15])
    takeaway(s,L('八行业 PairMask 另用两个 16 股面板；主策略在主样本最后一个月持有 603 只。','PairMask uses two separate 16-stock panels. The funded strategy held 603 names in its final main-sample month.'))
    s=base(L('备用页　课堂绩效评价','Backup   Course performance measures'),L('将策略缩放到与基准相同的波动率','Compare the strategy and its benchmark at equal risk'),L('第 4 讲第 47 页的 RAP 按基准波动率调整风险头寸。扣费后策略年化波动 25.28%，基准 23.70%。以无风险资产调整到同样波动率后比较月均收益。','Lecture 4, page 47 rescales the risky position to benchmark volatility. Annualized net volatility was 25.28% versus 23.70%. Compare monthly arithmetic returns after mixing in the risk-free asset.'))
    tab(s,[L('指标','Measure'),L('中间三组','Middle three'),L('同权重整层','Matched band')],[[L('年化夏普','Annualized Sharpe'),'0.447','0.418'],[L('同风险月收益','Monthly RAP'),'1.063%','1.007%'],[L('CAPM 月 α (t)','CAPM monthly α (t)'),'0.55% (3.43)','0.45% (3.27)']],.75,2.04,11.8,2.85,17)
    takeaway(s,L('同风险月均差为 0.056 个百分点。减去整层后，自建 FF3 的选股 α 的 t 值为 1.15。','Equal-risk gain: 0.056 percentage points per month. Active alpha versus the band has t = 1.15 under local FF3.'))
    d.save(out/L('课堂展示.pptx','Class presentation.pptx'))
