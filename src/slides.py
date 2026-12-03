from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from figures import read
from PIL import Image
INK='173541';GREEN='006F65';RUST='A8482F';MUT='506774';PALE='ECF3EE';WHITE='FFFFFF'
def slides(lang,out,P,sh,stats,hist,factors,rh,raw,ah,alpha,ch,cost,seh,sr):
    zh=lang=='zh';L=lambda a,b:a if zh else b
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
    s=base(L('6　进一步分析 · 多头配置','6   Further analysis · Long-only implementation'),L('低波动层内增加共同下跌暴露','Taking co-distress exposure inside the calmest band'),P[6][1]+'\n'+P[6][2]+'\n'+P[6][3]);img(s,'wealth',.63,1.85,7.75,3.93)
    tx(s,8.66,2.1,3.93,1.08,'8.60  /  6.16',32,GREEN,True);tx(s,8.7,3.18,3.72,1.82,L('1 元起投，24 年毛终值。按每成交 1 元计 10 bp 后，终值降为 6.99 / 5.82。','Gross terminal wealth per unit over 24 years. At 10 bp per unit traded, the values fall to 6.99 / 5.82.'),17)
    takeaway(s,L('探索性倾斜策略的最大回撤为 68.47%，同层基准为 65.75%。','The exploratory tilt suffers a 68.47% maximum drawdown versus 65.75% for its own band.'))
    s=base(L('6　进一步分析 · 论文模型','6   Further analysis · Paper model'),L('联合概率如何进入持仓？','How do joint probabilities enter the portfolio?'),P[7][1]+'\n'+P[7][2]);img(s,'network',.62,2.0,7.30,3.0)
    tx(s,8.10,1.95,4.42,2.95,L('每天 14:00 枚举 256 个状态。按月汇总每个行业的七个配对概率，再以自身边际概率归一化。按暴露将八个行业分成 2 / 4 / 2。','At 14:00 enumerate 256 states. Aggregate seven pair probabilities per sector over the month and normalize by its own marginal probability. Sort eight sectors into 2 / 4 / 2.'),19)
    takeaway(s,L('原始与替换面板分别训练，共享八个行业类别，各用 16 只不同股票。','The two separately trained panels span the same eight sectors with disjoint sets of sixteen stocks.'))
    s=base(L('6　进一步分析 · 样本外组合','6   Further analysis · Sector portfolios'),L('行业排序能区分收益，模型增量因面板而异','Sector returns separate; model increments depend on the panel'),P[7][3]+'\n'+P[7][4]);img(s,'sector',.65,1.9,7.03,3.3);tab(s,seh,sr,7.7,2.18,5.08,2.55,12)
    takeaway(s,L('每面板 23 个持有月。相对同广度对照，PairMask 低组月均差为 +0.10 / −0.02 个百分点。','23 months per panel. PairMask’s low group gains +0.10 / −0.02 percentage points per month versus matched count.'))
    s=base(L('6　讨论','6   Discussion'),L('投资者承受的，是别人也要用钱时的损失','The relevant loss arrives when peers also need liquidity'),L('主排序来自长期个股数据，行业检验来自原论文预测。长期价差大多可以被规模暴露解释。行业联合概率可以生成可交易的排序，稳定择时和模型附加收益仍需更长记录。','The long stock sort and the sector forecasts use different information. Size absorbs most of the long-sample spread. The industry joint law yields a feasible ranking; incremental model returns need longer records.'));img(s,'years',.65,1.9,7.49,3.36);panel(s,8.38,1.95,4.22,3.5,L('经济含义','Interpretation'),L('同样波动的股票，可能在完全不同的时刻损失。所有者能要求多大补偿，取决于这些损失与已有持仓、规模及价值风格的关系。','Equally volatile stocks can lose money at different times. Compensation depends on how those losses align with existing holdings, size and value.'))
    takeaway(s,L('日历格为各年度 H−L 月均值，颜色与数值共用同一对称色标。','Calendar cells show each year’s mean monthly H−L, using one symmetric color scale.'))
    d.save(out/L('课堂展示.pptx','Class presentation.pptx'))
