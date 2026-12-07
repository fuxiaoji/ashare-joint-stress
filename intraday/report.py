"""Build the Chinese research report from the final audited results."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
from market import ROOT

R=ROOT/"results"


def tbl(df):
    return "\n".join(["| "+" | ".join(map(str,df.columns))+" |",
                      "| "+" | ".join(["---"]*len(df.columns))+" |"]+
                     ["| "+" | ".join(map(str,row))+" |" for row in df.itertuples(index=False,name=None)])


def pct(x):return f"{100*x:.3f}%"
def pp(x):return f"{100*x:.4f} pp"


def generate():
    all=pd.read_csv(R/"table7_robustness.csv",dtype={"cost":str,"lam":str})
    score=pd.read_csv(R/"table1_prediction.csv")
    pooled=score[(score.panel=="pooled")&(score.schedule=="all")&(score.weight=="inverse")]
    a=pooled.set_index("model")
    p=pd.read_csv(R/"phase1_paired.csv")
    q=p.query("weight=='inverse' and metric=='nll' and reference=='cb'").iloc[0]
    em=p.query("weight=='inverse' and metric=='nll' and reference=='maxent'").iloc[0]
    match=pd.read_csv(R/"matching.csv")
    main=all[(all.panel=="combined")&(all.period=="all")&(all.band==.05)&(all.exposure=="full")]
    A=main[(main.env=="T1")&(main.cost=="real")]
    def row(freq,method,model="none",lam=None,env="T1",cost="real"):
        v=main[(main.frequency==freq)&(main.method==method)&(main.model==model)&(main.env==env)&(main.cost==cost)]
        if lam is not None:v=v[v.lam==lam]
        assert len(v)==1,(freq,method,model,lam,len(v))
        return v.iloc[0]
    pm=row("F1","hybrid","pm","0.5");cb=row("F1","hybrid","cb","0.5")
    mw=row("F1","markowitz")
    pm2=row("F2","hybrid","pm","0.5")
    p0=row("F0","hybrid","pm","0.5")
    cp=row("F1","covariance","pm","0.5");cc=row("F1","covariance","cb","0.5")
    cm=row("F1","markowitz_slow");cp2=row("F2","covariance","pm","0.5")
    dp=row("F1","dynamic_hybrid","pm","0.5");dc=row("F1","dynamic_hybrid","cb","0.5")
    dm=row("F1","dynamic_markowitz")
    pair=pd.read_csv(R/"paired_financial.csv",dtype={"cost":str})
    dpr=pd.read_csv(R/"dynamic_financial_paired.csv",dtype={"cost":str})
    cpr=pd.read_csv(R/"state_covariance_paired.csv")
    rv=pair.query("frequency=='F1' and env=='T1' and cost=='real' and reference=='cb' and metric=='rv'").iloc[0]
    ext_rv=dpr.query("frequency=='F1' and env=='T1' and cost=='real' and reference=='cb' and metric=='rv'").iloc[0]
    audit=json.loads((R/"leakage_audit.json").read_text())
    case=pd.read_csv(R/"cases.csv")
    equal_match=pd.read_csv(R/"table8_matched.csv",dtype={"cost":str})
    same=equal_match.query("frequency=='F1' and env=='T1' and cost=='real' and reference=='markowitz' and match=='same_vol'").iloc[0]
    d2026=pd.read_csv(R/"transfer_2026_windows.csv")
    val=d2026.query("frequency=='F1'").groupby("model")[["execution_rv","execution_ret"]].mean()
    pm_seed=all[(all.panel=="combined")&(all.period=="all")&(all.frequency=="F1")&(all.method=="hybrid")&
                (all.env=="T1")&(all.cost=="real")&all.model.str.contains("_s")]
    exposure=all[(all.panel=="combined")&(all.period=="all")&(all.frequency=="F1")&(all.method=="hybrid")&
                 (all.env=="T1")&(all.cost=="real")&(all.model=="pm")&(all.lam=="0.5")&(all.band==.05)]
    tails=A[(A.frequency=="F1")&(A.method=="tail")]
    labels={"historical":"历史频率","independent":"边际独立","cb":"CB","pm":"PairMask","maxent":"最大熵匹配"}
    lines=["# PairMask 高频联合风险预测与日内动态投资组合管理",
           "**独立金融实证研究报告 | 2026年12月7日 | 2024–2025重复研究样本**",
           "",
           "## 摘要与研究判断",
           f"本研究以32只两套不重叠股票、八行业为对象，复用冻结三种子，不重新训练。预测在同一交易时段内面向未来一小时，"
           f"连续账本以五分钟价格计量真实收益，处理持仓漂移、现金、隔夜、费用及股票级T+1。PairMask完整状态NLL为{a.loc['pm','nll']:.5f}，CB为{a.loc['cb','nll']:.5f}；"
           f"然而其同时匹配行业边际及数量分布的最大熵对照已接近PairMask。实际连续策略中，14:00一次混合配置净年化为{pct(pm.cagr)}，"
           f"近小时级为{pct(pm2.cagr)}，传统每日Markowitz为{pct(mw.cagr)}。在费用与库存限制下，直接用二元压力优化没有产生稳定经济增量。",
           f"后续条件协方差机制把F1换手从{pct(pm.daily_turn)}降至{pct(cp.daily_turn)}，年化收益恢复至{pct(cp.cagr)}，但同惩罚传统Markowitz仍有{pct(cm.cagr)}。"
           "目前最值得保留的是可在同一频率、同一概率约束下检验风险信息价值的研究框架，而非把细小统计差异包装为成熟投资策略。",
           "",
           "## 1. 数据、模型与时间完整性",
           "- 2019–2022训练，2023校准/验证，2024–2025在原论文已接触的时期复核，2026原面板是已存的跨供应商样本。原版模型支持上午09:35–10:30、下午13:05–14:00各12个五分钟起点。",
           "- F1采用14:00预测、14:05价格代理成交，之后至15:00的投资窗口只有55分钟。F2使用09:35、10:30、13:05和14:00四个起点，上午和下午各相隔55分钟。F0用上月预测混合分布，在新月首个日期14:05实施。",
           "- 两面板2024各968个预测起点、2025各967个，共3,870个可对齐面板起点和484个共同预测日。2026已存原面板579个起点、146日。全部未来12条五分钟对数收益与模型原始数组逐点相等。",
           "- 2025-08-28分钟档案两面板各缺528个股票×五分钟单元（11只股票全天），日线收盘均可取得。保留485个连续交易日收益及该日实际日终估值，缺失日不计算完整分钟RV、下行RV、最差小时及下午收益；盘中最大回撤不能恢复该日未观察到的极值。",
           "- 模型不可外推到任意时点，当前有标签的24个起点才可使用。F3–F5需承担更多相互重叠的信息与换手成本，此轮不扩展。",
           "- 三个随机种子在每个预测点保留完整概率；所有出入样基于冻结预测样本，与未来标签的归档完整性相关，缺失时持仓继续、无免费重置。",
           "",
           "## 2. 同一风险事件与概率对照",
           "状态为未来60分钟内每行业两股平均对数收益的实现波动率超过训练期同钟点80%分位。历史对照回看60个先前同钟点观测状态；独立对照逐行业边际与PairMask相同；CB共用精确广度分布；最大熵控制同时匹配广度、边际，不使用显式行业对参数。",
           f"三种子集成后，CB与PairMask的最大广度差为{match.max_count_gap.max():.3g}，平均绝对边际差按面板期为{pct(match.mean_marginal_gap.min())}至{pct(match.mean_marginal_gap.max())}；最大熵的最大边际匹配误差仅{match.maxent_marginal_gap.max():.3g}，广度误差{match.maxent_count_gap.max():.3g}。因而CB与最大熵提供两种强度不同的对照。"
           f" PairMask对CB的NLL改善为{q.gain_pm:.6f}，95%日期块区间[{q.lo:.6f}, {q.hi:.6f}]；相对最大熵的区间[{em.lo:.6f}, {em.hi:.6f}]跨零。",
           "",
           "### 表1 · 固定逆波动组合，全部4钟点，2024–25",
           tbl(pd.DataFrame([[labels[k],f"{a.loc[k,'nll']:.5f}",f"{a.loc[k,'pair_brier']:.6f}",
                              f"{a.loc[k,'brier50']:.6f}",f"{a.loc[k,'rv_mse']:.3e}",f"{a.loc[k,'down_mse']:.3e}",
                              f"{a.loc[k,'loss_brier']:.6f}",f"{a.loc[k,'rv_rank']:.3f}"] for k in labels],
                            columns=["模型","NLL","行业对Brier","50%承压Brier","RV MSE","下行MSE","尾损Brier","Z²-RV rank"])),
           "",
           "历史经验分布的状态NLL下限概率固定1e-12，避免数值无穷，故其NLL对未见状态惩罚敏感。金融RV与下行风险的映射以2023期拟合，未来亏损门槛也在2023确定。等权组合Z=K/8，广度匹配CB与PairMask的E[Z²]和阈值概率理论相同。真实风险映射的CB、独立、最大熵与PairMask十分接近，说明金融风险信息高度集中于边际与广度，而精确行业组合关系的额外作用较小。",
           "![预测与真实风险](figures/09_forecast_actual.png)",
           "",
           "## 3. 金融资产配置与完整交易账本",
           "以投资组合理论为核心，传统协方差S取前20个交易日去隔夜及午休的五分钟行业收益样本，25%对角收缩。历史与预测风险矩阵分别按逆波动基准的二次型归一化。主优化目标为归一化 wᵀΣw + 0.5 wᵀMw + 0.02‖w-w_pre‖₁。M为行业事件交互二阶矩。风险状态高波动不区分正负方向，因此M不是实际收益协方差。另设纯M、λ=0、λ=.25/1、±2/5/10百分点、状态CVaR以及市场总仓位实验。",
           "所有目标满仓或统一动态仓位，长仓无杠杆。第一日09:35按同一逆波动目标建仓；此后每笔依照对应预测时间成交，T1新买股票不可当日卖。先卖后买，现金约束缩放买单，正成交量且非封板方向才执行。原始未成交使用现金或保留持仓，仓位目标与实际仓位区别。复权等价股份账本用于总收益计量，未模拟实际分红支付与整数手。"
           "按市场历史规则使用日内自由T0反事实和股票级T+1代理，0/5/10/20bp以及制度费率情景。费用与假设详见[rules_sources.md](rules_sources.md)。",
           "",
           "### 表2 · 联合混合优化的调仓频率与费用（T+1，费用每边）",
           tbl(pd.DataFrame([[freq,*[pct(row(freq,"hybrid","pm","0.5",cost=c).cagr) for c in ["0","5","10","20","real"]],
                              pct(row(freq,"hybrid","pm","0.5").daily_turn),pct(row(freq,"hybrid","pm","0.5").vol)] for freq in ["F0","F1","F2"]],
                            columns=["频率","0bp","5bp","10bp","20bp","制度情景","日均成交","年化波动"])),
           "![费用与频率](figures/06_frequency_cost.png)",
           "",
           f"即便不计费用，F2年化低于F1及F0。制度情景下，F0、F1、F2分别为{pct(p0.cagr)}、{pct(pm.cagr)}、{pct(pm2.cagr)}。F2日均成交为{pct(pm2.daily_turn)}，对应大量费用，预测期限对齐并未抵消换手。旧课程23个月参考的逆波动实测年化18.9026%，旧形成23个月×32只股票的末交易日报价检查缺失0；新F0为同一日内账本时间安排，不能与旧23个月月末实现收益直接等同。",
           "",
           "## 4. 核心金融绩效比较",
           "下列全部使用2024–25的两个起始等资本独立投资组合合并净值（不免费跨面板重平衡），真实日收益包含隔夜。252个交易日年化；零现金收益下Sharpe、Sortino；ES定义为最差ceil(5%×N)个日收益的平均损失；共同市场压力日由32股等权日收益最差十分位确定。"
           " 所有盘中风险在相同484日比较，日收益/回撤终点覆盖485日。五分钟风险包括首根开盘到收盘收益，午间、隔夜跳变进入完整净值但不进入五分钟RV。",
           "",
           "### 表3 · 每日一次T+1主比较（制度费用）",
           tbl(pd.DataFrame([[k,pct(r.cagr),pct(r.vol),pct(r.rv),pct(r.down),pct(r.cvar95),pct(r.mdd),
                              f"{r.sharpe:.3f}",pct(r.daily_turn)] for k,r in
                             [("逆波动",row("F1","inverse")),("Markowitz",mw),("历史联合",row("F1","hybrid","historical","0.5")),
                              ("独立边际",row("F1","hybrid","independent","0.5")),("CB",cb),("PairMask",pm),
                              ("最大熵匹配",row("F1","hybrid","maxent","0.5")),("PairMask条件协方差",cp),("动态Markowitz",dm)]],
                            columns=["策略","净年化","年化波动","日RV","下行RV","ES95%","盘中MDD","Sharpe","日成交"])),
           "![完整净值与回撤](figures/01_wealth_drawdown.png)",
           "![日内风险](figures/02_realized_risk.png)",
           "![下行与ES](figures/03_downside_es.png)",
           "",
           f"相同混合优化下，PairMask比CB的全日平均RV低{rv.gain_pm*10000:.4f}bp，95%区间[{rv.lo*10000:.4f}, {rv.hi*10000:.4f}] bp，约{100*rv.gain_pm/cb.rv:.3f}%相对改善。"
           f"该差距虽排除零但经济量级有限，而且14:05后RV的配对区间跨零，日收益、下行RV、ES及年化波动均未稳定改善。对照纯Markowitz的结果显示，金融协方差优化本身才是主要真实波动降低来源。",
           "",
           "## 5. 机制改进与强金融基准",
           "第一项改进依2023期估计每行业在高、低压力状态相对历史风险的实际波动乘子a。将历史协方差与E[a(X)a(X)ᵀ]逐元素相乘，得到正半定条件协方差，保留行业联合概率的信息。与历史协方差50%混合并采用0.10 L1抑制换手。该方法针对实际风险，不把二元事件矩阵直接当协方差。",
           "第二项改进加入更强传统基准：每日从历史协方差开始，用预测时点之前已经发生的当日五分钟收益进行EWMA更新，权重0.03，25%对角收缩。所有模型共用此更新和0.10换手惩罚。",
           "",
           "### 表4 · 两种新机制及匹配基准（T+1制度费用）",
           tbl(pd.DataFrame([[k,pct(r.cagr),pct(r.vol),pct(r.rv),pct(r.cvar95),pct(r.daily_turn)] for k,r in
                             [("F1慢Markowitz",cm),("F1条件协方差 CB",cc),("F1条件协方差 PM",cp),
                              ("F2慢Markowitz",row("F2","markowitz_slow")),("F2条件协方差 PM",cp2),
                              ("F1动态Markowitz",dm),("F1动态CB",dc),("F1动态PM",dp),
                              ("F2动态Markowitz",row("F2","dynamic_markowitz")),("F2动态PM",row("F2","dynamic_hybrid","pm","0.5"))]],
                            columns=["比较","净年化","波动","日RV","ES95%","日成交"])),
           f"条件协方差方法相对原混合PM的F1收益提高{pp(cp.cagr-pm.cagr)}，换手下降{100*(1-cp.daily_turn/pm.daily_turn):.1f}%。但其与同惩罚Markowitz仍有收益差。"
           f"动态协方差匹配下，PM对CB全日RV改善约{100*ext_rv.gain_pm/dc.rv:.3f}%，同样经济量级有限。预测本身的状态条件协方差缩放能显著提高相对传统历史协方差的未来RV MSE，但相较CB和最大熵没有稳定增量。"
           "加入压力项后随λ上升，换手增加、扣费收益下降。比较了所有预设范围，没有按测试期挑选赢家。",
           f"另行优化联合承压比例CVaR（95%）后，F1 PM年化{pct(tails[tails.model=='pm'].iloc[0].cagr)}、CB年化{pct(tails[tails.model=='cb'].iloc[0].cagr)}；二者实际日收益损失ES分别{pct(tails[tails.model=='pm'].iloc[0].cvar95)}及{pct(tails[tails.model=='cb'].iloc[0].cvar95)}。这是承压CVaR优化的真实金融结果，未求解收益损失CVaR最小化。",
           "![风险收益点](figures/07_risk_return_frontier.png)",
           "![压力惩罚敏感性](figures/10_lambda.png)",
           "",
           "### 市场仓位",
           "满仓、固定90%、2023期平均告警仓位、P(K≥4)动态仓位、传统实现波动动态仓位结果全部在第7表。广度驱动的总仓位规则与CB相同，因此它的风险下降不能解释为PairMask行业对交互优势。严格同仓位的核心试验都使用满仓目标，实际平均仓位约99.9%。同风险/收益和最接近换手匹配的事后诊断见第8表，静态缩放是非可交易归因。",
           tbl(pd.DataFrame([[r.exposure,pct(r.mean_stockshare),pct(r.cagr),pct(r.vol),pct(r.cvar95),f"{r.sharpe:.3f}"] for r in exposure.itertuples()],
                            columns=["总仓位规则","平均股票仓位","净年化","波动","ES95%","Sharpe"])),
           f"同波动率事后现金缩放检验中，主PM和传统Markowitz匹配年化波动{pct(same.pm_vol)}，对应净年化{pct(same.pm_cagr)}及{pct(same.ref_cagr)}；该诊断也未产生PM收益优势。",
           "",
           "## 6. 真实交易日案例",
           "每个面板年度选14:00预测矩阵差异最大的日期，规则与事后收益无关。以下为4个实测案例，收益从14:05成交后到15:00，RV用其后11个五分钟收益。半数资金处于承压的定义仍然使用归档14:00–15:00标签。",
           tbl(pd.DataFrame([[r.panel,r.origin,r.model,pct(r.z),f"{r.z2:.4f}",pct(r.after_return),pct(r.after_rv)] for r in case.itertuples()],
                            columns=["面板","预测时间","模型","承压资金","Z²","成交后收益","成交后RV"])),
           "![真实行业持仓案例](figures/05_case_allocation.png)",
           "![行业对联合概率差异](figures/08_case_network_difference.png)",
           "![实际权重热力图](figures/04_actual_weight_heatmap.png)",
           "",
           "## 7. 稳健性、2026有限验证与因子检验",
           "年度、两面板及合并结果、主F1三种子分别执行见第7表。预测结果亦含全部种子。两面板共享日期，采用10连续日区块3000次，交易配对按合并日序列，预测配对先按共同日期平均，禁止将分钟条或两个面板作为独立市场时期。",
           tbl(pd.DataFrame([[r.model,pct(r.cagr),pct(r.vol),pct(r.rv),pct(r.daily_turn)] for r in pm_seed.itertuples()],
                            columns=["种子F1","净年化","波动","日RV","日成交"])),
           f"2026原面板有146个14:00起点和共579个四钟点起点，之前已用于供应商外部研究，且日线复权因子仅到2025年底。所以只报告冻结条件协方差规则的未来完整小时和成交后55分钟的非连续持仓实验：F1 PM成交后RV {pct(val.loc['pm','execution_rv'])}，CB {pct(val.loc['cb','execution_rv'])}，传统{pct(val.loc['none','execution_rv'])}。不报告在缺失复权数据情况下的连续2026净值。",
           f"月频回归采用真实日净收益复合为24个月，使用课程历史因子与风险无利率。F1主PM FF3月alpha为{pct(pm.FF3_alpha)}，HAC t={pm.FF3_t:.2f}；CAPM、FF3、CH3全部在第7表，短样本统计功效有限。",
           "",
           "## 8. 数据泄漏及交易独立复核",
           f"两个面板合计逐股票成交日志{sum(v['stock_log_rows'] for v in audit['panels'].values()):,}行，T+1超卖测试最大误差为{max(v['max_t1_sell_excess'] for v in audit['panels'].values()):g}，"
           f"现金自融资恒等式最大绝对误差{max(v['cash_identity_max_error'] for v in audit['panels'].values()):.3g}（初始资本为1）。"
           "目标总和、边界、成交后持仓、每天可卖刷新及原标签路径逐项核验。全部回放在独立分支完成，没有更改原模型、课程报告或PPT。",
           "当前分钟资料缺少交易所逐笔撮合、特殊状态标记及真实账户冲击，因而T+1结果是有库存账本的制度代理，并非已证明真实逐笔可执行的收益。状态概率与分钟原始行情仅保存本机，验收包提供代码和完整汇总。",
           "",
           "## 9. 结论与下一阶段金融AI方向",
           "1. 支持在时间尺度一致的实验中检验联合概率经济价值，但没有证据说明更快调仓就提高投资收益；F0在此模型下的费用权衡优于F1/F2。没有理由以测试期表现推动30/15/5分钟更高换手。",
           "2. 同时匹配广度和边际的最大熵基线将PairMask的额外可利用信息压缩至很小量级，这是比仅与CB比较更关键的发现。说明原任务对联合高波动的预测优势难以迁移成方向性损失管理。",
           "3. 条件协方差机制提供真实金融风险映射且显著控制换手，但未独立产生足以支持一区论文的PairMask经济效益。下一阶段优先建模下跌方向的条件幅度、状态依赖的收益协方差和价格方向，而非增加掩码步骤或反复搜索λ。",
           "4. 扩样应该用当时已知行业归属构建宽行业篮子，并以新时期数据冻结新模型，减少两股代理偏差。2026现有样本仍不是完全未接触的独立测试集，需补齐连续调整因子。",
           "",
           "### 全部正式结果文件索引",
           "- [Table 1](results/table1_prediction.csv)：多组合风险预测与各分期/种子",
           "- [Table 2](results/table2_frequency.csv)：F0/F1/F2金融绩效",
           "- [Table 3](results/table3_models.csv)：同优化器比较",
           "- [Table 4](results/table4_markowitz.csv)：Markowitz及联合项",
           "- [Table 5](results/table5_costs.csv)：全部成本情景",
           "- [Table 6](results/table6_T1.csv)：T0与T1及制度费用",
           "- [Table 7](results/table7_robustness.csv)：完整分年度、分面板、种子和敏感性结果",
           "- [Table 8](results/table8_matched.csv)：风险、收益、换手匹配",
           "- [预测区块Bootstrap](results/phase1_paired.csv)、[金融区块Bootstrap](results/paired_financial.csv)、[最大熵核验](results/matching.csv)",
           "- [条件协方差](results/state_covariance_allocation.csv)、[动态金融基准](results/dynamic_benchmark.csv)、[2026窗口](results/transfer_2026_summary.csv)、[独立核验](results/leakage_audit.json)。",
           ""]
    (ROOT/"report_zh.md").write_text("\n".join(lines),encoding="utf8")


if __name__=="__main__":generate()
