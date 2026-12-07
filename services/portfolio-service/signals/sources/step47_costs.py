r"""Step 47 (Aykut, 7 Dec 2026: "2 ve 3 ayrı ayrı çalıştır"). Item 2: what the rehearsal leaves out. The research algorithm (F) with
  - funding: every Binance BTCUSDT funding (8 h) between the trade's signal candle and its exit, on the whole position (a long pays a positive
    rate, a short receives it). The position is held whole until the exit here, so partial take-profits make the real amount smaller
    (an upper bound of its size, cost or income);
  - slippage, in % of the price: a market entry at the signal close (v1, H, HL, M1 Pazartesi; M2 golden fills with limit orders, none) and
    a stop exit (r <= -0.9R) fill worse than the price. Normal: entry 0.02 %, stop 0.05 %; bad: entry 0.05 %, stop 0.15 %.
Every cost turns into R through the trade's own stop distance (riskPct): cost_R = cost % / riskPct. Fees are already in r (0.10-0.11 %).
Not measured here: limit orders that are touched but not filled (take-profits, M2 entries).

  .\venv\Scripts\python.exe -m signals.sources.step47_costs     -> signals/reports/adim47-maliyetler.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import algo, v1
from signals.sources.combine4 import algorithm_trades
from signals.sources.filters import HOUR_SETUPS
from signals.sources.prova_final import RISK, rehearse
from signals.sources.step28_new_rules import win
from signals.sources.step35_relative_weights import weighted

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim47-maliyetler.md"
SLIP = {"normal": (0.02, 0.05), "kötü": (0.05, 0.15)}     # (market entry, stop exit) in % of the price
MARKET_ENTRY = ("v1", "H", "HL", "M1 Pazartesi")


def funding_r(X: pd.DataFrame, funding: pd.Series) -> np.ndarray:
    """Funding of each trade in R (positive = a cost)."""
    ft = funding.index.as_unit("ns").asi8
    cum = np.concatenate([[0.0], np.cumsum(funding.to_numpy())])
    step = X.src.map(lambda s: pd.Timedelta("1h") if s in HOUR_SETUPS else pd.Timedelta("15min"))
    a = np.searchsorted(ft, pd.DatetimeIndex(X.time + step).as_unit("ns").asi8, side="right")     # settled after the entry ...
    b = np.searchsorted(ft, pd.DatetimeIndex(X.exitTime).as_unit("ns").asi8, side="right")       # ... and at or before the exit
    rate = cum[b] - cum[a]                                                                         # summed rate, a fraction
    return np.where(X.long.to_numpy(), 1.0, -1.0) * rate * 100 / X.riskPct.to_numpy()


def slip_r(X: pd.DataFrame, entry: float, stop: float) -> np.ndarray:
    market = X.src.isin(MARKET_ENTRY).to_numpy()
    stopped = (X.r <= -0.9).to_numpy()
    return (np.where(market, entry, 0.0) + np.where(stopped, stop, 0.0)) / X.riskPct.to_numpy()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, _ = algorithm_trades()
    assert X.riskPct.notna().all()
    end = X.time.max()
    fr, sn, sb = funding_r(X, v1.funding_series()), slip_r(X, *SLIP["normal"]), slip_r(X, *SLIP["kötü"])
    cases = {"prova (bugünkü hesap)": 0.0, "+ funding": fr, "+ kayma normal": sn, "+ kayma kötü": sb,
             "+ funding + kayma normal": fr + sn, "+ funding + kayma kötü": fr + sb}
    lines = ["# Adım 47: provada olmayan maliyetler (funding, kayma)", "",
             "Araştırma algoritması (F), 1.000 $, risk %1,52 × kurulum ağırlıkları. Komisyon zaten içinde (%0,10–0,11). Eklenenler: "
             "**funding** (sinyal mumu ile çıkış arasındaki her 8 saatlik Binance funding'i, bütün pozisyon üzerinden; long artıyı öder, "
             "short alır; kısmi kâr almalar pozisyonu küçülttüğü için gerçek tutar daha küçük) ve **kayma** (fiyatın %'si: kapanışta piyasa "
             "emriyle giriş v1 / H / HL / M1'de; M2 limit emirle girer; stopla çıkış r ≤ −0,9R). Normal: giriş %0,02, stop %0,05; kötü: giriş "
             "%0,05, stop %0,15. Maliyet işlemin kendi stop mesafesiyle R'ye çevrilir (maliyet % / stop %). Ölçülmeyen: dokunulup dolmayan "
             "limit emirler (kâr hedefleri, M2 girişleri).", "",
             "## Stop mesafesi (maliyetin R'ye çevrildiği ölçü, son 3 yıl, girişin %'si)", "",
             "| kurulum | işlem | medyan | en dar %10 |", "|---|---|---|---|"]
    s3 = X.time >= end - pd.Timedelta(days=3 * 365)
    for src, g in X[s3].groupby("src"):
        lines.append(f"| {src} | {len(g)} | %{g.riskPct.median():.2f} | %{g.riskPct.quantile(0.1):.2f} |")
    lines += ["", "## Sonuç", "", "| durum | dönem | kazanma | R | kasa %1,52 (düşüş) |", "|---|---|---|---|---|"]
    for name, c in cases.items():
        T0 = X.assign(r=X.r - c)
        for p, days in (("son 3 yıl", 3 * 365), ("son 1 yıl", 365)):
            T = T0[T0.time >= end - pd.Timedelta(days=days)].reset_index(drop=True)
            a = rehearse(weighted(T, algo.WEIGHT), RISK)
            lines.append(f"| {name} | {p} | %{win(T):.1f} | {(T.r * T['size']).sum():+.1f}R | {a['eq']:,.0f} $ (%{a['dd']:.1f}) |")
            print(lines[-1], flush=True)
    F3 = X[s3]
    lines += ["", f"Funding, son 3 yıl: işlem başına ortalama {fr[s3.to_numpy()].mean():+.3f}R (artı = maliyet); short "
              f"{fr[(s3 & ~X.long).to_numpy()].mean():+.3f}R, long {fr[(s3 & X.long).to_numpy()].mean():+.3f}R. "
              f"Stopla kapanan işlem: {int((F3.r <= -0.9).sum())} / {len(F3)}."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[-1])


if __name__ == "__main__":
    main()
