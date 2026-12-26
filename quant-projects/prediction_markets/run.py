from datetime import datetime, timezone

import numpy as np
import pandas as pd

from common.data import get_json
from common.plot import COLORS, new, save
from prediction_markets.model import book_edge, devig, simulate_kelly

API = ("https://gamma-api.polymarket.com/events?closed=false&active=true&order=volume24hr"
       "&ascending=false&limit=100&offset={}")


def scan(pages=5):
    """Live multi-outcome events that Polymarket marks as mutually exclusive (negRisk)."""
    rows = {}
    for page in range(pages):
        for e in get_json(API.format(page * 100)):
            ms = [m for m in e.get("markets", []) if m.get("active") and not m.get("closed")
                  and m.get("acceptingOrders")]
            if not e.get("negRisk") or len(ms) < 3:
                continue
            # A missing ask means nobody is selling, so the full set cannot be bought.
            edge = book_edge([float(m.get("bestBid") or 0) for m in ms],
                             [float(m.get("bestAsk") or 1) for m in ms])
            rows[e["id"]] = {"event": e["title"][:55], "outcomes": len(ms), **edge}
    return pd.DataFrame(rows.values())


if __name__ == "__main__":
    odds = [1.25, 6.0, 13.0]
    print("Fair probabilities for decimal odds", odds)
    for m in ("proportional", "power", "shin"):
        print(f"  {m:13}", np.round(devig(odds, m), 4))
    print("Kelly, true win chance 55% at even odds, 500 bets")
    res = {}
    for f in (0.25, 0.5, 1.0, 2.0):
        res[f] = simulate_kelly(0.55, 2.0, f)
        over = simulate_kelly(0.52, 2.0, f, believed=0.55)
        print(f"  {f:4}x  median {np.median(res[f]):8.2f}  chance of losing half "
              f"{(res[f] < 0.5).mean():.1%}  median if the true chance is 52% {np.median(over):.2f}")
    s = scan()
    print(f"Polymarket scan {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC, {len(s)} events")
    print(f"  bids sum above 1: {(s.sell_all > 0).sum()}   asks sum below 1: {(s.buy_all > 0).sum()}")
    print(s.nlargest(5, "sell_all").to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    fig, ax = new("Bankroll after 500 bets by Kelly fraction", "Final bankroll (log scale)",
                  "Share of paths below")
    for f, c in zip((0.25, 1.0, 2.0), (COLORS[0], COLORS[1], COLORS[2])):
        ax.plot(np.sort(res[f]), np.linspace(0, 1, len(res[f])), color=c, label=f"{f}x Kelly")
    ax.set_xscale("log")
    ax.legend(frameon=False)
    save(fig, __file__)
