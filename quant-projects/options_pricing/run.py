import numpy as np

from common.plot import COLORS, new, save
from options_pricing.model import binomial, monte_carlo, price

A = dict(S=100, K=100, T=1.0, r=0.05, sigma=0.2)

if __name__ == "__main__":
    exact = price(**A)
    print(f"Black-Scholes call      {exact:.4f}")
    for c in (False, True):
        m, se = monte_carlo(**A, control=c)
        print(f"Monte Carlo control={c!s:5} {m:.4f}  standard error {se:.4f}")
    eu, am = price(**A, kind="put"), binomial(**A)
    print(f"European put {eu:.4f}, American put {am:.4f}, early exercise worth {am - eu:.4f}")
    ns = np.arange(10, 201)
    err = [binomial(**A, kind="call", american=False, steps=int(n)) - exact for n in ns]
    fig, ax = new("Binomial tree error against Black-Scholes", "Tree steps", "Price error")
    ax.plot(ns, err, color=COLORS[0])
    ax.axhline(0, color=COLORS[2], lw=1)
    save(fig, __file__)
