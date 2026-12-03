"""Generate the course crosswalk and interpretation from the print-edition data."""
from classroom import ROOT,materials,read
from classroom_story import story


def write(lang):
    zh=lang=='zh'
    L=lambda a,b:a if zh else b
    T=materials(lang);s=story(lang,T)
    title=L('共同下跌风险与低波动投资策略——基于中国 A 股的实证研究','Co-distress Risk and Low-Volatility Investment Strategies: Evidence from the Chinese A-Share Market')
    report=L('联合下跌与资产定价','Co-distress%20and%20asset%20pricing')
    deck=L('课堂展示','Class%20presentation')
    notes=L('逐页讲稿.md','Speaker%20notes.md')
    folder=f'deliverables/{lang}/'
    bits=['# '+title, L('[English](README.md)','[中文版](README.zh-CN.md)'),s[0][1],
          ' · '.join('['+name+']('+folder+file+')' for name,file in [(L('纸质报告 PDF','Print PDF'),report+'.pdf'),('Word',report+'.docx'),('PowerPoint',deck+'.pptx'),(L('放映 PDF','Projection PDF'),deck+'.pdf'),(L('逐页讲稿','Speaker notes'),notes)]),
          '## '+L('课程要求与页码','Course requirements and page map'),L('两个语言版本的页码一致。课件第 1–14 页为主体，第 15–21 页备查。','Both editions use the same page numbers. Slides 1–14 are the main talk and slides 15–21 are backups.')]
    rows=[
        [L('动机、研究问题与文献','Motivation, question and literature'),'1–2','1–2','literature/sources.json'],
        [L('样本、信号与分组','Sample, signal and formation'),'3–5','3–5','results/coverage_summary.csv'],
        [L('表 1 描述性统计','Table 1. Descriptive statistics'),'6','6, 20–21','results/table1.csv'],
        [L('表 2 双重排序与热力图','Table 2. Double sort and heat map'),'7','7, 15','results/pricing_grid.csv'],
        [L('表 3 原始收益与价差','Table 3. Raw returns and spread'),'8','7','results/table3.csv'],
        [L('表 4 风险调整收益与 t 值','Table 4. Risk-adjusted returns and t-statistics'),'9','8','results/table4.csv'],
        [L('表 5 扣费多头、市场与基准','Table 5. Funded portfolios and market'),'10–11','9–10, 16','results/table5.csv'],
        [L('稳健性、风险归因及同风险评价','Robustness, attribution and matched risk'),'12–13','11, 17–18','results/course_evaluation.csv'],
        ['PairMask','14–15','12–13, 19','results/ai_summary.csv'],
        [L('结论、文献与局限','Conclusions, sources and limits'),'16–17','14','research/sector_protocol.md'],
        [L('12 行数据、贡献表与程序','12-row excerpt, contributions and code'),'18–19','—','results/snapshot.csv']]
    bits.append('\n'.join(['|'+L('要求 | 报告 | 课件 | 文件','Requirement | Report | Slides | File')+'|','|---|---:|---:|---|',*['| '+ ' | '.join([*r[:3],f'[{r[3]}]({r[3]})'])+' |' for r in rows]]))
    bits.append(L('报告第 18 页留有待填的成员姓名、学号、任务、编程负责人及贡献比例。全组合计 100%。按老师要求，2026 年 12 月 10 日前向助教报送名单，展示当天交纸质报告。','Report p. 18 reserves space for actual names, student IDs, work, programming responsibility and contribution percentages totaling 100%. The instructor asks for the roster by Dec 10, 2026 and the printed report on presentation day.'))
    bits+=['## '+L('证据与解释','Evidence and interpretation'),*[s[i][1] for i in [6,9,10,12]]]
    bits+=['## '+L('复现','Replication'),L('在仓库根目录安装 requirements.txt。公开数据可复核组别均值、净值、成本恒等式及行业绩效，并重建双语 DOCX 与 PPTX。完整行情复算、实验归档及 PDF 导出步骤见[数据说明](data/README.md)。','Install requirements.txt from the repository root. The public result tables support checks of group means, wealth, fee identities and sector performance, and regenerate DOCX and PPTX. Licensed-input reconstruction and PDF export are described in the [data guide](data/README.md).'),'```shell\npython src/verify_results.py\npython src/publish.py\npython src/project_notes.py\n```',L('[研究结论](research/研究结论.md) · [修改记录与独立复算](research/audit.md) · [行业配置预先固定规则](research/sector_protocol.md)','[Findings](research/findings.md) · [Changes and independent reconstruction](research/audit.md) · [Frozen sector design](research/sector_protocol.md)')]
    (ROOT/L('README.zh-CN.md','README.md')).write_text('\n\n'.join(bits)+'\n',encoding='utf8')
    findings=['# '+title,s[0][2]]
    for i in [6,7,8,9,10,11,12,13]:
        findings+=['## '+s[i][0],s[i][1]]
    stress=T['stress'][1]
    findings.append(L(f'最差十分位的市场月份，中间三组平均收益 {stress[3][1]}%，整层 {stress[0][1]}%。选择中间暴露组并未改善这种压力期保护。',f'In the weakest market decile the middle groups returned {stress[3][1]}% on average against {stress[0][1]}% for the full band. The middle-exposure filter did not improve protection in those months.'))
    (ROOT/'research'/L('研究结论.md','findings.md')).write_text('\n\n'.join(findings)+'\n',encoding='utf8')

if __name__=='__main__':
    for lang in ['zh','en']:write(lang)
