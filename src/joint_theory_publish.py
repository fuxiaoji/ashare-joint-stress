"""Build new bilingual report, slide deck and speaker scripts; older editions are kept."""
import json
from pathlib import Path
import shutil
import numpy as np
import pandas as pd
from PIL import Image
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches, Pt as PowerPt
from pptx.dml.color import RGBColor as PowerRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

from classroom import materials, read
from joint_theory_story import story
from joint_theory_figures import draw

ROOT=Path(__file__).resolve().parents[1]
INK,TEAL,GRAY,PALE,GOLD="183747","007A71","60737B","E8F1EE","D28F37"


def tables(lang):
    L=lambda a,b:a if lang=="zh" else b
    T=materials(lang)
    T["stats_signals"]=(T["stats"][0],T["stats"][1][:3])
    T["stats_returns"]=(T["stats"][0],T["stats"][1][3:])
    labels={"historical":L("历史经验","Historical"),"independent":L("独立边际","Independent"),
            "cb":L("条件伯努利","Cond. Bernoulli"),"pm":"PairMask"}
    order=list(labels)
    scores=read("bridge_scores").set_index(["model","weights"])
    T["bridge_scores"]=( [L("模型","Model"),L("权重","Weights"),"Pair Brier","E[Z²] MSE","P(Z≥.5) Brier",L("预测/实际%","Pred./obs.%")],
        [[labels[name],L("等权","Equal") if w=="equal" else L("逆波动","Inv. vol"),
          *[f"{scores.loc[(name,w),k]:.5f}" for k in ["pair_brier","second_mse","alarm_brier"]],
          f"{100*scores.loc[(name,w),'alarm']:.2f}/{100*scores.loc[(name,w),'event']:.2f}"]
          for w in ["equal","inverse_vol"] for name in order])
    allocation=read("bridge_allocation").query("panel=='composite'").set_index("model")
    realized=read("bridge_realized").set_index("model")
    old=read("ai_summary").query("panel=='composite' and budget=='full'").set_index("method")
    names={"A":L("逆波动基准","Inverse-vol base"),"B":L("边际调权","Marginal tilt"),
           "C":L("条件平均调权","CB mean tilt"),"D":L("PairMask平均","PairMask mean"),**labels}
    rows=[]
    for k,n in names.items():
        x=old.loc[k] if k in old.index else allocation.loc[k]
        z=realized.loc[k]
        rows.append([n,f"{100*x.cagr:.2f}",f"{100*x.vol:.2f}",f"{x.sharpe:.2f}",f"{100*x.mdd:.2f}",
                     f"{z.realized_second:.5f}",f"{100*z.realized_half:.2f}",f"{100*x.turnover:.2f}"])
    T["bridge_alloc"]=([L("配置","Allocation"),"CAGR %",L("波动%","Vol %"),"Sharpe","DD %","Z²",L("半数%","Half %"),L("成交%","Turn %")],rows)
    active=read("course_evaluation").set_index("portfolio")
    T["active"]=([L("组合","Portfolio"),L("净月均%","Net mean %"),"t","FF3 α %","t","CH3 α %","t"],
      [[name,f"{100*active.loc[k,'net_mean']:.3f}",f"{active.loc[k,'net_t']:.2f}",f"{100*active.loc[k,'FF3']:.3f}",
        f"{active.loc[k,'FF3_t']:.2f}",f"{100*active.loc[k,'CH3']:.3f}",f"{active.loc[k,'CH3_t']:.2f}"]
       for k,name in [("band",L("整层","Full band")),("middle",L("中间三组","Middle three")),("middle-band",L("主动收益","Active"))]])
    return T


