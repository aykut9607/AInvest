r"""News study (Aykut, 6 Dec 2026): daily prices and fear gauges for the news window, downloaded once into data/news/.

  BTC   Binance BTCUSDT perp 1d klines (public fapi), UTC days
  SPX   S&P 500 index ^GSPC daily (Yahoo chart API), New York sessions
  VIX   ^VIX daily close (Yahoo) - fear gauge for SPX
  FNG   Crypto Fear & Greed index (alternative.me, 0 = extreme fear, 100 = extreme greed) - fear gauge for BTC

  .\venv\Scripts\python.exe -m signals.news.fetch          (news window)
  .\venv\Scripts\python.exe -m signals.news.fetch long     (S&P 500 + VIX since 1990, fear study)
"""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "data" / "news"
START = datetime(2023, 1, 1, tzinfo=timezone.utc)  # 3 years of news (Dec 2023 on) plus room for the first weekly swing


def _get(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def btc() -> list[dict]:
    rows, start = [], int(START.timestamp() * 1000)
    while True:
        k = _get(f"https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=1d&startTime={start}&limit=1500")
        if not k:
            break
        rows += [{"date": datetime.fromtimestamp(x[0] / 1000, timezone.utc).date().isoformat(), "open": float(x[1]),
                  "high": float(x[2]), "low": float(x[3]), "close": float(x[4])} for x in k]
        if len(k) < 1500:
            break
        start = k[-1][0] + 1
    return rows


def yahoo(symbol: str, start: datetime = START) -> list[dict]:
    p1, p2 = int(start.timestamp()), int(datetime.now(timezone.utc).timestamp())
    j = _get(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1={p1}&period2={p2}&interval=1d")
    r = j["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    tz = r["meta"].get("gmtoffset", 0)
    out = []
    for i, t in enumerate(r["timestamp"]):
        if None in (q["open"][i], q["high"][i], q["low"][i], q["close"][i]):
            continue
        day = datetime.fromtimestamp(t + tz, timezone.utc).date().isoformat()
        out.append({"date": day, "open": q["open"][i], "high": q["high"][i], "low": q["low"][i], "close": q["close"][i]})
    return out


def fng() -> list[dict]:
    j = _get("https://api.alternative.me/fng/?limit=0&format=json")
    rows = [{"date": datetime.fromtimestamp(int(x["timestamp"]), timezone.utc).date().isoformat(), "value": int(x["value"]),
             "label": x["value_classification"]} for x in j["data"]]
    return sorted(rows, key=lambda r: r["date"])


def long_history() -> None:
    """Fear study (signals/news/fear_study.py): S&P 500 and VIX since 1990 into data/news/long/ (BTC comes from the
    local Binance archive, FNG.json already holds the whole index)."""
    out = OUT / "long"
    out.mkdir(parents=True, exist_ok=True)
    start = datetime(1990, 1, 1, tzinfo=timezone.utc)
    for name, sym in (("SPX", "%5EGSPC"), ("VIX", "%5EVIX")):
        rows = yahoo(sym, start)
        (out / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")
        print(name, len(rows), rows[0]["date"], "->", rows[-1]["date"])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = {"BTC": btc(), "SPX": yahoo("%5EGSPC"), "VIX": yahoo("%5EVIX"), "FNG": fng()}
    for name, rows in data.items():
        (OUT / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")
        print(name, len(rows), rows[0]["date"], "->", rows[-1]["date"])


if __name__ == "__main__":
    import sys

    long_history() if sys.argv[1:] == ["long"] else main()
