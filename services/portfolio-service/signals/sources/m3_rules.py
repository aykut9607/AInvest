r"""M3 backtests (signals/rules/another_source/M3.md).

1. M3-11 value area ("hacim bandı", 22.08.2024): "if price gets into the volume band it carries on, if it cannot it falls; if it tries
   again and still cannot, it falls harder". The previous UTC day's value area (70 % of the volume around the POC, from 5m bars, 200 price
   bins). From below: a 15m close back inside (above VAL) = "got in" -> does it reach VAH before closing back below VAL - 0.3 %? A touch of
   VAL from below whose 15m close stays under it = "could not" -> -1 % before +1 %? Second failed try ("tekrar dener") separately. From
   above mirrored (VAH).
2. M3-04 oversold, no short ("bu kadar oversold markette scalp short bile almak boşuna", 21.11.2026): short reactions at period levels
   (m1_levels touches, resistance side) and our v1 / H short signals, when the daily RSI(14) is under 30 (and under 35) vs not.

  .\venv\Scripts\python.exe -m signals.sources.m3_rules     -> signals/reports/m3.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.sources.m1_levels import outcome, period_levels, touches

REPORT = Path(__file__).resolve().parents[1] / "reports" / "m3.md"


def value_areas(bars5: pd.DataFrame) -> pd.DataFrame:
    out = {}
    for day, g in bars5.groupby(bars5.index.floor("1D")):
        lo, hi = g.low.min(), g.high.max()
        if hi <= lo or len(g) < 200:
            continue
        edges = np.linspace(lo, hi, 201)
        mid = ((g.high + g.low) / 2).to_numpy()
        vol, _ = np.histogram(mid, bins=edges, weights=g.volume.to_numpy())
        poc = int(vol.argmax())
        a = b = poc
        total, need = vol[poc], 0.7 * vol.sum()
        while total < need and (a > 0 or b < len(vol) - 1):
            up = vol[b + 1] if b < len(vol) - 1 else -1
            dn = vol[a - 1] if a > 0 else -1
            if up >= dn:
                b += 1
                total += up
            else:
                a -= 1
                total += dn
        out[day + pd.Timedelta("1D")] = {"VAL": edges[a], "VAH": edges[b + 1], "POC": (edges[poc] + edges[poc + 1]) / 2}
    return pd.DataFrame(out).T


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    end = D.index[-1]
    VA = value_areas(bars5)
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    day = D.index.floor("1D")
    got_in, failed = [], []
    for d0, va in VA.iterrows():
        if d0 not in day:
            continue
        a = D.index.searchsorted(d0)
        b = D.index.searchsorted(d0 + pd.Timedelta("1D"))
        for side, edge, other, poc in ((1, va.VAL, va.VAH, va.POC), (-1, va.VAH, va.VAL, va.POC)):   # 1: from below VAL, -1: from above VAH
            tries = 0
            k = a + 1
            while k < b:
                outside_before = (c[k - 1] < edge) if side == 1 else (c[k - 1] > edge)
                touch = (h[k] >= edge) if side == 1 else (l[k] <= edge)
                if not (outside_before and touch):
                    k += 1
                    continue
                inside = (c[k] > edge) if side == 1 else (c[k] < edge)
                tries += 1
                if inside:
                    res = resp = np.nan
                    for q in range(k + 1, min(k + 1 + 96, len(c))):
                        if np.isnan(resp) and ((h[q] >= poc) if side == 1 else (l[q] <= poc)):
                            resp = 1.0
                        if (c[q] - edge * (1 - side * 0.003)) * side < 0:
                            res = 0.0
                            resp = 0.0 if np.isnan(resp) else resp
                            break
                        if (h[q] >= other) if side == 1 else (l[q] <= other):
                            res = 1.0
                            break
                    got_in.append({"time": D.index[k], "side": side, "w": res, "wp": resp})
                    break
                failed.append({"entry": k, "side": -side, "try": tries, "time": D.index[k]})
                k += 1
    G = pd.DataFrame(got_in)
    Fd = pd.DataFrame(failed)
    Fd["w"] = outcome(D, Fd, 1.0)
    lines = ["# M3: backtestler", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    last_g = G.time >= end - pd.Timedelta(days=365)
    last_f = Fd.time >= end - pd.Timedelta(days=365)
    lines += ["## 1. Hacim bandı (M3-11)", "", "| olay | adet | oran | son 1 yıl |", "|---|---|---|---|",
              f"| banda girdi (VAL üstü / VAH altı 15m kapanış) → karşı kenara ulaştı | {G.w.notna().sum()} | %{100 * G.w.mean():.1f} | %{100 * G[last_g].w.mean():.1f} |",
              f"| banda girdi → POC'a ulaştı (bant dışına %0,3 dönmeden) | {G.wp.notna().sum()} | %{100 * G.wp.mean():.1f} | %{100 * G[last_g].wp.mean():.1f} |"]
    for t, name in ((1, "giremedi, 1. deneme → bandın tersine −/+%1 önce"), (2, "giremedi, 2. deneme ('tekrar dener, yine giremezse')"),
                    (3, "giremedi, 3.+ deneme")):
        m = (Fd["try"] == t) if t < 3 else (Fd["try"] >= 3)
        X = Fd[m]
        lines.append(f"| {name} | {X.w.notna().sum()} | %{100 * X.w.mean():.1f} | %{100 * X[last_f & m].w.mean():.1f} |")
    lines.append("| kontrol: rastgele giriş (M2 testi) | | %~50 | |")
    T = touches(D, period_levels(D))
    T = T[T.entry.notna() & (T.side == -1)].reset_index(drop=True)
    T["entry"] = T["entry"].astype(int)
    T["time"] = D.index[T.entry]
    T["w"] = outcome(D, T, 1.0)
    d1 = frame(bars5, "1d")
    rsi = d1["rsi"].shift(1)                                     # yesterday's close: known at today's start
    r = rsi.reindex(T.time.dt.floor("1D")).to_numpy()
    lines += ["", "## 2. Aşırı satımda short yok (M3-04)", "", "Seviyelerde short tepkileri (+%1 aşağı, −%1'den önce).", "",
              "| günlük RSI (dünkü kapanış) | adet | short başarısı | son 1 yıl |", "|---|---|---|---|"]
    last_t = (T.time >= end - pd.Timedelta(days=365)).to_numpy()
    for name, m in (("< 30 (aşırı satım)", r < 30), ("< 35", r < 35), ("35–65", (r >= 35) & (r <= 65)), ("> 65", r > 65), ("hepsi", r == r)):
        X = T[m]
        lines.append(f"| {name} | {X.w.notna().sum()} | %{100 * X.w.mean():.1f} | %{100 * T[m & last_t].w.mean():.1f} |")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
