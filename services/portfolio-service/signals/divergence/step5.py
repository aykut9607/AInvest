r"""Step 5 (Aykut, 30 Nov 2026): the step-2 search again, on the base after step 4, with the new criterion.

Base: v1 with the volume-profile veto (step 1) and the stop room x1.25 = 0.911 % (step 4); H unchanged; far plan, entry at the close, one
trade at a time, the real exit. Changes per setup, for every tag of the tables (known at the signal's close): ŞART / VETO, or another
take-profit plan when the tag is present (far plan otherwise). Criterion (Aykut: "son 3 yılı ayrı, son yılı ayrı check et, 2-1 değil"):
taken only if BOTH the total R AND the win rate rise over the last three years AND over the last year, keeping at least MIN_KEEP trades in
three years. Ranked by the total R gain (3 years + 1 year).

Two checks, because thousands of changes are tried on the whole data: (1) "her yıl": the change also raises both metrics in each of the
three years on its own; (2) chance control: every real tag gets a random twin (the same number of random signals of that setup, fixed
seed), and the same changes are tried; how many of those pass is what chance alone gives.

  .\venv\Scripts\python.exe -m signals.divergence.step5     -> signals/reports/adim5.md
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.plan_per_setup import PLANS
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step2 import trades
from signals.divergence.step4_stop import passes
from signals.divergence.table import OUT
from signals.live import v1

MIN_TAGGED, MIN_KEEP = 10, 60
V1_ROOM = v1.ROOM_PERCENT * 1.25          # step 4
FAR = [(k, u / 100) for k, u in v1.FAR]
YEARS = ("y1", "y2", "1y")
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim5.md"


def every_year(s: dict, b: dict) -> bool:
    return all(s[y][2] > b[y][2] and s[y][1] > b[y][1] for y in YEARS)


def search(D, js, room, groups: dict[str, set], b: dict, end) -> tuple[int, list]:
    """Try every change for every group of signals; return (tried, passing)."""
    tried, found = 0, []
    for tg, has in groups.items():
        options = [("ŞART", [j for j in js if j in has], lambda j: FAR), ("VETO", [j for j in js if j not in has], lambda j: FAR)]
        for pname, plan in PLANS.items():
            if plan != FAR:
                options.append((f"plan: {pname.split(':')[0]}", js, lambda j, plan=plan, has=has: plan if j in has else FAR))
        for kind, keep, plan_of in options:
            tried += 1
            p = periods(trades(D, keep, room, plan_of), end)
            s = {k: stats(v) for k, v in p.items()}
            if s["3y"][0] >= MIN_KEEP and passes(s, b):
                gain = (s["3y"][2] - b["3y"][2]) + (s["1y"][2] - b["1y"][2])
                found.append((gain, kind, tg, len(has), p, every_year(s, b)))
    found.sort(key=lambda x: -x[0])
    return tried, found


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
    setups = {"v1 (15m, vetolu, stop %0,911)": (F[v1.FRAME], js_v1, V1_ROOM, dict(zip(s15.j.astype(int), s15.tags))),
              "H (1h)": (F[v1.H_FRAME], v1.h_signals(F, funding, 0), v1.H_ROOM, dict(zip(s1.j.astype(int), s1.tags)))}
    end = F[v1.FRAME].index[-1]
    lines = ["# Adım 5: Adım 2'nin araması, güncel tabanda ve yeni ölçütle", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[2].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R. Yıllar: keşif 1. yıl (27.11.2023–), keşif 2. yıl, son yıl.", ""]
    rng = random.Random(44)
    for name, (D, js, room, tags) in setups.items():
        bp = periods(trades(D, js, room, lambda j: FAR), end)
        b = {k: stats(v) for k, v in bp.items()}
        groups: dict[str, set] = {}
        for j in js:
            for tg in tags.get(int(j), ()):
                groups.setdefault(tg, set()).add(j)
        groups = {tg: g for tg, g in groups.items() if MIN_TAGGED <= len(g) <= len(js) - MIN_TAGGED}
        twins = {f"rastgele {i}": set(rng.sample(js, len(g))) for i, g in enumerate(groups.values())}
        tried, found = search(D, js, room, groups, b, end)
        r_tried, r_found = search(D, js, room, twins, b, end)
        n_every, r_every = sum(f[5] for f in found), sum(f[5] for f in r_found)
        lines += [f"## {name}", "",
                  f"Bugün: **son 3 yıl {cell(bp['3y'])}** · **son 1 yıl {cell(bp['1y'])}**", "",
                  f"Yıl yıl: keşif 1. yıl {cell(bp['y1'])} · keşif 2. yıl {cell(bp['y2'])} · son yıl {cell(bp['1y'])}", "",
                  "| | denenen | ölçütü geçen | üç yılın her birinde de geçen |", "|---|---|---|---|",
                  f"| gerçek etiketler | {tried} | {len(found)} (%{100 * len(found) / max(tried, 1):.1f}) | {n_every} |",
                  f"| rastgele ikizleri (şans) | {r_tried} | {len(r_found)} (%{100 * len(r_found) / max(r_tried, 1):.1f}) | {r_every} |", "",
                  "Üç yılın her birinde de geçenler:", "",
                  "| değişiklik | koşul | sinyal | **son 3 yıl** | keşif 1. yıl | keşif 2. yıl | **son yıl** |", "|---|---|---|---|---|---|---|"]
        for gain, kind, tg, c, p, ev in found:
            if ev:
                lines.append(f"| {kind} | {tg} | {c} | {cell(p['3y'])} | {cell(p['y1'])} | {cell(p['y2'])} | {cell(p['1y'])} |")
        lines += ["", "Ölçütü geçen ilk 20 (3 yıl + son yıl R kazancına göre; ✓ = her yıl):", "",
                  "| değişiklik | koşul | sinyal | **son 3 yıl** | **son 1 yıl** | her yıl |", "|---|---|---|---|---|---|"]
        for gain, kind, tg, c, p, ev in found[:20]:
            lines.append(f"| {kind} | {tg} | {c} | {cell(p['3y'])} | {cell(p['1y'])} | {'✓' if ev else '–'} |")
        lines += ["", "Rastgele ikizlerin en iyi 5'i (şansla ne kadar iyi görünebildiği):", "",
                  "| değişiklik | sinyal | **son 3 yıl** | **son 1 yıl** | her yıl |", "|---|---|---|---|---|"]
        for gain, kind, tg, c, p, ev in r_found[:5]:
            lines.append(f"| {kind} | {c} | {cell(p['3y'])} | {cell(p['1y'])} | {'✓' if ev else '–'} |")
        lines.append("")
        print(name, "gerçek:", tried, len(found), n_every, "rastgele:", r_tried, len(r_found), r_every, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
