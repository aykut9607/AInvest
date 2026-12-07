r"""The single table, analysed (Aykut, 30 Nov 2026): signals/divergence/table.py -> data/work/tablo.pkl.

Two periods: keşif (discovery) = 27.11.2023 - 27.11.2025, kontrol (check) = the last year. Rules are chosen on keşif only; kontrol is
only reported.
  1. Base: RSI + CVD alone; per side and frame: signals, share of real 1h / 4h tops, net R per trade (TRADE_SPEC v1, plan C).
  2. Each tag (rule and branch) on top of the base: R and the real-top share with / without it, in both periods.
     "tutarlı" = the R difference has the same sign in both periods, with at least 100 signals with it in keşif and 30 in kontrol.
  3. Gates (kapılar): starting from the base, add one at a time the condition (a tag required, or a tag excluded = veto) that raises the
     total net R of keşif the most while keeping at least MIN_TRADES trades; stop when nothing helps. Only tags whose R difference has
     the same sign in BOTH years of keşif may be used (a required tag: plus in both; a veto: minus in both), so kontrol stays untouched.
     Each step also shown on kontrol.
Break-even share of real 1h tops with plan C (kar-alma.md): about 10 % for N.U, 6 % for P.U.

  .\venv\Scripts\python.exe -m signals.divergence.table_analysis     -> signals/reports/tablo-analiz.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.table import OUT

SPLIT = pd.Timestamp("2024-11-27", tz="UTC")          # keşif year 1 / year 2

MIN_WITH, MIN_WITH_LAST = 100, 30
MIN_TRADES = 150          # in keşif (2 years): about 1.5 a week, one side
MAX_STEPS = 6
REPORT = Path(__file__).resolve().parents[1] / "reports" / "tablo-analiz.md"


def stats(s: pd.DataFrame) -> dict:
    t = s[~s.r.isna()]
    return {"n": len(s), "t1": s.t1.mean() if len(s) else np.nan, "t4": s.t4.mean() if len(s) else np.nan,
            "r": t.r.mean() if len(t) else np.nan, "win": (t.r > 0).mean() if len(t) else np.nan, "sum": t.r.sum()}


def fmt(d: dict) -> str:
    if not d["n"]:
        return "–"
    return f"{d['r']:+.3f}R · tepe %{100 * d['t1']:.1f} ({d['n']})"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    T = pd.read_pickle(OUT)
    T["k"] = ~T["last"]
    lines = ["# Tek tablo: RSI + CVD sinyalleri ve bütün kurallar (Binance BTCUSDT perp)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem başına ortalama net R · gerçek 1h tepe payı (sinyal sayısı).", ""]
    for side in ("N.U", "P.U"):
        S = T[T.side == side]
        K, L = S[S.k], S[~S.k]
        lines += [f"## {side}", "", "### 1. Temel: yalnız RSI + CVD", "", "| dilim | keşif (ilk 2 yıl) | kontrol (son 1 yıl) | 4h tepe payı (keşif) |", "|---|---|---|---|"]
        for f in ("15m", "30m", "45m", "1h", None):
            a, b = (K, L) if f is None else (K[K.f == f], L[L.f == f])
            lines.append(f"| {f or '**hepsi**'} | {fmt(stats(a))} | {fmt(stats(b))} | %{100 * a.t4.mean():.1f} |")
        lines.append("")
        # 2. tags
        all_tags = sorted({x for v in S.tags for x in v})
        rows = []
        for tg in all_tags:
            hk = K.tags.map(lambda v, tg=tg: tg in v).to_numpy()
            hl = L.tags.map(lambda v, tg=tg: tg in v).to_numpy()
            if hk.sum() < MIN_WITH or (~hk).sum() < MIN_WITH:
                continue
            wk, ok_, wl, ol = stats(K[hk]), stats(K[~hk]), stats(L[hl]), stats(L[~hl])
            dk, dl = wk["r"] - ok_["r"], (wl["r"] - ol["r"]) if hl.sum() >= MIN_WITH_LAST else np.nan
            y1 = (K.time < SPLIT).to_numpy()
            d1 = stats(K[hk & y1])["r"] - stats(K[~hk & y1])["r"]
            d2 = stats(K[hk & ~y1])["r"] - stats(K[~hk & ~y1])["r"]
            rows.append({"tag": tg, "group": tg.split("|")[0], "dk": dk, "dl": dl, "wk": wk, "wl": wl, "tk": wk["t1"] - ok_["t1"],
                         "steady": (not np.isnan(dl)) and np.sign(dk) == np.sign(dl),
                         "gate": "ŞART" if d1 > 0 and d2 > 0 else "VETO" if d1 < 0 and d2 < 0 else None})
        lines += ["### 2. Her kural ve dal, temelin üstünde", "",
                  "Fark = varken − yokken, işlem başına R. Tepe farkı = gerçek 1h tepe payı farkı (puan). ✓ = iki dönemde aynı yön.", ""]
        for group in sorted({r["group"] for r in rows}):
            G = sorted([r for r in rows if r["group"] == group], key=lambda r: -r["dk"])
            lines += [f"#### {group}", "", "| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |", "|---|---|---|---|---|---|---|"]
            for r in G:
                lines.append(f"| {r['tag'].split('|', 1)[1]} | {fmt(r['wk'])} | {r['dk']:+.3f} | {100 * r['tk']:+.1f} | {fmt(r['wl'])} | "
                             + (f"{r['dl']:+.3f}" if not np.isnan(r['dl']) else "–") + f" | {'✓' if r['steady'] else ''} |")
            lines.append("")
        # 3. gates
        lines += ["### 3. Kapılar (keşifte seçildi, kontrolde ölçüldü)", "",
                  f"Her adımda keşifte toplam net R'yi en çok artıran şart eklenir: bir kural ŞART ya da VETO (varsa girme). En az {MIN_TRADES} işlem kalmalı.", "",
                  "| adım | şart | keşif | kontrol |", "|---|---|---|---|"]
        cand = [r["tag"] for r in rows if r["gate"]]
        mode_of = {r["tag"]: r["gate"] for r in rows}
        mk, ml = np.ones(len(K), dtype=bool), np.ones(len(L), dtype=bool)
        has_k = {tg: K.tags.map(lambda v, tg=tg: tg in v).to_numpy() for tg in cand}
        has_l = {tg: L.tags.map(lambda v, tg=tg: tg in v).to_numpy() for tg in cand}
        rk = K.r.to_numpy()
        lines.append(f"| 0 | temel | {fmt(stats(K))} | {fmt(stats(L))} |")
        chosen = []
        for step in range(1, MAX_STEPS + 1):
            best, best_sum = None, np.nansum(rk[mk])
            for tg in cand:
                for mode in (mode_of[tg],):
                    m = mk & (has_k[tg] if mode == "ŞART" else ~has_k[tg])
                    ntr = int((m & ~np.isnan(rk)).sum())
                    if ntr < MIN_TRADES:
                        continue
                    s_ = np.nansum(rk[m])
                    if s_ > best_sum + 1.0:
                        best, best_sum = (tg, mode), s_
            if best is None:
                break
            tg, mode = best
            mk &= has_k[tg] if mode == "ŞART" else ~has_k[tg]
            ml &= has_l[tg] if mode == "ŞART" else ~has_l[tg]
            chosen.append(best)
            lines.append(f"| {step} | {mode}: {tg} | {fmt(stats(K[mk]))} · toplam {np.nansum(rk[mk]):+.0f}R | {fmt(stats(L[ml]))} · toplam {np.nansum(L.r.to_numpy()[ml]):+.0f}R |")
        lines.append("")
        print("  ", side, "kapılar:", chosen, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
