"""One verified source for every number in the final course edition.

Loads the result tables, names the three sort families unambiguously and writes
the bilingual course tables used by the report, the slides and the figures.

Sort families
  Q1-Q5      whole-market univariate sort on S (value weighted is the main result)
  CD1-CD5    5 x 5 sort: own-volatility band, then S, each band one fifth of capital
  LV-CD1-5   S groups inside the lowest-volatility band (funded, sqrt-cap weights)
"""
import csv
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from portfolios import D, R, bins
from risk_performance import metrics

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / 'deliverables' / 'tables'
DAILY_ZIP = Path('E:/BaiduNetdiskDownload/A股数据/股票日线/股票全量数据.zip')
PERIODS = {'full': ('2001-02', '2024-12'), 'early': ('2001-02', '2012-12'),
           'late': ('2013-01', '2024-12'), 'extension': ('2025-01', '2025-12')}
PERIOD_LABEL = {'full': ('2001–2024 全期', '2001–2024 full'), 'early': ('2001–2012 研究期', '2001–2012 research period'),
                'late': ('2013–2024 固定规则期', '2013–2024 fixed-rule period'), 'extension': ('2025 扩展', '2025 extension')}
# strategy key, rule, Chinese label, English label
STRATEGIES = [
    ('market', 'full', '市场基准（毛收益）', 'Market benchmark (gross)'),
    ('lowvol', 'full', 'A 传统低波动', 'A Traditional low-volatility'),
    ('middle', 'full', 'B 中间三组', 'B Middle three'),
    ('tilt25', 'full', 'C S 倾斜 θ=0.25', 'C S tilt θ=0.25'),
    ('tilt50', 'full', 'C S 倾斜 θ=0.50', 'C S tilt θ=0.50'),
    ('lowvol', 'budget', 'A + 风险预算', 'A + risk budget'),
    ('middle', 'budget', 'B + 风险预算', 'B + risk budget'),
    ('tilt25', 'budget', 'C0.25 + 风险预算', 'C0.25 + risk budget'),
    ('tilt50', 'budget', 'C0.50 + 风险预算', 'C0.50 + risk budget'),
    ('lowvol', 'constant', 'A + 恒定仓位', 'A + constant share'),
    ('middle', 'constant', 'B + 恒定仓位', 'B + constant share'),
    ('tilt25', 'constant', 'C0.25 + 恒定仓位', 'C0.25 + constant share'),
    ('tilt50', 'constant', 'C0.50 + 恒定仓位', 'C0.50 + constant share')]
FINAL = ('middle', 'budget')
MAIN = [('market', 'full'), ('lowvol', 'full'), ('middle', 'full'), ('tilt25', 'full'),
        ('lowvol', 'budget'), ('middle', 'budget')]
GROUPS = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'H-L']
VARIABLES = {'S': ('共同下跌风险 S', 'Co-distress risk S'), 'Vol': ('个股日波动率', 'Own daily volatility'),
             'Firm return': ('企业月收益', 'Firm monthly return'), 'H-L': ('H−L（Q5−Q1）', 'H−L (Q5−Q1)'),
             'RF': ('无风险利率 RF', 'Risk-free rate RF'), 'MKT': ('市场因子 MKT', 'Market factor MKT'),
             'SMB': ('规模因子 SMB', 'Size factor SMB'), 'HML': ('价值因子 HML', 'Value factor HML'),
             'CH_MKT': ('CH-3 市场', 'CH-3 market'), 'CH_SMB': ('CH-3 规模', 'CH-3 size'), 'VMG': ('CH-3 价值 VMG', 'CH-3 value VMG'),
             'Q1': ('Q1 组合（S 最低）', 'Q1 portfolio (lowest S)'), 'Q2': ('Q2 组合', 'Q2 portfolio'), 'Q3': ('Q3 组合', 'Q3 portfolio'),
             'Q4': ('Q4 组合', 'Q4 portfolio'), 'Q5': ('Q5 组合（S 最高）', 'Q5 portfolio (highest S)')}
