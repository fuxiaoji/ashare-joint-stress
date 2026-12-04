"""Synchronize the README and old-to-new crosswalk with the rendered report and actual slide notes."""
import re
from pathlib import Path
from urllib.parse import quote
import pymupdf
from classroom import ROOT, materials
from classroom_story import story


def write(lang):
    zh=lang=='zh'
    L=lambda z,e:z if zh else e
    dest=ROOT/'deliverables'/lang
    doc=next(dest.glob('*.docx'));deck=next(dest.glob('*.pptx'));notes=next(dest.glob('*.md'))
    with pymupdf.open(doc.with_suffix('.pdf')) as pdf:
        pages=[p.get_text() for p in pdf]
    def page(rx):
        return next(i for i,s in enumerate(pages,1) if re.search(rx,s,re.M))
    def interval(a,b):
        return str(a) if a==b else f'{a}–{b}'
    sec={i:page(r'^'+str(i)+r'\s{2,}\S') for i in range(1,12)}
    supp=page(L(r'^补充分析\s',r'^Supplement\s'))
    refs=page(L(r'^参考文献\s',r'^References\s'))
    snap=page(L(r'^附录 A\s',r'^Appendix A\s'))
    code=page(L(r'^附录 B\s',r'^Appendix B\s'))
    def table(n):
        return page(L('^表 '+n+'\\s','^Table '+n+r'\.'))
    def figure(n):
        return page(L('^图 '+n+'\\s','^Figure '+n+r'\.'))
    rows=[
        [L('投资动机、案例及文献','Motivation, opening pair and literature'),interval(1,sec[3]),'1–3','results/snapshot.csv'],
        [L('样本、S 及双重排序','Universe, exposure and double sort'),interval(sec[2],table('2')),'3–6','results/coverage_summary.csv'],
        [L('表 1 描述性统计','Table 1. Descriptive statistics'),table('1'),'5','results/table1.csv'],
        [L('表 2 双重排序与热力图','Table 2. Double sort and heat map'),interval(figure('3'),table('2')),'6, 9, 17','results/pricing_grid.csv'],
        [L('表 3 原始收益与价差','Table 3. Raw returns and spread'),table('3'),'7','results/table3.csv'],
        [L('表 4 六组 α、t 值与规模归因','Table 4. Alpha, t-statistics and size attribution'),table('4'),'8','results/table4.csv'],
        [L('压力时期与普通月份','Stress and ordinary months'),interval(sec[6],figure('6')),'9','results/table5.csv'],
        [L('传统与增强低波动策略、绩效','Traditional and enhanced strategy performance'),interval(sec[7],table('5B')),'10–11, 18','results/table5_monthly.csv'],
        [L('主动收益、同风险比较与分期','Active returns, matched risk and subperiods'),interval(table('5A'),table('6')),'12, 19','results/course_evaluation.csv'],
        [L('历史度量到行业风险预测','Historical measurement to sector forecasts'),interval(sec[9],sec[10]),'13–14','results/network_example.csv'],
        [L('联合配置、告警对照与局限','Allocation, breadth and limitations'),interval(table('7'),max(sec[11],supp,refs-1)),'15–16, 20','results/ai_paired.csv'],
        [L('12 行数据、成员贡献及程序','Twelve real rows, contributions and code'),interval(snap,code),'—','results/snapshot.csv']]
    lectures=story(lang,materials(lang))
    title=L('共同下跌风险与低波动投资策略——基于中国 A 股的实证研究','Co-distress Risk and Low-Volatility Investment Strategies: Evidence from the Chinese A-Share Market')
    def link(name,path):
        return f'[{name}]({quote(path.relative_to(ROOT).as_posix())})'
    links=' · '.join(link(n,p) for n,p in [(L('打印 PDF','Print PDF'),doc.with_suffix('.pdf')),('Word',doc),('PowerPoint',deck),(L('放映 PDF','Projection PDF'),deck.with_suffix('.pdf')),(L('讲稿','Speaker notes'),notes)])
    lines=['# '+title,L('[English](README.md)','[中文](README.zh-CN.md)'),L('2023 年末，两只同在最低波动层的股票，在自己的坏日却有截然不同的同跌同伴比例。项目从这笔选股决定出发，检验同跌暴露的价格、坏月损失和多头配置，再用行业共同压力预测研究未来的风险搭配。','At end-2023 two stocks in the calmest volatility band had markedly different shares of distressed peers on their own bad days. Starting from this investment choice, we examine pricing, losses in bad months and long-only allocation, then explore forward-looking risk pairings across sectors.'),links,
        '## '+L('课程要求对应表','Course requirements and locations'),
        L(f'中文版报告 {len(pages)} 页。主体投影片 1–16，备用页 17–20。',f'The English report runs to {len(pages)} pages. Slides 1–16 form the main talk; 17–20 are backups.'),
        '\n'.join(['|'+L('要求 | 报告页 | 课件页 | 证据','Requirement | Report page | Slide | Evidence')+'|','|---|---:|---:|---|',*['| '+' | '.join([str(x) for x in r[:3]]+[f'[{r[3]}]({r[3]})'])+' |' for r in rows]]),
        L(f'打印前请在报告第 {snap} 页填写真实姓名、学号、具体工作、编程负责人和合计 100% 的贡献比例。按课程要求，名单须于 2026 年 12 月 10 日前报助教，展示当天提交纸质报告。',f'Before printing, complete names, student IDs, responsibilities, programming lead and contribution shares totaling 100% on p. {snap}. The class roster is due to the TA by Dec 10, 2026. Submit the printed report on presentation day.'),
        '## '+L('研究结果','Findings'),lectures[6][1],lectures[10][1],lectures[14][1],
        '## '+L('复现与版本','Replication and version history'),L('复用已核验的月度收益、预测和行情快照。先运行公开复核，再重建 DOCX、PPTX、所有配图与讲稿。按数据说明导出 PDF 后生成页码表。','The build uses verified monthly returns, forecasts and observed stock records. Run the public checks, rebuild DOCX, PPTX, charts and notes, then export PDFs using the data guide before rebuilding the page map.'),
        '```shell\npython src/verify_results.py\npython src/publish.py\n# Export both DOCX and PPTX to PDF (data/README.md)\npython src/project_notes.py\n```',
        L('[新旧顺序对照](research/叙事顺序对照.md) · [实证复核](research/audit.md) · [完整数据说明](data/README.md) · [研究结论](research/研究结论.md)','[Old and new order](research/sequence-crosswalk.md) · [Independent reconstruction](research/audit.md) · [Data guide](data/README.md) · [Findings](research/findings.md)')]
    (ROOT/L('README.zh-CN.md','README.md')).write_text('\n\n'.join(lines)+'\n',encoding='utf8')
    names=[line.split('. ',1)[1] for line in notes.read_text(encoding='utf8').splitlines() if line.startswith('## ')]
    slide_old=['1–2','报告附录 A / report appendix A','4','3','6, 20–21','5, 15','7','8','15, 17','5, 9','9–10','11, 16–18','12 + new','12','13','14','15','16','18','19']
    sect_old=['1, appendix A','2.1','2, 4','3, 5, 5.1','6','5, 8','3, 7','7.1, 8, 8.1','9 + new','9, 9.1','10']
    chapters=[L('投资问题与真实股票对','Investor decision and stock pair'),L('条件同跌暴露','Conditional co-distress'),L('数据与描述性统计','Data and descriptive statistics'),L('双排、原始收益与检验','Double sort and raw returns'),L('风格归因与截距','Style attribution and alpha'),L('最低层的状态权衡','State trade-off in the calmest band'),L('整层与中间暴露组','Full band and middle groups'),L('净值、费用、风格和分期','Wealth, costs, style and periods'),L('历史测量与未来预测','Historical measurement and forecasting'),L('行业联合状态及配置','Joint sector stress and allocation'),L('结论与边界','Conclusions and scope')]
    cross=['# '+L('重构前后顺序对照','Before and after the narrative revision'),L('旧版为本地提交 `ee8c31c`。两版共用同一批回测结果。以下依新版的阅读顺序列出对应位置。','The previous edition is preserved in local commit `ee8c31c`. Both editions use the same backtest results. The sequence below follows the new edition.'),'## '+L('报告章节','Report chapters'),'\n'.join(['|'+L('旧章节 | 新章节 | 切入问题 | 新版起始页','Former section | New section | Focus | New start page')+'|','|---|---:|---|---:|',*[f'| {old} | {i} | {name} | {sec[i]} |' for i,(old,name) in enumerate(zip(sect_old,chapters),1)]]),'## '+L('课堂展示','Class presentation'),'\n'.join(['|'+L('旧投影片 | 新投影片 | 内容','Former slide | New slide | Focus')+'|','|---|---:|---|',*[f'| {old} | {i} | {name} |' for i,(old,name) in enumerate(zip(slide_old,names),1)]])]
    assert len(names)==len(slide_old)==20
    (ROOT/'research'/L('叙事顺序对照.md','sequence-crosswalk.md')).write_text('\n\n'.join(cross)+'\n',encoding='utf8')
    findings=['# '+title,*[f'## {lectures[i][0]}\n\n{lectures[i][1]}' for i in [1,6,7,8,10,11,14,15]]]
    (ROOT/'research'/L('研究结论.md','findings.md')).write_text('\n\n'.join(findings)+'\n',encoding='utf8')

if __name__=='__main__':
    for lang in ['zh','en']:write(lang)
