from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from figures import read

from PIL import Image
INK='173541';GREEN='006F65';RUST='A8482F';MUT='506774';PALE='ECF3EE';WHITE='FFFFFF'
def slides(lang,out,S,T):
    zh=lang=='zh'
    L=lambda a,b:a if zh else b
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
    def picture(s,key,x=.7,y=1.72,w=11.95,h=4.18):
        img(s,key,x,y,w,h)
    def table(s,key,x,y,w,h,size=15,rows=None):
        header,data=T[key]
        tab(s,header,data if rows is None else rows,x,y,w,h,size)
    def margin(s,x,y,w,title,body):
        tx(s,x,y,w,.48,title,19,GREEN,True)
        tx(s,x,y+.52,w,1.57,body,18,INK)
    notes=[]
    for idx,(heading,speech,line) in enumerate(S,1):
        kicker=L('金融经济学   /   中国 A 股','Financial Economics   /   Chinese A shares')
        if idx==1:kicker=L('共同下跌风险与低波动投资策略——基于中国 A 股的实证研究','Co-distress Risk and Low-Volatility Investment Strategies: Evidence from the Chinese A-Share Market')
        s=base(kicker,heading,speech)
        notes.append((heading,speech))
        if idx==1:
            margin(s,.78,2.36,3.65,L('投资者的选择','The investor’s choice'),L('已有一篮子股票。现在可以增加 A 或 B，哪只股票能在坏日分担损失？','You hold a portfolio and can add A or B. Which helps when existing holdings lose?'))
            picture(s,'loss_timing',4.5,1.76,8.0,3.98)
        elif idx==2:picture(s,'stock_pair')
        elif idx==3:
            picture(s,'signal_example',.68,1.78,8.35,4.15)
            margin(s,9.24,2.35,3.25,L('252 日窗口','252-day window'),L('各股自己的 10% 门槛。至少 200 个有效收益，窗口末日可观察。','Stock-specific 10% threshold. At least 200 valid returns and an observed final day.'))
        elif idx==4:
            row=T['coverage'][1][0]
            tx(s,.83,1.95,5.8,.95,row[2],50,INK,True,True)
            tx(s,6.64,1.95,5.8,.95,row[3],50,GREEN,True,True)
            tx(s,.86,3.02,5.4,.5,L('不同股票代码','Distinct stock tickers'),21)
            tx(s,6.69,3.02,5.4,.5,L('可排序股票月','Eligible stock-months'),21)
            tx(s,.86,4.32,11.4,1.06,L('沪深历史复权报价和形成月市值决定股票池；定价回归使用自建市场、规模、价值因子及外部中国 CH-3。','Historical adjusted prices and formation caps define the universe. Pricing uses local market, size and value factors and external China CH-3.'),21)
        elif idx==5:
            table(s,'stats',.67,1.92,5.97,3.92,12,T['stats'][1][:9])
            table(s,'stats',6.83,1.92,5.78,3.92,12,T['stats'][1][9:])
        elif idx==6:
            margin(s,.83,1.97,3.46,L('每个月末','At month-end'),L('按波动率分五层。层内按 S 分五组，各单元格市值加权。','Sort into five volatility bands. Rank S inside each band. Use cap weights inside cells.'))
            tx(s,.84,4.22,3.49,1.38,L('同列五层各占 20%，持有次月。','Each band gets 20% in a column portfolio. Hold for the following month.'),17,GREEN,True)
            picture(s,'grid_base',4.4,1.68,8.15,4.25)
        elif idx==7:
            picture(s,'pricing_bars',.66,1.78,7.22,4.08);table(s,'raw',8.06,2.01,4.56,3.43)
        elif idx==8:
            table(s,'alpha',.61,2.13,6.03,3.32,13)
            picture(s,'ff3_waterfall',6.78,1.79,5.91,3.86)
            tx(s,.65,1.65,6.0,.4,L('2001–2024　月 α（%）与六阶 HAC t','2001–24   Monthly alpha (%) and six-lag HAC t'),13,MUT)
        elif idx==9:
            picture(s,'v1_highlight',.62,2.02,4.3,3.50)
            picture(s,'state_tradeoff',4.98,1.79,7.73,4.13)
        elif idx==10:
            picture(s,'formation',.7,1.79,11.96,3.09)
            tx(s,.9,5.0,11.45,.76,L('月末形成 → 间隔一个月成交 → 持有一个月。每元买卖额均计费 10 bp。','Form at month-end → wait one month to trade → hold for one month. Charge 10 bp on buys and sells.'),18,MUT)
        elif idx==11:
            picture(s,'funded_nav',.55,1.72,7.55,4.2)
            perf=T['perf'][1];cost=T['cost'][1]
            rows=[[label,perf[0][i],perf[3][i]] for label,i in [(L('净年化 %','Net CAGR %'),2),(L('年波动 %','Ann. SD %'),3),('Sharpe',4),(L('回撤 %','Max DD %'),5)]]
            rows.append([L('终值','Wealth'),cost[0][3],cost[3][3]])
            tab(s,[L('指标','Measure'),'1.0','2.0'],rows,8.22,2.08,4.42,3.43,15)
        elif idx==12:
            table(s,'models',.63,1.95,6.64,2.72,14)
            active=read('course_evaluation')
            q=active.loc['middle-band'];r=active.loc['middle']
            tab(s,[L('整层对照','Matched band'),L('月差 %','Monthly %')],[[L('主动 FF3 α','Active FF3 α'),f'{q.FF3*100:.3f}'],[L('同风险 RAP 差','Matched-risk RAP'),f'{r.rap_minus_band*100:.3f}']],7.52,1.95,5.11,1.75,15)
            tx(s,7.61,4.05,4.95,1.28,'2013–2024  |  '+L('净年化','Net CAGR')+'\n2.0   '+T['robust'][1][1][1]+'%       1.0   '+T['robust'][1][1][2]+'%',20,INK,True)
        elif idx==13:
            tx(s,.83,1.82,4.72,.41,L('过去一年 · 个股','Look back · stocks'),18,GREEN,True)
            tx(s,.84,2.34,4.65,.9,L('用已经发生的共同坏日，决定月末股票排序。','Observed joint bad days determine a stock’s monthly rank.'),18)
            tx(s,.83,3.52,4.72,.41,L('未来一小时 · 行业','Look ahead · sectors'),18,GREEN,True)
            tx(s,.84,4.06,4.65,1.35,L('14:00 预测哪些行业会同时大幅波动，月内汇总后调整次月配置。','Forecast joint high volatility at 14:00 and aggregate the probabilities for next month’s allocation.'),18)
            picture(s,'three_sectors',5.78,1.86,6.94,3.88)
        elif idx==14:
            picture(s,'joint_network',.68,1.68,8.05,4.22)
            margin(s,8.97,2.03,3.64,L('256 种状态','256 possible states'),L('每个行业有承压和未承压两种状态。把包含同一行业对的状态概率相加。','Each sector has two possible states. Sum all state probabilities containing a given pair.'))
            tx(s,9.0,4.67,3.54,.77,L('月内汇总 → 下月配置','Pool within month → allocate next month'),16,GREEN,True)
        elif idx==15:
            picture(s,'sector_compare',.64,1.77,6.25,3.59)
            ai=T['ai'][1];tab(s,[L('配置','Rule'),'Sharpe',L('回撤 %','DD %'),L('压力月 %','Stress %')],[[r[0],r[3],r[4],r[5]] for r in ai],7.02,1.96,5.6,2.95,15)
            tx(s,.74,5.34,11.94,.51,L('A 历史低波动　　B 边际压力　　C 条件伯努利联合压力　　D PairMask 联合压力','A inverse volatility     B marginal risk     C conditional Bernoulli joint risk     D PairMask joint risk'),15,MUT)
        else:
            picture(s,'stock_pair',.65,1.94,6.4,3.76)
            tx(s,7.23,2.13,5.1,3.35,L('单只股票有多稳？\n\n整个账户亏损时，它与谁一起跌？\n\n未来的压力是否仍会落在同一组持仓？','How calm is the stock?\n\nWho loses alongside it when the account is down?\n\nWill the next stress event hit the same holdings?'),21,INK,True,True)
        takeaway(s,line)
    more=[
        ('grid',L('逐层端点价差的精度','Precision of the within-band spreads'),L('如果大家想核对热力图，最后两列把每一行左右端点相减并报告六阶 HAC t。五行同向，但每行精度不同。把这个定价排序带到持仓时，还得看费用。','To check the heat map, read the final two columns as the endpoint difference and its six-lag HAC t. The five signs agree but precision varies. Implementing the sort then raises the question of costs.')),
        ('cost',L('成交额和扣费后的财富','Trading and wealth after fees'),L('从交易的角度看，同样的 10 bp 对成交多的组合影响更大。按买卖绝对成交额计费，再计算期末财富。市场行是毛参考；持有哪只组合的答案还要看分期。','At 10 bp a portfolio that trades more pays more. Read traded value as buys plus sells and wealth after the fee. The market row is gross. We can also check whether performance survives changes in period and weighting.')),
        ('robust',L('改变时期、费用或权重','Change the period, fees or weighting'),L('每行比较同一条件下增强策略与整层的年化。后半段是观察过的历史时期，2025 年单列。费用增加时优势缩小，因此应按相同收费规则解释收益差。接下来还可问行业实验是否仅靠减仓。','Each row compares enhanced and traditional annual growth under the same specification. The later half had been seen during strategy design; 2025 is separate. Higher fees shrink the gain. A related question in sectors is whether less equity explains the result.')),
        ('budget',L('市场广度告警与恒定仓位','Breadth alerts versus constant equity'),L('这三行都用 D 的行业权重。动态组把至少四行业承压的概率转为减仓比例，恒定组只匹配同一期间的平均股票仓位。比较后两行有助于区分市场择时与单纯少持股票。它是短样本诊断，也是我们对投资增量保持谨慎的理由。','All rows use D’s sector weights. Dynamic exposure reduces equity by the chance of four or more stressed sectors. Constant exposure matches its sample-average equity. Compare those rows to distinguish timing from simply holding less stock. This short-window diagnostic qualifies the investment interpretation.'))]
    for key,heading,speech in more:
        s=base(L('备用页','Backup'),heading,speech)
        table(s,key,.72,1.9,11.88,4.65,15)
        notes.append((heading,speech))
    d.save(out/L('课堂展示.pptx','Class presentation.pptx'))
    (out/L('逐页讲稿.md','Speaker notes.md')).write_text('\n\n'.join(f'## {i}. {t}\n\n{n}' for i,(t,n) in enumerate(notes,1))+'\n',encoding='utf8')