METRICS = [('cagr', '净年化收益 %', 'Net CAGR %'), ('vol', '年化波动率 %', 'Ann. volatility %'),
           ('downside', '下行波动率 %', 'Downside deviation %'), ('mdd', '最大回撤 %', 'Max drawdown %'),
           ('es95', 'ES95%（日）', 'ES95% (daily)'), ('sharpe', 'Sharpe', 'Sharpe'), ('sortino', 'Sortino', 'Sortino'),
           ('calmar', 'Calmar', 'Calmar'), ('equity', '平均股票仓位 %', 'Average equity %'),
           ('turnover', '月换手率 %', 'Monthly turnover %')]
EXAMPLES = [('600019.SH', '宝钢股份', 'Baosteel', '钢铁', 'Steel'), ('000063.SZ', '中兴通讯', 'ZTE', '通信', 'Telecom'),
            ('600276.SH', '恒瑞医药', 'Hengrui Medicine', '医药', 'Pharma'), ('600519.SH', '贵州茅台', 'Kweichow Moutai', '白酒', 'Spirits'),
            ('002352.SZ', '顺丰控股', 'SF Holding', '物流', 'Logistics')]


class Results:
    def __init__(self):
        read = lambda name, **kw: pd.read_csv(R / f'{name}.csv', **kw)
        self.pricing = read('univariate_regressions')
        self.quintile = read('univariate_monthly', index_col=0)
        self.descriptive = read('univariate_descriptive')
        self.traits = read('univariate_characteristics')
        self.decomposition = read('univariate_decomposition')
        self.states_q = read('univariate_states')
        self.correlations = read('univariate_correlations').iloc[0]
        self.cd = read('regressions')
        self.grid = read('grid', index_col=0)
        self.cd_grid = read('pricing_grid')
        self.cd_diagnostics = read('pricing_diagnostics').set_index('measure').estimate
        self.descriptive_cd = read('descriptive')
        self.cd_states = read('market_states')
        self.performance = read('risk_performance')
        self.monthly = read('strategy_monthly', dtype={'month': str})
        self.selection = read('risk_selection')
        self.verdict = read('risk_verdict')
        self.episodes = read('risk_episodes')
        self.states_s = read('risk_states')
        self.strategy_pricing = read('risk_pricing')
        self.share = read('strategy_constant_share').set_index('strategy').constant_share
        self.daily = {}
        for bp in (0, 10, 20):
            frame = read(f'strategy_daily_net{bp}', index_col=0)
            frame.index = pd.to_datetime(frame.index.astype(str))
            self.daily[bp] = frame
        self.ai = read('ai_summary')
        self.ai_paired = read('ai_paired')
        self.bridge_scores = read('bridge_scores')
        self.bridge_allocation = read('bridge_allocation')
        self.bridge_realized = read('bridge_realized')
        self.bridge_matching = read('bridge_matching')
        self.unified_shortfall = read('unified_shortfall', index_col=[0, 1])
        self.bootstrap = read('unified_bootstrap_daily')
        self.factors = pd.read_csv(D / 'factors.csv', index_col=0)
        intraday = ROOT / 'intraday' / 'results'
        costs = pd.read_csv(intraday / 'table5_costs.csv')
        pick = lambda frame: frame[(frame.method == 'hybrid') & (frame.model == 'pm') & (frame.lam.astype(str) == '0.5')
                                  & (frame.exposure == 'full') & (frame.env == 'T1')]
        self.intraday_cost = pick(costs).set_index(['frequency', 'cost']).sort_index()
        self.intraday_models = pick(pd.read_csv(intraday / 'table6_T1.csv')).query("frequency == 'F1' and cost == 'real'")
        models = pd.read_csv(intraday / 'table6_T1.csv')
        base = models[(models.frequency == 'F1') & (models.env == 'T1') & (models.cost == 'real') & (models.exposure == 'full')]
        self.intraday_base = base
        robust = pd.read_csv(intraday / 'table7_robustness.csv', low_memory=False)
        self.intraday_exposure = pick(robust).query("frequency == 'F1' and cost == 'real'").set_index('exposure')

    # ---- accessors -------------------------------------------------------------------------
    def perf(self, strategy, rule, period='full', bp=10):
        rows = self.performance
        return rows[(rows.strategy == strategy) & (rows.rule == rule) & (rows.period == period) & (rows.bp == bp)].iloc[0]

    def alpha(self, weight, group, model, period='full'):
        rows = self.pricing
        return rows[(rows.weight == weight) & (rows.portfolio == group) & (rows.model == model) & (rows.period == period)].iloc[0]

    def label(self, strategy, rule, lang):
        return next(item[2 if lang == 'zh' else 3] for item in STRATEGIES if item[:2] == (strategy, rule))

    def series(self, strategy, rule, bp=10, period='full'):
        start, end = PERIODS[period]
        return self.daily[bp].loc[start:end, f'{strategy}|{rule}']

    def expost(self):
        """Diagnostic only: the benchmark scaled after the fact to the final strategy's mean equity."""
        final = self.perf(*FINAL)
        daily = self.daily[10].loc['2001-02':'2024-12']
        base = daily['lowvol|full']
        ratio = final.equity / self.perf('lowvol', 'full').equity
        net = daily.rf + ratio * (base - daily.rf)
        return metrics(net.to_numpy(), daily.rf.to_numpy(), daily.index.strftime('%Y-%m').to_numpy())

    def running_example(self, month='2024-11'):
        quotes = pd.read_csv(D / 'month_ends.csv.gz')
        quotes['month'] = pd.PeriodIndex(quotes.date.astype(str).str[:6], freq='M')
        period = pd.Period(month, 'M')
        price = quotes.pivot(index='month', columns='code', values='adjusted_close')
        cap = quotes.pivot(index='month', columns='code', values='cap_wan').loc[period]
        signal = pd.read_csv(D / 'signal.csv.gz', dtype={'month': str})
        signal['month'] = pd.PeriodIndex(signal.month, freq='M')
        frame = signal[signal.month == period].set_index('code')
        frame = frame.loc[cap.reindex(frame.index) > 0]
        frame['Q'] = bins(frame.score)
        frame['V'] = bins(frame.vol)
        frame['cap'] = cap.reindex(frame.index)
        frame['return'] = price.pct_change(fill_method=None).loc[period + 1].reindex(frame.index)
        return frame

    def snapshot(self, month='2024-11'):
        """Fifteen real formation rows: the four sector examples plus the largest names of each group."""
        frame = self.running_example(month)
        examples = [code for code, *_ in EXAMPLES]
        picks = [frame[(frame.Q == q) & ~frame.index.isin(examples)].cap.nlargest(2).index for q in range(1, 6)]
        rows = examples + [code for group in picks for code in group] + [frame[(frame.Q == 3) & ~frame.index.isin(examples)].cap.nlargest(3).index[2]]
        table = frame.loc[rows].reset_index()
        table['name'] = [name(code) for code in table.code]
        return table


