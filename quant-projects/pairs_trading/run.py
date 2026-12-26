from common.data import load_prices
from common.plot import COLORS, new, save
from common.stats import sharpe_ci, summary, table
from pairs_trading.model import walk_forward

if __name__ == "__main__":
    px = load_prices()
    net, log = walk_forward(px)
    free, _ = walk_forward(px, cost_bps=0)
    print(f"{net.index[0].date()} to {net.index[-1].date()}, 21 candidate pairs per 90-day block")
    print(table({"after 10 bps costs": summary(net), "before costs": summary(free)}))
    print("Sharpe 95% interval", [round(x, 2) for x in sharpe_ci(net)])
    print(f"pairs selected per block {log.pairs.mean():.1f}, position changes {log.trades.sum()}")
    fig, ax = new("Walk-forward pairs trading, out of sample", "", "Growth of $1")
    ax.plot((1 + net).cumprod(), color=COLORS[0], label="After costs")
    ax.plot((1 + free).cumprod(), color=COLORS[2], label="Before costs")
    ax.axhline(1, color="black", lw=0.7)
    ax.legend(frameon=False)
    save(fig, __file__)
