"""Performance statistics for daily simple returns. Crypto trades 365 days a year."""
import numpy as np
import pandas as pd

ANN = 365


def sharpe(r):
    sd = r.std()
    return float(r.mean() / sd * np.sqrt(ANN)) if sd > 0 else 0.0


def max_drawdown(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def summary(r):
    growth = float((1 + r).prod())
    return {"cagr": growth ** (ANN / len(r)) - 1, "vol": float(r.std() * np.sqrt(ANN)),
            "sharpe": sharpe(r), "max_drawdown": max_drawdown(r)}


def sharpe_ci(r, n=2000, block=20, seed=0):
    """95% interval from a circular block bootstrap, which keeps short-run autocorrelation."""
    x = np.asarray(r)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, len(x), (n, int(np.ceil(len(x) / block))))
    idx = (starts[..., None] + np.arange(block)).reshape(n, -1)[:, :len(x)] % len(x)
    s = x[idx]
    return np.percentile(s.mean(1) / s.std(1, ddof=1) * np.sqrt(ANN), [2.5, 97.5]).tolist()


def table(d):
    return pd.DataFrame(d).T.to_string(float_format=lambda v: f"{v:.3f}")