def name(code):
    """Current security name from the read-only daily archive."""
    with zipfile.ZipFile(DAILY_ZIP) as archive:
        member = next(m for m in archive.namelist() if re.fullmatch(rf'.*/{re.escape(code)}\.csv', m))
        text = archive.read(member).decode('utf-8-sig')
    return next(csv.reader(io.StringIO(text.split('\n', 1)[1])))[1]


def percent(value, digits=2):
    return f'{100 * value:.{digits}f}%'


def build_tables(results, lang):
    """Write the bilingual course tables (returns in percent) into deliverables/tables."""
    zh = lang == 'zh'
    suffix = '' if zh else '_en'
    TABLES.mkdir(parents=True, exist_ok=True)
    write = lambda frame, name: frame.to_csv(TABLES / f'{name}{suffix}.csv', index=False, encoding='utf-8-sig')
    # Table 1: descriptive statistics; stock-month observations precede month observations.
    rows = []
    for x in results.descriptive.itertuples():
        unit = ('股票月' if zh else 'Stock-month') if x.kind == 'stock-month' else ('月' if zh else 'Month')
        rows.append([x.variable, VARIABLES.get(x.variable, (x.variable, x.variable))[0 if zh else 1], unit, int(x.N),
                     *[f'{100 * v:.3f}' for v in (x.mean, x.sd, x.median, x.p10, x.p90)]])
    header = ['变量 Variable', '含义 Description', '观测单位 Unit', 'N', '均值 Mean %', '标准差 SD %', '中位数 Median %', 'P10 %', 'P90 %']
    write(pd.DataFrame(rows, columns=header), 'Table_1_Descriptive_Statistics')

    # Tables 2 and 3: whole-market S sort, value weighted (main) and equal weighted (robustness).
    descriptive = results.descriptive.set_index('variable')
    for weight, tag in [('vw', 'ValueWeighted'), ('ew', 'EqualWeighted')]:
        rows = []
        for group in GROUPS:
            raw, capm, ff3, ch3 = (results.alpha(weight, group, m) for m in ('raw', 'CAPM', 'FF3', 'CH3'))
            sd = descriptive.loc[group, 'sd'] if weight == 'vw' else results.quintile.loc['2001-01':'2024-12', f'ew_{group}'].std()
            rows.append([group, f'{100 * raw.estimate:.3f}', f'{100 * sd:.3f}', f'{raw.t:.2f}', f'{100 * capm.estimate:.3f}', f'{capm.t:.2f}',
                         f'{100 * ff3.estimate:.3f}', f'{ff3.t:.2f}', f'{100 * ch3.estimate:.3f}', f'{ch3.t:.2f}'])
        header = (['组合', '平均月度原始收益 %', '标准差 %', 't 值', 'CAPM α %', 't 值', 'FF3 α %', 't 值', 'CH-3 α %', 't 值'] if zh else
                  ['Portfolio', 'Mean monthly raw return %', 'SD %', 't', 'CAPM alpha %', 't', 'FF3 alpha %', 't', 'CH-3 alpha %', 't'])
        write(pd.DataFrame(rows, columns=header), 'Table_2_3_S_Quintile_' + tag)
    raw_header = ['组合 Portfolio', '平均月度原始收益 Mean %', '标准差 SD %', 't 值 t']
    alpha_header = ['组合 Portfolio', 'CAPM α %', 't 值 t', 'FF3 α %', 't 值 t', 'CH-3 α %', 't 值 t']
    raw_rows, alpha_rows = [], []
    for group in GROUPS:
        raw, capm, ff3, ch3 = (results.alpha('vw', group, m) for m in ('raw', 'CAPM', 'FF3', 'CH3'))
        raw_rows.append([group, f'{100 * raw.estimate:.3f}', f'{100 * descriptive.loc[group, "sd"]:.3f}', f'{raw.t:.2f}'])
        alpha_rows.append([group, f'{100 * capm.estimate:.3f}', f'{capm.t:.2f}', f'{100 * ff3.estimate:.3f}', f'{ff3.t:.2f}',
                           f'{100 * ch3.estimate:.3f}', f'{ch3.t:.2f}'])
    write(pd.DataFrame(raw_rows, columns=raw_header), 'Table_2_Quintile_Raw_Returns')
    write(pd.DataFrame(alpha_rows, columns=alpha_header), 'Table_3_Quintile_Abnormal_Returns')
    raw_ew, alpha_ew = [], []
    for group in GROUPS:
        raw, capm, ff3, ch3 = (results.alpha('ew', group, m) for m in ('raw', 'CAPM', 'FF3', 'CH3'))
        sd = results.quintile.loc['2001-01':'2024-12', f'ew_{group}'].std()
        raw_ew.append([group, f'{100 * raw.estimate:.3f}', f'{100 * sd:.3f}', f'{raw.t:.2f}'])
        alpha_ew.append([group, f'{100 * capm.estimate:.3f}', f'{capm.t:.2f}', f'{100 * ff3.estimate:.3f}', f'{ff3.t:.2f}', f'{100 * ch3.estimate:.3f}', f'{ch3.t:.2f}'])
    write(pd.DataFrame(raw_ew, columns=raw_header), 'Table_2b_Quintile_Raw_Returns_EqualWeighted')
    write(pd.DataFrame(alpha_ew, columns=alpha_header), 'Table_3b_Quintile_Abnormal_Returns_EqualWeighted')

    # Double sort and the calm-band groups keep their own names.
    estimate = results.cd[results.cd.weight == 'vw'].pivot_table(index='portfolio', columns='model', values='estimate') * 100
    tstat = results.cd[results.cd.weight == 'vw'].pivot_table(index='portfolio', columns='model', values='t')
    rows = [[k.replace('Q', 'CD'), estimate.loc[k, 'raw'], tstat.loc[k, 'raw'], estimate.loc[k, 'CAPM'], tstat.loc[k, 'CAPM'],
             estimate.loc[k, 'FF3'], tstat.loc[k, 'FF3'], estimate.loc[k, 'CH3'], tstat.loc[k, 'CH3']] for k in GROUPS]
    header = (['组合', '平均月收益 %', 't 值', 'CAPM α %', 't 值', 'FF3 α %', 't 值', 'CH-3 α %', 't 值'] if zh else
              ['Portfolio', 'Mean monthly return %', 't', 'CAPM alpha %', 't', 'FF3 alpha %', 't', 'CH-3 alpha %', 't'])
    rows = [[row[0]] + [f'{v:.3f}' if i % 2 == 1 else f'{v:.2f}' for i, v in enumerate(row) if i] for row in rows]
    write(pd.DataFrame(rows, columns=header), 'Table_4_Double_Sort_CD')
    grid, band = results.grid, results.cd_grid.set_index('band')
    rows = [[f'V{i}', *[f'{100 * grid.loc[i, str(j)]:.3f}' for j in range(1, 6)], f'{100 * (grid.loc[i, "5"] - grid.loc[i, "1"]):.3f}', f'{band.loc[i, "t"]:.2f}']
            for i in range(1, 6)]
    write(pd.DataFrame(rows, columns=['自身波动层 Own-volatility band', 'CD1', 'CD2', 'CD3', 'CD4', 'CD5', 'CD5−CD1 %', 't 值 t']), 'Table_4b_Double_Sort_Grid')
    calm = results.performance[(results.performance.period == 'full') & (results.performance.bp == 10) & results.performance.strategy.str.startswith('LV-CD')]
    rows = [[f'LV-CD{k}', *[f'{100 * calm[calm.strategy == f"LV-CD{k}"].iloc[0][m]:.2f}' for m in ('cagr', 'vol', 'mdd', 'es95')]]
            for k in range(1, 6)]
    write(pd.DataFrame(rows, columns=['最低波动层内 S 分组 Calm-band S group', '净年化 % Net CAGR %', '年化波动 % Ann. vol %', '最大回撤 % Max DD %', 'ES95%（日） ES95% daily']), 'Table_4c_Low_Volatility_Band_S_Groups')

    # Strategy performance: main table, periods, cost sensitivity, stress windows and selection targets.
    header, rows = results.table_performance(lang)
    write(pd.DataFrame(rows, columns=header), 'Table_5_Strategy_Performance_Main')
    for period in PERIODS:
        _, rows = results.table_performance(lang, period)
        write(pd.DataFrame(rows, columns=header), f'Table_6_Strategy_Performance_{period.title()}')
    frames = [[f'{bp} bp', *row] for bp in (0, 10, 20) for row in results.table_performance(lang, 'full', bp)[1]]
    write(pd.DataFrame(frames, columns=['单边交易成本 Cost per side', *header]), 'Table_7_Strategy_Cost_Sensitivity')
    e = results.episodes[results.episodes.bp == 10]
    windows = e[(e.strategy == 'market') & (e.rule == 'full')].sort_values('start')
    rows = []
    for strategy, rule, *_ in STRATEGIES:
        block = e[(e.strategy == strategy) & (e.rule == rule)].sort_values('start')
        rows.append([results.label(strategy, rule, lang), *[f'{100 * x.ret:.1f}' for x in block.itertuples()]])
    header = ['策略 Strategy', *[f'{x.start} → {x.end}' for x in windows.itertuples()]]
    write(pd.DataFrame(rows, columns=header), 'Table_8_Shared_Stress_Windows')
    rows = []
    for x in results.verdict.itertuples():
        flag = lambda ok: ('是' if zh else 'Yes') if ok else ('否' if zh else 'No')
        rows.append([results.label(x.strategy, x.rule, lang), f'{100 * x.cagr:.2f}', f'{100 * x.cagr_ratio:.1f}', f'{100 * x.mdd:.2f}',
                     f'{100 * x.mdd_gain:+.2f}', f'{100 * x.downside_ratio:+.1f}', f'{100 * x.es_ratio:+.1f}', f'{100 * x.equity:.1f}',
                     flag(x.keeps_return), flag(x.cuts_drawdown), flag(x.trims_tail)])
    header = (['策略', '净年化 %', '保留基准收益 %', '最大回撤 %', '回撤改善（百分点）', '下行波动改善 %', 'ES 改善 %', '平均仓位 %',
               '保留≥90%收益', '回撤减少≥3个百分点', '尾部改善≥5%'] if zh else
              ['Strategy', 'Net CAGR %', 'Share of benchmark CAGR %', 'Max drawdown %', 'Drawdown gain (pp)', 'Downside change %', 'ES change %',
               'Average equity %', 'Keeps >=90% return', 'Cuts drawdown >=3 pp', 'Trims tail >=5%'])
    write(pd.DataFrame(rows, columns=header), 'Table_9_Selection_Targets')

    # PairMask: 23-month sector allocation and the frozen joint-law comparison.
    ai = results.ai[results.ai.panel == 'composite'].set_index(['method', 'budget'])
    names = {'A': ('逆波动基准', 'Inverse-volatility'), 'B': ('边际压力调权', 'Marginal tilt'),
             'C': ('条件伯努利 CB', 'Conditional Bernoulli'), 'D': ('PairMask', 'PairMask')}
    rows = [[names[m][0 if zh else 1], *[f'{100 * ai.loc[(m, b), k]:.2f}' for b in ('full', 'alert', 'constant') for k in ('cagr', 'vol', 'mdd')]] for m in 'ABCD']
    header = ['行业配置 Sector rule', '满仓年化 %', '波动 %', '回撤 %', '告警减仓年化 %', '波动 %', '回撤 %', '恒定仓位年化 %', '波动 %', '回撤 %']
    write(pd.DataFrame(rows, columns=header), 'Table_10_PairMask_Sector_Allocation')
    scores = results.bridge_scores[results.bridge_scores.weights == 'inverse_vol'].set_index('model')
    allocation = results.bridge_allocation[results.bridge_allocation.panel == 'composite'].set_index('model')
    realized = results.bridge_realized.set_index('model')
    rows = [[m, f'{scores.loc[m, "alarm_brier"]:.5f}', *[f'{100 * allocation.loc[m, k]:.2f}' for k in ('cagr', 'vol', 'mdd', 'turnover')],
             f'{realized.loc[m, "realized_second"]:.5f}', f'{realized.loc[m, "realized_half"]:.5f}'] for m in ('historical', 'independent', 'cb', 'pm')]
    write(pd.DataFrame(rows, columns=['Joint law', 'Half-capital stress Brier', 'CAGR %', 'Vol %', 'Max DD %', 'Turnover %', 'Realized Z^2', 'Half-capital stressed']),
          'Table_11_PairMask_Joint_Laws')
    costs = results.intraday_cost
    rows = [[f, *[f'{100 * costs.loc[(f, str(c)), "cagr"]:.2f}' for c in (0, 5, 10, 20, 'real')], f'{100 * costs.loc[(f, "10"), "daily_turn"]:.2f}', f'{costs.loc[(f, "10"), "sharpe"]:.2f}']
            for f in ('F0', 'F1', 'F2')]
    header = (['调仓频率', '0 bp 年化 %', '5 bp 年化 %', '10 bp 年化 %', '20 bp 年化 %', '制度费率年化 %', '日均成交 %', 'Sharpe（10 bp）'] if zh else
              ['Rebalancing frequency', 'CAGR 0 bp %', 'CAGR 5 bp %', 'CAGR 10 bp %', 'CAGR 20 bp %', 'CAGR institutional fees %', 'Daily turnover %', 'Sharpe (10 bp)'])
    write(pd.DataFrame(rows, columns=header), 'Table_12_PairMask_Intraday_Frequency')
    return TABLES


def _performance_table(self, lang, period='full', bp=10, keys=STRATEGIES):
    zh = lang == 'zh'
    header = ['策略 Strategy'] + [m[1 if zh else 2] for m in METRICS]
    rows = []
    for strategy, rule, *_ in keys:
        row = self.perf(strategy, rule, period, bp)
        cells = []
        for metric, *_ in METRICS:
            value = row[metric]
            digits = 2 if metric not in ('sharpe', 'sortino', 'calmar') else 2
            cells.append('—' if np.isnan(value) else (f'{100 * value:.2f}' if metric not in ('sharpe', 'sortino', 'calmar') else f'{value:.2f}'))
        rows.append([self.label(strategy, rule, lang)] + cells)
    return header, rows


Results.table_performance = _performance_table

if __name__ == '__main__':
    results = Results()
    for language in ('zh', 'en'):
        build_tables(results, language)
    print(sorted(path.name for path in TABLES.glob('*.csv')))
