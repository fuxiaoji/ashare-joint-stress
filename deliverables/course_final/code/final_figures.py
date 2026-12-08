"""Bilingual figures for the final course edition, all drawn from Results."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import colors
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
INK, TEAL, GOLD, RED, GRAY, PALE, BLUE, MIST = '#183747', '#007A71', '#D28F37', '#AB463D', '#60737B', '#E8F1EE', '#2F6F9F', '#9FB2B8'
STYLE = {('market', 'full'): (MIST, '-'), ('lowvol', 'full'): (INK, '-'), ('middle', 'full'): (TEAL, '-'), ('tilt25', 'full'): (GOLD, '-'),
         ('lowvol', 'budget'): (BLUE, '--'), ('middle', 'budget'): (RED, '--'), ('tilt50', 'full'): ('#C9A66B', ':'),
         ('lowvol', 'constant'): (BLUE, ':'), ('middle', 'constant'): (RED, ':')}
FREQUENCIES = {'F0': ('每月一次', 'Monthly'), 'F1': ('每日一次', 'Daily'), 'F2': ('每日四次', 'Four times a day')}


def draw(results, lang, out):
    zh = lang == 'zh'
    L = lambda a, b: a if zh else b
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family': 'Microsoft YaHei' if zh else 'Segoe UI', 'font.size': 11, 'axes.unicode_minus': False,
                         'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': GRAY, 'ytick.color': GRAY,
                         'axes.edgecolor': '#C9D4D1', 'axes.spines.right': False, 'axes.spines.top': False, 'figure.facecolor': 'white'})
    names = {(s, r): results.label(s, r, lang) for s, r, *_ in __import__('final_data').STRATEGIES}
    short = {('market', 'full'): L('市场', 'Market'), ('lowvol', 'full'): L('A 传统低波动', 'A Low-vol'),
             ('middle', 'full'): L('B 中间三组', 'B Middle'), ('tilt25', 'full'): L('C S倾斜', 'C S tilt'),
             ('lowvol', 'budget'): L('A + 风险预算', 'A + budget'), ('middle', 'budget'): L('B + 风险预算', 'B + budget')}
    main = [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('tilt25', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]

    def save(fig, key):
        fig.savefig(out / f'{key}.png', dpi=200, facecolor='white', bbox_inches='tight', pad_inches=.12)
        plt.close(fig)

    def box(ax, x, y, w, h, text, color=TEAL, fill=PALE, size=12, weight='bold', color_text=None):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=.03', fc=fill, ec=color, lw=1.3))
        ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', size=size, weight=weight, color=color_text or INK)

    def arrow(ax, x1, y1, x2, y2):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops={'arrowstyle': '->', 'color': GRAY, 'lw': 1.4})

    def nav(key, bp=10):
        series = results.series(*key, bp).loc['2001-02':'2024-12']
        return pd.concat([pd.Series([1.], index=[series.index[0] - pd.Timedelta(days=1)]), (1 + series).cumprod()])

    # ---- concept figures --------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(11.6, 1.45), layout='constrained')
    ax.set(xlim=(0, 11.6), ylim=(0, 1.35)); ax.axis('off')
    steps = L(['组合分散化理论\n风险如何相加', '共同下跌指标 S\n坏日里谁同跌', '五分组资产定价\n高 S 有无补偿',
               '风险管理策略\n仓位与倾斜', '收益与下行保护\n回撤、ES、Sortino', 'PairMask 拓展\n预测未来联合承压'],
              ['Portfolio theory\nhow risks add up', 'Score S\nwho falls together', 'Quintile pricing\nis high S paid',
               'Risk rules\nposition and tilt', 'Return and downside\nDD, ES, Sortino', 'PairMask outlook\njoint stress forecast'])
    for i, text_ in enumerate(steps):
        x = .04 + i * 1.94
        box(ax, x, .2, 1.8, .95, text_, size=9.8)
        if i < len(steps) - 1:
            arrow(ax, x + 1.81, .675, x + 1.93, .675)
    save(fig, 'roadmap')

    # Teaching example: four calm sectors, equal weights, different pairwise correlations (hypothetical).
    fig, ax = plt.subplots(figsize=(9.6, 3.9), layout='constrained')
    rho = np.array([0., .3, .6, .9]); sigma = 20.
    portfolio = sigma * np.sqrt((1 + 3 * rho) / 4)
    bars = ax.bar([L('相关系数 0', 'ρ = 0'), L('相关系数 0.3', 'ρ = 0.3'), L('相关系数 0.6', 'ρ = 0.6'), L('相关系数 0.9', 'ρ = 0.9')],
                  portfolio, color=[TEAL, '#3F9A92', GOLD, RED], width=.62)
    for bar, value in zip(bars, portfolio):
        ax.text(bar.get_x() + bar.get_width() / 2, value - .7, f'{value:.1f}%', ha='center', va='top', weight='bold', color='white')
    ax.axhline(sigma, color=INK, ls='--', lw=1)
    ax.text(-.42, sigma + .5, L('单个行业年化波动率 20%', 'Each sector alone: 20% annual volatility'), ha='left', size=10, color=INK)
    ax.set_ylim(0, 26); ax.set_ylabel(L('等权组合年化波动率 %', 'Equal-weight portfolio volatility %'))
    ax.set_title(L('钢铁、通信、医药、白酒各占 25%：每个行业都很稳，组合未必稳（教学假设）',
                   'Steel, telecom, pharma and spirits at 25% each: calm sectors, less calm portfolio (hypothetical)'), size=11.5, loc='left')
    save(fig, 'diversification')

    # Teaching example of the score: share of peers also in distress on a stock's own bad days.
    sectors = L(['钢铁', '通信', '医药', '白酒', '银行', '电力', '家电', '化工'], ['Steel', 'Telecom', 'Pharma', 'Spirits', 'Bank', 'Power', 'Appliance', 'Chemical'])
    bad = {0: [2, 6], 1: [2, 5, 8], 2: [5, 7], 3: [2, 6], 4: [5], 5: [0, 5], 6: [1, 8], 7: [4, 6]}
    fig, ax = plt.subplots(figsize=(10.2, 4.3), layout='constrained')
    for i in range(8):
        for d in range(10):
            flag = d in bad[i]
            ax.add_patch(Rectangle((d, 7 - i), .94, .86, fc='#F3D9D4' if flag else PALE, ec='white'))
            if flag:
                ax.text(d + .47, 7 - i + .43, L('坏日', 'bad'), ha='center', va='center', size=9, color=RED, weight='bold')
    ax.add_patch(Rectangle((-.05, .04), 10, 1, fill=False, ec=TEAL, lw=2.4))
    ax.set_xticks(np.arange(10) + .47, [L('第 %d 天' % (d + 1), 'Day %d' % (d + 1)) for d in range(10)])
    ax.set_yticks(np.arange(8) + .45, sectors[::-1]); ax.tick_params(length=0); ax.set_ylim(-.02, 7.9)
    for side in ax.spines.values():
        side.set_visible(False)
    share = (2 / 7 + 4 / 7 + 0 / 7) / 3
    ax.set_title(L('通信股有 3 个坏日；坏日中其他股票也处于坏日的比例分别为 2/7、4/7、0/7，S ≈ 29%（教学示意，假设数据）',
                   'Telecom has three bad days; the share of peers also in distress is 2/7, 4/7 and 0/7, so S ≈ 29%\n(illustration with hypothetical data)'),
                size=11, loc='left', pad=12)
    save(fig, 'signal_example')

    fig, ax = plt.subplots(figsize=(11.2, 3.5), layout='constrained')
    ax.set(xlim=(0, 11.2), ylim=(0, 3.4)); ax.axis('off')
    box(ax, .1, 1.1, 2.3, 1.2, L('月末全部合格股票\n按 S 从低到高排序', 'All eligible stocks\nranked by S, low to high'), size=11)
    labels = L(['Q1（S 最低）', 'Q2', 'Q3', 'Q4', 'Q5（S 最高）'], ['Q1 (lowest S)', 'Q2', 'Q3', 'Q4', 'Q5 (highest S)'])
    for i, text in enumerate(labels):
        y = 2.72 - i * .56
        box(ax, 3.2, y, 2.5, .46, text, size=10.5, fill=PALE if i not in (0, 4) else ('#FCEFE3' if i == 4 else '#E3ECF4'), color=GRAY if i not in (0, 4) else (GOLD if i == 4 else BLUE))
        arrow(ax, 2.42, 1.7, 3.18, y + .23)
    box(ax, 6.6, 1.1, 2.1, 1.2, L('形成月确定\n名单与权重', 'Formation month\nnames and weights'), size=11)
    box(ax, 9.3, 1.1, 1.8, 1.2, L('下一月\n实际收益', 'Next month\nrealized return'), size=11)
    arrow(ax, 5.72, 1.7, 6.58, 1.7)
    arrow(ax, 8.72, 1.7, 9.28, 1.7)
    save(fig, 'sort_flow')

    fig, ax = plt.subplots(figsize=(11.2, 2.7), layout='constrained')
    ax.set(xlim=(0, 11.2), ylim=(0, 2.6)); ax.axis('off')
    steps = L(['信号月 M\n月末计算 S、波动率、市值', '入场月 M+1\n最后一个交易日收盘成交', '持有月 M+2\n逐日估值，现金计无风险利息'],
              ['Signal month M\nS, volatility and cap at month-end', 'Entry month M+1\ntrade at the closing prices', 'Holding month M+2\ndaily valuation, cash earns RF'])
    for i, text in enumerate(steps):
        box(ax, .15 + i * 3.75, .95, 3.2, 1.25, text, size=11)
        if i < 2:
            arrow(ax, 3.37 + i * 3.75, 1.58, 3.88 + i * 3.75, 1.58)
    ax.text(5.6, .45, L('风险预算：用截至信号月的 12 个月收益估计年化波动率，仓位 = min(1, 15% ÷ 估计波动率)',
                       'Risk budget: annualized volatility from the twelve months ending at M; equity = min(1, 15% / estimate)'),
            ha='center', size=11, color=INK)
    save(fig, 'timeline')

    fig, ax = plt.subplots(figsize=(11.2, 2.2), layout='constrained')
    ax.set(xlim=(0, 11.2), ylim=(0, 2.1)); ax.axis('off')
    box(ax, .15, .45, 4.6, 1.25, L('历史指标 S：向后看\n统计过去一年里已经发生的共同坏日', 'Historical S: backward looking\ncounts bad days already observed'), size=11)
    box(ax, 6.45, .45, 4.6, 1.25, L('PairMask：向前看\n预测未来一小时哪些行业同时承压', 'PairMask: forward looking\npredicts which sectors stress together'), size=11, color=GOLD, fill='#FDF4E6')
    arrow(ax, 4.8, 1.08, 6.42, 1.08)
    save(fig, 'pm_path')

    # ---- pricing exhibits -------------------------------------------------------------------
    groups = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'H-L']
    fig, ax = plt.subplots(figsize=(9.2, 3.7), layout='constrained')
    x = np.arange(6)
    vw = [100 * results.alpha('vw', g, 'raw').estimate for g in groups]
    ew = [100 * results.alpha('ew', g, 'raw').estimate for g in groups]
    ax.bar(x - .19, vw, width=.38, color=[TEAL] * 5 + [RED], label=L('市值加权（主结果）', 'Value weighted (main)'))
    ax.bar(x + .19, ew, width=.38, color=[GRAY] * 5 + [MIST], label=L('等权（稳健性）', 'Equal weighted (robustness)'))
    for i, (a, b) in enumerate(zip(vw, ew)):
        ax.text(i - .19, a + .03, f'{a:.2f}', ha='center', size=9.5, weight='bold')
        ax.text(i + .19, b + .03, f'{b:.2f}', ha='center', size=9.5, color=GRAY)
    ax.axhline(0, color=INK, lw=.8)
    ax.set_xticks(x, groups); ax.set_ylabel(L('2001–2024 平均月收益 %', 'Mean monthly return 2001–2024 %'))
    ax.legend(frameon=False, loc='upper left'); ax.set_ylim(0, 1.75)
    save(fig, 'quintile_bars')

    traits = results.traits.groupby('group')[['cap_share', 'vw_vol', 'ew_vol']].mean().loc[['Q1', 'Q2', 'Q3', 'Q4', 'Q5']]
    states = results.states_q.set_index('portfolio').loc[['Q1', 'Q2', 'Q3', 'Q4', 'Q5']]
    fig, axs = plt.subplots(1, 2, figsize=(10.2, 3.5), layout='constrained')
    ax = axs[0]
    ax.bar(x[:5] - .19, 100 * traits.cap_share, width=.38, color=BLUE, label=L('占全市场市值 %', 'Share of market capitalization %'))
    ax.bar(x[:5] + .19, 100 * traits.vw_vol, width=.38, color=GOLD, label=L('市值加权日波动率 %', 'Value-weighted daily volatility %'))
    for i in range(5):
        ax.text(i - .19, 100 * traits.cap_share.iloc[i] + .7, f'{100 * traits.cap_share.iloc[i]:.1f}', ha='center', size=9)
        ax.text(i + .19, 100 * traits.vw_vol.iloc[i] + .7, f'{100 * traits.vw_vol.iloc[i]:.2f}', ha='center', size=9)
    ax.set_xticks(x[:5], groups[:5]); ax.legend(frameon=False, fontsize=9, loc='upper right', ncol=1); ax.set_ylim(0, 58)
    ax = axs[1]
    ax.bar(x[:5] - .19, 100 * states.stress, width=.38, color=RED, label=L('市场最差 10% 月份', 'Worst tenth of market months'))
    ax.bar(x[:5] + .19, 100 * states.other, width=.38, color=TEAL, label=L('其余月份', 'Other months'))
    for i in range(5):
        ax.text(i - .19, 100 * states.stress.iloc[i] - .7, f'{100 * states.stress.iloc[i]:.1f}', ha='center', va='top', size=9.5, color=RED, weight='bold')
        ax.text(i + .19, 100 * states.other.iloc[i] + .2, f'{100 * states.other.iloc[i]:.1f}', ha='center', size=9)
    ax.axhline(0, color=INK, lw=.8); ax.set_xticks(x[:5], groups[:5]); ax.legend(frameon=False, fontsize=9, loc='lower left', ncol=2); ax.set_ylim(-21.5, 4.5)
    ax.set_title(L('市场下跌时谁亏得多', 'Losses when the market falls'), loc='left')
    save(fig, 'quintile_traits')

    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.2), layout='constrained', sharey=True)
    labels = [L('原始价差', 'Raw spread'), 'CAPM α', 'FF3 α', 'CH-3 α']
    for ax, weight, title in zip(axs, ['vw', 'ew'], [L('市值加权', 'Value weighted'), L('等权', 'Equal weighted')]):
        rows = [results.alpha(weight, 'H-L', m) for m in ('raw', 'CAPM', 'FF3', 'CH3')]
        y = np.arange(4)
        ax.hlines(y, [100 * (r.estimate - 1.96 * r.se) for r in rows], [100 * (r.estimate + 1.96 * r.se) for r in rows], color=TEAL, lw=2.4)
        ax.scatter([100 * r.estimate for r in rows], y, color=INK, s=46, zorder=3)
        for i, r in enumerate(rows):
            ax.text(100 * r.estimate, i - .3, f'{100 * r.estimate:+.2f}', ha='center', size=9.5, weight='bold')
        ax.axvline(0, color=GRAY, ls='--', lw=.9); ax.set_yticks(y, labels); ax.set_ylim(3.65, -.65)
        ax.set_title(title, loc='left'); ax.set_xlabel(L('月均 %（95% HAC 区间）', 'Monthly % (95% HAC interval)'))
    save(fig, 'alpha_forest')
    fig, axs = plt.subplots(2, 1, figsize=(4.9, 4.3), layout='constrained', sharex=True)
    for ax, weight, title in zip(axs, ['vw', 'ew'], [L('市值加权', 'Value weighted'), L('等权', 'Equal weighted')]):
        rows = [results.alpha(weight, 'H-L', m) for m in ('raw', 'CAPM', 'FF3', 'CH3')]
        y = np.arange(4)
        ax.hlines(y, [100 * (r.estimate - 1.96 * r.se) for r in rows], [100 * (r.estimate + 1.96 * r.se) for r in rows], color=TEAL, lw=2.6)
        ax.scatter([100 * r.estimate for r in rows], y, color=INK, s=50, zorder=3)
        for i, r in enumerate(rows):
            ax.text(100 * r.estimate, i - .3, f'{100 * r.estimate:+.2f}', ha='center', size=10.5, weight='bold')
        ax.axvline(0, color=GRAY, ls='--', lw=.9); ax.set_yticks(y, labels); ax.set_ylim(3.65, -.65)
        ax.set_title(title, loc='left', size=12)
    axs[1].set_xlabel(L('月均 %（95% HAC 区间）', 'Monthly % (95% HAC interval)'))
    save(fig, 'alpha_forest_tall')

    # Decomposition of the high-minus-low spread under the local three-factor model.
    fig, axs = plt.subplots(1, 2, figsize=(10.2, 3.6), layout='constrained')
    row = results.decomposition.query("weight=='vw' and model=='FF3'").iloc[0]
    spread = results.cd.query("weight=='vw' and portfolio=='H-L'")
    panels = [([L('全市场单变量排序 Q', 'Whole-market sort Q')], [row.spread, row.factor_1, row.factor_2, row.factor_3, row.alpha]),
              ([L('双重排序 CD', 'Double sort CD')], [spread[spread.model == 'raw'].estimate.iloc[0],
                                                     results.cd_diagnostics['market_contribution'], results.cd_diagnostics['size_contribution'],
                                                     results.cd_diagnostics['value_contribution'], spread[spread.model == 'FF3'].estimate.iloc[0]])]
    labels = [L('原始价差', 'Raw spread'), L('市场', 'Market'), L('规模', 'Size'), L('价值', 'Value'), L('α', 'Alpha')]
    for ax, ((title,), values) in zip(axs, panels):
        total = 100 * values[0]
        ax.bar(0, total, color=INK)
        ax.text(0, total + .03, f'{total:.2f}', ha='center', va='bottom', size=10, weight='bold')
        running = 0.
        for i, (value, color) in enumerate(zip(values[1:], [BLUE, GOLD, TEAL, RED]), start=1):
            value = 100 * value
            ax.bar(i, abs(value), bottom=running if value >= 0 else running + value, color=color)
            ax.plot([i - .62, i + .62], [running, running], color=GRAY, lw=.8, ls=':')
            ax.text(i, running + value + .03, f'{value:+.2f}', ha='center', va='bottom', size=10, weight='bold')
            running += value
        ax.set_xticks(range(5), labels); ax.axhline(0, color=GRAY, lw=.8); ax.set_title(title, loc='left'); ax.set_ylabel(L('月均 %', 'Monthly %'))
        ax.set_ylim(min(0, running) - .25, max(total, running) + .3)
    save(fig, 'waterfall')

    grid = 100 * results.grid
    fig, ax = plt.subplots(figsize=(8.2, 3.9), layout='constrained')
    cmap = colors.LinearSegmentedColormap.from_list('sea', ['#FCF6E7', '#B7D8CE', '#006A65'])
    im = ax.imshow(grid, cmap=cmap, aspect='auto', vmin=0, vmax=grid.to_numpy().max())
    tvalues = results.cd_grid.set_index('band').t
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f'{grid.iloc[i, j]:.2f}', ha='center', va='center', size=12, color='white' if grid.iloc[i, j] > .9 else INK)
    ax.set_xticks(range(5), [f'CD{k}' for k in range(1, 6)]); ax.set_yticks(range(5), [f'V{i}' for i in range(1, 6)])
    ax.set_xlabel(L('共同下跌风险 S　低 → 高', 'Co-distress risk S   low → high')); ax.set_ylabel(L('自身波动率　低 → 高', 'Own volatility   low → high'))
    ax.set_title(L('25 个单元格的平均月收益 %（市值加权）', 'Mean monthly return % of 25 cells (value weighted)'), loc='left', size=11.5)
    save(fig, 'grid')

    # ---- strategy exhibits ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10.2, 4.4), layout='constrained')
    for key in main:
        line = nav(key)
        color, style = STYLE[key]
        ax.plot(line.index, line.to_numpy(), color=color, lw=1.9 if key in (('middle', 'budget'), ('lowvol', 'full')) else 1.4, ls=style, label=short[key])
    ax.set_yscale('log'); ax.set_yticks([1, 2, 5, 10, 20], ['1', '2', '5', '10', '20'])
    ax.set_ylabel(L('1 元本金的累计净值（对数刻度，扣除 10 bp 成本）', 'Wealth of 1 unit (log scale, net of 10 bp)'))
    ax.legend(frameon=False, ncol=3, loc='upper left', fontsize=9.5)
    ax.set_title(L('累计净值 2001–2024', 'Cumulative net wealth 2001–2024'), loc='left', size=12)
    save(fig, 'nav')

    fig, ax = plt.subplots(figsize=(10.2, 3.5), layout='constrained')
    for key in main:
        line = nav(key)
        ax.plot(line.index, 100 * (line / line.cummax() - 1).to_numpy(), color=STYLE[key][0], lw=1.3, ls=STYLE[key][1], label=short[key])
    ax.legend(frameon=False, ncol=6, loc='lower left', fontsize=9); ax.set_ylabel(L('回撤 %', 'Drawdown %'))
    ax.set_title(L('相对此前高点的回撤（日度净值）', 'Drawdown from the running peak (daily net wealth)'), loc='left', size=12)
    save(fig, 'drawdown')

    fig, ax = plt.subplots(figsize=(9.2, 4.6), layout='constrained')
    color_of = {'market': MIST, 'full': INK, 'budget': RED, 'constant': BLUE}
    for strategy, rule, *_ in __import__('final_data').STRATEGIES:
        row = results.perf(strategy, rule)
        size = 60 + 260 * row.equity
        ax.scatter(100 * row.cagr, 100 * row.mdd, s=size, color=color_of[rule] if strategy != 'market' else MIST, alpha=.85, edgecolor='white', lw=1.2, zorder=3)
        name = short.get((strategy, rule)) or (L('C 倾斜', 'C tilt') if strategy.startswith('tilt') else '')
        offset = {('market', 'full'): (10, 4), ('lowvol', 'budget'): (-11, 9), ('tilt25', 'full'): (10, -9), ('tilt50', 'full'): None,
                 ('tilt25', 'budget'): (10, -24), ('tilt50', 'budget'): None}.get((strategy, rule), (0, 11))
        if offset is None:
            continue
        if (strategy, rule) in short:
            ax.annotate(short[(strategy, rule)], (100 * row.cagr, 100 * row.mdd), xytext=offset, textcoords='offset points',
                        ha='right' if offset[0] < 0 else 'left' if offset[0] else 'center', size=9.5,
                        weight='bold' if (strategy, rule) == __import__('final_data').FINAL else 'normal')
        elif strategy.startswith('tilt'):
            ax.annotate(L('C 倾斜 + 预算', 'C tilt + budget') if rule == 'budget' else L('C 倾斜', 'C tilt'),
                        (100 * row.cagr, 100 * row.mdd), xytext=offset, textcoords='offset points',
                        ha='right' if offset[0] < 0 else 'left' if offset[0] else 'center', size=8.5, color=GRAY)
    ax.set_xlabel(L('净年化收益 %', 'Net annualized return %')); ax.set_ylabel(L('最大回撤 %（越接近 0 越好）', 'Maximum drawdown % (closer to 0 is better)'))
    ax.set_title(L('收益与回撤：气泡大小为平均股票仓位（2001–2024，10 bp）', 'Return against drawdown; bubble area is average equity (2001–2024, 10 bp)'), loc='left', size=11.5)
    save(fig, 'scatter')

    fig, axs = plt.subplots(1, 3, figsize=(10.4, 3.5), layout='constrained')
    panels = [('es95', L('ES95%：最差 5% 交易日的平均日收益 %', 'ES95%: mean return of the worst 5% of days %')),
              ('downside', L('年化下行波动率 %', 'Annualized downside deviation %')), ('sortino', L('Sortino 比率', 'Sortino ratio'))]
    for ax, (metric, title) in zip(axs, panels):
        values = [results.perf(*key)[metric] * (100 if metric != 'sortino' else 1) for key in main]
        ax.barh(np.arange(len(main))[::-1], values, color=[STYLE[k][0] for k in main], height=.62)
        ax.set_yticks(np.arange(len(main))[::-1], [short[k] for k in main] if ax is axs[0] else [''] * len(main))
        for i, value in enumerate(values):
            ax.text(value + (.03 if metric != 'es95' else -.03), len(main) - 1 - i, f'{value:.2f}', va='center', ha='left' if metric != 'es95' else 'right', size=9, weight='bold')
        ax.set_title(title, size=10.5, loc='left')
        if metric == 'es95':
            ax.set_xlim(-4.3, -.5)
        elif metric == 'downside':
            ax.set_xlim(0, 21)
        else:
            ax.set_xlim(0, .82)
    save(fig, 'tail')

    fig, axs = plt.subplots(3, 1, figsize=(5.3, 4.35), layout='constrained')
    for ax, (metric, title) in zip(axs, panels):
        values = [results.perf(*key)[metric] * (100 if metric != 'sortino' else 1) for key in main]
        ax.barh(np.arange(len(main))[::-1], values, color=[STYLE[k][0] for k in main], height=.64)
        ax.set_yticks(np.arange(len(main))[::-1], [short[k] for k in main])
        ax.tick_params(axis='y', labelsize=10)
        ax.set_title(title, size=10.5, loc='left')
        for i, value in enumerate(values):
            ax.text(value + (.03 if metric != 'es95' else -.03), len(main) - 1 - i, f'{value:.2f}', va='center',
                    ha='left' if metric != 'es95' else 'right', size=9.5, weight='bold')
        if metric == 'es95':
            ax.set_xlim(-4.4, -1.2)
        elif metric == 'downside':
            ax.set_xlim(0, 24)
        else:
            ax.set_xlim(0, .95)
    save(fig, 'tail_tall')

    fig, ax = plt.subplots(figsize=(10.2, 3.1), layout='constrained')
    monthly = results.monthly
    for key in (('lowvol', 'budget'), ('middle', 'budget')):
        block = monthly[(monthly.strategy == key[0]) & (monthly.rule == key[1]) & (monthly.month <= '2024-12')].copy()
        block['date'] = pd.to_datetime(block.month + '-01')
        color, style = STYLE[key]
        ax.plot(block.date, 100 * block.equity, color=color, lw=1.6, ls=style, label=short[key])
        ax.axhline(100 * results.share[key[0]], color=color, lw=.9, ls=':')
    ax.set_ylim(20, 105); ax.set_ylabel(L('月初股票仓位 %', 'Equity share at the start of the month %'))
    ax.legend(frameon=False, ncol=4, loc='lower right', fontsize=9.5)
    ax.set_title(L('动态风险预算的股票仓位（点线：2001–2012 平均仓位，即恒定仓位对照）', 'Equity share under the dynamic budget (dotted: 2001–2012 mean, the constant-share control)'), loc='left', size=11)
    save(fig, 'equity_share')

    fig, axs = plt.subplots(1, 2, figsize=(10.2, 3.5), layout='constrained')
    keys = [('lowvol', 'full'), ('middle', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]
    width = .2
    for ax, metric, title in zip(axs, ['cagr', 'mdd'], [L('净年化收益 %', 'Net annualized return %'), L('最大回撤 %', 'Maximum drawdown %')]):
        for i, key in enumerate(keys):
            values = [100 * results.perf(*key, period)[metric] for period in ('early', 'late')]
            ax.bar(np.arange(2) + (i - 1.5) * width, values, width=width * .92, color=STYLE[key][0], label=short[key])
            for j, value in enumerate(values):
                ax.text(j + (i - 1.5) * width, value + (.25 if metric == 'cagr' else -.25), f'{value:.1f}', ha='center', va='bottom' if metric == 'cagr' else 'top', size=8.5)
        ax.set_xticks(np.arange(2), [L('2001–2012 研究期', '2001–2012 research'), L('2013–2024 固定规则期', '2013–2024 fixed rule')])
        ax.set_title(title, loc='left'); ax.axhline(0, color=INK, lw=.8)
    axs[0].legend(frameon=False, fontsize=9, loc='upper left')
    save(fig, 'subperiod')

    e = results.episodes[results.episodes.bp == 10]
    windows = e[(e.strategy == 'market') & (e.rule == 'full')].sort_values('start')
    keys = [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]
    fig, ax = plt.subplots(figsize=(10.2, 3.4), layout='constrained')
    width = .16
    for i, key in enumerate(keys):
        block = e[(e.strategy == key[0]) & (e.rule == key[1])].sort_values('start')
        values = 100 * block.ret.to_numpy()
        ax.bar(np.arange(len(windows)) + (i - 2) * width, values, width=width * .92, color=STYLE[key][0], label=short[key])
        for j, value in enumerate(values):
            ax.text(j + (i - 2) * width, value - 1.2, f'{value:.0f}', ha='center', va='top', size=8, color='white', weight='bold')
    ax.set_xticks(np.arange(len(windows)), [f'{a.start[:7]}\n→ {a.end[:7]}' for a in windows.itertuples()])
    ax.set_ylabel(L('区间累计收益 %', 'Cumulative return %')); ax.legend(frameon=False, ncol=5, fontsize=9, loc='upper left', bbox_to_anchor=(0, -0.24))
    ax.set_title(L('四段共享的市场压力窗口（市场滚动一年亏损最深的四段）', 'Four shared stress windows (deepest one-year market losses)'), loc='left', size=11.5)
    save(fig, 'stress_windows')

    # ---- PairMask exhibits ------------------------------------------------------------------
    scores = results.bridge_scores[results.bridge_scores.weights == 'inverse_vol'].set_index('model')
    laws = L(['历史经验', '独立边际', '条件伯努利', 'PairMask'], ['Historical', 'Independent', 'Cond. Bernoulli', 'PairMask'])
    order = ['historical', 'independent', 'cb', 'pm']
    fig, ax = plt.subplots(figsize=(8.2, 3.2), layout='constrained')
    bars = ax.bar(laws, [scores.loc[m, 'alarm_brier'] for m in order], color=[GRAY, BLUE, TEAL, GOLD], width=.58)
    for bar, m in zip(bars, order):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + .0008, f'{scores.loc[m, "alarm_brier"]:.4f}', ha='center', weight='bold', size=10)
    fig.suptitle(L('“半数资金承压”概率的预测误差（968 个面板日，越低越好）', 'Forecast error for the half-capital stress event (968 panel-days, lower is better)'), x=.01, ha='left', size=11.5)
    save(fig, 'pm_scores')

    allocation = results.bridge_allocation[results.bridge_allocation.panel == 'composite'].set_index('model')
    realized = results.bridge_realized.set_index('model')
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.3), layout='constrained')
    ticks = L(['历史经验', '独立边际', 'CB', 'PairMask'], ['History', 'Indep.', 'CB', 'PairMask'])
    first = axs[0].bar([*ticks, L('逆波动基准', 'Inv-vol base')], [realized.loc[m, 'realized_second'] for m in order] + [realized.loc['A', 'realized_second']],
                       color=[GRAY, BLUE, TEAL, GOLD, INK], width=.62)
    axs[0].tick_params(axis='x', labelsize=9)
    for bar, m in zip(first, order + ['A']):
        axs[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + .0007, f'{realized.loc[m, "realized_second"]:.4f}', ha='center', size=9.5, weight='bold')
    axs[0].set_title(L('实际承压资金集中度 Z²（越低越好）', 'Realized stressed-capital concentration Z² (lower is better)'), loc='left', size=11)
    x = np.arange(4); width = .38
    axs[1].bar(x - width / 2, [100 * allocation.loc[m, 'cagr'] for m in order], width, color=TEAL, label='CAGR')
    axs[1].bar(x + width / 2, [100 * allocation.loc[m, 'mdd'] for m in order], width, color=RED, label=L('最大回撤', 'Max DD'))
    axs[1].axhline(0, color=INK, lw=.8); axs[1].set_xticks(x, ticks); axs[1].tick_params(axis='x', labelsize=9); axs[1].set_ylim(-12.5, 25)
    axs[1].legend(frameon=False, fontsize=9, loc='upper right', ncol=2)
    axs[1].set_title(L('23 个持有月的净年化与回撤 %', 'Net CAGR and drawdown over 23 holding months %'), loc='left', size=11)
    save(fig, 'pm_alloc')

    costs = results.intraday_cost
    fig, ax = plt.subplots(figsize=(9.2, 3.3), layout='constrained')
    x = np.arange(3); width = .26
    fee_labels = [('0', L('0 bp', '0 bp')), ('5', L('5 bp', '5 bp')), ('10', L('10 bp', '10 bp')), ('20', L('20 bp', '20 bp')), ('real', L('制度费率', 'Institutional fees'))]
    for i, (cost, label) in enumerate(fee_labels):
        values = [100 * costs.loc[(f, cost), 'cagr'] for f in ('F0', 'F1', 'F2')]
        ax.bar(x + (i - 2) * width, values, width=width * .9, color=[MIST, BLUE, TEAL, GOLD, RED][i], label=label)
    fee_legend = L('每边交易成本', 'Cost per side')
    ax.set_xticks(x, [L('%s（日均成交 %s）' % (FREQUENCIES[f][0 if zh else 1], f'{100 * costs.loc[(f, "10"), "daily_turn"]:.1f}%'),
                      '%s (daily turnover %s)' % (FREQUENCIES[f][0 if zh else 1], f'{100 * costs.loc[(f, "10"), "daily_turn"]:.1f}%')) for f in ('F0', 'F1', 'F2')])
    ax.axhline(0, color=INK, lw=.8); ax.legend(frameon=False, ncol=5, fontsize=9, loc='lower left', title=fee_legend)
    ax.set_ylabel(L('净年化收益 %', 'Net annualized return %'))
    ax.set_title(L('32 只股票 2024–2025：调仓越频繁，成本吃掉的收益越多', '32 stocks, 2024–2025: faster trading, more return lost to costs'), loc='left', size=11.5)
    save(fig, 'pm_frequency')
    return out


def slide_exhibits(results, lang, out):
    """Slide-sized exhibits drawn at their placement size so label text stays legible."""
    zh = lang == 'zh'
    L = lambda a, b: a if zh else b
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family': 'Microsoft YaHei' if zh else 'Segoe UI', 'font.size': 12, 'axes.unicode_minus': False,
                         'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': GRAY, 'ytick.color': GRAY,
                         'axes.edgecolor': '#C9D4D1', 'axes.spines.right': False, 'axes.spines.top': False, 'figure.facecolor': 'white'})
    save = lambda fig, key: (fig.savefig(out / f'{key}.png', dpi=200, facecolor='white', bbox_inches='tight', pad_inches=.08), plt.close(fig))
    # Waterfall of the whole-market spread under the local three-factor model.
    row = results.decomposition.query("weight=='vw' and model=='FF3'").iloc[0]
    fig, ax = plt.subplots(figsize=(6.3, 3.1), layout='constrained')
    values = [row.spread, row.factor_1, row.factor_2, row.factor_3, row.alpha]
    labels = [L('原始价差', 'Raw'), L('市场', 'Market'), L('规模', 'Size'), L('价值', 'Value'), L('α', 'Alpha')]
    running = 0.
    for i, (value, color) in enumerate(zip(values, [INK, BLUE, GOLD, TEAL, RED])):
        value = 100 * value
        if i == 0:
            ax.bar(i, value, color=color, width=.62)
            ax.text(i, value + .04, f'{value:+.2f}', ha='center', size=13, weight='bold')
        elif i == 4:
            ax.bar(i, value, bottom=running, color=color, width=.62)
            ax.text(i, running + value - .06, f'{value:+.2f}', ha='center', va='top', size=13, weight='bold')
        else:
            ax.bar(i, abs(value), bottom=running if value >= 0 else running + value, color=color, width=.62)
            ax.plot([i - .42, i + .42], [running, running], color=GRAY, lw=1, ls=':')
            ax.text(i, running + value + (.05 if value >= 0 else -.05), f'{value:+.2f}', ha='center',
                    va='bottom' if value >= 0 else 'top', size=13, weight='bold')
            running += value
    ax.axhline(0, color=GRAY, lw=.9)
    ax.set_xticks(range(5), labels); ax.set_ylabel(L('月均 %', 'Monthly %'), fontsize=12)
    ax.set_ylim(-.35, .75)
    ax.set_title(L('H−L 价差的因子分解（FF3）', 'Factor decomposition of H−L (FF3)'), loc='left', size=13)
    save(fig, 'waterfall_slide')
    # What each group holds, and how it behaves in the worst market months.
    traits = results.traits.groupby('group')[['cap_share']].mean().loc[['Q1', 'Q2', 'Q3', 'Q4', 'Q5']]
    states = results.states_q.set_index('portfolio').loc[['Q1', 'Q2', 'Q3', 'Q4', 'Q5']]
    fig, axs = plt.subplots(1, 2, figsize=(5.9, 3.1), layout='constrained')
    x = np.arange(5)
    axs[0].bar(x, 100 * traits.cap_share, color=BLUE, width=.62)
    for i in range(5):
        axs[0].text(i, 100 * traits.cap_share.iloc[i] + 1.2, f'{100 * traits.cap_share.iloc[i]:.0f}', ha='center', size=11.5, weight='bold')
    axs[0].set_xticks(x, ['Q1', 'Q2', 'Q3', 'Q4', 'Q5']); axs[0].set_ylim(0, 60)
    axs[0].set_title(L('占全市场市值 %', 'Share of market cap %'), loc='left', size=12)
    axs[1].bar(x - .19, 100 * states.stress, width=.36, color=RED)
    axs[1].bar(x + .19, 100 * states.other, width=.36, color=TEAL)
    axs[1].axhline(0, color=INK, lw=.8)
    axs[1].set_xticks(x, ['Q1', 'Q2', 'Q3', 'Q4', 'Q5']); axs[1].set_ylim(-19, 4)
    axs[1].set_title(L('最差 10% 月份 vs 其余（%）', 'Worst tenth vs other months (%)'), loc='left', size=12)
    save(fig, 'traits_slide')
    # Three risk metrics with short row labels, sized for a narrow slide column.
    main = [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('tilt25', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]
    short = L(['市场', 'A', 'B', 'C', 'A+预算', 'B+预算'], ['Market', 'A', 'B', 'C', 'A+RB', 'B+RB'])
    colors = [STYLE[k][0] for k in main]
    panels = [('es95', L('ES95%：最差 5% 交易日的平均日收益 %', 'ES95%: mean of the worst 5% of days %'), 100, (-4.6, -.3)),
              ('downside', L('年化下行波动率 %', 'Annualized downside deviation %'), 100, (0, 24))]
    fig, axs = plt.subplots(2, 1, figsize=(4.5, 3.5), layout='constrained')
    for ax, (metric, title, scale, limits) in zip(axs, panels):
        values = [results.perf(*key)[metric] * scale for key in main]
        ax.barh(np.arange(6)[::-1], values, color=colors, height=.62)
        ax.set_yticks(np.arange(6)[::-1], short); ax.tick_params(axis='y', labelsize=12)
        ax.set_xlim(*limits); ax.set_title(title, loc='left', size=11.5)
        for i, value in enumerate(values):
            if metric == 'es95':
                ax.text(value - .07, 5 - i, f'{value:.2f}', va='center', ha='right', size=11, weight='bold')
            else:
                ax.text(value + .25, 5 - i, f'{value:.2f}', va='center', size=11, weight='bold')
        ax.tick_params(axis='x', labelsize=10.5)
    save(fig, 'tail_slide')
    return out
