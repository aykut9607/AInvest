r"""Long (P.U) search, one more day (Aykut, 30 Nov 2026).

Two bases: RSI + CVD on the same candle (data/work/tablo.pkl) and RSI alone with the CVD divergence as a tag (data/work/tablo-rsi.pkl).
Rules are chosen on keşif (27.11.2023 - 27.11.2025) only and only if their R difference has the same sign in both of its years;
kontrol (the last year) is only reported. Gates as in table_analysis, with two goals:
  toplam R      raise the total net R of keşif (at least MIN_TRADES trades)
  işlem başı R  raise the net R per trade of keşif (at least MIN_TRADES trades)
TRADE_SPEC v1 (plan C), the same as for N.U.

  .\venv\Scripts\python.exe -m signals.divergence.pu_search     -> signals/reports/pu-arama.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.table import OUT
from signals.divergence.table_analysis import SPLIT, fmt, stats

SIDE = "P.U"
MIN_WITH, MIN_TRADES, MAX_STEPS = 100, 150, 6
REPORT = Path(__file__).resolve().parents[1] / "reports" / "pu-arama.md"


def tag_rows(K: pd.DataFrame, L: pd.DataFrame) -> list[dict]:
    y1 = (K.time < SPLIT).to_numpy()
    out = []
    for tg in sorted({x for v in K.tags for x in v}):
        hk = K.tags.map(lambda v, tg=tg: tg in v).to_numpy()
        if hk.sum() < MIN_WITH or (~hk).sum() < MIN_WITH:
            continue
        hl = L.tags.map(lambda v, tg=tg: tg in v).to_numpy()
        d = lambda a, b: stats(a)["r"] - stats(b)["r"]          # noqa: E731
        d1, d2 = d(K[hk & y1], K[~hk & y1]), d(K[hk & ~y1], K[~hk & ~y1])
        out.append({"tag": tg, "hk": hk, "hl": hl, "d1": d1, "d2": d2, "dk": d(K[hk], K[~hk]), "dl": d(L[hl], L[~hl]) if hl.sum() >= 30 else np.nan,
                    "wk": stats(K[hk]), "wl": stats(L[hl]), "gate": "ŞART" if d1 > 0 and d2 > 0 else "VETO" if d1 < 0 and d2 < 0 else None})
    return out


def gates(K: pd.DataFrame, L: pd.DataFrame, rows: list[dict], goal: str) -> list[str]:
    rk, rl = K.r.to_numpy(), L.r.to_numpy()
    mk, ml = np.ones(len(K), dtype=bool), np.ones(len(L), dtype=bool)
    score = (lambda m: np.nansum(rk[m])) if goal == "toplam R" else (lambda m: np.nanmean(rk[m]))
    lines = [f"| 0 | temel | {fmt(stats(K))} | {fmt(stats(L))} |"]
    cur = score(mk)
    for step in range(1, MAX_STEPS + 1):
        best = None
        for r in rows:
            if not r["gate"]:
                continue
            m = mk & (r["hk"] if r["gate"] == "ŞART" else ~r["hk"])
            if int((m & ~np.isnan(rk)).sum()) < MIN_TRADES:
                continue
            s = score(m)
            if s > cur + (1.0 if goal == "toplam R" else 0.01):
                best, cur = r, s
        if best is None:
            break
        mk &= best["hk"] if best["gate"] == "ŞART" else ~best["hk"]
        ml &= best["hl"] if best["gate"] == "ŞART" else ~best["hl"]
        lines.append(f"| {step} | {best['gate']}: {best['tag']} | {fmt(stats(K[mk]))} · toplam {np.nansum(rk[mk]):+.0f}R | "
                     f"{fmt(stats(L[ml]))} · toplam {np.nansum(rl[ml]):+.0f}R |")
    return lines


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    lines = ["# P.U (long) araması", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem başına net R · gerçek 1h dip payı (sinyal sayısı).", ""]
    for title, path in (("Temel: RSI + CVD aynı mumda", OUT), ("Temel: yalnız RSI (CVD bir kural)", OUT.with_name("tablo-rsi.pkl"))):
        T = pd.read_pickle(path)
        S = T[T.side == SIDE]
        K, L = S[~S["last"]].reset_index(drop=True), S[S["last"]].reset_index(drop=True)
        y1 = K.time < SPLIT
        lines += [f"## {title}", "", "| dönem | sonuç |", "|---|---|",
                  f"| keşif 1. yıl | {fmt(stats(K[y1]))} |", f"| keşif 2. yıl | {fmt(stats(K[~y1]))} |", f"| kontrol | {fmt(stats(L))} |", ""]
        for f in ("15m", "30m", "45m", "1h"):
            lines.append(f"- {f}: keşif {fmt(stats(K[K.f == f]))} · kontrol {fmt(stats(L[L.f == f]))}")
        lines.append("")
        rows = tag_rows(K, L)
        good = sorted([r for r in rows if r["gate"] == "ŞART"], key=lambda r: -r["dk"])[:25]
        lines += ["### Keşifin iki yılında da artı olan kurallar (ilk 25)", "", "| kural | keşif 1. yıl fark | 2. yıl fark | keşif: varken | kontrol: varken | kontrol fark |",
                  "|---|---|---|---|---|---|"]
        for r in good:
            lines.append(f"| {r['tag']} | {r['d1']:+.3f} | {r['d2']:+.3f} | {fmt(r['wk'])} | {fmt(r['wl'])} | " + (f"{r['dl']:+.3f}" if not np.isnan(r['dl']) else "–") + " |")
        lines.append("")
        for goal in ("toplam R", "işlem başı R"):
            lines += [f"### Kapılar, amaç: {goal}", "", "| adım | şart | keşif | kontrol |", "|---|---|---|---|"] + gates(K, L, rows, goal) + [""]
        print("  ", title, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
