import numpy as np

from common.plot import COLORS, new, save
from market_making.model import simulate

if __name__ == "__main__":
    out = {}
    for gamma in (0.01, 0.1, 0.5):
        for skew in (True, False):
            pnl, q = simulate(gamma, skew, paths=20_000)
            out[gamma, skew] = pnl
            print(f"gamma {gamma:<4} {'inventory' if skew else 'symmetric'}  profit {pnl.mean():6.2f}"
                  f"  sd {pnl.std():5.2f}  final inventory sd {q.std():.2f}")
    fig, ax = new("Final profit per path, risk aversion 0.1", "Profit", "Density")
    bins = np.linspace(0, 130, 80)
    ax.hist(out[0.1, True], bins, density=True, color=COLORS[0], alpha=0.65, label="Inventory-adjusted")
    ax.hist(out[0.1, False], bins, density=True, color=COLORS[1], alpha=0.45, label="Symmetric")
    ax.legend(frameon=False)
    save(fig, __file__)