def build(lang):
    zh=lang=="zh"; L=lambda a,b:a if zh else b
    out=ROOT/"deliverables"/lang/"joint_risk"
    figure=out/"figures"
    figure.mkdir(parents=True,exist_ok=True)
    for name in ["signal_example","range","grid","ff3_waterfall","state_tradeoff","funded_nav","formation","years","forest"]:
        shutil.copyfile(ROOT/"deliverables"/lang/"figures"/(name+".png"),figure/(name+".png"))
    draw(lang,figure)
    T=tables(lang)
    pages=story(lang)
    title=L("超越个体波动率：联合风险的资产定价与投资组合管理","Beyond Volatility: Joint Risk, Asset Pricing and Portfolio Allocation")
    subtitle=L("基于中国 A 股的实证研究","Evidence from the Chinese A-Share Market")
    report=Document()
    section=report.sections[0]
    section.page_width=Cm(21);section.page_height=Cm(29.7)
    section.left_margin=section.right_margin=Cm(1.95)
    section.top_margin=Cm(1.65);section.bottom_margin=Cm(1.7)
    normal=report.styles["Normal"]
    normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.16
    def font(run,size=11,color=INK,bold=False,mono=False):
        family="Consolas" if mono else L("宋体","Cambria")
        run.font.name=family
        run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"),family)
        run.font.size=Pt(size);run.font.bold=bold;run.font.color.rgb=RGBColor.from_string(color)
    def paragraph(s,size=11,color=INK,bold=False):
        p=report.add_paragraph();font(p.add_run(s),size,color,bold);return p
    def heading(s,size=16):
        p=paragraph(s,size,TEAL,True);p.paragraph_format.keep_with_next=True;return p
    def image(name,w=16.0):
        p=report.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(figure/(name+".png")),width=Cm(w))
        return p
    def table(key):
        h,rows=T[key]
        t=report.add_table(rows=0,cols=len(h));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=True
        for i,row in enumerate([h]+rows):
            tr=t.add_row();pr=tr._tr.get_or_add_trPr();pr.append(OxmlElement("w:cantSplit"))
            if i==0:pr.append(OxmlElement("w:tblHeader"))
            for j,s in enumerate(row):
                c=tr.cells[j];p=c.paragraphs[0];p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(3);p.paragraph_format.line_spacing=1
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT if j==0 else WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = i < len(rows)
                font(p.add_run(str(s)),8.2 if len(h)>6 else 9,"FFFFFF" if i==0 else INK,i==0)
                cpr=c._tc.get_or_add_tcPr();sh=OxmlElement("w:shd");sh.set(qn("w:fill"),INK if i==0 else ("F0F5F3" if i%2 else "FFFFFF"));cpr.append(sh)
        return t
    font(section.header.paragraphs[0].add_run(L("金融经济学课程项目   /   联合风险","Financial Economics   /   Joint risk")),8,GRAY)
    footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    font(footer.add_run(L("西南财经大学  ·  ","SWUFE  ·  ")),8,GRAY)
    fld=OxmlElement("w:fldSimple");fld.set(qn("w:instr"),"PAGE");footer._p.append(fld)
    paragraph(L("金融经济学 · 实证研究报告","FINANCIAL ECONOMICS · EMPIRICAL REPORT"),12,TEAL,True)
    paragraph(title,24,INK,True);paragraph(subtitle,15,GRAY)
    heading(L("摘要","Abstract"),13)
    paragraph(L("本文研究联合风险信息的经济价值。2001–2024年沪深股票实证显示，控制波动率层构成后，高共同下跌暴露股票的平均收益较高，但风险补偿对定价基准敏感。探索性中间三组筛选提高全期净年化收益至10.84%，高于传统低波动层9.73%，同时提高波动率。两套八行业面板的同标签桥梁实验进一步检验完整联合预测。PairMask 显著降低滚动历史法的预测误差，较条件伯努利的边际改善较小，独立边际在部分评分领先。完整联合概率配置降低实现承压集中程度，但月度投资回报低于传统基准。结果说明联合风险的价值取决于风险定义、预测目标与配置约束。",
        "This study examines the economic value of joint risk information. Chinese A-share data for 2001–2024 show higher average returns for high co-distress exposure after controlling volatility-band composition, with benchmark-sensitive pricing conclusions. An exploratory middle-three screen increases full-period net CAGR to 10.84% versus 9.73% for a traditional low-volatility band, with greater volatility. A same-label bridge across two eight-sector panels evaluates complete joint forecasts. PairMask substantially reduces rolling-history forecasting errors, offers small gains over conditional Bernoulli, and trails independence on some scores. Direct joint-law allocation lowers realized stress concentration but delivers lower monthly-investment returns than the conventional benchmark. The economic value depends on the definition, forecasting objective and allocation constraints."))
    paragraph(L("研究路线：组合理论 → 历史联合风险 → 数据与定价 → 风险收益权衡 → 联合状态预测 → 投资组合风险配置","Research path: portfolio theory → historical joint risk → data and pricing → risk–return trade-off → joint-state forecasts → allocation"),11,TEAL,True)
    image("research_map",16)
    image("portfolio_choice",13)
    paragraph(L("研究问题：联合风险能否独立解释股票收益？完整的风险搭配信息在组合管理中有何价值？","Questions: Does joint risk independently explain stock returns? What is the value of knowing complete risk pairings for portfolio management?"))
    chapter=[
       (L("一、联合风险与投资组合理论","1. Joint risk and portfolio theory"),[1,2,3]),
       (L("二、历史联合风险的度量","2. Measuring historical joint risk"),[4]),
       (L("三、数据与描述性统计","3. Data and descriptive statistics"),[5]),
       (L("四、联合风险的资产定价检验","4. Pricing joint risk"),[6,7,8]),
       (L("五、联合风险与低波动组合构建","5. Joint risk and the low-volatility portfolio"),[9,10]),
       (L("六、历史度量的局限与联合概率预测","6. From historical measures to joint-law forecasts"),[11,12,13]),
       (L("七、PairMask 与投资组合风险管理","7. PairMask and portfolio risk management"),[14,15,16]),
       (L("八、经济价值与局限","8. Economic value and limitations"),[17])]
    for chapter_index,(ct,indices) in enumerate(chapter):
        if chapter_index == 0:report.add_page_break()
        heading(ct)
        for i in indices:
            page=pages[i]
            heading(page["title"],12);paragraph(page["note"])
            if i==4:
                paragraph("Sᵢ = (1/|Dᵢ|) Σd∈Dᵢ [Σj≠i Iⱼd / (Nᵈ−1)]",13,TEAL,True)
            if i==8:
                paragraph("rₚ,t − RFₜ = αₚ + βM MKTₜ + βS SMBₜ + βV HMLₜ + εₚ,t",12,TEAL,True)
            if i==12:
                paragraph("P(X=x | h) = P(K=|x| | h) × P(X=x | K=|x|, h)",12,TEAL,True)
                image("actual_states",14.5)
                paragraph(L("冻结研究的完整预测实验含额外2026年原始面板，五个面板年度中相对直接联合分类的联合对数损失降低3.03%–5.77%，相对神经自回归6.41%–18.05%。替代面板中，相同广度的条件伯努利对照改善0.51%–0.63%，两块揭示相较同权重一块退出改善0.08%–0.16%。本课程的新增实验单独锁定2024–25年14:00预测，使用组合风险评分，研究范围与目标均不同。","The frozen forecasting study includes an additional 2026 original-panel evaluation. Across five panel-years, joint log loss falls 3.03%–5.77% versus direct joint classification and 6.41%–18.05% versus neural autoregression. On the replacement panel, gains over the count-matched conditional Bernoulli are 0.51%–0.63%; two-block exit improves over identical-weight one-block exit by 0.08%–0.16%. The new course experiment focuses separately on 14:00 predictions in 2024–25 and portfolio-level scores."))
            if i==13:
                image("state_law",14.5)
            if page["visual"] and i not in [13,14,17,5]:
                image(page["visual"],14.4 if i in [1,2,6,7] else 15.6)
                paragraph(L("图示来源：","Exhibit source: ")+(L("教学假设。","Hypothetical example.") if page["visual"] in ["four_sectors","correlation","signal_example","double_sort"] else L("小组模型结构或实测结果。","Group model specification or empirical results.")),8,GRAY)
            for key in page["tables"]:
                heading({"stats_signals":L("排序变量与个股收益","Signals and stock returns"),
                    "coverage":L("样本覆盖","Sample coverage"),"raw":L("原始月收益与t","Raw monthly returns and t"),
                    "alpha":L("定价模型截距与t","Alphas and t-statistics"),
                    "bridge_scores":L("预测误差（越低越好）","Probability errors (lower is better)"),
                    "bridge_alloc":L("真实配置风险与绩效","Realized allocation risk and performance")}.get(key,L("实证结果","Empirical results")),10)
                table(key)
            if i==5:
                heading(L("组合收益与因子分布（所有列为百分比）","Portfolio returns and factor distributions (percent)"),10);table("stats_returns")
                paragraph(L("市值是形成月可见总市值，收益因子用滞后信息构建。自建FF3的SMB与HML使用6月规模、上年12月账面市值比代理的独立2×3排序；中国CH-3从作者维护的数据库读取。归档包含停报股票，但缺少完整历史ST标志和退市回收值。","Formation-month capitalization is observable at formation. The local FF3 uses independent June size and previous December book-to-market proxy 2×3 sorts; CH-3 comes from the authors' factor database. The archive includes discontinued stock series, while full historical ST flags and liquidation recoveries are unavailable."))
            if i==3:
                paragraph(L("Bali、Cakici和Whitelaw（2014）以及Kelly与Jiang（2014）将尾部状态与预期收益联系起来，Chabi-Yo等（2018）考察崩盘敏感度。这些结果支持从不利状态出发构造特征，但本研究关注有限阈值下共同承压的条件比例。低波动异常则提示风险补偿与传统总波动并不总能一一对应（Frazzini与Pedersen，2014；Blitz等，2021）。故设计同波动层内的第二重排序，随后以Fama–French（1993）及Liu等（2019）的中国因子模型衡量风险调整收益。","Bali, Cakici and Whitelaw (2014) and Kelly and Jiang (2014) connect tail states to expected returns, while Chabi-Yo et al. (2018) study crash sensitivity. Their work motivates characteristics defined in adverse states; here we examine a finite-threshold conditional peer share. The low-volatility anomaly also suggests a complex relation between conventional total volatility and compensation (Frazzini and Pedersen, 2014; Blitz et al., 2021). We therefore use a second sort within volatility bands and then evaluate risk-adjusted returns with Fama–French (1993) and the Chinese factor model of Liu et al. (2019)."))
            if i==10:
                heading(L("策略主动收益和收益归因","Active return and factor attribution"),10);table("active");table("models");table("cost")
                image("risk_return",14)
                image("formation",14)
                paragraph(L("FF3+LVOL 下中间三组 Alpha 降至0.076%（t=0.82）。LVOL为与策略实施时点相匹配的低减高波动毛收益价差。统计量使用六阶Newey–West HAC，不能将单独多头alpha与H−L的alpha混同。","Adding LVOL lowers the middle-rule alpha to 0.076% (t=0.82). LVOL is the execution-timed gross low-minus-high own-volatility factor. Inference uses six-lag Newey–West HAC; the funded long-only alpha differs from spread alpha."))
            if i==15:
                paragraph(L("相同权重的两个模型若共享K的分布，则等权组合中Z=K/8，E[Z²]及P(Z≥.5)完全相同。有不等权时身份信息才可能改变这些预测。样本按两套面板共享日期，968是面板日而不是独立交易日。","For equal weights, Z=K/8. Models with the same K law must produce identical E[Z²] and P(Z≥.5). With unequal weights, sector identities can change these predictions. The panels share calendar dates: 968 panel-days are not 968 independent days."))
                paragraph(L("484个共同交易日、10日移动区块的3,000次重抽样显示，逆波动组合半数资金承压Brier改善（对照减PairMask）相对历史法为0.01924，95%区间[0.00563, 0.03806]；相对条件伯努利0.000179，[0.000045, 0.000315]；相对独立边际 −0.000841，[−0.002091, 0.000594]。","A 3,000-draw moving-block bootstrap on 484 common dates (ten-day blocks) yields an inverse-volatility event Brier improvement (reference minus PairMask) of 0.01924 over history, 95% interval [0.00563, 0.03806]; 0.000179 over conditional Bernoulli [0.000045, 0.000315]; and −0.000841 over independence [−0.002091, 0.000594]."))
                image("bridge_calibration",15)
                paragraph(L("分箱边界事前固定为0、2.5%、5%、10%、20%、40%、100%，右图报告各箱样本数量；低频箱估计存在较大不确定性。","Fixed probability bin edges are 0, 2.5%, 5%, 10%, 20%, 40% and 100%; the right panel displays counts. Sparse bins have substantial uncertainty."),9,GRAY)
            if i==16:
                paragraph(L("实现Z²与半数资金承压率来自924个持有面板日，使用月初形成的行业权重保持固定进行风险计算，不包含月内价格漂移；两面板组合的资金收益来自23个月。训练标签固定；60日窗、±5个百分点偏离、满仓、10bp及优化目标先于本轮评分确定。旧方法依据平均条件暴露调权，新方法直接计算二阶联合概率矩阵。缺报价无法实施部分按原规则留现金；历史法高收益并不意味着预测更准确。","Realized Z² and half-stress rates use 924 holding panel-days with fixed formation weights, without intramonth price drift; composite returns cover 23 months. Labels are fixed; the 60-day lookback, ±5-point tracking band, fully invested target, 10 bp and objective were set before computing these results. Former methods tilt by average conditional exposure; new methods directly use the pair moment matrix. Missing execution quotes leave cash under the original convention. Historical-law returns do not imply more accurate probability forecasts."))
            if i==17:
                paragraph(L("可检验的三种结论应分开：风险定价依赖所选模型，风险预测可在同事件上公平比较，风险配置效果还受回报分布和交易约束影响。后续需扩大八行业成分与股票面板，补充历史ST/退市回收值及点时行业分类，避免把样本覆盖等同于完整市场。","Keep three conclusions distinct: risk pricing depends on the benchmark, forecasts can be compared on identical outcomes, and allocation effects also depend on returns and trading constraints. Wider point-in-time industry baskets and historical ST/delisting information would improve coverage."))
    if not zh:report.add_page_break()
    heading(L("参考文献与数据来源","References and data sources"))
    for q in json.loads((ROOT/"literature/sources.json").read_text(encoding="utf8")):
        paragraph(f"{q['authors']} ({q['year']}). {q['title'].strip('*')}. {q['journal']}. doi.org/{q['doi']}",9)
    paragraph(L("数据：本地沪深A股日线及2019–2025五分钟行情档案；Mingshi中国股票因子数据库；金融经济学课程第1–6讲；小组冻结PairMask行业研究及本次回放。","Data: local daily and 2019–2025 five-minute A-share archives; Mingshi China equity factor database; Financial Economics lectures 1–6; frozen PairMask sector study and current replay."),9)
    report.add_page_break();heading(L("附录 A  真实数据与组员贡献","Appendix A  Actual data and contributions"))
    sn=read("snapshot")
    T["snapshot"]=(["code","S %","σ %","V","CD","Cap (10k CNY)","Return %"],
      [[x.code,f"{100*x.score:.2f}",f"{100*x.vol:.2f}",int(x.vbin),int(x.group),f"{x.cap:,.0f}",f"{100*x.raw:.2f}"] for x in sn.itertuples()])
    paragraph(L("2023年12月形成，2024年1月实际复权收益；按代码排序12行。","End-Dec 2023 formation, realized Jan 2024 adjusted return; twelve rows by ticker."))
    table("snapshot")
    T["contributions"]=([L("姓名","Name"),L("学号","Student ID"),L("具体分工","Specific tasks"),L("编程负责人","Programming lead"),L("贡献%","Share %")],[["","","","",""] for _ in range(5)])
    paragraph(L("由小组成员在提交前如实填写；贡献百分比合计100%。","Complete with actual contributions before submission; shares must sum to 100%."))
    table("contributions")
    report.add_page_break();heading(L("附录 B  主要程序","Appendix B  Main analysis code"))
    excerpts=[("daily_signal.py","        x=x[:,keep]","        rows.append"),("portfolios.py","        d['vbin']", "        if hold<="),
              ("joint_bridge.py","def optimize(matrix, baseline):","def run():")]
    for filename,start,end in excerpts:
        src=(ROOT/"src"/filename).read_text(encoding="utf8");part=src[src.index(start):src.index(end,src.index(start))].strip()
        heading(filename,11);p=report.add_paragraph();p.paragraph_format.line_spacing=1;font(p.add_run(part),7.5,INK,False,True)
    paragraph(L("完整复现：src/daily_signal.py，src/portfolios.py，src/implementation.py，src/joint_bridge_replay.py，src/joint_bridge.py；结果位于results目录。","Full reproduction: src/daily_signal.py, src/portfolios.py, src/implementation.py, src/joint_bridge_replay.py, src/joint_bridge.py; tables in results."),9)
    report.save(out/"Joint_Risk_Report.docx")

    # Classroom deck shares the verified tables and the exact lecture argument above.
    deck=Presentation();deck.slide_width=Inches(13.333);deck.slide_height=Inches(7.5)
    blank=deck.slide_layouts[6]
    def text(s,x,y,w,h,txt,size=20,color=INK,bold=False):
        v=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
        tf=v.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.025);tf.margin_top=tf.margin_bottom=Inches(.01)
        p=tf.paragraphs[0];r=p.add_run();r.text=txt;r.font.name=L("微软雅黑","Calibri");r.font.size=PowerPt(size);r.font.bold=bold;r.font.color.rgb=PowerRGB.from_string(color)
        return v
    def rect(s,x,y,w,h,color):
        z=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));z.fill.solid();z.fill.fore_color.rgb=PowerRGB.from_string(color);z.line.fill.background()
    def base(title,note):
        s=deck.slides.add_slide(blank)
        rect(s,.6,.44,.09,.38,TEAL);text(s,.8,.45,11,.35,L("金融经济学  /  联合风险","FINANCIAL ECONOMICS  /  JOINT RISK"),13,TEAL,True)
        text(s,.63,.95,12.1,.82,title,30,INK,True)
        rect(s,.65,7.02,12,.014,"BDD0CD")
        text(s,.65,7.13,10,.24,L("中国 A 股  ·  日线 2001–24  /  分时 2024–25","Chinese A shares · daily 2001–24 / intraday 2024–25"),10,GRAY)
        text(s,12.12,7.10,.48,.3,str(len(deck.slides)),11,GRAY)
        s.notes_slide.notes_text_frame.text=note
        return s
    def picture(s,key,x,y,w,h):
        p=figure/(key+".png")
        with Image.open(p) as im:ratio=im.width/im.height
        width=min(w,h*ratio);height=width/ratio
        s.shapes.add_picture(str(p),Inches(x+(w-width)/2),Inches(y+(h-height)/2),width=Inches(width),height=Inches(height))
    def table_slide(s,key,x,y,w,h,sz=15,subset=None):
        hds,rows=T[key]
        if subset is not None:rows=rows[subset]
        t=s.shapes.add_table(len(rows)+1,len(hds),Inches(x),Inches(y),Inches(w),Inches(h)).table
        if len(hds)>5:
            t.columns[0].width=Inches(w*.23)
            for j in range(1,len(hds)):t.columns[j].width=Inches(w*.77/(len(hds)-1))
        for i,row in enumerate([hds]+rows):
            for j,val in enumerate(row):
                c=t.cell(i,j);c.vertical_anchor=MSO_ANCHOR.MIDDLE;c.margin_left=c.margin_right=Inches(.03);c.margin_top=c.margin_bottom=0
                c.fill.solid();c.fill.fore_color.rgb=PowerRGB.from_string(INK if i==0 else (PALE if i%2 else "FFFFFF"))
                c.text=str(val);p=c.text_frame.paragraphs[0];p.alignment=PP_ALIGN.CENTER
                for r in p.runs:r.font.name=L("微软雅黑","Calibri");r.font.size=PowerPt(sz);r.font.bold=i==0;r.font.color.rgb=PowerRGB.from_string("FFFFFF" if i==0 else INK)
    scripts=[]
    def add(title,note):
        scripts.append((title,note));return base(title,note)
    for i,p in enumerate(pages):
        s=add(title if i==0 else p["title"],p["note"])
        if i in [0,1,11,17]:
            picture(s,"portfolio_choice" if i==0 else "four_sectors",.7,1.82,8.45,4.85)
            if i==0:lead=L("四个行业\n如何有效分散？","Four sectors\nHow to diversify?")
            elif i==11:lead=L("K = 2\nSᵢ = 1/3\n两市场完全相同","K = 2\nSᵢ = 1/3\nSame in both markets")
            elif i==17:lead=L("风险补偿\n风险预测\n风险配置","Risk pricing\nRisk forecasting\nRisk allocation")
            else:lead=L("钢铁 × 通信\n50% vs 0%","Steel × telecom\n50% vs 0%")
            text(s,9.43,2.4,3.15,2.75,lead,28,TEAL,True)
            text(s,9.43,5.33,3.2,.78,L("教学假设 · 边际均 50%","Hypothetical · all marginals 50%"),15,GRAY)
        elif i==2:
            picture(s,"correlation",.6,1.9,8.4,4.75)
            text(s,9.1,2.3,3.5,1.1,"σₚ² = Σwᵢ²σᵢ²\n+ 2ΣwᵢwⱼCovᵢⱼ",25,TEAL,True)
            text(s,9.1,4.12,3.5,1.5,L("自身风险 + 共同变动\n组合相关性决定分散化效果","Own variance + comovement\nDependence determines diversification"),20)
        elif i==3:
            rect(s,.85,2.0,5.85,3.7,PALE)
            text(s,1.12,2.36,5.3,1.25,L("风险厌恶\n财富越低，额外损失越昂贵","Risk aversion\nLosses cost more when wealth is low"),27,TEAL,True)
            text(s,1.12,4.1,5.1,1.1,L("边际效用与状态依赖","Marginal utility & adverse states"),21)
            text(s,7.2,2.35,5.3,.9,"E[mR] = 1",37,INK,True)
            text(s,7.2,3.8,5.1,2.05,L("风险溢价来自收益在不利状态下的表现。\n检验：同波动层内，高共同下跌暴露是否获得更高回报？","Risk compensation depends on returns in adverse states.\nDo high co-distress stocks earn more within the same volatility band?"),22)
        elif i==4:
            picture(s,"signal_example",.6,1.9,8.1,4.7)
            text(s,8.95,2.2,3.7,1.6,L("252 日历史\n10% 门槛\n至少 200 个收益","252 trading days\n10% cutoff\n200 valid returns"),24,TEAL,True)
            text(s,8.95,4.5,3.65,1.5,L("观察到的同伴才进入分母。","Only observed peers enter each denominator."),19)
        elif i==5:
            text(s,.75,1.86,12,.72,L("5,333 只股票   ·   288 个月   ·   644,307 个股票月","5,333 stocks   ·   288 months   ·   644,307 stock-months"),27,TEAL,True)
            table_slide(s,"stats_signals",.8,2.78,11.7,2.0,18)
            text(s,.85,5.3,11.6,1.0,L("S 中位数 35.37%  |  均值 36.23%   ·   所列统计以百分比呈现","Median S 35.37%  |  Mean 36.23%   ·   Statistics shown in percent"),22,INK,True)
        elif i==6:
            picture(s,"double_sort",.65,1.88,12,4.9)
        elif i==7:
            picture(s,"grid",.7,1.85,7.4,4.85)
            table_slide(s,"raw",8.05,2.25,4.65,3.65,15)
        elif i==8:
            picture(s,"ff3_waterfall",.6,1.8,7.1,4.85)
            text(s,8.0,2.3,4.7,1.35,"FF3 α  −0.021%\nCH-3 α  +0.405%",28,TEAL,True)
            text(s,8.0,4.2,4.6,1.6,L("模型决定无法解释的部分。\n下一页保留各组合全部估计。","The model determines the unexplained part.\nFull portfolio estimates follow."),20)
        elif i==9:
            picture(s,"state_tradeoff",.65,1.85,8.7,4.8)
            text(s,9.6,2.35,3.1,1.65,L("坏月亏损\n−8.82%\n−11.63%","Bad-month loss\n−8.82%\n−11.63%"),24,TEAL,True)
            text(s,9.6,4.55,3.0,1.55,L("最低与最高暴露组\n29 个压力月","Low vs high exposure\n29 stress months"),17,GRAY)
        elif i==10:
            picture(s,"funded_nav",.6,1.8,8.2,4.95)
            text(s,8.98,2.25,3.8,1.5,L("净年化\n9.73% → 10.84%","Net CAGR\n9.73% → 10.84%"),26,TEAL,True)
            text(s,8.98,4.2,3.65,1.7,L("波动也上升\n23.69% → 25.27%\n2013–24 落后基准","Volatility also rises\n23.69% → 25.27%\nTrails base in 2013–24"),19)
        elif i==12:
            picture(s,"model_path",.6,2.0,12.1,3.8)
            text(s,.9,5.93,12,.7,L("训练 2019–22   |   验证 2023   |   检验 2024–25   ·   两面板共32只股票","Train 2019–22   |   Validation 2023   |   Test 2024–25   ·   Two disjoint 16-stock panels"),17,TEAL,True)
        elif i==13:
            picture(s,"four_sectors",.65,1.83,5.75,3.3)
            picture(s,"state_law",6.4,1.83,6.2,3.3)
            text(s,.9,5.4,11.5,1.1,L("边际均 50%  ·  P(K=2)=1  ·  只有状态分布保留行业搭配","All marginals 50%  ·  P(K=2)=1  ·  Full law retains sector pairings"),23,TEAL,True)
        elif i==14:
            text(s,.85,2.0,12,1.1,"Z = ΣwᵢXᵢ     ·     E[Z²] = Σwᵢ²pᵢ + 2Σᵢ<ⱼwᵢwⱼpᵢⱼ",27,TEAL,True)
            text(s,.9,3.2,5.9,2.6,L("完整分布 → 组合承压概率\n\nE[Z²] 衡量承压集中程度\nP(Z≥50%) 衡量半数资金承压","Full joint law → portfolio stress\n\nE[Z²] captures concentration\nP(Z≥50%) captures half-capital stress"),22)
            text(s,7.05,3.2,5.4,2.6,L("权重优化\n\n满仓、偏离基准 ±5个百分点\n形成月风险 → 次月持有","Allocation\n\nFull investment; ±5 pp from base\nFormation-month risk → next month"),22)
        elif i==15:
            picture(s,"bridge_brier",.65,1.88,8.65,4.82)
            text(s,9.42,2.4,3.2,1.2,L("968 面板日\n同钟点、同标签","968 panel-days\nSame time and label"),23,TEAL,True)
            text(s,9.42,4.1,3.16,1.9,L("历史法明显落后；独立边际在此指标上领先","History trails; independence leads on this score"),20)
        elif i==16:
            picture(s,"bridge_nav",.6,1.78,8.25,5.06)
            text(s,9.0,2.3,3.75,1.24,L("实际承压 Z²\n0.04428 → 0.03529","Realized stress Z²\n0.04428 → 0.03529"),25,TEAL,True)
            text(s,9.0,4.12,3.65,1.68,L("净年化收益\n18.90% → 16.14%\n23 个共同持有月","Net CAGR\n18.90% → 16.14%\n23 shared months"),21)
        # The required evidence tables receive their own legible continuation slides.
        if i==5:
            head=L("描述性统计：组合收益及风险因子","Descriptive statistics: portfolios and factors")
            rows=T["stats_returns"][1]
            for start in range(0,len(rows),9):
                extra=add(head,p["note"]+L(" 此页中所有统计列为百分数。"," All descriptive columns are percentages."))
                table_slide(extra,"stats_returns",.8,1.9,11.75,4.85,16, slice(start,start+9))
        if i==8:
            extra=add(L("定价检验：各组合 Alpha 与 t","Pricing test: portfolio alphas and t"),p["note"])
            table_slide(extra,"alpha",.8,1.85,11.75,4.9,17)
    # Detailed backup follows the actual conclusion.
    extra=add(L("备用：收益与风险的平衡","Backup: risk and return trade-off"),pages[10]["note"])
    picture(extra,"risk_return",.7,1.85,7.2,4.8);table_slide(extra,"perf",7.95,2.3,4.75,3.9,13)
    extra=add(L("备用：真实的256种联合状态概率","Backup: actual probabilities of all 256 states"),L("上方为原始面板2024–25年484个14:00预测日的平均分布，状态按K分组、每组内按PairMask概率排序。下方两种模型的广度概率几乎完全重合，这是数量约束的实际效果。","Top: average probability over 484 14:00 origins on the original panel in 2024–25, grouped by count and ranked within group. Bottom: both models share the breadth distribution up to numerical precision."))
    picture(extra,"actual_states",.7,1.85,12,4.9)
    extra=add(L("备用：组合承压概率的校准","Backup: portfolio stress probability calibration"),L("比较每个概率区间内的平均预测概率与实际发生率，理想情况落在对角线上。右图保留各箱样本数量，少量观测不应过度解释。","Compare mean forecast probability to observed event rates within fixed bins. Perfect calibration lies on the diagonal. Counts on the right show how much evidence each bin has."))
    picture(extra,"bridge_calibration",.7,1.85,12,4.9)
    for key,heading_text in [("robust",L("备用：分期与交易成本","Backup: subperiods and trading costs")),
                             ("active",L("备用：主动收益与多因子调整","Backup: active and factor-adjusted returns")),
                             ("models",L("备用：低波动因子如何解释收益","Backup: LVOL attribution")),
                             ("bridge_scores",L("备用：联合风险预测完整对照","Backup: complete probability scoring comparison")),
                             ("bridge_alloc",L("备用：23个月行业配置结果","Backup: 23-month sector allocation results")),
                             ("coverage",L("备用：股票样本和实际持仓覆盖","Backup: coverage and holdings")),
                             ("cost",L("备用：月收益、交易和Alpha","Backup: monthly returns, trading and alpha")),
                             ("grid",L("备用：5×5双重排序数值","Backup: 5×5 double-sort estimates")),
                             ("snapshot",L("备用：真实数据快照","Backup: actual data snapshot"))]:
        note={
            "robust":L("前半段中间三组年化9.29%，整层6.92%；后半段12.40%对12.59%。费用越高，优势一般越小；2025年是扩展检验，不能替代24年主样本。", "The middle group earns 9.29% versus 6.92% early and 12.40% versus 12.59% late. Higher fees generally narrow its edge. The 2025 extension supplements the 24-year main sample."),
            "active":L("主动收益是两种扣费多头之差，月均0.115%，t=1.83；FF3截距0.067%，t=1.15，中国CH-3截距0.113%，t=2.05。选择不同基准会改变对异常收益的判断。","Active return is the difference between two net long returns: 0.115% monthly, t=1.83. FF3 alpha is 0.067%, t=1.15, and CH-3 alpha 0.113%, t=2.05. Benchmark selection changes the inference."),
            "models":L("加入与策略时点匹配的低减高波动因子后，原FF3月Alpha从0.295%降为0.076%，t从2.76降到0.82。策略的收益有相当部分可由低波动因子解释。","Adding the execution-timed low-minus-high volatility factor reduces FF3 monthly alpha from 0.295% to 0.076%, and t from 2.76 to 0.82. Much performance is associated with low-volatility exposure."),
            "bridge_scores":L("四种方法按等权和逆波动分别计算。PairMask相对历史法三项误差下降，但独立边际略低。等权情况下共享K分布的两个模型具有相同的组合风险预测。","Four laws are scored using equal and inverse-volatility weights. PairMask lowers all three errors against history, whereas independence has slightly lower errors. With equal weights, the two count-matched laws necessarily agree on portfolio risk."),
            "bridge_alloc":L("前四行是原有逆波动及平均风险调权，后四行是直接联合二阶矩优化。所有策略都使用相同23个月和成本。直接配置的承压集中改善应当与更高换手、更低回报一起理解。","The first four rows use inverse-volatility and average-risk tilts; the last four optimize joint second moments. All share 23 months and costs. Lower stress concentration must be interpreted alongside more trading and weaker returns."),
            "coverage":L("5,333是跨期去重的可排序股票数，3,174是曾进入实际资金持仓的名称。每月数量不同，最大排序股票5,039只。","The 5,333 eligible stocks and 3,174 funded stocks are distinct across time. Monthly counts vary, peaking at 5,039 eligible stocks."),
            "cost":L("比较实际资金组合的每月收益、成交额和最终财富。10bp按买卖金额计算，换仓后资金继续投资。市场列是毛收益参考。","Compare funded monthly return, trading and final wealth. The 10 bp cost is charged on traded capital; post-cost funds are invested. The market row is a gross benchmark."),
            "grid":L("每格先按形成市值加权，再将各层共同暴露等级等权汇总。最后一列是每个波动层高减低价差的HAC t。","Within each cell formation capitalization weights returns; pooled exposure portfolios equally average the bands. The final column is the HAC t-statistic of each band's high-minus-low spread."),
            "snapshot":L("这些是2023年12月形成的真实数据行，S、波动率、组别与市值为形成信息；末列是2024年1月实际复权收益。","These are actual December 2023 formation records. S, volatility, group and cap are formation information; the final column is the realized adjusted return in January 2024.")
        }[key]
        s=add(heading_text,note);table_slide(s,key,.8,1.85,11.75,4.9,13 if key=="snapshot" else 16)
    deck.save(out/"Joint_Risk_Presentation.pptx")
    (out/"Speaker_Notes.md").write_text("# "+title+"\n\n"+"\n\n".join(f"## {i}. {head}\n\n{note}" for i,(head,note) in enumerate(scripts,1)),encoding="utf8")


if __name__=="__main__":
    for lang in ("zh","en"):
        build(lang)
