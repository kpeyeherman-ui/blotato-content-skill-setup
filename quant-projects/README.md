# Quant projects

Six small projects in Python: pricing, backtesting, risk, market making and prediction markets. Each has a `model.py` with the maths and a `run.py` that reproduces the numbers and chart below. Crypto tests use daily Coinbase closes for BTC, ETH, LTC, LINK, ADA, SOL and DOGE, July 2021 to November 2026.

| Project | What it does | Main result |
|---|---|---|
| [Options pricing](options_pricing) | Black-Scholes, Greeks, implied volatility, American binomial tree, Monte Carlo | A control variate cuts Monte Carlo error by 73% |
| [Trend following](trend_following) | Long-or-flat, volatility-targeted, after costs | Sharpe 0.48 against 0.09 for equal weight; not statistically conclusive |
| [Pairs trading](pairs_trading) | Walk-forward cointegration pairs | **Loses money**: Sharpe -0.32 after costs |
| [VaR backtest](var_backtest) | Three 99% risk models with coverage tests | The normal model is breached 1.9 times as often as it should be |
| [Market making](market_making) | Avellaneda-Stoikov quoting simulation | Managing inventory halves profit risk for 5% less profit |
| [Prediction markets](prediction_markets) | Removing bookmaker margin, Kelly sizing, live Polymarket scan | Full Kelly on a slightly wrong estimate loses money |

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q
python -m trend_following.run
```

Swap in any project folder name. Prices download on first use and are cached in `data/`.

## Results

### Trend following

Each coin is held in proportion to how many of its 20, 60 and 120-day returns are positive, scaled to a volatility target. Weights set at one close earn the next day's return. Trades cost 10 bps.

![Trend following](trend_following/chart.png)

| Oct 2021 to Nov 2026 | Yearly return | Volatility | Sharpe | Worst drawdown |
|---|---|---|---|---|
| Trend | 4.5% | 10.2% | 0.48 | -15.0% |
| Equal weight | -15.8% | 67.7% | 0.09 | -81.8% |
| Equal weight at trend's volatility | 0.4% | 10.2% | 0.09 | -18.9% |

The 95% interval for the trend Sharpe is -0.54 to 1.46, so five years cannot separate this from luck. The gains came from 2023 and 2024, and at 50 bps per trade the Sharpe falls to 0.14.

### Pairs trading

Every 90 days, all 21 pairs are tested for cointegration on the past year. Those with p < 0.05 are traded for the next 90 days with the hedge ratio frozen.

![Pairs trading](pairs_trading/chart.png)

It loses 5.3% a year, and costs explain little of that. About 1.2 of 21 pairs pass each time, close to the 1.05 expected by chance if no pair were truly cointegrated. The test was probably picking noise.

### VaR backtest

![VaR](var_backtest/chart.png)

| 99% one-day VaR, 1,448 days | Breaches (14.5 expected) | Kupiec p-value | Average VaR |
|---|---|---|---|
| Historical | 14 | 0.90 | 9.4% |
| EWMA normal | 27 | 0.003 | 7.4% |
| Filtered historical | 16 | 0.69 | 9.2% |

The normal distribution misses crypto's fat tails and is rejected. None of the three shows significant clustering of breaches.

### Market making

![Market making](market_making/chart.png)

At risk aversion 0.1, inventory-adjusted quotes earn 65.0 with a standard deviation of 6.6. Symmetric quotes earn 68.2 with 13.5. This is a simulation: it has no fees, queue position or informed traders, all of which matter in real markets.

### Prediction markets

![Kelly](prediction_markets/chart.png)

With a true 55% chance at even odds, full Kelly has the best median after 500 bets but an 8.9% chance of ending below half the bankroll. If the true chance is 52%, sizing for 55% at full Kelly leaves a median of 0.60 of the bankroll, while quarter Kelly still grows to 1.41.

One scan of 251 Polymarket events (26 December 2026) found 4 where the bids summed above 1, by at most 1 cent per dollar, before fees and order size. In 7 the asks summed below 1, by as much as 9 cents, but that is only riskless if one of the listed outcomes must happen, which this scan does not check.

### Options pricing

![Options](options_pricing/chart.png)

An at-the-money one-year put (5% rate, 20% volatility) is worth 5.57 as European and 6.09 as American.

## Limits

- The coins were chosen knowing they survived to 2026, which flatters any long strategy.
- Parameters are conventional values set once, not tuned. No short borrowing or funding cost is charged in the pairs test, so its true result would be worse.
- Fills are assumed at the daily close.

For learning and research, not investment advice.
