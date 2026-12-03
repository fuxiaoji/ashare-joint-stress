"""Equity trades and returns per unit of beginning wealth, including cash."""
import numpy as np
import pandas as pd


def settle(target, previous, gross, bp):
    """Solve x = 1 - c sum|x w - v| for post-cost investable wealth x."""
    now, old = target.align(previous, join='outer', fill_value=0.)
    return settle_arrays(now.to_numpy(), old.to_numpy(), gross, bp)


def settle_arrays(target, previous, gross, bp):
    rate = bp / 10000
    investable = 1.
    for _ in range(12):
        turnover = np.abs(investable * target - previous).sum()
        updated = 1. - rate * turnover
        if abs(updated - investable) < 1e-14:
            break
        investable = updated
    return turnover, updated * (1. + gross) - 1.


def cost_columns(target, previous, gross):
    now, old = target.align(previous, join='outer', fill_value=0.)
    return [value for bp in (10,20) for value in settle_arrays(now.to_numpy(),old.to_numpy(),gross,bp)]


def spread_series(history, bp=10):
    h = history.pivot(index='month',columns='portfolio',values='gross')
    net = history.pivot(index='month',columns='portfolio',values=f'net{bp}')
    trade = history.pivot(index='month',columns='portfolio',values=f'trade{bp}')
    spread = h.Q5 - h.Q1
    return pd.DataFrame({'gross_HL':spread, 'net_long_difference':net.Q5-net.Q1,
                         'theoretical_HL':spread - bp/10000*(trade.Q5+trade.Q1)})
