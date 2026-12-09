"""Generate the audit register, the final audit note, the teacher Q&A and the revision ledger."""
import csv
from pathlib import Path

import pandas as pd

from final_data import FINAL, ROOT
from final_story import numbers

DOCS = ROOT / 'deliverables' / 'course_final' / 'docs'


def write(name, text):
    DOCS.mkdir(parents=True, exist_ok=True)
    path = DOCS / name
    path.write_text(text, encoding='utf8')
    return path


def audit_plan(N):
    rows = [
        ('A01', 'P0', 'src/final_bootstrap.py', '统一仓位 bootstrap 使用月度收益（均值×12、月度下行、月度 ES），与主表日度口径不一致',
         '改用日度净收益、6 个自然月区块、配对抽样；点估计调用主表同一函数；补充 3/12 月区块敏感性', '已修复；点估计与表 15 差异 <1e-12', '是（bootstrap 数值与结论表述）'),
        ('A02', 'P0', 'src/final_report.py、final_slides.py、final_package.py', '旧版 77%/23% 固定归因出现在摘要与备用页',
         '改为两种顺序的分解：先减仓 14.45+4.38，先选股 0.38+18.45，交互 3.99；声明为描述性比较', '已修复；全文不再出现 77/23', '否（仅表述）'),
        ('A03', 'P0', 'src/final_report.py', 'ES95 以负收益表示，读者易与损失幅度混淆',
         '表头改为“ES95 收益 %”，注明负值为损失、损失口径为 −ES95；bootstrap 表使用 ES 损失差', '已修复；中英文表头一致', '否'),
        ('A04', 'P0', 'src/final_report.py 表 2', '“RF 由同一行情构建”不准确：RF 来自外部 CH-3 工作簿',
         '改为市场/规模/价值本地构建、RF 与 CH-3 取自 Liu–Stambaugh–Yuan 数据库', '已核对 prepare_factors.py 的 ch.rf', '否'),
        ('A05', 'P0', 'src/final_report.py 第五章', '最低波动层五组的风险收益梯度埋在附录，未在策略前解释',
         '移入正文 5.1，新增四面板图（CAGR、波动、ES、散点）与表；明确“不是最优性证明”', '已加入；图 7、表 9', '否（结构调整）'),
        ('A06', 'P1', 'src/risk_performance.py、final_report.py', '年化按样本实际交易日折算，重抽样时重复月份会扰动年数',
         '主结果保留主表函数；bootstrap 每次抽样固定 242.7 个交易日年化', '代码注释与报告脚注说明', '否'),
        ('A07', 'P1', 'src/final_report.py', '“保留 93.8%”易被读成财富保留',
         '同时报告年化保留 93.8% 与累计财富 8.07/9.21=87.6%，并解释复利差异', '已加入 6.6 节', '否'),
        ('A08', 'P1', 'src/final_report.py', '恒定性仓位对照以 2001–2012 平均仓位校准，属事后',
         '在表注与正文标明为事后诊断，不是 2001 年已知规则', '已加入', '否'),
        ('A09', 'P1', 'src/final_report.py', 'PairMask 的 20.3% 承压集中度改善可能被误读为投资风险改善',
         '明确 Z² 是承压资金比例、不是损失；说明大部分改善可由简单联合优化取得', '已加入第七章', '否'),
        ('A10', 'P2', 'docs', '缺少模拟答辩与审计文件', '生成 AUDIT_PLAN、FINAL_AUDIT_ZH、TEACHER_QA（中英）、修订对照表', '本次生成', '否'),
        ('A11', 'P0', 'src/risk_performance.py', 'risk_states 的年度字段对月收益求和，年度投资收益应为几何复合', '改为 (1+r).prod()−1；年度字段仅用于导出，未进入报告表', '已修复；主结果不变', '否'),
        ('A12', 'P0', 'src/risk_strategies.py', '市场基准 gross 字段用 held.mean()（等权平均），真实应为市值加权', '改为 stock·held；与 MKT+RF 的最大差 4.6e-11；earned/net/equity 未变', '已修复；主结果不变', '否'),
        ('A13', 'P0', 'src/final_verify.py', '缺少独立复算与 bootstrap 区块敏感性核验', '新增独立循环复算，与主表差 6e-11、与 bootstrap 点估计差 5e-13；3/6/12 月区块齐备', 'verification_summary.csv: passed=True', '否'),
        ('A14', 'P0', 'src/final_slides.py', 'PPT 第 4 页称 RF 由行情构建；描述性两页重复；策略页过密；PairMask 占两页', 'RF 改为外部数据库；描述统计去重；策略拆两页；PairMask 合并一页，高频移备用', '已重建并渲染检查', '否'),
        ('A15', 'P1', 'src/final_report.py', 'Bootstrap 脚注仍指表 15；费用时点写错；A/B 仓位混用；2013–2024 归因过强', '脚注改表 16；费用改为持有月首日；示例标明 A 路径 79.1/77.7 与 B 的 74.49；改为“可能解释、未识别机制”', '已修复', '否'),
    ]
    lines = ['# 审计与修复清单 / Audit register', '',
             '本文件登记本轮审查发现的问题、修复方式与验证结果。所有数值以 `results/` 中的机器可读结果为准。', '',
             '| 编号 | 级别 | 涉及文件 | 问题 | 修复方法 | 验证 | 影响主要结论 |', '|---|---|---|---|---|---|---|']
    lines += [f'| {r[0]} | {r[1]} | `{r[2]}` | {r[3]} | {r[4]} | {r[5]} | {r[6]} |' for r in rows]
    lines += ['', '## 未解决 / 受数据限制', '',
              '- 行情档案缺少完整历史 ST 标记、退市回收值与停牌期间成交，无法逐笔还原真实可执行交易；结果为成本调整后的模拟策略。',
              '- 2001–2024 各期均在此前项目中分析过，分期检验不是完全独立的确认性样本。',
              '- PairMask 只有 32 只股票、23 个共同持有月，增量不显著。', '']
    return write('AUDIT_PLAN.md', '\n'.join(lines))


