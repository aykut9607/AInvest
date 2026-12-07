r"""Step 1 (Aykut, 30 Nov 2026): which conditions do the losing trades of v1 and H share? Vetoes ("do not enter if ...").

Trades as the engine makes them: each setup alone, one trade at a time with the real exit, the far plan (signals/live/v1.py). The tags of a
signal come from the tables (v1: data/work/tablo.pkl, 15m rows; H: tablo-1h.pkl), all known at its close. A veto removes the signals with
the tag BEFORE the one-trade-at-a-time selection, so a signal it frees may be taken. A veto is a candidate only if it raises the total R
in BOTH years of keşif (27.11.2023 - 27.11.2024 and - 27.11.2025) and keeps at least MIN_KEEP trades; the best one is chosen on keşif.
Shown: the last year and the last three years.

  .\venv\Scripts\python.exe -m signals.divergence.step1_veto     -> signals/reports/adim1-veto.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.plan_per_setup import trades
from signals.divergence.table import OUT
from signals.divergence.table_analysis import SPLIT
from signals.divergence.trigger_v2 import LAST_YEAR
from signals.live import v1

MIN_TAGGED, MIN_KEEP = 10, 60
FAR = [(k, u / 100) for k, u in v1.FAR]
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim1-veto.md"


def stats(t: pd.DataFrame) -> tuple[int, float, float]:
    return len(t), (100 * (t.r > 0).mean() if len(t) else 0.0), (t.r.sum() if len(t) else 0.0)


def cell(t: pd.DataFrame) -> str:
    n, w, s = stats(t)
    return f"{n} işlem · %{w:.0f} kazanan · {s:+.1f}R"


def periods(t: pd.DataFrame, end: pd.Timestamp) -> dict[str, pd.DataFrame]:
    if "time" not in t:          # no trade at all
        t = pd.DataFrame({"time": pd.Series(dtype="datetime64[ns, UTC]"), "r": pd.Series(dtype=float)})
    return {"y1": t[t.time < SPLIT], "y2": t[(t.time >= SPLIT) & (t.time < LAST_YEAR)], "keşif": t[t.time < LAST_YEAR],
            "1y": t[t.time >= end - pd.Timedelta(days=365)], "3y": t}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    F = v1.frames_of(load_5m("BTCBN"))
    funding = v1.funding_series()
    T15, T1 = pd.read_pickle(OUT), pd.read_pickle(OUT.with_name("tablo-1h.pkl"))
    setups = {
        "v1 (15m)": (F[v1.FRAME], v1.signals(F[v1.FRAME], F[v1.LOWER], 0), v1.ROOM_PERCENT,
                     dict(zip(T15[(T15.side == "N.U") & (T15.f == "15m")].j.astype(int), T15[(T15.side == "N.U") & (T15.f == "15m")].tags))),
        "H (1h)": (F[v1.H_FRAME], v1.h_signals(F, funding, 0), v1.H_ROOM, dict(zip(T1[T1.side == "N.U"].j.astype(int), T1[T1.side == "N.U"].tags))),
    }
    end = F[v1.FRAME].index[-1]
    lines = ["# Adım 1: kaybedenlerin ortak koşulları (veto)", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    for name, (D, js, room, tags) in setups.items():
        base = trades(D, js, room, FAR)
        bp = periods(base, end)
        b = {k: stats(v) for k, v in bp.items()}
        lines += [f"## {name}", "", f"Bugün: keşif {cell(bp['keşif'])} · **son 1 yıl {cell(bp['1y'])}** · son 3 yıl {cell(bp['3y'])}", "",
                  "| veto (varsa girme) | sinyal | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl |", "|---|---|---|---|---|---|"]
        counts: dict[str, int] = {}
        for j in js:
            for tg in tags.get(int(j), ()):
                counts[tg] = counts.get(tg, 0) + 1
        rows = []
        for tg, c in counts.items():
            if c < MIN_TAGGED:
                continue
            kept = [j for j in js if tg not in tags.get(int(j), ())]
            t = trades(D, kept, room, FAR)
            p = periods(t, end)
            s = {k: stats(v) for k, v in p.items()}
            if s["keşif"][0] < MIN_KEEP or s["y1"][2] <= b["y1"][2] or s["y2"][2] <= b["y2"][2]:
                continue
            rows.append((s["keşif"][2] - b["keşif"][2], tg, c, p))
        rows.sort(key=lambda x: -x[0])
        for gain, tg, c, p in rows[:12]:
            lines.append(f"| {tg} | {c} | {cell(p['y1'])} | {cell(p['y2'])} | **{cell(p['1y'])}** | {cell(p['3y'])} |")
        if rows:
            gain, tg, c, p = rows[0]
            lines += ["", f"Keşifte en iyi veto: **{tg}** (keşif {gain:+.1f}R). Son 1 yıl: {cell(bp['1y'])} → **{cell(p['1y'])}**; "
                      f"son 3 yıl: {cell(bp['3y'])} → {cell(p['3y'])}.", ""]
        else:
            lines += ["", "İki keşif yılında da artı olan veto yok.", ""]
        print(name, "aday:", len(rows), "en iyi:", rows[0][1] if rows else None, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
