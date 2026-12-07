r"""Step 2 (Aykut, 30 Nov 2026): a change is taken only if it raises BOTH the total R and the win rate.

Starting point: the engine's setups (signals/live/v1.py): v1 with the volume-profile veto (step 1), H; each alone, one trade at a time with
the real exit, the far plan. Two kinds of change, per setup, for every tag of the tables (known at the signal's close):
  filter   ŞART (only with the tag) or VETO (not with the tag), applied before the one-trade-at-a-time selection
  plan     with the tag, another take-profit plan (signals/divergence/plan_per_setup.PLANS); without it, the far plan
A candidate must raise the total R AND the win rate (net R > 0) in BOTH years of keşif and keep at least MIN_KEEP trades; the best is the
one with the largest keşif R gain. Shown: the last year and the last three years.

  .\venv\Scripts\python.exe -m signals.divergence.step2     -> signals/reports/adim2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.manage import simulate_exit
from signals.divergence.plan_per_setup import FEE, MAX_STOP, PLANS, W
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.table import OUT
from signals.live import v1

MIN_TAGGED, MIN_KEEP = 10, 60
FAR = [(k, u / 100) for k, u in v1.FAR]
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim2.md"


def trades(D: pd.DataFrame, js: list[int], room: float, plan_of) -> pd.DataFrame:
    """One short at a time; plan_of(j) gives the plan of signal j."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + W + 1 >= len(D):
            continue
        px = c[j]
        stop = h[j] * (1 + room / 100)
        risk = stop - px
        if risk <= 0 or 100 * risk / px > MAX_STOP:
            continue
        k = slice(j + 1, j + 1 + W)
        r, e = simulate_exit((px - l[k]) / risk, (h[k] - px) / risk, (px - c[k]) / risk, plan_of(j))
        free = j + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px)})
    return pd.DataFrame(out)


def better(s: dict, b: dict) -> bool:
    """More total R AND a higher win rate in both years of keşif, enough trades."""
    return (s["keşif"][0] >= MIN_KEEP and all(s[y][2] > b[y][2] and s[y][1] > b[y][1] for y in ("y1", "y2")))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1 = v1.signals(F[v1.FRAME], F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js_v1)
    js_v1 = [j for j in js_v1 if j not in hit]
    T15, T1 = pd.read_pickle(OUT), pd.read_pickle(OUT.with_name("tablo-1h.pkl"))
    s15, s1 = T15[(T15.side == "N.U") & (T15.f == "15m")], T1[T1.side == "N.U"]
    setups = {"v1 (15m, hacim profili vetosuyla)": (F[v1.FRAME], js_v1, v1.ROOM_PERCENT, dict(zip(s15.j.astype(int), s15.tags))),
              "H (1h)": (F[v1.H_FRAME], v1.h_signals(F, funding, 0), v1.H_ROOM, dict(zip(s1.j.astype(int), s1.tags)))}
    end = F[v1.FRAME].index[-1]
    lines = ["# Adım 2: hem toplam R hem kazanma oranı artmalı", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    for name, (D, js, room, tags) in setups.items():
        base = trades(D, js, room, lambda j: FAR)
        bp = periods(base, end)
        b = {k: stats(v) for k, v in bp.items()}
        counts: dict[str, int] = {}
        for j in js:
            for tg in tags.get(int(j), ()):
                counts[tg] = counts.get(tg, 0) + 1
        found = []
        for tg, c in counts.items():
            if c < MIN_TAGGED or len(js) - c < MIN_TAGGED:
                continue
            has = {j for j in js if tg in tags.get(int(j), ())}
            options = [("ŞART", [j for j in js if j in has], lambda j: FAR), ("VETO", [j for j in js if j not in has], lambda j: FAR)]
            for pname, plan in PLANS.items():
                if plan != FAR:
                    options.append((f"plan: {pname.split(':')[0]}", js, lambda j, plan=plan, has=has: plan if j in has else FAR))
            for kind, keep, plan_of in options:
                p = periods(trades(D, keep, room, plan_of), end)
                s = {k: stats(v) for k, v in p.items()}
                if better(s, b):
                    found.append((s["keşif"][2] - b["keşif"][2], kind, tg, c, p))
        found.sort(key=lambda x: -x[0])
        lines += [f"## {name}", "", f"Bugün: keşif {cell(bp['keşif'])} · **son 1 yıl {cell(bp['1y'])}** · son 3 yıl {cell(bp['3y'])}", "",
                  f"Ölçütü geçen değişiklik: {len(found)}", "",
                  "| değişiklik | koşul | sinyal | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl |", "|---|---|---|---|---|---|---|"]
        for gain, kind, tg, c, p in found[:15]:
            lines.append(f"| {kind} | {tg} | {c} | {cell(p['y1'])} | {cell(p['y2'])} | **{cell(p['1y'])}** | {cell(p['3y'])} |")
        if found:
            gain, kind, tg, c, p = found[0]
            s1y, b1y = stats(p["1y"]), b["1y"]
            held = s1y[2] > b1y[2] and s1y[1] > b1y[1]
            lines += ["", f"Keşifte en iyi: **{kind} · {tg}**. Son 1 yıl: {cell(bp['1y'])} → **{cell(p['1y'])}** "
                      f"({'iki ölçütte de tutuyor' if held else 'son yılda TUTMUYOR'}); son 3 yıl: {cell(bp['3y'])} → {cell(p['3y'])}.", ""]
        print(name, "ölçütü geçen:", len(found), "en iyi:", found[0][1:3] if found else None, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
