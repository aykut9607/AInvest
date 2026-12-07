r"""Binance USD-M BTCUSDT perp 5m klines before the research data (2020-01 .. 2023-11), for a clean out-of-sample test of the algorithm
(Aykut, 6 Dec 2026: "önce eski veriyi indir"). Monthly archives of data.binance.vision, each checked against Binance's own SHA-256
(.CHECKSUM). Same columns as `signals.data.trades` (taker-buy volume = aggressor buy volume of the bar's trades). Written to a SEPARATE
folder so the research data (`binance_perp/BTCUSDT/5m.csv`) does not change:

  data/raw/binance_perp/BTCUSDT_old/zips/      the archives (kept for re-checking)
  data/raw/binance_perp/BTCUSDT_old/5m.csv     the bars

  .\venv\Scripts\python.exe -m signals.data.old_perp
"""

from __future__ import annotations

import hashlib
import io
import sys
import zipfile

import pandas as pd

from signals.data.trades import COLUMNS, RAW_DIR, fetch

BASE = "https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/5m"
FOLDER = RAW_DIR / "binance_perp" / "BTCUSDT_old"
MONTHS = [f"{m:%Y-%m}" for m in pd.date_range("2020-01-01", "2023-11-01", freq="MS")]
KLINE = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades", "buy_volume", "buy_quote_volume"]


def one(month: str) -> pd.DataFrame:
    name = f"BTCUSDT-5m-{month}.zip"
    path = FOLDER / "zips" / name
    if not path.exists():
        raw = fetch(f"{BASE}/{name}")
        want = fetch(f"{BASE}/{name}.CHECKSUM")
        if raw is None or want is None:
            raise RuntimeError(f"{name}: indirilemedi")
        if hashlib.sha256(raw).hexdigest() != want.decode().split()[0]:
            raise RuntimeError(f"{name}: SHA-256 tutmuyor")
        path.write_bytes(raw)
    with zipfile.ZipFile(path) as z:
        text = z.read(z.namelist()[0]).decode()
    k = pd.read_csv(io.StringIO(text), header=0 if text.startswith("open_time") else None).iloc[:, :11]
    k.columns = KLINE
    k["open_time"] = pd.to_datetime(k["open_time"].astype("int64"), unit="ms", utc=True)
    k["sell_volume"] = k["volume"] - k["buy_volume"]
    return k[COLUMNS]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    (FOLDER / "zips").mkdir(parents=True, exist_ok=True)
    parts = []
    for m in MONTHS:
        parts.append(one(m))
        print(m, len(parts[-1]), flush=True)
    bars = pd.concat(parts).drop_duplicates("open_time").sort_values("open_time")
    bars.to_csv(FOLDER / "5m.csv", index=False)
    gaps = bars.open_time.diff().dt.total_seconds().div(300).sub(1).clip(lower=0).sum()
    print(f"{FOLDER / '5m.csv'}: {len(bars)} mum, {bars.open_time.iloc[0]} .. {bars.open_time.iloc[-1]}, eksik 5m: {int(gaps)}")


if __name__ == "__main__":
    main()
