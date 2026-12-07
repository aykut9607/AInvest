r"""Monthly and weekly naked POCs of Aug 2023 - Feb 2024 between 26k and 44k (Aykut, 5 Dec 2026): where do they sit close together?

Volume profile of each calendar month / Monday-start week (UTC) from Binance BTCUSDT spot 15m candles; each candle's volume
spread evenly over its high-low range in 25 $ bins; POC = the bin with the most volume (its middle). Naked = no candle after the
period's end has traded through the POC up to the end of the data. A pair = a monthly and a weekly POC within 1 % of each other.

  .\venv\Scripts\python.exe -m signals.sources.npoc_2023      -> signals/reports/npoc-2023.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.sources.m4_visuals import spot_frame

OUT = Path(__file__).resolve().parents[1] / "reports" / "npoc-2023.md"
BIN = 25.0
LO, HI = 26_000, 44_000


def poc(win: pd.DataFrame) -> float:
    lo, hi, vol = win.low.to_numpy(), win.high.to_numpy(), win.volume.to_numpy()
    b0 = np.floor(lo.min() / BIN)
    prof = np.zeros(int(np.floor(hi.max() / BIN) - b0) + 1)
    for l, h, v in zip(lo, hi, vol):
        i, j = int(np.floor(l / BIN) - b0), int(np.floor(h / BIN) - b0)
        prof[i:j + 1] += v / (j - i + 1)
    return (b0 + prof.argmax() + 0.5) * BIN


def pocs(F: pd.DataFrame, kind: str) -> pd.DataFrame:
    key = F.index.tz_localize(None).to_period("M") if kind == "M" else F.index.tz_localize(None).to_period("W-SUN")
    rows = []
    for k, win in F.groupby(key):
        start, end = win.index[0], win.index[-1] + pd.Timedelta(minutes=15)
        if not (pd.Timestamp("2023-08-01", tz="UTC") <= start < pd.Timestamp("2024-03-01", tz="UTC")):
            continue
        x = poc(win)
        later = F[F.index >= end]
        hit = later[(later.low <= x) & (later.high >= x)]
        rows.append({"kind": "aylık" if kind == "M" else "haftalık", "period": str(k.start_time.date()), "poc": x,
                     "naked": hit.empty, "touched": None if hit.empty else str(hit.index[0].date())})
    return pd.DataFrame(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    F = spot_frame("15m")
    F = F[F.index >= "2023-07-01"]
    M, W = pocs(F, "M"), pocs(F, "W")
    lines = ["# Ağustos 2023 – Şubat 2024: aylık ve haftalık nPOC (26k–44k)", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Veri sonu: {F.index[-1].date()} (o tarihe kadar dokunulmamış = naked).", "",
             "## Aylık POC'lar", "", "| ay | POC | durum |", "|---|---|---|"]
    lines += [f"| {r.period[:7]} | {r.poc:,.0f} | {'**naked**' if r.naked else 'dokunuldu ' + r.touched} |" for r in M.itertuples()]
    lines += ["", "## Haftalık POC'lar (26k–44k)", "", "| hafta (Pzt) | POC | durum |", "|---|---|---|"]
    lines += [f"| {r.period} | {r.poc:,.0f} | {'**naked**' if r.naked else 'dokunuldu ' + r.touched} |"
              for r in W.itertuples() if LO <= r.poc <= HI]
    nm, nw = M[M.naked & M.poc.between(LO, HI)], W[W.naked & W.poc.between(LO, HI)]
    pairs = [(m, w, abs(w.poc / m.poc - 1)) for m in nm.itertuples() for w in nw.itertuples() if abs(w.poc / m.poc - 1) <= 0.01]
    lines += ["", "## Kesişim: naked aylık + naked haftalık, aradaki fark ≤ %1", ""]
    if pairs:
        lines += ["| aylık (ay · POC) | haftalık (hafta · POC) | fark |", "|---|---|---|"]
        lines += [f"| {m.period[:7]} · {m.poc:,.0f} | {w.period} · {w.poc:,.0f} | %{100 * d:.2f} |" for m, w, d in sorted(pairs, key=lambda x: x[2])]
    else:
        lines.append("Yok.")
    nm = M[M.naked & M.poc.between(LO * 0.98, HI)]          # September's monthly POC sits just under 26k
    near = sorted(((m, w, abs(w.poc / m.poc - 1)) for m in nm.itertuples() for w in nw.itertuples()), key=lambda x: x[2])[:5]
    lines += ["", "## En yakın 5 çift (sınırsız; Eylül'ün aylık POC'u 26k'nın hemen altında olduğu için dahil)", "",
              "| aylık (ay · POC) | haftalık (hafta · POC) | fark |", "|---|---|---|"]
    lines += [f"| {m.period[:7]} · {m.poc:,.0f} | {w.period} · {w.poc:,.0f} | %{100 * d:.2f} |" for m, w, d in near]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