def final_audit(N):
    text = f"""# 最终审计说明 / Final audit note

## 1. 上一轮问题是否解决

| # | 问题 | 状态 |
|---|---|---|
| 1 | 统一仓位 bootstrap 与主表统计口径不一致 | 已修复：日度净收益、6 月区块、点估计与表 15 一致 |
| 2 | 77%/23% 固定归因 | 已删除，改为两种顺序分解 |
| 3 | ES 符号与命名混乱 | 表头改为“ES95 收益 %”，另设 ES 损失差 |
| 4 | RF 来源表述错误 | 已改为外部 CH-3 工作簿 |
| 5 | 最低波动层梯度未在正文 | 已移入 5.1 并配图 |
| 6 | 收益保留被读成财富保留 | 已同时报告 87.6% 财富比 |
| 7 | 恒定仓位的事后性质 | 已在表注与正文标明 |
| 8 | PairMask 表述过强 | 已限定为承压集中度、非损失 |
| 9 | 缺答辩与审计材料 | 本次生成 |

## 2. 代码错误与表达/局限的区分

- **代码/统计口径问题**：bootstrap 口径（已改）、ES 命名（已改）、RF 表述（已改）。
- **表达问题**：77/23 归因、财富保留、PairMask 措辞、恒定仓位性质。
- **研究局限**：样本期均被早期分析过；缺 ST/退市/停牌成交；PairMask 样本小。

## 3. 哪些数值变化，为什么

统一仓位 B−A：几何年化差由月度口径的 +0.97 改为日度 **{N['b_boot_cagr']}**；下行波动差由 +0.66 改为 **{N['b_boot_ds']}**；ES 差由 −0.57（收益口径）改为 ES 损失差 **{N['b_boot_es']}**。C0.50−A 的 ES 改善由 0.31 改为 **{N['c50_boot_es_gain']}**（日度损失口径）。原因是旧 bootstrap 使用月度收益，而主表使用日度净值。

## 4. 修复后五分组与 Alpha

- 市值加权：Q1 {N['q1']} → Q5 {N['q5']}，H−L {N['hl']}（t = {N['hl_t']}），FF3 α {N['hl_ff3']}，CH-3 α {N['hl_ch3']}（t = {N['hl_ch3_t']}）。
- 等权：H−L {N['ew_hl_raw']}（t = {N['ew_hl_raw_t']}），FF3 α {N['ew_hl_ff3']}，CH-3 α {N['ew_hl_ch3']}。
- 结论：收益补偿方向稳健；独立 Alpha 依赖模型与加权方式。

## 5. 长期收益保留与极端亏损保护

- 最终候选：净年化 {N['brb_cagr']}，保留 {N['ret_ratio']}；累计财富 {N['wealth_final']} 对 {N['wealth_a']}（{N['wealth_ratio']}）。
- 最大回撤 {N['brb_mdd']} 对 {N['a_mdd']}（改善 {N['mdd_gain']} 个百分点）；ES95 收益 {N['brb_es']} 对 {N['a_es']}；下行波动 {N['brb_ds']} 对 {N['a_ds']}。
- 2013–2024：B+预算 {N['late_brb_cagr']}、−44.54%，落后 A+预算 {N['late_arb_cagr']}、{N['late_arb_mdd']}；C0.50+预算 {N['late_c50_cagr']}、{N['late_c50_mdd']}（探索性）。

## 6. 统一仓位后 S 的价值

- B 对 A：年化 {N['b_boot_cagr']} 个百分点，财富比 {N['uni_wealth_ratio']}；但下行差 {N['b_boot_ds']}、ES 损失差 {N['b_boot_es']}，均为更差且区间不含零。
- C0.50 对 A：年化 {N['c50_boot_cagr']}（含零），下行减少 {N['c50_boot_ds_gain']}、ES 损失减少 {N['c50_boot_es_gain']}（不含零）。
- 结论：S 是“收益补偿型选股”或“尾部改善型倾斜”，不是无成本降风险的指标。

## 7. 风险预算与 S 的分工

风险预算对回撤改善发挥较大作用，但两种顺序分解的贡献不同（先减仓 14.45+4.38，先选股 0.38+18.45，交互 3.99），不能作为严格因果归因。S 负责选股收益或尾部倾斜。

## 8. 课堂应重点展示的真实正结果

1) 五组单调收益与等权/市值加权对比；2) 最低波动层五组的风险梯度；3) 四策略 2×2（选股改收益、预算改回撤）；4) 统一仓位实验（B 收益、C 尾部）；5) 两序归因。

## 9. 课程硬性要求

14 项全部满足（见验收清单），纸质附件 A/B 已附，C 组员信息待填。

## 10. 受数据限制无法解决

逐笔可执行性、退市清算、ST 历史、独立样本外验证；PairMask 样本规模。
"""
    return write('FINAL_AUDIT_ZH.md', text)


