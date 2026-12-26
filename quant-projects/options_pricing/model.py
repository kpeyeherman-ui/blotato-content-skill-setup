"""Black-Scholes, Greeks, implied volatility, an American binomial tree and Monte Carlo."""
import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm


def _d(S, K, T, r, sigma, q):
    d1 = (np.log(S / K) + (r - q + sigma**2 / 2) * T) / (sigma * np.sqrt(T))
    return d1, d1 - sigma * np.sqrt(T)


def price(S, K, T, r, sigma, q=0.0, kind="call"):
    w = 1 if kind == "call" else -1
    d1, d2 = _d(S, K, T, r, sigma, q)
    return w * (S * np.exp(-q * T) * norm.cdf(w * d1) - K * np.exp(-r * T) * norm.cdf(w * d2))


def greeks(S, K, T, r, sigma, q=0.0, kind="call"):
    """Vega and rho are per 1.00 change; theta is per year."""
    w = 1 if kind == "call" else -1
    d1, d2 = _d(S, K, T, r, sigma, q)
    dq, dr = np.exp(-q * T), np.exp(-r * T)
    return {
        "delta": w * dq * norm.cdf(w * d1),
        "gamma": dq * norm.pdf(d1) / (S * sigma * np.sqrt(T)),
        "vega": S * dq * norm.pdf(d1) * np.sqrt(T),
        "theta": (-S * dq * norm.pdf(d1) * sigma / (2 * np.sqrt(T))
                  - w * r * K * dr * norm.cdf(w * d2) + w * q * S * dq * norm.cdf(w * d1)),
        "rho": w * K * T * dr * norm.cdf(w * d2),
    }


def implied_vol(target, S, K, T, r, q=0.0, kind="call"):
    lo, hi = 1e-4, 5.0
    f = lambda s: price(S, K, T, r, s, q, kind) - target  # noqa: E731
    if f(lo) > 0 or f(hi) < 0:
        raise ValueError("price is outside the no-arbitrage range")
    return brentq(f, lo, hi, xtol=1e-10)


def binomial(S, K, T, r, sigma, q=0.0, kind="put", american=True, steps=1000):
    """Cox-Ross-Rubinstein tree."""
    w = 1 if kind == "call" else -1
    dt = T / steps
    u = np.exp(sigma * np.sqrt(dt))
    p = (np.exp((r - q) * dt) - 1 / u) / (u - 1 / u)
    if not 0 < p < 1:
        raise ValueError("use more steps")
    disc = np.exp(-r * dt)
    v = np.maximum(w * (S * u ** (2.0 * np.arange(steps + 1) - steps) - K), 0)
    for n in range(steps - 1, -1, -1):
        v = disc * (p * v[1:] + (1 - p) * v[:-1])
        if american:
            v = np.maximum(v, w * (S * u ** (2.0 * np.arange(n + 1) - n) - K))
    return float(v[0])


def monte_carlo(S, K, T, r, sigma, q=0.0, kind="call", pairs=100_000, seed=0, control=True):
    """European price and standard error, with antithetic draws and a stock control variate."""
    w = 1 if kind == "call" else -1
    z = np.random.default_rng(seed).standard_normal(pairs)
    drift, vol = (r - q - sigma**2 / 2) * T, sigma * np.sqrt(T)
    st = np.stack([S * np.exp(drift + vol * z), S * np.exp(drift - vol * z)])
    pay = (np.exp(-r * T) * np.maximum(w * (st - K), 0)).mean(0)
    if control:
        x = st.mean(0)
        beta = np.cov(pay, x)[0, 1] / x.var(ddof=1)
        pay = pay - beta * (x - S * np.exp((r - q) * T))
    return float(pay.mean()), float(pay.std(ddof=1) / np.sqrt(pairs))
