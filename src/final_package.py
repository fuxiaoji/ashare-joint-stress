"""Build the acceptance checklist, the one-page Chinese summary, and the delivery package."""
import shutil
import zipfile
from pathlib import Path

import pymupdf
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from final_data import FINAL, ROOT, STRATEGIES
from final_story import numbers

INK, TEAL, GRAY, PALE = '183747', '007A71', '60737B', 'F0F5F3'
OUT = ROOT / 'deliverables' / 'course_final'
OUT.mkdir(parents=True, exist_ok=True)


def style(doc):
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.0)
    section.top_margin, section.bottom_margin = Cm(1.7), Cm(1.7)
    doc.styles['Normal'].paragraph_format.space_after = Pt(4)
    doc.styles['Normal'].paragraph_format.line_spacing = 1.2


def helpers(doc):
    def font(run, size=10.5, color=INK, bold=False):
        run.font.name = '宋体'
        run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size, run.font.bold = Pt(size), bold
        run.font.color.rgb = RGBColor.from_string(color)

    def P(text, size=10.5, color=INK, bold=False, align=None, space=4):
        p = doc.add_paragraph()
        font(p.add_run(text), size, color, bold)
        p.paragraph_format.space_after = Pt(space)
        if align is not None:
            p.alignment = align
        return p

    def H(text, size=15):
        p = P(text, size, TEAL, True, space=6)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.keep_with_next = True
        return p

    def TAB(header, rows, size=8.6, widths=None):
        t = doc.add_table(rows=0, cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        margins = OxmlElement('w:tblCellMar')
        for side, width in (('top', '0'), ('left', '60'), ('bottom', '0'), ('right', '60')):
            element = OxmlElement(f'w:{side}')
            element.set(qn('w:w'), width)
            element.set(qn('w:type'), 'dxa')
            margins.append(element)
        t._tbl.tblPr.append(margins)
        for i, row in enumerate([header] + rows):
            tr = t.add_row()
            tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for j, value in enumerate(row):
                cell = tr.cells[j]
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.line_spacing = 1.05
                p.paragraph_format.keep_with_next = i < len(rows)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in (1, 3, 4) else WD_ALIGN_PARAGRAPH.CENTER
                font(p.add_run(str(value)), size, 'FFFFFF' if i == 0 else INK, i == 0)
                shade = OxmlElement('w:shd')
                shade.set(qn('w:fill'), INK if i == 0 else (PALE if i % 2 else 'FFFFFF'))
                cell._tc.get_or_add_tcPr().append(shade)
        if widths:
            twips = [int(17.0 * 567 * share) for share in widths]
            grid = t._tbl.tblGrid
            for child in list(grid):
                grid.remove(child)
            for value in twips:
                column = OxmlElement('w:gridCol')
                column.set(qn('w:w'), str(value))
                grid.append(column)
            for row in t.rows:
                for cell, value in zip(row.cells, twips):
                    cell.width = Cm(value / 567)
            width = t._tbl.tblPr.find(qn('w:tblW'))
            if width is None:
                width = OxmlElement('w:tblW')
                t._tbl.tblPr.append(width)
            width.set(qn('w:w'), str(sum(twips)))
            width.set(qn('w:type'), 'dxa')
        return t
    return P, H, TAB


def page_map(pdf):
    doc = pymupdf.open(pdf)
    pages = [page.get_text() for page in doc]
    def find(needle):
        for i, text in enumerate(pages, 1):
            if needle in text:
                return i
        return '—'
    return find, len(pages)


def checklist(lang='zh'):
    zh = lang == 'zh'
    report = ROOT / 'deliverables' / 'zh' / 'course_final' / '共同下跌风险与投资组合风险管理_课程报告.pdf'
    find, total = page_map(report)
    doc = Document()
    style(doc)
    P, H, TAB = helpers(doc)
    P('金融经济学课程项目 · 交付验收清单', 11, TEAL, True, space=8)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run('课程要求逐项核对')
    r.font.name = '宋体'; r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size, r.font.bold = Pt(17), True; r.font.color.rgb = RGBColor.from_string(TEAL)
    P(f'中文课程报告共 {total} 页；下表页码为 PDF 实际页码。所有数值、表格与插图均来自同一批结果文件（results/ 与 deliverables/tables/）。', 9.5, GRAY)
    rows = [
        ['1', '研究动因', '完成', f'第一章（第 {find("第一章  研究动机")} 页）：组合理论、协方差与风险厌恶；四个真实行业案例', ''],
        ['2', '数据选择与来源', '完成', f'2.1 节与表 2（第 {find("表 2  样本与数据说明")} 页）：本地沪深日线、复权与市值；外部 CH-3', ''],
        ['3', '样本时间范围', '完成', f'表 2：形成期 2000-12 至 2024-11，持有期 2001-01 至 2024-12（288 个月），2025 年单列', ''],
        ['4', '核心排序变量 S 的定义', '完成', f'2.2 节与公式（第 {find("2.2  共同下跌风险指标 S")} 页）：252 日窗口、10% 坏日、同伴承压比例', ''],
        ['5', '五分组排序流程', '完成', f'第四章开篇（第 {find("第四章  Fama 风格五分组")} 页）与表 4（第 {find("表 4  五分组组合的平均月度原始收益")} 页）：每月排序、等分五组、形成月定权、次月持有', ''],
        ['6', 'Fama–French 异常收益估计', '完成', f'4.3 节与表 5（第 {find("表 5  五分组组合的异常收益")} 页）：CAPM、FF3、CH-3，六阶 HAC', ''],
        ['7', '排序变量描述性统计', '完成', f'表 3 第 1 行（第 {find("表 3  描述性统计")} 页）：N、均值、标准差、中位数、P10、P90', ''],
        ['8', '个股收益描述性统计', '完成', f'表 3 第 3 行：企业月收益，标注为股票月观测', ''],
        ['9', '组合收益描述性统计', '完成', f'表 3 第 4–8 行：Q1–Q5 与 H−L，标注为月度观测', ''],
        ['10', '因子描述性统计', '完成', f'表 3 第 9–16 行：RF、MKT、SMB、HML、CH-3（CH_MKT、CH_SMB、VMG）', ''],
        ['11', '五组月度平均原始收益', '完成', f'表 4（第 {find("表 4  五分组组合的平均月度原始收益")} 页）与图 3：市值加权主结果、等权稳健性（表 6 与附录 D）', ''],
        ['12', 'H−L 月度平均原始收益', '完成', f'表 4 末行：月均与 HAC t 值；等权对照见附录 D', ''],
        ['13', '五组异常收益及 t 值', '完成', f'表 5：CAPM、FF3、CH-3 三组 α 与 t；多头用超额收益回归', ''],
        ['14', 'H−L 异常收益及 t 值', '完成', f'表 5 末行：H−L 不重复扣除无风险利率；图 4 给出 95% HAC 区间', ''],
    ]
    TAB(['#', '课程要求', '状态', '证据位置', '备注'], rows, size=7.5, widths=[.032, .20, .06, .49, .218])
    P('', 4, space=2)
    p = doc.add_paragraph()
    r = p.add_run('纸质报告必须附上的材料')
    r.font.name = '宋体'; r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size, r.font.bold = Pt(13), True; r.font.color.rgb = RGBColor.from_string(INK)
    P('', 4, space=2)
    rows = [
        ['A', '本项目核心分析代码', '完成', f'附录 B（第 {find("附录 B  核心分析代码")} 页）摘录；完整代码见 code/ 与仓库 src/', ''],
        ['B', '10–15 行真实数据（列名、排序变量、收益率）', '完成', f'附录 A（第 {find("附录 A  真实数据与组员贡献")} 页）：15 行，2024-11 形成、2024-12 持有', '真实复权数据'],
        ['C', '组员姓名、学号、任务分工、编程负责人', '待填写', f'附录 A 空白表（第 {find("附录 A  真实数据与组员贡献")} 页）', '不得编造'],
        ['D', '贡献比例合计 100%', '待填写', '同上；名单须于 2026-12-10 前报助教', ''],
    ]
    TAB(['#', '要求', '状态', '位置', '说明'], rows, size=7.9, widths=[.032, .29, .06, .41, .208])
    P('', 6, space=2)
    p = doc.add_paragraph()
    r = p.add_run('本轮三项研究任务的完成情况')
    r.font.name = '宋体'; r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size, r.font.bold = Pt(12), True; r.font.color.rgb = RGBColor.from_string(INK)
    for text in ['任务一（定价）：完成 Q1–Q5 单变量排序、H−L 与 CAPM/FF3/CH-3 异常收益；市值加权为主结果，等权为稳健性；双重排序与 LV-CD 保留并单独命名。',
                 '任务二（策略）：完成 A、B、C（θ=0.25/0.50）、三组 15% 风险预算与三组恒定仓位对照；θ 按 2001–2012 Calmar 事前确定。',
                 '任务三（绩效）：完成日度净值口径的十项指标、四个分期、0/10/20 bp 成本敏感性、四段共享压力窗口与四张核心金融图。']:
        para = doc.add_paragraph(style='List Bullet')
        run = para.add_run(text)
        run.font.name = '宋体'; run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(8.8)
        para.paragraph_format.space_after = Pt(1)
    doc.save(OUT / '课程要求验收清单.docx')
    return OUT / '课程要求验收清单.docx'


def summary(results):
    N = numbers(results, 'zh')
    doc = Document()
    style(doc)
    P, H, TAB = helpers(doc)
    P('金融经济学课程项目 · 一页核心结果摘要', 11, TEAL, True, space=2)
    p = doc.add_paragraph()
    r = p.add_run('共同下跌风险与投资组合风险管理——基于中国 A 股的实证研究')
    r.font.name = '宋体'; r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size, r.font.bold = Pt(15), True; r.font.color.rgb = RGBColor.from_string(INK)
    P('样本：2001 年 1 月–2024 年 12 月，288 个月，5,333 只沪深 A 股，644,307 个股票月；2025 年单独报告。', 9, GRAY, space=6)
    rows = [
        ['统一仓位后 S 还有价值吗？', 'B 对 A 的年化优势 ' + N['b_boot_cagr'] + ' 个百分点，但 ES 损失更大；C 倾斜 ES 损失减少 ' + N['c50_boot_es_gain'] + ' 个百分点'],
        ['高 S 是否获得补偿？', f'Q1 {N["q1"]} → Q5 {N["q5"]}（月均，单调）；H−L {N["hl"]}，HAC t = {N["hl_t"]}'],
        ['传统因子能解释多少？', f'本地 FF3：规模贡献 {N["d_size"]}，α = {N["hl_ff3"]}（t = {N["hl_ff3_t"]}）；CH-3 α = {N["hl_ch3"]}（t = {N["hl_ch3_t"]}）'],
        ['最终策略', f'中间三组 + 15% 风险预算：净年化 {N["brb_cagr"]}，波动 {N["brb_vol"]}，回撤 {N["brb_mdd"]}，ES95 {N["brb_es"]}'],
        ['保留多少长期收益？', f'保留满仓传统低波动 {N["ret_ratio"]} 的年化（{N["brb_cagr"]} 对 {N["a_cagr"]}）；累计财富 {N["wealth_final"]} 对 {N["wealth_a"]}，比值 {N["wealth_ratio"]}'],
        ['下行改善了多少？', f'回撤改善 {N["mdd_gain"]} 个百分点，ES95 改善 {N["es_gain"]}，下行波动率改善 {N["ds_gain"]}，Sortino {N["a_so"]} → {N["brb_so"]}'],
        ['改善来自哪里？', f'先减仓：{N["pos_first_a"]} + {N["pos_first_b"]} 个百分点；先选股：{N["sel_first_a"]} + {N["sel_first_b"]} 个百分点；交互 {N["interaction"]}（描述性顺序分解，非因果归因）'],
        ['PairMask 的价值', f'承压资金集中度 Z² {N["z_base"]} → {N["z_pm"]}（−{N["z_gain"]}）；23 个月年化 {N["law_pm_cagr"]}，低于历史法 {N["law_hist_cagr"]}；高频调仓被成本抵消（F2 制度费率年化 {N["f2_real"]}）'],
    ]
    TAB(['问题', '结果'], rows, size=9.2, widths=[.24, .76])
    P('', 4, space=2)
    p = doc.add_paragraph()
    r = p.add_run('四条结论')
    r.font.name = '宋体'; r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size, r.font.bold = Pt(12.5), True; r.font.color.rgb = RGBColor.from_string(INK)
    for text in [
        '共同下跌风险有价格补偿：五组收益单调上升，高 S 股票在市场最差月份亏得更多；但按市值加权 t 值约 1.4，且“是否异常”取决于规模因子的构造。',
        f'统一仓位后 S 仍有选股价值但不免费：B 比 A 年化高约 0.8 个百分点，代价是更高的下行波动与 ES；C 倾斜以小幅收益换取 ES 改善。',
        '回撤保护主要来自仓位管理：15% 风险预算把回撤从 −63% 压到 −45%，恒定仓位同样有效，动态预算的增量有限。',
        'PairMask 提供“哪些行业可能同时承压”的信息，但尚未转化为稳定的投资收益；高频路线在真实费率下不成立。',
    ]:
        para = doc.add_paragraph(style='List Bullet')
        run = para.add_run(text)
        run.font.name = '宋体'; run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(10)
        para.paragraph_format.space_after = Pt(2)
    P('', 4, space=2)
    rows = [
        ['定价结果', 'Table_2、Table_3、Table_4、Table_4b（deliverables/tables/）'],
        ['策略结果', 'Table_5–Table_9；results/risk_performance.csv、strategy_monthly.csv、strategy_daily_net*.csv'],
        ['PairMask', 'Table_10–Table_12；results/bridge_*、ai_*；intraday/results/*'],
        ['报告与课件', '中文/英文报告 DOCX+PDF；中文/英文 PPTX+PDF 与逐页演讲稿'],
    ]
    TAB(['交付物', '文件'], rows, size=9, widths=[.18, .82])
    doc.save(OUT / '一页核心结果摘要.docx')
    return OUT / '一页核心结果摘要.docx'


def package():
    OUT.mkdir(parents=True, exist_ok=True)
    for folder, pattern in [('results', '*.csv'), ('code', '*.py')]:
        target = OUT / folder
        target.mkdir(exist_ok=True)
        for path in (ROOT / ('results' if folder == 'results' else 'src')).glob(pattern):
            if folder == 'results' and (path.name.startswith(('univariate_', 'risk_', 'strategy_', 'unified_', 'verification_'))
                                        or path.name == 'verification_stdout.txt'):
                shutil.copy2(path, target / path.name)
            elif folder == 'code' and path.stem in {'daily_signal', 'prepare_factors', 'portfolios', 'execution', 'univariate_sort',
                                                    'risk_strategies', 'risk_performance', 'final_bootstrap', 'final_verify',
                                                    'final_data', 'final_story', 'final_figures', 'final_report', 'final_slides', 'final_docs'}:
                shutil.copy2(path, target / path.name)
    archive = ROOT / 'deliverables' / 'Joint_Risk_Project_Final_20261208.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path in (ROOT / 'deliverables').rglob('*'):
            if path.is_file() and 'course_final' in path.parts and path.suffix.lower() in {'.pdf', '.docx', '.pptx', '.md', '.csv', '.py', '.png'}:
                z.write(path, path.relative_to(ROOT / 'deliverables').as_posix())
        for path in (ROOT / 'deliverables' / 'tables').glob('*.csv'):
            z.write(path, f'tables/{path.name}')
    return archive


if __name__ == '__main__':
    from final_data import Results
    results = Results()
    print(checklist())
    print(summary(results))
    print(package())