def teacher_qa(N, lang):
    zh = lang == 'zh'
    qa = []
    def add(q, a): qa.append((q, a))
    if zh:
        add('你们研究的是风险溢价还是风险管理？', '两者都有，但主问题是风险管理：先检验 S 是否有收益补偿，再检验能否在保留收益的同时减少极端亏损。')
        add('S 与传统相关系数有什么区别？', '相关系数使用全部日收益的线性共同变动；S 只看坏日，统计“我跌得最惨时，有多少同伴也在自己的坏日”。')
        add('为什么不直接研究协方差？', '协方差概括平均共同变动，容易被平静日稀释；S 聚焦不利状态，和投资者的损失厌恶更接近。')
        add('为什么 252 日和 10%？', '一年约 252 个交易日；10% 给每只股票约 25 个坏日，既保证样本又聚焦尾部。两者都是事先设定，未做搜索。')
        add('为什么要五分组？', 'Fama 风格排序用非参数方式展示单调性，不预设线性关系，也便于构造 H−L。')
        add('为什么还要双重排序？', '先按自身波动率分层，排除“高 S 只是高波动”的解释；它不控制所有混杂因素。')
        add('为什么市值加权与等权不同？', f'Q1 占市值 {N["q1_cap"]}、Q5 仅 {N["q5_cap"]}；等权放大小盘股，价差更大（{N["ew_hl_raw"]} 对 {N["hl"]}）。')
        add('SMB 和 HML 怎么构造？', '六月按市值中位数与上年 12 月 B/M 的 30/70 断点做 2×3 独立排序，市值加权，持 12 个月；是本地简化版本。')
        add('为什么 FF3 α 不显著而 CH-3 显著？', f'本地 FF3 的规模因子吸收了价差（贡献 {N["d_size"]}）；CH-3 剔除最小 30% 股票，规模定价不同。')
        add('是不是只发现小盘股效应？', '规模是主要渠道，但控制规模后仍有正价差（匹配后 0.35%，t=2.56），只是精度下降。')
        add('为什么不买最低 S 组？', f'最低 S 组风险最低（波动 {N["lv1_vol"]}）但收益只有 {N["lv1_cagr"]}，长期财富不足。')
        add('为什么选中间三组？', '中间组在风险与收益之间更平衡；这是历史探索的结果，不是理论最优。')
        add('中间三组是否事后选择？', '是，规则来自早期研究。因此只称“候选”，并报告它在 2013–2024 落后的事实。')
        add('为什么市值平方根加权？', '介于市值加权与等权之间，降低单一超大权重，又不完全忽略规模。')
        add('为什么月度调仓、延迟一个月成交？', 'S 用月末信息，下一月末成交确保信息可实现；持有再一个月，避免前视。')
        add('为什么 15% 风险预算？', '事先设定的教学目标，接近低波动组合长期波动的下限；未做参数搜索。')
        add('风险改善是不是只因为持有现金？', '仓位是主要来源，但不能给出固定比例：先减仓的顺序下仓位贡献 14.45 个百分点，先选股的顺序下仓位贡献 18.45 个百分点，交互 3.99。两种顺序都是描述性分解，不是因果归因。同一仓位下 B 仍多赚约 0.8 个百分点。')
        add('如何证明 S 有独立价值？', f'统一仓位实验：B 对 A 年化 {N["b_boot_cagr"]}，但尾部更差；C 倾斜尾部更好。价值有条件。')
        add('为什么统一仓位下 B 的 ES 反而更差？', 'B 放弃低 S 的大盘股，集中到中间组，平时收益更高但极端月份损失更大；收益与尾部是权衡。')
        add('回撤下降与 ES 上升能同时发生吗？', '能。回撤取决于路径与持续时间，ES 只看最差 5% 单日；B 的日尾更差但危机期路径更短。')
        add('为什么 2013–2024 效果下降？', '规则没有改，后半段确实更弱。可能的解释包括 S 的补偿在早期更强、后期规模风格与市场结构变化，但这些都只是尚未验证的可能解释；本文没有做机制识别，不能把它当作已证明的原因。')
        add('年化保留与财富保留的区别？', f'年化保留 {N["ret_ratio"]}，但复利 23 年后财富只保留 {N["wealth_ratio"]}（{N["wealth_final"]} 对 {N["wealth_a"]}）。')
        add('停牌和退市怎么处理？', '持有月内无报价按最后价结转，整月无报价按 RF 估值；未模拟跌停卖不出与退市清算，属模拟假设。')
        add('CB 与 PairMask 的区别？', 'CB 先定承压行业数再按边际分配；PairMask 进一步刻画行业对交互，但两者共享承压数量分布。')
        add('PairMask 参与长期策略了吗？', '没有。长期策略只用历史 S 与风险预算；PairMask 是独立的前瞻性拓展。')
        add('为什么分钟级模型没有优秀高频结果？', f'高频换手被成本抵消：每日四次调仓在制度费率下年化仅 {N["f2_real"]}，日均成交 {N["f2_turn"]}。')
        add('项目最重要的发现？', '共同下跌风险有收益区分能力，但独立溢价依赖模型；回撤保护主要来自仓位，S 的价值在于选股与尾部权衡。')
        add('最大的局限？', '样本期均被早期分析；缺 ST/退市/停牌成交；PairMask 样本小，无法做独立样本外验证。')
    else:
        add('Is this a risk-premium or a risk-management study?', 'Both, but the main question is risk management: first test whether S is compensated, then whether it can keep returns while limiting extreme losses.')
        add('How does S differ from a correlation?', 'A correlation uses all daily returns and linear comovement; S looks only at bad days and counts how many peers are in their own bad days when a stock has its worst days.')
        add('Why not study covariance directly?', 'Covariance averages comovement over all days and is diluted by calm periods; S focuses on adverse states, closer to loss aversion.')
        add('Why 252 days and 10%?', 'About 252 sessions a year; the 10% cut gives roughly 25 bad days per stock, enough observations while focusing on the tail. Both were fixed in advance.')
        add('Why quintiles?', 'A Fama-style sort shows monotonicity without imposing linearity and gives a clean H−L spread.')
        add('Why a double sort?', 'Sorting within volatility bands rules out “high S is just high volatility”; it does not control every confounder.')
        add('Why do value and equal weights differ?', f'Q1 holds {N["q1_cap"]} of market capitalization and Q5 only {N["q5_cap"]}; equal weights amplify small firms and widen the spread ({N["ew_hl_raw"]} versus {N["hl"]}).')
        add('How are SMB and HML built?', 'June sorts on the size median and prior-December B/M with 30/70 breakpoints, value weighted, held twelve months; a local simplified version.')
        add('Why is FF3 alpha insignificant but CH-3 significant?', f'The local size factor absorbs the spread (contribution {N["d_size"]}); CH-3 excludes the smallest 30% of stocks and prices size differently.')
        add('Is this just a small-cap effect?', 'Size is the main channel, but a positive spread survives size matching (0.35%, t = 2.56) with less precision.')
        add('Why not buy the lowest-S group?', f'It has the least risk (volatility {N["lv1_vol"]}) but earns only {N["lv1_cagr"]}, too little for long-run wealth.')
        add('Why the middle three?', 'They sit at a better risk–return point; the rule is the product of historical exploration, not a theoretical optimum.')
        add('Is the middle-three rule chosen ex post?', 'Yes, it came from earlier work. It is presented as a candidate, with its weaker 2013–2024 record.')
        add('Why square-root capitalization weights?', 'It lies between cap and equal weights, limiting single-stock dominance without ignoring size.')
        add('Why monthly rebalancing and a one-month delay?', 'S uses month-end information, trading one month later makes it implementable, and holding for a further month avoids look-ahead.')
        add('Why a 15% risk budget?', 'A pre-specified teaching target near the lower end of the strategy’s realized volatility; no parameter search.')
        add('Is the improvement just holding cash?', 'The position is the main source, but no fixed share should be quoted: with position first it contributes 14.45 points, with selection first 18.45, and the interaction is 3.99. Both orders are descriptive, not causal. At the same position B still earns about 0.8 points more.')
        add('How do you show S has independent value?', f'The unified experiment: B beats A by {N["b_boot_cagr"]} a year but with a worse tail; the C tilt improves the tail. The value is conditional.')
        add('Why is B’s ES worse at the same position?', 'B drops the low-S large caps and concentrates in the middle, earning more normally but losing more in extreme months.')
        add('Can drawdown fall while ES rises?', 'Yes. Drawdown depends on the path and duration, ES on the worst 5% of days; B has a worse daily tail but a shorter crisis path.')
        add('Why weaker results in 2013–2024?', 'The rule was frozen and the later period is indeed weaker. Possible explanations include stronger compensation early on and later changes in size/style and market structure, but these remain unverified possibilities; the paper does not identify the mechanism and does not present them as proven causes.')
        add('Return retention versus wealth retention?', f'It keeps {N["ret_ratio"]} of the annual return but only {N["wealth_ratio"]} of terminal wealth ({N["wealth_final"]} versus {N["wealth_a"]}) after compounding.')
        add('How are suspensions and delistings handled?', 'Missing quotes carry the last price; a whole month without a quote earns RF. Limit-down sales and delisting recoveries are not modelled; these are simulations.')
        add('CB versus PairMask?', 'CB fixes the stressed count and allocates by marginals; PairMask adds pair interactions while sharing the count distribution.')
        add('Did PairMask enter the long-run strategy?', 'No. The long-run strategy uses historical S and the risk budget; PairMask is a separate forward-looking extension.')
        add('Why did the intraday model not deliver?', f'Turnover is absorbed by costs: four rebalances a day earn {N["f2_real"]} under institutional fees with {N["f2_turn"]} daily turnover.')
        add('What is the main finding?', 'Co-distress carries return information, but the independent premium depends on the model; drawdown protection comes mainly from the position, and S trades return against tail risk.')
        add('What is the biggest limitation?', 'Every period was analysed earlier; ST/delisting/suspension fills are missing; the PairMask sample is small.')
    title = '# 模拟答辩问题与参考回答' if zh else '# Mock defence: questions and answers'
    lines = [title, '', '所有数字来自 `results/` 与报告同一数据源。', '']
    for i, (q, a) in enumerate(qa, 1):
        lines += [f'## {i}. {q}', '', a, '']
    return write('TEACHER_QA_ZH.md' if zh else 'TEACHER_QA_EN.md', '\n'.join(lines))


