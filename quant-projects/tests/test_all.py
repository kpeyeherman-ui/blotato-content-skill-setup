import numpy as np
import pandas as pd
import pytest

from common.stats import max_drawdown, sharpe
from market_making.model import simulate
from options_pricing import model as opt
from pairs_trading.model import fit_pair, positions, trade_block, walk_forward
from prediction_markets.model import book_edge, devig, kelly
from trend_following.model import backtest, target_weights
from var_backtest.model import christoffersen, forecasts, kupiec

A = dict(S=100, K=100, T=1.0, r=0.05, sigma=0.2)


def fake_prices(n=700, k=3, seed=1):
    r = np.random.default_rng(seed).normal(0.0005, 0.03, (n, k))
    return pd.DataFrame(100 * np.exp(r.cumsum(0)), pd.date_range("2020-01-01", periods=n),
                        [f"c{i}" for i in range(k)])


# --- options: textbook values
def test_black_scholes_known_values():
    assert opt.price(**A) == pytest.approx(10.4506, abs=1e-4)
    assert opt.price(**A, kind="put") == pytest.approx(5.5735, abs=1e-4)


def test_put_call_parity_with_dividend():
    c, p = (opt.price(100, 90, 0.7, 0.03, 0.3, 0.02, k) for k in ("call", "put"))
    assert c - p == pytest.approx(100 * np.exp(-0.014) - 90 * np.exp(-0.021))


@pytest.mark.parametrize("kind", ["call", "put"])
def test_greeks_match_finite_differences(kind):
    a = dict(S=100., K=95., T=0.8, r=0.04, sigma=0.25, q=0.01)
    g = opt.greeks(**a, kind=kind)
    def diff(name, h):
        up, dn = dict(a, **{name: a[name] + h}), dict(a, **{name: a[name] - h})
        return (opt.price(**up, kind=kind) - opt.price(**dn, kind=kind)) / (2 * h)
    assert g["delta"] == pytest.approx(diff("S", 1e-3), abs=1e-6)
    assert g["vega"] == pytest.approx(diff("sigma", 1e-4), abs=1e-4)
    assert g["rho"] == pytest.approx(diff("r", 1e-4), abs=1e-4)
    assert g["theta"] == pytest.approx(-diff("T", 1e-4), abs=1e-4)
    up, dn = (opt.greeks(**dict(a, S=100 + h), kind=kind)["delta"] for h in (1e-3, -1e-3))
    assert g["gamma"] == pytest.approx((up - dn) / 2e-3, abs=1e-6)


def test_implied_vol_round_trip_and_bounds():
    assert opt.implied_vol(opt.price(**A), 100, 100, 1, 0.05) == pytest.approx(0.2, abs=1e-8)
    with pytest.raises(ValueError):
        opt.implied_vol(1.0, 100, 50, 1, 0.05)


def test_american_put_and_call():
    assert opt.binomial(**A) == pytest.approx(6.090, abs=2e-3)
    assert opt.binomial(**A, kind="call") == pytest.approx(10.4506, abs=3e-3)


def test_monte_carlo_within_error_and_control_helps():
    m, se = opt.monte_carlo(**A)
    assert abs(m - opt.price(**A)) < 4 * se
    assert se < opt.monte_carlo(**A, control=False)[1]


# --- backtests: no lookahead, exact accounting
def test_trend_weights_ignore_the_future():
    px = fake_prices()
    changed = px.copy()
    changed.iloc[400:] *= 3
    pd.testing.assert_frame_equal(target_weights(px)[:400], target_weights(changed)[:400])


def test_backtest_accounting():
    px = pd.DataFrame({"a": [100., 110., 121.]})
    w = pd.DataFrame({"a": [1., 1., 1.]})
    r, turn = backtest(px, w, cost_bps=100)
    assert r.tolist() == pytest.approx([-0.01, 0.10, 0.10])
    assert turn.tolist() == pytest.approx([1, 0, 0])


def test_pairs_positions():
    assert positions([0, 2.5, 1, 0.4, -2.5, 0]).tolist() == [0, -1, -1, 0, 1, 0]
    assert positions([2.5, 4.5, 3, 2.5, 0.1, 2.5]).tolist() == [-1, 0, 0, 0, 0, -1]


def test_pairs_profit_on_reverting_spread():
    rng = np.random.default_rng(0)
    x = 100 * np.exp(rng.normal(0, 0.02, 1000).cumsum())
    e = np.zeros(1000)
    for t in range(1, 1000):
        e[t] = 0.8 * e[t - 1] + rng.normal(0, 0.02)
    idx = pd.date_range("2020-01-01", periods=1000)
    y, x = pd.Series(x * np.exp(e), idx), pd.Series(x, idx)
    fit = fit_pair(y[:500], x[:500])
    assert fit[1] == pytest.approx(1, abs=0.05)
    assert sharpe(trade_block(y[499:], x[499:], fit)[0]) > 1


def test_walk_forward_ignores_the_future_and_covers_each_day_once():
    px = fake_prices(640, 3)
    changed = px.copy()
    changed.iloc[455:, 0] *= 2
    a, _ = walk_forward(px, pmax=0.9)
    b, _ = walk_forward(changed, pmax=0.9)
    pd.testing.assert_series_equal(a[:89], b[:89])
    assert a.index.equals(px.index[365:])


# --- risk
def test_var_forecasts_ignore_the_future():
    r = fake_prices(900, 1).iloc[:, 0].pct_change().dropna()
    changed = r.copy()
    changed.iloc[700:] *= 5
    day = r.index[700]
    pd.testing.assert_frame_equal(forecasts(r)[:day], forecasts(changed)[:day])


def test_coverage_tests():
    h = np.zeros(1000, int)
    h[::100] = 1
    assert kupiec(h, 0.01) == pytest.approx(1)
    assert kupiec(np.r_[np.ones(40), np.zeros(960)], 0.01) < 1e-6
    assert christoffersen(np.r_[np.zeros(500), np.ones(10), np.zeros(490)]) < 1e-6


def test_drawdown_counts_a_first_day_loss():
    assert max_drawdown(np.array([-0.5, 0.5])) == pytest.approx(-0.5)


# --- market making: Table 2 of the paper reports profit 62.94 (sd 5.89) and 67.21 (sd 13.43)
def test_avellaneda_stoikov_matches_paper():
    inv, _ = simulate(0.1, True, 20_000)
    sym, _ = simulate(0.1, False, 20_000)
    assert inv.mean() == pytest.approx(62.94, abs=3) and inv.std() == pytest.approx(5.89, abs=1)
    assert sym.mean() == pytest.approx(67.21, abs=3) and sym.std() == pytest.approx(13.43, abs=1.5)


# --- prediction markets
@pytest.mark.parametrize("method", ["proportional", "power", "shin"])
def test_devig(method):
    p = devig([1.25, 6, 13], method)
    assert p.sum() == pytest.approx(1) and (np.diff(p) < 0).all()
    assert devig([2, 2], method) == pytest.approx([0.5, 0.5])


def test_kelly_and_book_edge():
    assert kelly(0.55, 2.0) == pytest.approx(0.10)
    assert kelly(0.45, 2.0) == 0
    e = book_edge([0.5, 0.4, 0.2], [0.52, 0.43, 0.22])
    assert e["sell_all"] == pytest.approx(0.10) and e["buy_all"] == pytest.approx(-0.17)
