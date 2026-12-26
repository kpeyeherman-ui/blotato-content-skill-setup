from common.data import load_prices
from common.plot import COLORS, new, save
from var_backtest.model import evaluate

if __name__ == "__main__":
    r = load_prices().pct_change().dropna().mean(axis=1)
    f, res = evaluate(r)
    print(f"{f.index[0].date()} to {f.index[-1].date()}, {len(f)} days, 99% one-day VaR")
    print(res.to_string(float_format=lambda v: f"{v:.3f}"))
    x = r.reindex(f.index)
    hit = -x > f["filtered historical"]
    fig, ax = new("Daily returns and the filtered historical VaR limit", "", "Return")
    ax.plot(x, color=COLORS[2], lw=0.6, label="Portfolio return")
    ax.plot(-f["filtered historical"], color=COLORS[0], label="99% VaR limit")
    ax.scatter(x.index[hit], x[hit], color=COLORS[1], s=18, zorder=3, label="Breach")
    ax.legend(frameon=False)
    save(fig, __file__)
