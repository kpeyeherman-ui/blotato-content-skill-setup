import pandas as pd

from common.data import load_prices
from common.plot import COLORS, new, save
from common.stats import sharpe, sharpe_ci, summary, table
from trend_following.model import backtest, target_weights

WARMUP = 120

if __name__ == "__main__":
    px = load_prices()
    w = target_weights(px)
    r, turn = backtest(px, w)
    eq = pd.DataFrame(1 / px.shape[1], index=px.index, columns=px.columns)
    hold, _ = backtest(px, eq)
    r, hold, turn = r[WARMUP + 1:], hold[WARMUP + 1:], turn[WARMUP + 1:]
    # Same volatility as the strategy, so the comparison is about timing and not about risk taken.
    scaled = hold * r.std() / hold.std()
    print(f"{r.index[0].date()} to {r.index[-1].date()}, {px.shape[1]} coins, 10 bps per trade")
    print(table({"trend": summary(r), "equal weight": summary(hold),
                 "equal weight, same vol": summary(scaled)}))
    print("trend Sharpe 95% interval", [round(x, 2) for x in sharpe_ci(r)])
    print("Sharpe gap to same-vol equal weight, 95% interval of difference portfolio",
          [round(x, 2) for x in sharpe_ci(r - scaled)])
    print(f"turnover per year {turn.mean() * 365:.1f}x")
    print("by year\n", pd.DataFrame({"trend": r, "equal weight": hold}).groupby(
        r.index.year).agg(sharpe).round(2).to_string())
    print("Sharpe by cost:", {c: round(sharpe(backtest(px, w, c)[0][WARMUP + 1:]), 2)
                              for c in (0, 10, 25, 50)})
    fig, ax = new("Trend following against equal weight at the same volatility", "", "Growth of $1")
    ax.plot((1 + r).cumprod(), color=COLORS[0], label="Trend, after costs")
    ax.plot((1 + scaled).cumprod(), color=COLORS[2], label="Equal weight, same volatility")
    ax.legend(frameon=False)
    save(fig, __file__)
