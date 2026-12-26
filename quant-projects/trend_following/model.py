"""Long-or-flat trend following with volatility targeting."""
import numpy as np
import pandas as pd

from common.stats import ANN


def target_weights(px, lookbacks=(20, 60, 120), vol_target=0.20, vol_window=30, cap=1.0):
    """Weights decided at each close, using only prices up to that close."""
    ret = px.pct_change()
    signal = sum((px / px.shift(n) - 1 > 0).astype(float) for n in lookbacks) / len(lookbacks)
    vol = ret.rolling(vol_window).std() * np.sqrt(ANN)
    w = signal * vol_target / vol / px.shape[1]
    w = w.where(px.shift(max(lookbacks)).notna() & vol.gt(0), 0.0)
    gross = w.sum(axis=1)
    return w.mul((cap / gross.where(gross > cap)).fillna(1.0), axis=0)


def backtest(px, weights, cost_bps=10):
    """Weights set at close t earn the return from t to t+1. Costs include drift rebalancing."""
    ret = px.pct_change().fillna(0.0)
    held = weights.shift(1).fillna(0.0)
    gross = (held * ret).sum(axis=1)
    drifted = held * (1 + ret)
    drifted = drifted.div(1 + gross, axis=0)
    turnover = (weights - drifted).abs().sum(axis=1)
    # A trade at close t is paid for out of that day's return.
    return pd.Series((1 + gross) * (1 - turnover * cost_bps / 1e4) - 1), turnover
