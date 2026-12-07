r"""Is the 5-minute open interest file reliable? (Aykut, 30 Nov 2026: download from the best source, then check it.)

1. Gaps: 5-minute steps missing in BTCUSDT_oi_5m.csv (built from Binance's archive, every zip checked with its SHA-256).
2. A second source: Binance's live endpoint fapi/v1/futures/data/openInterestHist (5m, last ~30 days, public) against the file.

  .\venv\Scripts\python.exe -m signals.data.oi_check
"""

from __future__ import annotations

import json
import sys
import urllib.request

import pandas as pd

from signals.data.download import RAW_DIR


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    s = pd.read_csv(RAW_DIR / "binance" / "BTCUSDT_oi_5m.csv", parse_dates=["time"]).set_index("time")["open_interest_btc"]
    step = s.index.to_series().diff().dropna()
    gaps = step[step > pd.Timedelta("5min")]
    last3 = s[s.index >= s.index[-1] - pd.Timedelta(days=3 * 365)]
    expected = int((last3.index[-1] - last3.index[0]) / pd.Timedelta("5min")) + 1
    print(f"satır {len(s):,}  ·  son 3 yıl {len(last3):,} / beklenen {expected:,} (%{100 * len(last3) / expected:.2f} dolu)")
    print(f"boşluk: {len(gaps)} adet; en uzun 5: " + ", ".join(f"{t:%Y-%m-%d %H:%M} ({d})" for t, d in gaps.sort_values().tail(5).items()))
    url = "https://fapi.binance.com/futures/data/openInterestHist?symbol=BTCUSDT&period=5m&limit=500"
    live = json.load(urllib.request.urlopen(url, timeout=15))          # noqa: S310  (fixed https host)
    api = pd.Series({pd.Timestamp(int(x["timestamp"]), unit="ms", tz="UTC"): float(x["sumOpenInterest"]) for x in live})
    both = pd.concat([s.rename("arşiv"), api.rename("api")], axis=1, join="inner").dropna()
    diff = (both["arşiv"] / both["api"] - 1).abs() * 100
    print(f"canlı API ile ortak {len(both)} nokta ({both.index[0]:%d.%m %H:%M} – {both.index[-1]:%d.%m %H:%M}); "
          f"fark: ortalama %{diff.mean():.4f}, en çok %{diff.max():.4f}; birebir aynı: {int((diff < 1e-6).sum())}")


if __name__ == "__main__":
    main()