def ledger(results):
    rows = []
    def add(item, old, new, source):
        rows.append([item, old, new, source])
    add('统一仓位 B−A 年化差', '+0.97 个百分点（月度均值×12）', '+0.83 个百分点（日度几何）', 'unified_bootstrap_daily.csv')
    add('统一仓位 B−A 下行波动差', '+0.66 个百分点（月度年化）', '+0.93 个百分点（日度年化）', '同上')
    add('统一仓位 B−A ES 差', '−0.57 个百分点（月度 ES 收益）', '+0.21 个百分点（日度 ES 损失，正为更差）', '同上')
    add('统一仓位 C0.50−A ES 改善', '0.31 个百分点（月度）', '0.09 个百分点（日度损失）', '同上')
    add('回撤归因', '77% 仓位 / 23% 选股', '两序：14.45+4.38 与 0.38+18.45，交互 3.99', '表 18')
    add('收益保留口径', '93.8%（易被读作财富）', '年化 93.8%，财富 87.6%（8.07/9.21）', '表 11、6.6 节')
    add('ES 命名', 'ES95 %（负值）', 'ES95 收益 %（负值为损失），另报 ES 损失差', '表 11')
    add('RF 来源', '与行情同源', '外部 CH-3 工作簿', '表 2')
    path = DOCS / 'REVISION_LEDGER_ZH.csv'
    DOCS.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['项目', '修复前', '修复后', '结果文件'])
        w.writerows(rows)
    return path


if __name__ == '__main__':
    from final_data import Results
    results = Results()
    N = numbers(results, 'zh')
    print(audit_plan(N))
    print(final_audit(N))
    for lang in ('zh', 'en'):
        print(teacher_qa(numbers(results, lang), lang))
    print(ledger(results))
