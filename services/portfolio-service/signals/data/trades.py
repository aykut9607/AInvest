r"""5-minute bars with the aggressor split (buy vs sell volume), for a correct CVD (Aykut, 27 Nov 2026).

  .\venv\Scripts\python.exe -m signals.data.trades bybit XAUTUSDT 2025-04-03
  .\venv\Scripts\python.exe -m signals.data.trades bybit BTCUSD 2023-11-27
  .\venv\Scripts\python.exe -m signals.data.trades binance XAUUSDT 2025-12-11

Sources, both public and keyless; only perpetuals, where the volume is:
  - bybit: public.bybit.com/trading/<SYMBOL>/ = every derivatives trade of a day with its aggressor side. The trades are summed into 5m bars
    in memory, 500k trades at a time, 2 days at a time; the raw file is never written to disk. Linear perps (XAUTUSDT): size in the coin, notional in USDT. Inverse perps (BTCUSD): size in
    USD contracts (1 contract = 1 USD), notional in BTC.
  - binance: data.binance.vision USD-M futures 5m klines; their taker-buy volume is the aggressor buy volume of the bar's trades.
  - okx: static.okx.com daily trade archive (every swap trade with the taker side; size in contracts x ctVal).
      .\venv\Scripts\python.exe -m signals.data.trades okx XAU-USDT-SWAP 2025-04-09
One CSV per day under data/raw/<source>_perp/<SYMBOL>/5m/ (a broken run continues where it stopped), and all days in one 5m.csv.
Columns: open_time (UTC), open, high, low, close, volume, buy_volume, sell_volume, quote_volume, buy_quote_volume, trades.
CVD = cumulative (buy_volume - sell_volume); higher frames are sums of the 5m bars.
"""

from __future__ import annotations

import gzip
import http.client
import io
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from signals.data.download import RAW_DIR, USER_AGENT

BAR = 300                       # seconds: 5 minutes
CHUNK = 500_000                 # trades read at a time (~30 MB); a whole BTCUSD day at once took ~400 MB per thread
WORKERS = 2                     # days at a time; 4 filled the RAM of a 16 GB laptop next to the usual apps (28 Nov 2026)
COLUMNS = ["open_time", "open", "high", "low", "close", "volume", "buy_volume", "sell_volume", "quote_volume", "buy_quote_volume", "trades"]


def fetch(url: str, tries: int = 4) -> bytes | None:
    """The file, or None when the archive has no file for that day (404)."""
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (k + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"could not download {url}")


def chunk_bars(t: pd.DataFrame, inverse: bool, part: int) -> pd.DataFrame:
    """The 5m bars of one slice of a day's trades, with the time of each bar's first and last trade so the slices can be joined."""
    base = t["foreignNotional"] if inverse else t["size"]          # in the coin
    quote = t["size"] if inverse else t["foreignNotional"]         # in USD / USDT
    buy = t["side"].eq("Buy")
    t = t.assign(bucket=(t["timestamp"] // BAR * BAR).astype("int64"), base=base, quote=quote, buy_base=base.where(buy, 0.0), buy_quote=quote.where(buy, 0.0))
    t = t.sort_values("timestamp", kind="stable")
    g = t.groupby("bucket")
    return pd.DataFrame({"first_at": g["timestamp"].first(), "last_at": g["timestamp"].last(),
                         "open": g["price"].first(), "high": g["price"].max(), "low": g["price"].min(), "close": g["price"].last(),
                         "volume": g["base"].sum(), "buy_volume": g["buy_base"].sum(), "quote_volume": g["quote"].sum(),
                         "buy_quote_volume": g["buy_quote"].sum(), "trades": g.size(), "part": part})


def join_chunks(parts: list[pd.DataFrame]) -> pd.DataFrame:
    """One row per bar from the slices: open = the earliest trade (on a tie the earlier slice, as one stable sort of the whole file would),
    close = the latest trade (on a tie the later slice); highs, lows and sums over the slices."""
    c = pd.concat(parts).rename_axis("bucket").reset_index()
    opens = c.sort_values(["first_at", "part"], kind="stable").groupby("bucket")["open"].first()
    closes = c.sort_values(["last_at", "part"], kind="stable").groupby("bucket")["close"].last()
    g = c.groupby("bucket")
    out = pd.DataFrame({"open": opens, "high": g["high"].max(), "low": g["low"].min(), "close": closes,
                        "volume": g["volume"].sum(), "buy_volume": g["buy_volume"].sum(), "quote_volume": g["quote_volume"].sum(),
                        "buy_quote_volume": g["buy_quote_volume"].sum(), "trades": g["trades"].sum()})
    out["sell_volume"] = out["volume"] - out["buy_volume"]
    out.index = pd.to_datetime(out.index, unit="s", utc=True)
    return out.rename_axis("open_time").reset_index()[COLUMNS]


def bybit_trades_to_bars(stream, inverse: bool, chunksize: int = CHUNK) -> pd.DataFrame:
    """The day's trades read in slices of `chunksize` rows, so a day of BTCUSD (millions of trades) never sits in memory at once."""
    reader = pd.read_csv(stream, usecols=["timestamp", "side", "size", "price", "foreignNotional"], chunksize=chunksize)
    return join_chunks([chunk_bars(t, inverse, k) for k, t in enumerate(reader)])


def bybit_day(symbol: str, day: date, tries: int = 4) -> pd.DataFrame | None:
    """Read straight from the connection: a BTCUSD day is ~340 MB compressed (~14 M trades), so neither the download nor the
    decompressed text is ever held whole. A broken connection restarts the day."""
    url = f"https://public.bybit.com/trading/{symbol}/{symbol}{day:%Y-%m-%d}.csv.gz"
    inverse = symbol.endswith("USD")          # BTCUSD: size = USD contracts, foreignNotional = BTC
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=120) as r, \
                    gzip.GzipFile(fileobj=r) as stream:
                return bybit_trades_to_bars(stream, inverse)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (k + 1))
        except (urllib.error.URLError, http.client.HTTPException, OSError, EOFError):          # IncompleteRead: cut off mid-file
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"could not download {url}")


