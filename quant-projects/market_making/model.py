"""Avellaneda and Stoikov (2008), 'High-frequency trading in a limit order book'."""
import numpy as np


def simulate(gamma=0.1, skew=True, paths=1000, s0=100.0, sigma=2.0, T=1.0, dt=0.005,
             A=140.0, k=1.5, seed=0):
    """Final profit and inventory per path.

    skew=True centres quotes on the inventory-adjusted reservation price; skew=False keeps the
    same spread but centres it on the mid.
    """
    rng = np.random.default_rng(seed)
    s, q, cash = np.full(paths, s0), np.zeros(paths), np.zeros(paths)
    n = round(T / dt)
    for i in range(n):
        left = T - i * dt
        half = gamma * sigma**2 * left / 2 + np.log(1 + gamma / k) / gamma
        shift = -q * gamma * sigma**2 * left if skew else 0.0
        bid_gap, ask_gap = half - shift, half + shift
        buy = rng.random(paths) < A * np.exp(-k * bid_gap) * dt
        sell = rng.random(paths) < A * np.exp(-k * ask_gap) * dt
        cash += sell * (s + ask_gap) - buy * (s - bid_gap)
        q += buy.astype(float) - sell
        s = s + sigma * np.sqrt(dt) * rng.choice([-1.0, 1.0], paths)
    return cash + q * s, q
