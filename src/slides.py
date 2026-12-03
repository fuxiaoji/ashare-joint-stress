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
    def panel(s,x,y,w,h,headline,body):
        shape(s,x,y,w,h,PALE);tx(s,x+.20,y+.22,w-.40,.55,headline,20,GREEN,True);tx(s,x+.20,y+.92,w-.40,h-1.03,body,17)
    def exhibit(s,key,rows=None,y=1.95,h=3.52):
        headers,all_rows=T[key]
        tab(s,headers,all_rows if rows is None else rows,.71,y,11.91,h,15)
    def three(s,items):
        for j,(heading,detail) in enumerate(items):
            panel(s,.72+4.05*j,2.06,3.82,3.32,heading,detail)
    notes=[]
    for i,(heading,speech,line) in enumerate(S):
        s=base(L('金融经济学  /  中国 A 股','Financial Economics  /  Chinese A shares'),heading,speech)
        context={
            2:L('股票数按代码去重；定价 2001.01–2024.12，多头 2001.02–2024.12。','Distinct tickers across Jan 2001–Dec 2024 (pricing) and Feb 2001–Dec 2024 (funded).'),
            5:L('2001–2024　｜　S 为比例、σ 为日波动、其他为月收益，均以 % 表示。','2001–24   |   S is a share, σ daily volatility and other rows monthly returns, all in %.'),
            7:L('2001.01–2024.12　｜　各模型月 α（%）和六阶 HAC t。','Jan 2001–Dec 2024   |   Monthly alpha (%) and six-lag HAC t-statistics.'),
            8:L('2001.02–2024.12　｜　市场列为毛收益；组合按每元成交额扣费 10 bp。','Feb 2001–Dec 2024   |   Market shown gross. Portfolios pay 10 bp per unit traded.'),
            10:L('左：2001.02–2024.12 月 α（%）；右：中间三组与整层的净年化（%）。','Left: monthly alpha (%) in Feb 2001–Dec 2024. Right: net annual growth (%) by period.'),
            12:L('2024.02–2025.12　｜　满仓、10 bp；A 低波动、B 边际、C 条件伯努利、D PairMask。','Feb 2024–Dec 2025 | Full equity, 10 bp. A inverse vol, B marginal, C conditional Bernoulli, D PairMask.')}
        if i in context:tx(s,.74,1.59,11.9,.30,context[i],12,MUT)
        notes.append((heading,speech))
        if i==0:
            three(s,[('H1',L('同样波动率的股票，共同下跌有无收益补偿？','Does shared downside earn compensation at similar volatility?')),('H2',L('最低波动层内，持有中间三组能否改善表现？','Can a middle-exposure portfolio improve on the whole calm band?')),('H3',L('预测行业组合的压力，能否改善下一月配置？','Can joint stress forecasts improve the following month’s allocation?'))])
        elif i==1:
            three(s,[(L('单股','One stock'),L('自身波动率衡量损失幅度的分散程度。','Own volatility measures dispersion of individual returns.')),(L('已有持仓','Other holdings'),L('目标股亏损时，还有几只股票也处于自己的坏日？','On its bad days, how many peers also reach their own lower tail?')),(L('投资者','Investor'),L('当组合一起亏损，额外损失的边际效用成本更高。','When the portfolio is already down, another loss costs more in marginal utility.'))])
        elif i==2:exhibit(s,'coverage',h=2.65)
        elif i==3:img(s,'signal_example',.72,1.88,11.85,3.85)
        elif i==4:
            three(s,[(L('①　形成月末','1   Formation'),L('252 日历史 → 自身波动五层 → 各层按 S 再分五组。','252-day history → five volatility bands → five co-distress groups per band.')),(L('②　定价组合','2   Pricing'),L('各层同号组等比例汇总，层内市值加权，持有次月。','Combine like-ranked groups across bands. Use value weights inside cells and hold next month.')),(L('③　资金组合','3   Funded sleeve'),L('最低波动层保留中间三组，市值平方根加权，间隔一个月入场。','Pool the middle three groups in the calm band. Weight by square-root cap and wait one month to enter.'))])
        elif i==5:exhibit(s,'stats',T['stats'][1][:3]+T['stats'][1][8:10],h=3.4)
        elif i==6:img(s,'pricing_bars',.67,2.0,7.15,3.52);tab(s,*T['raw'],8.02,2.0,4.60,3.52,14)
        elif i==7:exhibit(s,'alpha')
        elif i==8:exhibit(s,'perf')
        elif i==9:img(s,'funded_nav',.66,1.83,12.0,4.0)
        elif i==10:
            tab(s,*T['models'],.65,2.05,6.18,3.2,14)
            tab(s,T['robust'][0],T['robust'][1][:3],7.03,2.05,5.64,3.2,14)
        elif i==11:img(s,'joint_network',.65,1.87,7.0,3.83);panel(s,7.77,2.08,4.82,3.33,L('八个行业，256 种状态','8 sectors, 256 states'),L('每个 14:00 预测未来一小时。先累加共同承压概率，再除以目标行业各日边际概率之和的七倍。','At 14:00 forecast the next hour. Sum pair probabilities over peers and dates, then divide by seven times the sum of target-sector marginals.'))
        elif i==12:exhibit(s,'ai')
        else:
            three(s,[('H1',L('端点价差方向一致，规模暴露与定价基准影响结论。','Endpoint spreads agree in sign. Size and the benchmark affect pricing inference.')),('H2',L('全期净值较高，后半段整层略占优。','Higher full-period wealth. The full band leads slightly in the later half.')),('H3',L('可区分行业风险搭配，额外投资收益仍待检验。','Joint stress distinguishes sector pairs. Incremental investment gains remain unresolved.'))])
        if i==0:
            line=L('全市场高减低月均 '+T['raw'][1][-1][1]+'%；多头净年化 '+T['perf'][1][3][2]+'%，整层 '+T['perf'][1][0][2]+'%。','Monthly pricing spread '+T['raw'][1][-1][1]+'%. Net funded CAGR '+T['perf'][1][3][2]+'% vs '+T['perf'][1][0][2]+'% for the full band.')
        if i==10:
            tx(s,.75,5.41,11.82,.40,L('定价组合再匹配市值：15 层全市场排序的 FF3 α 仍不精确，见报告第 9 页。','Pricing control: matching on size within each volatility band still leaves imprecise FF3 alpha (report p. 9).'),13,MUT)
        takeaway(s,line)
    backups=[
        ('grid',L('五个波动层 × 五个同跌暴露组','Five volatility bands × five co-distress groups'),L('表内是 2001–2024 年月均收益率（%）。看每一行的端点，再看中间组；最后一列为六阶 HAC t。','Cells are mean monthly returns (%) in 2001–24. Compare the endpoints and then the intermediate cells. The last column gives six-lag HAC t-statistics.')),
        ('cost',L('成交额、净值与定价模型','Trading, wealth and alpha'),S[9][1]),
        ('stress',L('同一批压力月份中的损失','Losses in the same stress months'),L('压力月份是按市场超额收益事后划出的最弱十分位数。各列用同一批 29 个压力月份和其余月份计算月均收益率。','Stress months are the bottom market decile ex post. Every portfolio is compared in the same 29 stress months and in all other months. Values are mean monthly returns in percent.')),
        ('robust',L('成本、权重和分期','Fees, weighting and subperiods'),S[10][1]),
        ('budget',L('动态告警与恒定仓位','Dynamic alerts and constant equity'),L('满仓、告警减仓和同平均仓位三组均使用 D 的行业权重。恒定仓位用整段期间的均值，是帮助理解择时效应的事后检验。','All three portfolios use D sector weights. Constant exposure uses the sample mean of the alert allocation. Treat it as an ex-post timing diagnostic.'))]
    for key,heading,speech in backups:
        s=base(L('备用页','Backup'),heading,speech);notes.append((heading,speech))
        if key=='grid':
            tab(s,*T[key],.65,1.96,6.58,3.28,12);img(s,'grid',7.37,1.92,5.22,3.43)
        else:exhibit(s,key)
        takeaway(s,L('详细定义与完整统计见纸质报告。','Definitions and full estimates are in the printed report.'))
    for part,rows in enumerate([T['stats'][1][:9],T['stats'][1][9:]],1):
        heading=L('表 1　描述性统计','Table 1. Descriptive statistics')+f' ({part}/2)'
        speech=S[5][1]+' '+S[5][2];s=base(L('备用页','Backup'),heading,speech);exhibit(s,'stats',rows,h=4.00);notes.append((heading,speech))
    d.save(out/L('课堂展示.pptx','Class presentation.pptx'))
    (out/L('逐页讲稿.md','Speaker notes.md')).write_text('\n\n'.join(f'## {i}. {t}\n\n{speech}' for i,(t,speech) in enumerate(notes,1))+'\n',encoding='utf8')
