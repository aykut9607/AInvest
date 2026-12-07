r"""Which take-profit plan for the RSI + CVD signals? (Aykut, 30 Nov 2026). Binance BTCUSDT perp, 27.11.2023 - 27.11.2026.

Signals: RSI and CVD divergence on the same candle (Aykut's rule 1 or the confirmed rule 2), on 15m, 30m, 45m and 1h, tops (N.U, short)
and bottoms (P.U, long); each signal on its own (no one-trade-at-a-time).
Entry: the signal candle's close, or 2 / 5 candles later if none of them closed beyond the signal's extreme (else no trade).
Stop: the signal's extreme + the frame's SFP room (backtest 2: 15m 0.73 / 0.77 %, 30m and 45m 1.08 / 1.07 %, 1h 1.75 / 1.55 %);
1 R = entry -> stop; trades with a stop over 5 % are not taken. Management: signals/divergence/manage.py (stop to the entry after the
first take-profit, then to the previous take-profit); 300 candles at most. Net R = gross R - 0.11 % round-trip fee / stop %.
Groups (known only afterwards): the signal candle holds a real 1h (4h) zigzag top / bottom, or not.

  .\venv\Scripts\python.exe -m signals.divergence.manage_test     -> signals/reports/kar-alma.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from signals.divergence.cvd_rule import flags, prepare
from signals.divergence.manage import INF, reach, simulate
from signals.divergence.measure import LONG, SHORT
from signals.divergence.score_r import rooms
from signals.divergence.swings import TURN, zigzag
from signals.divergence.trigger_v2 import LAST_YEAR

FRAMES = ("15m", "30m", "45m", "1h")
WAITS = (0, 2, 5)
W = 300
FEE = 0.11
MAX_STOP = 5.0
PLANS = {
    "Şimdiki: %50 0,5R · %50 2R": [(0.5, 0.5), (2.0, 0.5)],
    "%50 1R · %50 2R": [(1.0, 0.5), (2.0, 0.5)],
    "%50 1R · %50 3R": [(1.0, 0.5), (3.0, 0.5)],
    "A: %50 1R · %20 2,5R · %10 3,5R · %20 5R": [(1.0, 0.5), (2.5, 0.2), (3.5, 0.1), (5.0, 0.2)],
    "B: %40 1R · %20 3R · %20 4R · %20 6R": [(1.0, 0.4), (3.0, 0.2), (4.0, 0.2), (6.0, 0.2)],
    "C: %30 1,5R · %30 2R · %20 3R · %20 5R": [(1.5, 0.3), (2.0, 0.3), (3.0, 0.2), (5.0, 0.2)],
    "D: %50 1R · %30 2R · %20 4R": [(1.0, 0.5), (2.0, 0.3), (4.0, 0.2)],
    "D': %50 1R · %30 2R · %20 hedefsiz (iz süren stop)": [(1.0, 0.5), (2.0, 0.3), (INF, 0.2)],
    "tamamı 1R": [(1.0, 1.0)],
    "tamamı 2R": [(2.0, 1.0)],
    "tamamı 3R": [(3.0, 1.0)],
}
LEVELS = (0.5, 1, 1.5, 2, 3, 5)
REPORT = Path(__file__).resolve().parents[1] / "reports" / "kar-alma"


def top_label(frames: dict, f: str, j: np.ndarray, side: int, big: str) -> np.ndarray:
    """The signal candle holds the extreme of a real `big` zigzag top (bottom)."""
    B, D = frames[big], frames[f]
    hb, lb = B["high"].to_numpy(), B["low"].to_numpy()
    tops = {i for i, k in zigzag(hb, lb, TURN[big]) if (k == 1) == (side == SHORT)}
    k = B.index.searchsorted(D.index[j], side="right") - 1
    ext_b = hb[k] if side == SHORT else lb[k]
    ext_f = (D["high"] if side == SHORT else D["low"]).to_numpy()[j]
    return np.array([kk in tops for kk in k]) & (ext_f == ext_b)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = prepare()
    fl = flags(frames, look=FRAMES)
    room = rooms()
    rows = []          # per (signal, wait): frame, side, wait, group labels, last year, net R per plan, reach per level
    for f in FRAMES:
        D = frames[f]
        h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
        for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
            j = np.flatnonzero(fl[(f, side, "RSI")] & fl[(f, side, "CVD (kapanış)")])
            j = j[j + max(WAITS) + W + 1 < len(D)]
            ext = h[j] if side == SHORT else l[j]
            t1, t4 = top_label(frames, f, j, side, "1h"), top_label(frames, f, j, side, "4h")
            last = D.index[j] >= LAST_YEAR
            for n in WAITS:
                held = np.ones(len(j), dtype=bool)
                for k in range(1, n + 1):
                    held &= (c[j + k] <= ext) if side == SHORT else (c[j + k] >= ext)
                e = j + n
                px = c[e]
                stop = ext * (1 + room[f][name] / 100) if side == SHORT else ext * (1 - room[f][name] / 100)
                risk = (stop - px) if side == SHORT else (px - stop)
                risk_pct = 100 * risk / px
                ok = held & (risk > 0) & (risk_pct <= MAX_STOP)
                ee, rr = e[ok], risk[ok]
                wh, wl, wc = (sliding_window_view(a, W)[ee + 1] for a in (h, l, c))
                p = px[ok][:, None]
                if side == SHORT:
                    fav, adv, cl = (p - wl) / rr[:, None], (wh - p) / rr[:, None], (p - wc) / rr[:, None]
                else:
                    fav, adv, cl = (wh - p) / rr[:, None], (p - wl) / rr[:, None], (wc - p) / rr[:, None]
                fee = FEE / risk_pct[ok]
                res = {name_: simulate(fav, adv, cl, plan) - fee for name_, plan in PLANS.items()}
                rch = {lv: reach(fav, adv, lv) for lv in LEVELS}
                for i in range(int(ok.sum())):
                    q = np.flatnonzero(ok)[i]
                    rows.append({"f": f, "side": name, "wait": n, "t1": bool(t1[q]), "t4": bool(t4[q]), "last": bool(last[q]),
                                 "risk": float(risk_pct[ok][i]), **{k: float(v[i]) for k, v in res.items()},
                                 **{f"r{lv}": bool(v[i]) for lv, v in rch.items()}})
                print(f"  {f} {name} bekleme {n}: {int(ok.sum())} işlem ({len(j)} sinyal)", flush=True)
    import pandas as pd
    T = pd.DataFrame(rows)
    groups = {"bütün sinyaller": T.t1 | ~T.t1, "gerçek 1h tepe/dip": T.t1, "gerçek 4h tepe/dip": T.t4, "tepe/dip değil": ~T.t1}
    lines = ["# Kâr alma planları: RSI + CVD sinyalleri (Binance BTCUSDT perp, 3 yıl)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem başına ortalama net R. Kazanç = net R > 0 olan işlemlerin payı.", ""]
    res_json = {}
    for side in ("N.U", "P.U"):
        S = T[T.side == side]
        lines += [f"## {side}", ""]
        # reach table
        lines += ["### Stopa değmeden kaç R gitti (bekleme 0)", "", "| grup | n | " + " | ".join(f"{lv:g}R" for lv in LEVELS) + " | medyan stop % |",
                  "|---|---|" + "---|" * len(LEVELS) + "---|"]
        for g, m in groups.items():
            s = S[m[S.index] & (S.wait == 0)]
            lines.append(f"| {g} | {len(s)} | " + " | ".join(f"%{100 * s[f'r{lv}'].mean():.0f}" for lv in LEVELS) + f" | %{s.risk.median():.2f} |")
        lines.append("")
        for n in WAITS:
            lines += [f"### Bekleme {n} mum", "", "| plan | " + " | ".join(groups) + " | ilk 2 yıl / son 1 yıl (bütün) |", "|---|" + "---|" * len(groups) + "---|"]
            for p in PLANS:
                cells = []
                for g, m in groups.items():
                    s = S[m[S.index] & (S.wait == n)]
                    cells.append(f"{s[p].mean():+.3f} (%{100 * (s[p] > 0).mean():.0f}, {len(s)})")
                    res_json[f"{side}|{n}|{p}|{g}"] = {"n": len(s), "r": float(s[p].mean()), "win": float((s[p] > 0).mean())}
                a = S[S.wait == n]
                cells.append(f"{a[~a['last']][p].mean():+.3f} / {a[a['last']][p].mean():+.3f}")
                lines.append(f"| {p} | " + " | ".join(cells) + " |")
            lines.append("")
        lines += ["### Dilim dilim (bekleme 0, bütün sinyaller / gerçek 1h tepe)", "", "| plan | " + " | ".join(FRAMES) + " |", "|---|" + "---|" * len(FRAMES)]
        for p in PLANS:
            cells = []
            for f in FRAMES:
                s = S[(S.f == f) & (S.wait == 0)]
                cells.append(f"{s[p].mean():+.3f} / {s[s.t1][p].mean():+.3f}")
            lines.append(f"| {p} | " + " | ".join(cells) + " |")
        lines.append("")
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps(res_json, ensure_ascii=False, indent=1), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
