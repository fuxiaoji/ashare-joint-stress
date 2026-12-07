"""Print the research Markdown to a Chinese A4 PDF using embedded fonts."""
from pathlib import Path
import re
from html import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,KeepTogether
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor,white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parent
FONT=Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("YaHei",str(FONT/"msyh.ttc"),subfontIndex=0))
pdfmetrics.registerFont(TTFont("YaHeiBold",str(FONT/"msyhbd.ttc"),subfontIndex=0))
INK=HexColor("#183747");TEAL=HexColor("#007A71")
body=ParagraphStyle("body",fontName="YaHei",fontSize=10.2,leading=16,wordWrap="CJK",textColor=INK,spaceAfter=6)
title=ParagraphStyle("title",parent=body,fontName="YaHeiBold",fontSize=21,leading=30,spaceAfter=10)
head=ParagraphStyle("head",parent=body,fontName="YaHeiBold",fontSize=15.2,leading=23,textColor=TEAL,spaceBefore=11,spaceAfter=6,keepWithNext=True)
sub=ParagraphStyle("sub",parent=head,fontSize=12,leading=18)
cell=ParagraphStyle("cell",parent=body,fontSize=7.5,leading=11,spaceAfter=0)
th=ParagraphStyle("th",parent=cell,fontName="YaHeiBold",textColor=white)
caption=ParagraphStyle("caption",parent=body,fontSize=8.8,leading=13,textColor=HexColor("#506774"),spaceAfter=10)
index_style=ParagraphStyle("index",parent=body,fontSize=8.3,leading=12,spaceAfter=2)


def clean(s):
    s=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",r"\1（\2）",s)
    return escape(s.replace("**","").replace("`",""))


def render():
    source=(ROOT/"report_zh.md").read_text(encoding="utf8").splitlines()
    story=[];i=0;available=A4[0]-84;pending=None;index_section=False
    while i<len(source):
        s=source[i].strip();i+=1
        if not s:continue
        if s.startswith("# "):
            heading=clean(s[2:]).replace("与日内动态投资组合管理","<br/>与日内动态投资组合管理")
            story.append(Paragraph(heading,title));continue
        if s.startswith("## "):story.append(Paragraph(clean(s[3:]),head));continue
        if s.startswith("### "):
            index_section=s.startswith("### 全部正式")
            if index_section:
                story.append(Paragraph(clean(s[4:]),sub))
                story.append(Paragraph("八张正式表、配对检验、匹配核验、条件协方差、动态基准、2026窗口及独立审计链接均见同包 report_zh.md 的完整结果索引；文件位于 results/。",index_style))
                break
            next_line=next((v for v in source[i:] if v.strip()),"")
            p=Paragraph(clean(s[4:]),sub)
            if next_line.startswith("|"):pending=p
            else:story.append(p)
            continue
        if s.startswith("| "):
            rows=[s]
            while i<len(source) and source[i].startswith("|"):
                rows.append(source[i]);i+=1
            rows=[rows[0]]+rows[2:]
            contents=[[c.strip() for c in row.strip("|").split("|")] for row in rows]
            n=len(contents[0]);widths=[available*.23]+[available*.77/(n-1)]*(n-1)
            vals=[[Paragraph(clean(c),th if j==0 else cell) for c in row] for j,row in enumerate(contents)]
            t=Table(vals,colWidths=widths,repeatRows=1,hAlign="LEFT")
            t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),INK),("ROWBACKGROUNDS",(0,1),(-1,-1),[HexColor("#EDF4F2"),white]),
                ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4),
                ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]))
            group=[t,Spacer(1,8)]
            if pending is not None:group.insert(0,pending);pending=None
            story.append(KeepTogether(group));continue
        if s.startswith("!["):
            m=re.match(r"!\[([^\]]+)\]\(([^)]+)\)",s);path=ROOT/m.group(2)
            w,h=ImageReader(str(path)).getSize()
            width=min(available,295*w/h);img=Image(str(path),width=width,height=width*h/w)
            story.append(KeepTogether([img,Paragraph(clean(m.group(1)),caption)]));continue
        story.append(Paragraph(clean(s),index_style if index_section else body))
    doc=SimpleDocTemplate(str(ROOT/"report_zh.pdf"),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=46,bottomMargin=42,
                          title="PairMask 高频联合风险预测与日内动态投资组合管理")
    def page(canvas,doc):
        canvas.setFont("YaHei",8);canvas.setFillColor(TEAL)
        canvas.drawString(42,A4[1]-27,"PairMask-Intraday  /  独立实证报告")
        canvas.setStrokeColor(HexColor("#D4E0DD"));canvas.line(42,32,A4[0]-42,32)
        canvas.drawRightString(A4[0]-42,19,f"{doc.page}")
    doc.build(story,onFirstPage=page,onLaterPages=page)


if __name__=="__main__":render()
