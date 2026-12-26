"""Daily closes from Coinbase's public candles endpoint, cached locally."""
import gzip
import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

CACHE = Path(__file__).resolve().parent.parent / "data"
URL = ("https://api.coinbase.com/api/v3/brokerage/market/products/{p}/candles"
       "?start={s}&end={e}&granularity=ONE_DAY")
DAY = 86_400
UNIVERSE = ["BTC-USD", "ETH-USD", "LTC-USD", "LINK-USD", "ADA-USD", "SOL-USD", "DOGE-USD"]
START, END = "2021-07-01", "2026-12-01"  # END is exclusive


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "quant-projects", "Accept-Encoding": "gzip"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                zipped = r.headers.get("Content-Encoding") == "gzip"
                return json.loads(gzip.decompress(body) if zipped else body)
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def closes(product, start=START, end=END):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{product}_{start}_{end}.csv"
    if not path.exists():
        lo = int(pd.Timestamp(start, tz="UTC").timestamp())
        stop = int(pd.Timestamp(end, tz="UTC").timestamp())
        rows = {}
        while lo < stop:
            hi = min(lo + 300 * DAY, stop)
            for c in get_json(URL.format(p=product, s=lo, e=hi))["candles"]:
                if int(c["start"]) < stop:
                    rows[int(c["start"])] = float(c["close"])
            lo = hi
        s = pd.Series(rows, name=product).sort_index()
        s.index = pd.to_datetime(s.index, unit="s")
        s.to_csv(path, index_label="date")
    return pd.read_csv(path, index_col="date", parse_dates=True)[product]


def load_prices(products=UNIVERSE, start=START, end=END):
    px = pd.concat([closes(p, start, end) for p in products], axis=1)
    px = px.reindex(pd.date_range(px.index[0], px.index[-1], freq="D"))
    return px.ffill(limit=3).dropna()
