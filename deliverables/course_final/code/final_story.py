"""Formatted numbers and course tables shared by the report, the slides and the summary."""
import numpy as np

from final_data import EXAMPLES, FINAL, GROUPS, PERIODS, STRATEGIES, VARIABLES, METRICS

NAME = {'market': 'mkt', 'lowvol': 'full_a', 'middle': 'full_b', 'tilt25': 'full_c25', 'tilt50': 'full_c50'}
RULE = {'full': '', 'budget': 'rb', 'constant': 'c'}
SHORT = {('market', 'full'): 'mkt', ('lowvol', 'full'): 'a', ('middle', 'full'): 'b', ('tilt25', 'full'): 'c25', ('tilt50', 'full'): 'c50',
         ('lowvol', 'budget'): 'arb', ('middle', 'budget'): 'brb', ('tilt25', 'budget'): 'c25rb', ('tilt50', 'budget'): 'c50rb',
         ('lowvol', 'constant'): 'ac', ('middle', 'constant'): 'bc', ('tilt25', 'constant'): 'c25c', ('tilt50', 'constant'): 'c50c'}
MAIN = [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('tilt25', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]


def numbers(results, lang='zh'):
    """Every figure quoted in the text, already formatted (returns in percent)."""
    zh = lang == 'zh'
    n = {}
    pct = lambda x, d=2: f'{100 * x:.{d}f}%'
    pcts = lambda x, d=2: f'{100 * x:+.{d}f}%'
    num = lambda x, d=2: f'{x:.{d}f}'
    # Whole-market quintile sort, value weighted.
    for group in ['Q1', 'Q2', 'Q3', 'Q4', 'Q5']:
        key = group.lower()
        raw = results.alpha('vw', group, 'raw')
        n[key] = pct(raw.estimate, 3); n[key + '_t'] = num(raw.t)
        n[key + '_sd'] = pct(results.descriptive.set_index('variable').loc[group, 'sd'])
        for model, tag in [('CAPM', 'capm'), ('FF3', 'ff3'), ('CH3', 'ch3')]:
            row = results.alpha('vw', group, model)
            n[f'{key}_{tag}'] = pct(row.estimate, 3); n[f'{key}_{tag}_t'] = num(row.t)
    raw = results.alpha('vw', 'H-L', 'raw')
    n.update(hl=pct(raw.estimate, 3), hl_sd=pct(results.descriptive.set_index('variable').loc['H-L', 'sd']), hl_t=num(raw.t))
    for model, tag in [('CAPM', 'capm'), ('FF3', 'ff3'), ('CH3', 'ch3')]:
        row = results.alpha('vw', 'H-L', model)
        n[f'hl_{tag}'] = pct(row.estimate, 3); n[f'hl_{tag}_t'] = num(row.t)
    for period in ['early', 'late', 'extension']:
        row = results.alpha('vw', 'H-L', 'raw', period)
        n[f'hl_{period}'] = pct(row.estimate); n[f'hl_{period}_t'] = num(row.t)
    for model, tag in [('FF3', 'ff3'), ('CH3', 'ch3')]:
        for period in ['early', 'late']:
            row = results.alpha('vw', 'H-L', model, period)
            n[f'hl_{tag}_{period}'] = pct(row.estimate); n[f'hl_{tag}_{period}_t'] = num(row.t)
    # Equal-weighted robustness.
    for group in ['Q1', 'Q5']:
        row = results.alpha('ew', group, 'raw'); n['ew_' + group.lower()] = pct(row.estimate); n['ew_' + group.lower() + '_t'] = num(row.t)
    for model, tag in [('raw', 'raw'), ('CAPM', 'capm'), ('FF3', 'ff3'), ('CH3', 'ch3')]:
        row = results.alpha('ew', 'H-L', model); n['ew_hl_' + tag] = pct(row.estimate, 3); n['ew_hl_' + tag + '_t'] = num(row.t)
    for group in ['Q2', 'Q3', 'Q4']:
        n['ew_' + group.lower()] = pct(results.alpha('ew', group, 'raw').estimate)
    traits = results.traits.groupby('group')[['cap_share', 'vw_vol', 'ew_vol', 'names']].mean()
    for group in ['Q1', 'Q2', 'Q3', 'Q4', 'Q5']:
        key = group.lower()
        n[key + '_cap'] = pct(traits.loc[group, 'cap_share'], 1); n[key + '_vol'] = pct(traits.loc[group, 'vw_vol'])
        n[key + '_ewvol'] = pct(traits.loc[group, 'ew_vol']); n[key + '_names'] = f"{traits.loc[group, 'names']:.0f}"
    states = results.states_q.set_index('portfolio')
    for group in ['Q1', 'Q5']:
        key = group.lower()
        n[key + '_stress'] = pct(states.loc[group, 'stress']); n[key + '_other'] = pct(states.loc[group, 'other'])
    n['stress_n'] = str(int(states.loc['Q1', 'stress_months']))
    row = results.decomposition.query("weight=='vw' and model=='FF3'").iloc[0]
    ch3 = results.decomposition.query("weight=='vw' and model=='CH3'").iloc[0]
    capm = results.decomposition.query("weight=='vw' and model=='CAPM'").iloc[0]
    n.update(d_mkt=pct(row.factor_1, 3), d_size=pct(row.factor_2, 3), d_value=pct(row.factor_3, 3), d_alpha=pct(row.alpha, 3),
             c_mkt=pct(ch3.factor_1, 3), c_smb=pct(ch3.factor_2, 3), c_vmg=pct(ch3.factor_3, 3),
             m_alpha=pct(capm.alpha, 3), m_mkt=pct(capm.factor_1, 3))
    # Double sort and the calm band.
    cd = results.cd[results.cd.weight == 'vw'].set_index(['portfolio', 'model'])
    for k in range(1, 6):
        n[f'cd{k}'] = pct(cd.loc[(f'Q{k}', 'raw'), 'estimate'], 3)
    for model, tag in [('raw', 'raw'), ('CAPM', 'capm'), ('FF3', 'ff3'), ('CH3', 'ch3')]:
        n['cd_hl_' + tag] = pct(cd.loc[('H-L', model), 'estimate'], 3); n['cd_hl_' + tag + '_t'] = num(cd.loc[('H-L', model), 't'])
    d = results.cd_diagnostics
    n.update(cd_size_load=num(d['size_loading']), cd_size=pct(d['size_contribution'], 3), cd_mkt=pct(d['market_contribution'], 3),
             cd_value=pct(d['value_contribution'], 3), cd_match_raw=pct(d['matched_raw'], 3), cd_match_raw_t=num(d['matched_raw_t']),
             cd_match_ff3=pct(d['matched_FF3'], 3), cd_match_ff3_t=num(d['matched_FF3_t']))
    for k in range(1, 6):
        row = results.perf(f'LV-CD{k}', 'full')
        n[f'lv{k}_cagr'] = pct(row.cagr); n[f'lv{k}_vol'] = pct(row.vol); n[f'lv{k}_mdd'] = pct(row.mdd)
        n[f'lv{k}_es'] = pct(row.es95); n[f'lv{k}_es_loss'] = pct(-row.es95)
    band_spread = 100 * (results.cd_grid.CD5 - results.cd_grid.CD1)
    snap = results.snapshot()
    n.update(cd_low=f'{band_spread.min():.2f}%', cd_high=f'{band_spread.max():.2f}%', snap_s_min=f'{100 * snap.score.min():.1f}%', snap_s_max=f'{100 * snap.score.max():.1f}%')
    n.update(corr_s_vol=f'{results.correlations.score_vol:.2f}', corr_s_cap=f'{results.correlations.score_log_cap:.2f}',
             cd_sig_bands='、'.join(str(int(b)) for b, t in zip(results.cd_grid.band, results.cd_grid.t) if t > 1.645),
             ret_ratio_arb=pct(results.perf('lowvol', 'budget').cagr / results.perf('lowvol', 'full').cagr, 1))
    # Sample description and the running sector examples.
    desc = results.descriptive.set_index('variable')
    n.update(rf_mean=pct(desc.loc['RF', 'mean']), mkt_mean=pct(desc.loc['MKT', 'mean']), smb_mean=pct(desc.loc['SMB', 'mean']),
             hml_mean=pct(desc.loc['HML', 'mean']), vmg_mean=pct(desc.loc['VMG', 'mean']))
    n.update(s_mean=pct(desc.loc['S', 'mean']), s_median=pct(desc.loc['S', 'median']), s_sd=pct(desc.loc['S', 'sd']),
             s_p10=pct(desc.loc['S', 'p10']), s_p90=pct(desc.loc['S', 'p90']), vol_mean=pct(desc.loc['Vol', 'mean']),
             firm_mean=pct(desc.loc['Firm return', 'mean']), firm_sd=pct(desc.loc['Firm return', 'sd']), firm_median=pct(desc.loc['Firm return', 'median']),
             n_stocks='5,333', n_months='288', n_stock_months='644,307', month_min='884', month_max='5,039')
    example = results.running_example()
    for code, *_ in EXAMPLES:
        key = code[:6]
        row = example.loc[code]
        n[f'ex_{key}_s'] = pct(row.score, 1); n[f'ex_{key}_s2'] = pct(row.score, 2); n[f'ex_{key}_vol'] = pct(row.vol); n[f'ex_{key}_q'] = f'Q{int(row.Q)}'
        n[f'ex_{key}_cap'] = f'{row.cap / 1e4:,.0f}'; n[f'ex_{key}_ret'] = pcts(row['return'])
    # Funded strategies, full period and sub-periods.
    for strategy, rule, *_ in STRATEGIES:
        key = SHORT[(strategy, rule)]
        for period, tag in [('full', ''), ('early', '_early'), ('late', '_late'), ('extension', '_ext')]:
            row = results.perf(strategy, rule, period)
            n.update({f'{key}{tag}_cagr': pct(row.cagr), f'{key}{tag}_vol': pct(row.vol), f'{key}{tag}_ds': pct(row.downside),
                      f'{key}{tag}_mdd': pct(row.mdd), f'{key}{tag}_es': pct(row.es95), f'{key}{tag}_sh': num(row.sharpe),
                      f'{key}{tag}_so': num(row.sortino), f'{key}{tag}_ca': num(row.calmar), f'{key}{tag}_eq': pct(row.equity, 1),
                      f'{key}{tag}_to': pct(row.turnover)})
        for bp in (0, 20):
            n.update({f'{key}_c{bp}_cagr': pct(results.perf(strategy, rule, 'full', bp).cagr)})
    for strategy in ['lowvol', 'middle', 'tilt25', 'tilt50']:
        n['share_' + {'lowvol': 'a', 'middle': 'b', 'tilt25': 'c25', 'tilt50': 'c50'}[strategy]] = pct(results.share[strategy], 1)
    base, final = results.perf('lowvol', 'full'), results.perf(*FINAL)
    n.update(ret_ratio=pct(final.cagr / base.cagr, 1), mdd_gain=f'{100 * (final.mdd - base.mdd):.1f}', es_gain=pct(1 - final.es95 / base.es95, 1),
             ds_gain=pct(1 - final.downside / base.downside, 1))
    a_rb, b_rb = results.perf('lowvol', 'budget'), results.perf(*FINAL)
    n.update(rb_vs_arb_cagr=f'{100 * (b_rb.cagr - a_rb.cagr):+.2f}', rb_vs_arb_mdd=f'{100 * (b_rb.mdd - a_rb.mdd):+.1f}')
    b_full = results.perf('middle', 'full')
    n.update(share_of_dd_position=f'{100 * (base.mdd - a_rb.mdd) / (base.mdd - b_rb.mdd):.0f}',
             share_of_dd_selection=f'{100 * (a_rb.mdd - b_rb.mdd) / (base.mdd - b_rb.mdd):.0f}',
             selection_alone_mdd=f'{100 * (b_full.mdd - base.mdd):+.2f}')
    b_c, a_c = results.perf('middle', 'constant'), results.perf('lowvol', 'constant')
    n.update(rb_vs_const_cagr=f'{100 * (b_rb.cagr - b_c.cagr):+.2f}', rb_vs_const_mdd=f'{100 * (b_rb.mdd - b_c.mdd):+.1f}',
             arb_vs_ac_cagr=f'{100 * (a_rb.cagr - a_c.cagr):+.2f}', arb_vs_ac_mdd=f'{100 * (a_rb.mdd - a_c.mdd):+.1f}')
    arb_early, brb_early = results.perf('lowvol', 'budget', 'early'), results.perf(*FINAL, 'early')
    arb_late, brb_late = results.perf('lowvol', 'budget', 'late'), results.perf(*FINAL, 'late')
    n.update(rb_vs_arb_cagr_early=f'{100 * (brb_early.cagr - arb_early.cagr):+.2f}', rb_vs_arb_mdd_early=f'{100 * (brb_early.mdd - arb_early.mdd):+.1f}',
             rb_vs_arb_cagr_late=f'{100 * (brb_late.cagr - arb_late.cagr):+.2f}', rb_vs_arb_mdd_late=f'{100 * (brb_late.mdd - arb_late.mdd):+.1f}',
             early_brb_cagr=pct(brb_early.cagr), early_arb_cagr=pct(arb_early.cagr), early_brb_mdd=pct(brb_early.mdd), early_arb_mdd=pct(arb_early.mdd),
             late_brb_cagr=pct(brb_late.cagr), late_arb_cagr=pct(arb_late.cagr), late_brb_mdd=pct(brb_late.mdd), late_arb_mdd=pct(arb_late.mdd))
    n.update(bc_vs_const_cagr_late=f'{100 * (results.perf(*FINAL, "late").cagr - results.perf("middle", "constant", "late").cagr):+.2f}',
             bc_vs_const_mdd_late=f'{100 * (results.perf(*FINAL, "late").mdd - results.perf("middle", "constant", "late").mdd):+.1f}',
             bc_vs_const_cagr_early=f'{100 * (results.perf(*FINAL, "early").cagr - results.perf("middle", "constant", "early").cagr):+.2f}')
    post = results.expost()
    n.update(post_cagr=pct(post['cagr']), post_mdd=pct(post['mdd']), post_es=pct(post['es95']), post_so=num(post['sortino']),
             post_vs_cagr=f'{100 * (final.cagr - post["cagr"]):+.2f}', post_vs_mdd=f'{100 * (final.mdd - post["mdd"]):+.1f}',
             final_vs_post_es=pct(1 - final.es95 / post['es95'], 1))
    selection = results.selection.set_index('strategy')
    n.update(cal_lowvol=num(selection.loc['lowvol', 'calmar'], 3), cal_tilt25=num(selection.loc['tilt25', 'calmar'], 3),
             cal_tilt50=num(selection.loc['tilt50', 'calmar'], 3), chosen=str(selection[selection.chosen].index[0]))
    verdict = results.verdict.set_index(['strategy', 'rule'])
    passed = [key for key in verdict.index if verdict.loc[key].keeps_return and verdict.loc[key].cuts_drawdown and verdict.loc[key].trims_tail]
    n['passed'] = ', '.join(SHORT[k] for k in passed)
    states = results.states_s.set_index(['strategy', 'rule'])
    for key in [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]:
        n[SHORT[key] + '_stress'] = pct(states.loc[key, 'stress']); n[SHORT[key] + '_other'] = pct(states.loc[key, 'other'])
    episodes = results.episodes[results.episodes.bp == 10]
    windows = episodes[(episodes.strategy == 'market') & (episodes.rule == 'full')].sort_values('start')
    n['windows'] = [f'{x.start} → {x.end}' for x in windows.itertuples()]
    for key in [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]:
        block = episodes[(episodes.strategy == key[0]) & (episodes.rule == key[1])].sort_values('start')
        n['win_' + SHORT[key]] = [pct(x) for x in block.ret]
    for key in [('lowvol', 'constant'), ('middle', 'constant')]:
        block = episodes[(episodes.strategy == key[0]) & (episodes.rule == key[1])].sort_values('start')
        n['win_' + SHORT[key]] = [pct(x) for x in block.ret]
    n.update(const_cut_a=f'{100 * (base.mdd - a_c.mdd):.0f}', const_cut_b=f'{100 * (base.mdd - b_c.mdd):.0f}')
    for strategy, rule in [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('lowvol', 'budget'), ('middle', 'budget')]:
        row = results.perf(strategy, rule)
        n[SHORT[(strategy, rule)] + '_wealth'] = f'{(1 + row.cagr) ** (row.months / 12):.1f}'
    # Unified-position experiment and tradeability statistics.
    for tag, key in [('a', ('lowvol', 'unified')), ('b', ('middle', 'unified')), ('c25', ('tilt25', 'unified')), ('c50', ('tilt50', 'unified')),
                     ('a75', ('lowvol', 'fixed')), ('b75', ('middle', 'fixed')), ('c5075', ('tilt50', 'fixed'))]:
        row = results.perf(*key)
        n.update({f'{tag}u_cagr': pct(row.cagr), f'{tag}u_vol': pct(row.vol), f'{tag}u_ds': pct(row.downside), f'{tag}u_mdd': pct(row.mdd),
                  f'{tag}u_es': pct(row.es95), f'{tag}u_sh': num(row.sharpe), f'{tag}u_so': num(row.sortino), f'{tag}u_ca': num(row.calmar),
                  f'{tag}u_wealth': f'{row.wealth:.2f}', f'{tag}u_eq': pct(row.equity, 1), f'{tag}u_to': pct(row.turnover)})
    for tag, key in [('a', ('lowvol', 'unified')), ('b', ('middle', 'unified')), ('c25', ('tilt25', 'unified')), ('c50', ('tilt50', 'unified'))]:
        for period, suffix in [('early', '_e'), ('late', '_l'), ('extension', '_x')]:
            row = results.perf(*key, period)
            n.update({f'{tag}u{suffix}_cagr': pct(row.cagr), f'{tag}u{suffix}_mdd': pct(row.mdd), f'{tag}u{suffix}_es': pct(row.es95)})
    uniform = results.unified_shortfall
    n.update(uni_target=pct(uniform.loc[('unified', 'lowvol'), 'target'], 1), uni_realized=pct(uniform.loc[('unified', 'lowvol'), 'realized'], 1),
             uni_short=pct(uniform.loc[('unified', 'lowvol'), 'shortfall'], 1), uni_short_max=pct(uniform.loc[('unified', 'lowvol'), 'shortfall_max'], 1),
             uni_short_months=f"{int(uniform.loc[('unified', 'lowvol'), 'months_short'])}/{int(uniform.loc[('unified', 'lowvol'), 'months'])}",
             fixed_target=pct(uniform.loc[('fixed', 'lowvol'), 'target'], 1), fixed_realized=pct(uniform.loc[('fixed', 'lowvol'), 'realized'], 1))
    boot = results.bootstrap[results.bootstrap.block_months == 6].set_index(
        ['strategy', 'rule', 'benchmark', 'benchmark_rule', 'statistic'])
    def interval(key, scale=100, digits=2):
        value, lo, hi = boot.loc[key, ['estimate', 'lo', 'hi']]
        if zh:
            return f'{scale * value:+.{digits}f}（95% 区间 {scale * lo:+.{digits}f} 至 {scale * hi:+.{digits}f}）'
        return f'{scale * value:+.{digits}f} (95% interval {scale * lo:+.{digits}f} to {scale * hi:+.{digits}f})'
    def gain(key, scale=100, digits=2):
        value, lo, hi = (-boot.loc[key, ['estimate', 'lo', 'hi']]).to_numpy()
        if zh:
            return f'{scale * value:.{digits}f}（95% 区间 {scale * hi:.{digits}f} 至 {scale * lo:.{digits}f}）'
        return f'{scale * value:.{digits}f} (95% interval {scale * hi:.{digits}f} to {scale * lo:.{digits}f})'
    for tag, strategy in [('b', 'middle'), ('c25', 'tilt25'), ('c50', 'tilt50')]:
        key = (strategy, 'unified', 'lowvol', 'unified')
        n[f'{tag}_boot_cagr'] = interval((*key, 'cagr'))
        n[f'{tag}_boot_ds'] = interval((*key, 'downside'))
        n[f'{tag}_boot_ds_gain'] = gain((*key, 'downside'))
        n[f'{tag}_boot_es'] = interval((*key, 'es_loss'))
        n[f'{tag}_boot_es_gain'] = gain((*key, 'es_loss'))
    n['bb_boot_cagr'] = interval(('middle', 'budget', 'lowvol', 'budget', 'cagr'))
    n['bb_boot_ds'] = interval(('middle', 'budget', 'lowvol', 'budget', 'downside'))
    n['bb_boot_es'] = interval(('middle', 'budget', 'lowvol', 'budget', 'es_loss'))
    n['b_boot_mean'] = n['b_boot_cagr']
    n['c25_boot_mean'] = n['c25_boot_cagr']
    n['c50_boot_mean'] = n['c50_boot_cagr']
    n['b_boot_es_gain'] = n['b_boot_es_gain']
    n['c50_boot_es_abs'] = n['c50_boot_es_gain']
    n.update(wealth_ratio=pct(results.perf(*FINAL).wealth / results.perf('lowvol', 'full').wealth, 1),
             wealth_final=f'{results.perf(*FINAL).wealth:.2f}', wealth_a=f'{results.perf("lowvol", "full").wealth:.2f}',
             wealth_b=f'{results.perf("middle", "full").wealth:.2f}',
             uni_wealth_ratio=pct(results.perf('middle', 'unified').wealth / results.perf('lowvol', 'unified').wealth, 1),
             pos_first_a=f'{100 * (results.perf("lowvol", "budget").mdd - results.perf("lowvol", "full").mdd):.2f}',
             pos_first_b=f'{100 * (results.perf(*FINAL).mdd - results.perf("lowvol", "budget").mdd):.2f}',
             sel_first_a=f'{100 * (results.perf("middle", "full").mdd - results.perf("lowvol", "full").mdd):.2f}',
             sel_first_b=f'{100 * (results.perf(*FINAL).mdd - results.perf("middle", "full").mdd):.2f}',
             interaction=f'{100 * ((results.perf(*FINAL).mdd - results.perf("lowvol", "budget").mdd) - (results.perf("middle", "full").mdd - results.perf("lowvol", "full").mdd)):.2f}',
             late_arb_cagr=pct(results.perf('lowvol', 'budget', 'late').cagr), late_arb_mdd=pct(results.perf('lowvol', 'budget', 'late').mdd),
             late_arb_es=pct(results.perf('lowvol', 'budget', 'late').es95), late_c50_cagr=pct(results.perf('tilt50', 'budget', 'late').cagr),
             late_c50_mdd=pct(results.perf('tilt50', 'budget', 'late').mdd), late_c50_es=pct(results.perf('tilt50', 'budget', 'late').es95),
             late_brb_cagr=pct(results.perf(*FINAL, 'late').cagr), late_brb_es=pct(results.perf(*FINAL, 'late').es95))
    # PairMask and the intraday acceptance.
    ai = results.ai[results.ai.panel == 'composite'].set_index(['method', 'budget'])
    paired = results.ai_paired[results.ai_paired.panel == 'composite'].set_index('budget')
    scores = results.bridge_scores[results.bridge_scores.weights == 'inverse_vol'].set_index('model')
    allocation = results.bridge_allocation[results.bridge_allocation.panel == 'composite'].set_index('model')
    realized = results.bridge_realized.set_index('model')
    n.update(pm_a_cagr=pct(ai.loc[('A', 'full'), 'cagr']), pm_b_cagr=pct(ai.loc[('B', 'full'), 'cagr']), pm_c_cagr=pct(ai.loc[('C', 'full'), 'cagr']),
             pm_d_cagr=pct(ai.loc[('D', 'full'), 'cagr']), pm_a_vol=pct(ai.loc[('A', 'full'), 'vol']), pm_d_vol=pct(ai.loc[('D', 'full'), 'vol']),
             pm_c_vol=pct(ai.loc[('C', 'full'), 'vol']), pm_a_mdd=pct(ai.loc[('A', 'full'), 'mdd']), pm_d_mdd=pct(ai.loc[('D', 'full'), 'mdd']),
             pm_c_mdd=pct(ai.loc[('C', 'full'), 'mdd']), pm_dc=f'{1e4 * paired.loc["full", "D_minus_C"]:+.2f}',
             pm_dc_lo=f'{1e4 * paired.loc["full", "lo"]:+.2f}', pm_dc_hi=f'{1e4 * paired.loc["full", "hi"]:+.2f}', pm_dc_t=num(paired.loc['full', 't']),
             pm_alert_vol=pct(ai.loc[('D', 'alert'), 'vol']), pm_alert_mdd=pct(ai.loc[('D', 'alert'), 'mdd']), pm_alert_cagr=pct(ai.loc[('D', 'alert'), 'cagr']),
             pm_const_vol=pct(ai.loc[('D', 'constant'), 'vol']), pm_const_mdd=pct(ai.loc[('D', 'constant'), 'mdd']), pm_const_cagr=pct(ai.loc[('D', 'constant'), 'cagr']),
             pm_alert_eq=pct(ai.loc[('D', 'alert'), 'equity'], 1),
             brier_hist=f'{scores.loc["historical", "alarm_brier"]:.4f}', brier_pm=f'{scores.loc["pm", "alarm_brier"]:.4f}',
             brier_cb=f'{scores.loc["cb", "alarm_brier"]:.4f}', brier_ind=f'{scores.loc["independent", "alarm_brier"]:.4f}',
             z_base=f'{realized.loc["A", "realized_second"]:.4f}', z_pm=f'{realized.loc["pm", "realized_second"]:.4f}',
             z_gain=pct(1 - realized.loc['pm', 'realized_second'] / realized.loc['A', 'realized_second'], 1),
             law_pm_cagr=pct(allocation.loc['pm', 'cagr']), law_hist_cagr=pct(allocation.loc['historical', 'cagr']),
             law_pm_vol=pct(allocation.loc['pm', 'vol']), law_hist_vol=pct(allocation.loc['historical', 'vol']),
             law_pm_mdd=pct(allocation.loc['pm', 'mdd']), law_hist_mdd=pct(allocation.loc['historical', 'mdd']),
             law_pm_turn=pct(allocation.loc['pm', 'turnover']), law_hist_turn=pct(allocation.loc['historical', 'turnover']))
    costs = results.intraday_cost
    for f, tag in [('F0', 'f0'), ('F1', 'f1'), ('F2', 'f2')]:
        n.update({f'{tag}_real': pct(costs.loc[(f, 'real'), 'cagr']),
                  f'{tag}_c0': pct(costs.loc[(f, '0'), 'cagr']), f'{tag}_c20': pct(costs.loc[(f, '20'), 'cagr']), f'{tag}_turn': pct(costs.loc[(f, '10'), 'daily_turn']),
                  f'{tag}_sh': num(costs.loc[(f, 'real'), 'sharpe'])})
    base_rows = results.intraday_base.set_index(['method', 'model'])
    n.update(hf_inverse=pct(base_rows.loc[('inverse', 'none'), 'cagr']), hf_inverse_sh=num(base_rows.loc[('inverse', 'none'), 'sharpe']),
             hf_markowitz=pct(base_rows.loc[('markowitz', 'none'), 'cagr']), hf_markowitz_sh=num(base_rows.loc[('markowitz', 'none'), 'sharpe']),
             hf_pm=pct(base_rows.loc[('hybrid', 'pm'), 'cagr']), hf_pm_sh=num(base_rows.loc[('hybrid', 'pm'), 'sharpe']),
             hf_pm_es=pct(base_rows.loc[('hybrid', 'pm'), 'cvar95']), hf_inverse_es=pct(base_rows.loc[('inverse', 'none'), 'cvar95']),
             hf_hist=pct(base_rows.loc[('hybrid', 'historical'), 'cagr']), hf_cb=pct(base_rows.loc[('hybrid', 'cb'), 'cagr']))
    return n


def tables(results, lang):
    """Bilingual (header, rows) pairs used by the report and the deck."""
    zh = lang == 'zh'
    T = {}
    label = lambda key: results.label(*key, lang)
    short = {('market', 'full'): '市场' if zh else 'Market', ('lowvol', 'full'): 'A 传统低波动' if zh else 'A Low-vol',
             ('middle', 'full'): 'B 中间三组' if zh else 'B Middle three', ('tilt25', 'full'): 'C S 倾斜' if zh else 'C S tilt',
             ('lowvol', 'budget'): 'A + 风险预算' if zh else 'A + budget', ('middle', 'budget'): 'B + 风险预算' if zh else 'B + budget'}
    metrics = [('cagr', '净年化 %', 'CAGR %'), ('vol', '波动 %', 'Vol %'), ('downside', '下行波动 %', 'Downside %'),
               ('mdd', '最大回撤 %', 'Max DD %'), ('es95', 'ES95 收益 %', 'ES95 ret. %'), ('sharpe', 'Sharpe', 'Sharpe'), ('sortino', 'Sortino', 'Sortino'),
               ('calmar', 'Calmar', 'Calmar'), ('equity', '仓位 %', 'Equity %'), ('turnover', '换手 %', 'Turnover %')]
    # Table 1
    rows = []
    for x in results.descriptive.itertuples():
        name, english = VARIABLES.get(x.variable, (x.variable, x.variable))
        unit = ('股票月' if zh else 'Stock-month') if x.kind == 'stock-month' else ('月' if zh else 'Month')
        rows.append([x.variable, name if zh else english, unit, f'{x.N:,}', *[f'{100 * v:.2f}' for v in (x.mean, x.sd, x.median, x.p10, x.p90)]])
    T['t1'] = (['变量', '含义', '观测', 'N', '均值', '标准差', '中位数', 'P10', 'P90'] if zh else
               ['Variable', 'Description', 'Unit', 'N', 'Mean', 'SD', 'Median', 'P10', 'P90'], rows)
    # Tables 2 and 3
    desc = results.descriptive.set_index('variable')
    pair = lambda weight, g: [cell for m in ('CAPM', 'FF3', 'CH3') for cell in (f'{100 * results.alpha(weight, g, m).estimate:.2f}', f'{results.alpha(weight, g, m).t:.2f}')]
    T['t2'] = (['组合', '平均月度原始收益', '标准差', 't 值'] if zh else ['Portfolio', 'Mean monthly raw return', 'SD', 't'],
               [[g, f'{100 * results.alpha("vw", g, "raw").estimate:.2f}', f'{100 * desc.loc[g, "sd"]:.2f}', f'{results.alpha("vw", g, "raw").t:.2f}'] for g in GROUPS])
    T['t3'] = (['组合', 'CAPM α', 't 值', 'FF3 α', 't 值', 'CH-3 α', 't 值'] if zh else ['Portfolio', 'CAPM α', 't', 'FF3 α', 't', 'CH-3 α', 't'],
               [[g, *pair('vw', g)] for g in GROUPS])
    T['t2b'] = (T['t2'][0], [[g, f'{100 * results.alpha("ew", g, "raw").estimate:.2f}', f'{100 * results.quintile.loc["2001-01":"2024-12", f"ew_{g}"].std():.2f}',
                              f'{results.alpha("ew", g, "raw").t:.2f}'] for g in GROUPS])
    T['t3b'] = (T['t3'][0], [[g, *pair('ew', g)] for g in GROUPS])
    # Double sort
    cd = results.cd[results.cd.weight == 'vw'].set_index(['portfolio', 'model'])
    T['t4'] = (['组合', '平均月收益', 't 值', 'CAPM α', 't 值', 'FF3 α', 't 值', 'CH-3 α', 't 值'] if zh else
               ['Portfolio', 'Mean return', 't', 'CAPM α', 't', 'FF3 α', 't', 'CH-3 α', 't'],
               [[k.replace('Q', 'CD'), *[cell for m in ('raw', 'CAPM', 'FF3', 'CH3') for cell in (f'{100 * cd.loc[(k, m), "estimate"]:.2f}', f'{cd.loc[(k, m), "t"]:.2f}')]]
                for k in GROUPS])
    grid, band = results.grid, results.cd_grid.set_index('band')
    T['t4b'] = (['波动层', 'CD1', 'CD2', 'CD3', 'CD4', 'CD5', 'CD5−CD1', 't'] if zh else ['Band', 'CD1', 'CD2', 'CD3', 'CD4', 'CD5', 'CD5−CD1', 't'],
                [[f'V{i}', *[f'{100 * grid.loc[i, str(j)]:.2f}' for j in range(1, 6)], f'{100 * (grid.loc[i, "5"] - grid.loc[i, "1"]):.2f}', f'{band.loc[i, "t"]:.2f}'] for i in range(1, 6)])
    T['t4c'] = (['最低波动层内分组', '净年化 %', '年化波动 %', '最大回撤 %', 'ES95 收益 %'] if zh else ['Calm-band group', 'Net CAGR %', 'Ann. vol %', 'Max DD %', 'ES95 ret. %'],
                [[f'LV-CD{k}', *[f'{100 * results.perf(f"LV-CD{k}", "full")[m]:.2f}' for m in ('cagr', 'vol', 'mdd', 'es95')]] for k in range(1, 6)])
    # Strategy performance
    def perf_rows(keys, period='full'):
        rows = []
        for key in keys:
            row = results.perf(*key, period)
            rows.append([short.get(key) or label(key)] + [f'{row[m]:.2f}' if m in ('sharpe', 'sortino', 'calmar') else f'{100 * row[m]:.2f}' for m, *_ in metrics])
        return rows
    header = ['策略' if zh else 'Strategy'] + [m[1] if zh else m[2] for m in metrics]
    T['t5'] = (header, perf_rows([(s, r) for s, r, *_ in STRATEGIES]))
    T['t5_main'] = (header, perf_rows(MAIN))
    # Sub-periods: CAGR / MDD / ES for the six main strategies.
    rows = []
    for key in MAIN:
        cells = [short[key]]
        for period in ['early', 'late', 'extension']:
            row = results.perf(*key, period)
            cells += [f'{100 * row.cagr:.2f}', f'{100 * row.mdd:.2f}', f'{100 * row.es95:.2f}']
        rows.append(cells)
    T['t6'] = (['策略', '01–12 年化', '回撤', 'ES', '13–24 年化', '回撤', 'ES', '2025 年化', '回撤', 'ES'] if zh else
               ['Strategy', '01–12 CAGR', 'DD', 'ES', '13–24 CAGR', 'DD', 'ES', '2025 CAGR', 'DD', 'ES'], rows)
    rows = []
    for key in MAIN:
        cells = [short[key]]
        for bp in (0, 10, 20):
            row = results.perf(*key, 'full', bp)
            cells += [f'{100 * row.cagr:.2f}', f'{100 * row.mdd:.2f}']
        rows.append(cells)
    T['t7'] = (['策略', '0bp 年化', '回撤', '10bp 年化', '回撤', '20bp 年化', '回撤'] if zh else
               ['Strategy', '0bp CAGR', 'DD', '10bp CAGR', 'DD', '20bp CAGR', 'DD'], rows)
    e = results.episodes[results.episodes.bp == 10]
    windows = e[(e.strategy == 'market') & (e.rule == 'full')].sort_values('start')
    rows = []
    for key in [MAIN[0], MAIN[1], MAIN[2], MAIN[4], MAIN[5]]:
        block = e[(e.strategy == key[0]) & (e.rule == key[1])].sort_values('start')
        rows.append([short[key]] + [f'{100 * x.ret:.1f}' for x in block.itertuples()] + [f'{100 * x.mdd:.1f}' for x in block.itertuples()])
    T['t8'] = ((['策略', '累计收益 ①', '②', '③', '④', '区间内回撤 ①', '②', '③', '④'] if zh else
               ['Strategy', 'Return ①', '②', '③', '④', 'Drawdown ①', '②', '③', '④']), rows)
    T['windows'] = [f'{x.start} → {x.end}' for x in windows.itertuples()]
    verdict = results.verdict
    rows = []
    for x in verdict.itertuples():
        flag = lambda ok: '✓' if ok else '✗'
        rows.append([label((x.strategy, x.rule)), f'{100 * x.cagr_ratio:.0f}%', f'{100 * x.mdd_gain:+.1f}', f'{100 * x.downside_ratio:+.0f}%',
                     f'{100 * x.es_ratio:+.0f}%', f'{100 * x.equity:.0f}%', flag(x.keeps_return) + flag(x.cuts_drawdown) + flag(x.trims_tail)])
    T['t9'] = (['策略', '保留收益', '回撤改善(pp)', '下行波动', 'ES', '仓位', '三项达标'] if zh else
               ['Strategy', 'Return kept', 'DD gain (pp)', 'Downside', 'ES', 'Equity', 'Targets'], rows)
    ai = results.ai[results.ai.panel == 'composite'].set_index(['method', 'budget'])
    names = {'A': '逆波动基准' if zh else 'Inverse-volatility', 'B': '边际压力调权' if zh else 'Marginal tilt',
             'C': '条件伯努利 CB' if zh else 'Cond. Bernoulli', 'D': 'PairMask'}
    rows = [[names[m], *[f'{100 * ai.loc[(m, b), k]:.2f}' for b in ('full', 'alert', 'constant') for k in ('cagr', 'vol', 'mdd')]] for m in 'ABCD']
    T['t10'] = (['行业配置', '满仓 年化', '波动', '回撤', '告警减仓 年化', '波动', '回撤', '恒定仓位 年化', '波动', '回撤'] if zh else
               ['Sector rule', 'Full CAGR', 'Vol', 'DD', 'Alert CAGR', 'Vol', 'DD', 'Constant CAGR', 'Vol', 'DD'], rows)
    scores = results.bridge_scores[results.bridge_scores.weights == 'inverse_vol'].set_index('model')
    allocation = results.bridge_allocation[results.bridge_allocation.panel == 'composite'].set_index('model')
    realized = results.bridge_realized.set_index('model')
    laws = {'historical': '历史经验' if zh else 'Historical', 'independent': '独立边际' if zh else 'Independent', 'cb': '条件伯努利' if zh else 'Cond. Bernoulli', 'pm': 'PairMask'}
    T['t11'] = (['联合分布', '半数资金承压 Brier', '23个月 年化 %', '波动 %', '最大回撤 %', '换手 %', '实际 Z²'] if zh else
               ['Joint law', 'Half-capital Brier', '23m CAGR %', 'Vol %', 'Max DD %', 'Turnover %', 'Realized Z²'],
               [[laws[m], f'{scores.loc[m, "alarm_brier"]:.4f}', *[f'{100 * allocation.loc[m, k]:.2f}' for k in ('cagr', 'vol', 'mdd', 'turnover')],
                 f'{realized.loc[m, "realized_second"]:.4f}'] for m in ('historical', 'independent', 'cb', 'pm')])
    costs = results.intraday_cost
    freq = {'F0': '每月一次', 'F1': '每日一次', 'F2': '每日四次'} if zh else {'F0': 'Monthly', 'F1': 'Daily', 'F2': 'Four times a day'}
    T['t12'] = (['调仓频率', '日均成交 %', '0 bp', '5 bp', '10 bp', '20 bp', '制度费率'] if zh else ['Frequency', 'Daily turnover %', '0 bp', '5 bp', '10 bp', '20 bp', 'Institutional fees'],
               [[freq[f], f'{100 * costs.loc[(f, "10"), "daily_turn"]:.1f}', *[f'{100 * costs.loc[(f, str(c)), "cagr"]:.2f}' for c in (0, 5, 10, 20, 'real')]] for f in ('F0', 'F1', 'F2')])
    example = results.running_example()
    T['example'] = (['股票', '行业', 'S', '波动率', 'V 层', 'S 组', '市值(亿)', '次月收益'] if zh else
                    ['Stock', 'Sector', 'S', 'Vol', 'V band', 'S grp', 'Cap (100m)', 'Next return'],
                   [[(a if zh else b) + ' ' + code, zh_sector if zh else en_sector, f'{100 * example.loc[code, "score"]:.1f}%',
                     f'{100 * example.loc[code, "vol"]:.2f}%', f'V{int(example.loc[code, "V"])}', f'Q{int(example.loc[code, "Q"])}',
                     f'{example.loc[code, "cap"] / 1e4:,.0f}', f'{100 * example.loc[code, "return"]:+.2f}%']
                    for code, a, b, zh_sector, en_sector in EXAMPLES])
    return T


def snapshot_table(results, lang):
    zh = lang == 'zh'
    frame = results.snapshot()
    header = ['代码', '名称', '形成月', 'S', '日波动率', 'Q', 'V', '总市值(亿元)', '次月收益'] if zh else [
        'Code', 'Name', 'Formation', 'S', 'Daily vol', 'Q', 'V', 'Cap (CNY 100m)', 'Next return']
    rows = [[x['code'], x['name'], '2024-11', f'{100 * x["score"]:.2f}%', f'{100 * x["vol"]:.2f}%', f'Q{int(x["Q"])}', f'V{int(x["V"])}',
             f'{x["cap"] / 1e4:,.1f}', f'{100 * x["return"]:+.2f}%'] for x in frame.to_dict('records')]
    return header, rows
