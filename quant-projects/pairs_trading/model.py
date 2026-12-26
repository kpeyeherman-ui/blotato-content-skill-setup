"""Walk-forward pairs trading: pick and fit on the past, trade the next block untouched."""
from itertools import combinations

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint


def fit_pair(y, x):
    """Hedge ratio, intercept and residual deviation of log(y) on log(x)."""
    ly, lx = np.log(y), np.log(x)
    beta = np.cov(ly, lx)[0, 1] / lx.var()
    alpha = ly.mean() - beta * lx.mean()
    return alpha, beta, (ly - alpha - beta * lx).std()


def positions(z, enter=2.0, leave=0.5, stop=4.0):
    """+1 long the spread, -1 short, 0 flat. After a stop, wait for z to come back inside."""
    out, pos, blocked = [], 0, False
    for v in z:
        if blocked and abs(v) < leave:
            blocked = False
        if pos and abs(v) > stop:
            pos, blocked = 0, True
        elif pos and -pos * v < leave:
            pos = 0
        elif not pos and not blocked and enter < abs(v) < stop:
            pos = -int(np.sign(v))
        out.append(pos)
    return np.array(out)


def trade_block(y, x, fit, cost_bps=10):
    """Daily return on gross exposure of 1 for one pair. Closed out at the end of the block."""
    alpha, beta, sd = fit
    z = (np.log(y) - alpha - beta * np.log(x)) / sd
    pos = positions(z.to_numpy())
    pos[-1] = 0
    wy, wx = 1 / (1 + abs(beta)), -beta / (1 + abs(beta))
    held = np.concatenate([[0], pos[:-1]])
    gross = held * (wy * y.pct_change().fillna(0) + wx * x.pct_change().fillna(0))
    cost = np.abs(np.diff(np.concatenate([[0], pos]))) * cost_bps / 1e4
    return gross - cost, int((np.diff(np.concatenate([[0], pos])) != 0).sum())


def walk_forward(px, train=365, test=90, pmax=0.05, cost_bps=10):
    """Equal capital across every selected pair; cash when none qualifies."""
    parts, log = [], []
    for t in range(train, len(px), test):
        past, future = px.iloc[t - train:t], px.iloc[t - 1:t + test]
        chosen = []
        for a, b in combinations(px.columns, 2):
            fit = fit_pair(past[a], past[b])
            if fit[1] > 0 and coint(np.log(past[a]), np.log(past[b]))[1] < pmax:
                chosen.append((a, b, fit))
        res = [trade_block(future[a], future[b], f, cost_bps) for a, b, f in chosen]
        block = (sum(r for r, _ in res) / len(res) if res
                 else pd.Series(0.0, index=future.index))
        # The first row is the decision close shared with the previous block; keep its cost.
        first = block.iloc[0]
        block = block.iloc[1:].copy()
        if len(block):
            block.iloc[0] += first
            parts.append(block)
        log.append({"start": future.index[0], "pairs": len(chosen),
                    "trades": sum(n for _, n in res)})
    return pd.concat(parts), pd.DataFrame(log)
