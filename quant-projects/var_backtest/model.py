"""One-day 99% value at risk, three ways, with the standard coverage tests."""
import numpy as np
import pandas as pd
from scipy.stats import chi2, norm


def ewma_vol(r, lam=0.94):
    """Volatility forecast for day t from returns before t."""
    return np.sqrt((r**2).ewm(alpha=1 - lam, adjust=False).mean()).shift(1)


def forecasts(r, alpha=0.01, window=500):
    """Positive numbers are losses. Every forecast uses only earlier returns."""
    vol = ewma_vol(r)
    z = (r / vol).iloc[30:].reindex(r.index)
    return pd.DataFrame({
        "historical": -r.rolling(window).quantile(alpha).shift(1),
        "ewma normal": -norm.ppf(alpha) * vol,
        "filtered historical": -z.rolling(window).quantile(alpha).shift(1) * vol,
    }).dropna()


def _ll(n0, n1, p):
    return (n0 * np.log(1 - p) if n0 else 0.0) + (n1 * np.log(p) if n1 else 0.0)


def kupiec(hits, alpha):
    """Is the breach rate right? Returns the p-value."""
    n, k = len(hits), int(np.sum(hits))
    return float(chi2.sf(max(-2 * (_ll(n - k, k, alpha) - _ll(n - k, k, k / n)), 0), 1))


def christoffersen(hits):
    """Do breaches cluster? Returns the p-value of the independence test."""
    h = np.asarray(hits, int)
    a, b = h[:-1], h[1:]
    n00, n01 = np.sum((a == 0) & (b == 0)), np.sum((a == 0) & (b == 1))
    n10, n11 = np.sum((a == 1) & (b == 0)), np.sum((a == 1) & (b == 1))
    if n10 + n11 == 0:
        return 1.0
    p01, p11, p = n01 / (n00 + n01), n11 / (n10 + n11), (n01 + n11) / len(b)
    stat = -2 * (_ll(n00 + n10, n01 + n11, p) - _ll(n00, n01, p01) - _ll(n10, n11, p11))
    return float(chi2.sf(max(stat, 0), 1))


def evaluate(r, alpha=0.01, window=500):
    f = forecasts(r, alpha, window)
    loss = -r.reindex(f.index)
    rows = {}
    for name, var in f.items():
        hit = loss > var
        rows[name] = {"breaches": int(hit.sum()), "expected": alpha * len(f),
                      "breach_rate": hit.mean(), "kupiec_p": kupiec(hit, alpha),
                      "independence_p": christoffersen(hit),
                      "avg_var": var.mean(),
                      "loss_when_breached": loss[hit].mean()}
    return f, pd.DataFrame(rows).T
