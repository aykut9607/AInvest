r"""Step 3 (Aykut, 30 Nov 2026): a better entry. Instead of selling at the signal's close, a LIMIT sell above it.

Short, for v1 (15m, with the volume-profile veto) and H (1h): stop as today (the signal's high + the frame's SFP room). Limit price =
close + f x (stop - close), f in {0.25, 0.5}; it must fill within N candles (N in {1, 3, 5}): a candle whose high reaches it. If not, no
trade. On the fill candle the stop counts too (a candle that reaches the stop has passed the limit: filled, then stopped = -1 R).
1 R = limit -> stop (smaller than today: the same move is worth more R); the far plan; one trade at a time (the slot is busy from the
signal until the trade ends or the order expires). A variant must raise BOTH the total R and the win rate in BOTH years of keşif (chosen
there); shown: the last year and the last three years.

  .\venv\Scripts\python.exe -m signals.divergence.step3_entry     -> signals/reports/adim3-giris.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.manage import simulate_exit
from signals.divergence.plan_per_setup import FEE, MAX_STOP, W
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step2 import MIN_KEEP, better
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
VARIANTS = [(f, n) for f in (0.25, 0.5) for n in (1, 3, 5)]
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim3-giris.md"


def trades(D: pd.DataFrame, js: list[int], room: float, frac: float | None, wait: int) -> pd.DataFrame:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + wait + W + 1 >= len(D):
            continue
        stop = h[j] * (1 + room / 100)
        if frac is None:          # today: at the close
            px, start = c[j], j
        else:
            px = c[j] + frac * (stop - c[j])
            hit = [k for k in range(j + 1, j + 1 + wait) if h[k] >= px]
            if not hit:
                free = j + wait          # the slot was busy with the order
                continue
            start = hit[0] - 1           # the path starts at the fill candle itself
        risk = stop - px
        if risk <= 0 or 100 * risk / px > MAX_STOP:
            continue
        k = slice(start + 1, start + 1 + W)
        fav = (px - l[k]) / risk
        if frac is not None:
            fav[0] = min(fav[0], 0.0)          # the fill candle: its low may have come before the fill; only its stop counts (cautious)
        r, e = simulate_exit(fav, (h[k] - px) / risk, (px - c[k]) / risk, FAR)
        free = start + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px)})
    return pd.DataFrame(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1 = v1.signals(F[v1.FRAME], F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js_v1)
    setups = {"v1 (15m, vetolu)": (F[v1.FRAME], [j for j in js_v1 if j not in hit], v1.ROOM_PERCENT),
              "H (1h)": (F[v1.H_FRAME], v1.h_signals(F, funding, 0), v1.H_ROOM)}
    end = F[v1.FRAME].index[-1]
    lines = ["# Adım 3: daha iyi giriş (limit emir)", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    for name, (D, js, room) in setups.items():
        bp = periods(trades(D, js, room, None, 0), end)
        b = {k: stats(v) for k, v in bp.items()}
        lines += [f"## {name}", "", "| giriş | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl | ölçüt (keşif) |", "|---|---|---|---|---|---|",
                  f"| bugün: kapanışta | {cell(bp['y1'])} | {cell(bp['y2'])} | **{cell(bp['1y'])}** | {cell(bp['3y'])} | – |"]
        best = None
        for frac, wait in VARIANTS:
            p = periods(trades(D, js, room, frac, wait), end)
            s = {k: stats(v) for k, v in p.items()}
            ok = better(s, b)
            lines.append(f"| limit: kapanış + %{100 * frac:.0f} stop mesafesi, {wait} mum | {cell(p['y1'])} | {cell(p['y2'])} | **{cell(p['1y'])}** | "
                         f"{cell(p['3y'])} | {'✓' if ok else '–'} |")
            if ok and (best is None or s["keşif"][2] > best[0]):
                best = (s["keşif"][2], frac, wait, p)
        if best:
            _, frac, wait, p = best
            s1, b1 = stats(p["1y"]), b["1y"]
            held = s1[2] > b1[2] and s1[1] > b1[1]
            lines += ["", f"Keşifte en iyi: **limit %{100 * frac:.0f}, {wait} mum**. Son 1 yıl: {cell(bp['1y'])} → **{cell(p['1y'])}** "
                      f"({'iki ölçütte de tutuyor' if held else 'son yılda TUTMUYOR'}); son 3 yıl: {cell(bp['3y'])} → {cell(p['3y'])}.", ""]
        else:
            lines += ["", "Ölçütü geçen giriş yok.", ""]
        print(name, "en iyi:", best[1:3] if best else None, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