def binance_day(symbol: str, day: date) -> pd.DataFrame | None:
    raw = fetch(f"https://data.binance.vision/data/futures/um/daily/klines/{symbol}/5m/{symbol}-5m-{day:%Y-%m-%d}.zip")
    if raw is None:
        return None
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        text = z.read(z.namelist()[0]).decode()
    k = pd.read_csv(io.StringIO(text), header=None if not text.startswith("open_time") else 0)
    k = k.iloc[:, :11]
    k.columns = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades", "buy_volume", "buy_quote_volume"]
    k["open_time"] = pd.to_datetime(k["open_time"], unit="ms", utc=True)
    k["sell_volume"] = k["volume"] - k["buy_volume"]
    return k[COLUMNS]


# OKX: one instrument can have had several names; the gold swap was XAUT-USDT-SWAP until 15 Jan 2026 08:05 UTC and XAU-USDT-SWAP
# after (same listing 9 Apr 2025, trade ids continue, no trade in both files). On the rename day both files exist and are joined.
OKX_NAMES = {"XAU-USDT-SWAP": ("XAUT-USDT-SWAP", "XAU-USDT-SWAP")}
OKX_CONTRACT = {"XAU-USDT-SWAP": 0.001}          # coin per contract (ctVal of the public instruments API, 0.001 XAU)


def okx_trades_to_bars(trades: pd.DataFrame, contract: float) -> pd.DataFrame:
    """OKX trades (side = the taker's direction, size in contracts, created_time in ms) as 5m bars."""
    t = trades.sort_values(["created_time", "trade_id"], kind="stable")
    base = t["size"] * contract
    t = pd.DataFrame({"timestamp": t["created_time"] / 1000, "side": t["side"].map({"buy": "Buy", "sell": "Sell"}), "price": t["price"],
                      "size": base, "foreignNotional": base * t["price"]})
    if t["side"].isna().any():
        raise ValueError("unknown OKX side")
    return join_chunks([chunk_bars(t, False, 0)])


def okx_day(symbol: str, day: date) -> pd.DataFrame | None:
    """OKX trade archive (static.okx.com), one zip per day of UTC+8; the 5m bars come from the trade times, so that day edge (16:00 UTC)
    never cuts a bar."""
    parts = []
    for name in OKX_NAMES.get(symbol, (symbol,)):
        raw = fetch(f"https://static.okx.com/cdn/okex/traderecords/trades/daily/{day:%Y%m%d}/{name}-trades-{day:%Y-%m-%d}.zip")
        if raw is not None:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                parts.append(pd.read_csv(z.open(z.namelist()[0]), usecols=["trade_id", "side", "price", "size", "created_time"]))
    if not parts:
        return None
    trades = pd.concat(parts).drop_duplicates("trade_id")
    return okx_trades_to_bars(trades, OKX_CONTRACT[symbol])


SOURCES = {"bybit": bybit_day, "binance": binance_day, "okx": okx_day}


def run(source: str, symbol: str, start: date, end: date | None = None) -> Path:
    end = end or (datetime.now(timezone.utc).date() - timedelta(days=1))
    folder = RAW_DIR / f"{source}_perp" / symbol / "5m"
    folder.mkdir(parents=True, exist_ok=True)
    days = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    todo = [d for d in days if not (folder / f"{d:%Y-%m-%d}.csv").exists()]
    print(f"{source} {symbol}: {len(days)} gün, {len(days) - len(todo)} hazır, {len(todo)} indirilecek", flush=True)

    def one(d: date) -> str:
        df = SOURCES[source](symbol, d)
        if df is None:
            return f"{d} yok"
        df.to_csv(folder / f"{d:%Y-%m-%d}.csv", index=False)
        return f"{d} {len(df)} mum"

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for n, line in enumerate(pool.map(one, todo), 1):
            if n % 25 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)} {line}", flush=True)
    parts = [pd.read_csv(p) for p in sorted(folder.glob("*.csv"))]
    allbars = pd.concat(parts).drop_duplicates("open_time").sort_values("open_time")
    target = folder.parent / "5m.csv"
    allbars.to_csv(target, index=False)
    print(f"{target}: {len(allbars)} mum, {allbars['open_time'].iloc[0]} .. {allbars['open_time'].iloc[-1]}", flush=True)
    return target


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    src, sym, first = sys.argv[1], sys.argv[2], date.fromisoformat(sys.argv[3])
    run(src, sym, first, date.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else None)
