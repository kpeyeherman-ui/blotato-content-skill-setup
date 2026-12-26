"""Fair odds, Kelly stakes and mispriced mutually exclusive outcomes."""
import numpy as np
from scipy.optimize import brentq


def devig(odds, method="power"):
    """Decimal odds on every outcome of one event -> probabilities that sum to 1."""
    pi = 1 / np.asarray(odds, float)
    if pi.sum() < 1:
        raise ValueError("odds sum below 1; there is no margin to remove")
    if method == "proportional" or np.isclose(pi.sum(), 1):
        return pi / pi.sum()
    if method == "power":
        k = brentq(lambda k: (pi**k).sum() - 1, 1, 100)
        return pi**k
    if method == "shin":
        def p(z):
            return (np.sqrt(z**2 + 4 * (1 - z) * pi**2 / pi.sum()) - z) / (2 * (1 - z))
        return p(brentq(lambda z: p(z).sum() - 1, 0, 0.99))
    raise ValueError(method)


def kelly(prob, odds, fraction=1.0):
    """Share of bankroll to stake on a single bet. Zero when there is no edge."""
    return max(fraction * (prob * odds - 1) / (odds - 1), 0.0)


def simulate_kelly(prob, odds, fraction, believed=None, bets=500, paths=4000, seed=0):
    """Final bankroll per path, sized on `believed` while outcomes follow `prob`."""
    f = kelly(prob if believed is None else believed, odds, fraction)
    win = np.random.default_rng(seed).random((paths, bets)) < prob
    return np.exp(np.where(win, np.log1p(f * (odds - 1)), np.log1p(-f)).sum(1))


def book_edge(bids, asks):
    """Edge per $1 payout, before fees, when at most one outcome can happen.

    sell_all: buy NO on every outcome at 1 - bid. Needs only that outcomes exclude each other.
    buy_all:  buy YES on every outcome. Also needs one of the listed outcomes to happen.
    """
    return {"sell_all": float(np.sum(bids) - 1), "buy_all": float(1 - np.sum(asks))}
