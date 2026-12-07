r"""Step 37 (Aykut, 6 Dec 2026: "bizde Bybit BTCUSD.P'den bakıyoruz ayrıca"). The trap study of step 36 (signals/rules/TRAPS.md, the same
definitions, nothing changed) on Bybit's inverse perp BTCUSD alone: its own 5m bars and aggressor flow (from Bybit's trade archive,
`signals.data.trades`) and its own open interest (USD contracts, `signals.data.bybit_oi`), so the position estimate needs no other venue.
The research years only (Bybit's OI history starts 2023-11-20): size categories from the discovery years (the first 2), checked in the
last year. Also the zone width 2 % / 3 %.

  .\venv\Scripts\python.exe -m signals.sources.step37_traps_bybit     -> signals/reports/adim37-trap-bybit.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data import bybit_oi
from signals.data.perp_frames import load_5m
from signals.sources.step36_traps import measure, row, table
from signals.sources.traps import build_flows, trap_events

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim37-trap-bybit.md"
SAVE = Path(__file__).resolve().parents[2] / "data" / "work" / "trap-olaylari-bybit.pkl"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rng = np.random.default_rng(37)
    b5 = load_5m("BTC")
    oi = bybit_oi.load("BTCUSD")
    oi = oi[oi.index <= b5.index[-1] + pd.Timedelta("5min")]
    b5 = b5[b5.index >= oi.index[0]]
    end = b5.index[-1]
    disc = (end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365))
    periods = {"keşif (araştırmanın ilk 2 yılı)": disc, "son yıl": (disc[1], end + pd.Timedelta("1h"))}
    flows = build_flows(b5, [oi], in_usd=[True])
    E = measure(trap_events(b5, flows, oi), b5, rng, periods)
    D = E[(E.time >= disc[0]) & (E.time < disc[1])]
    cuts = np.nanquantile(D.share, np.linspace(0, 1, 101))
    cuts[0] = 0.0
    SAVE.parent.mkdir(parents=True, exist_ok=True)
    E.to_pickle(SAVE)
    lines = ["# Adım 37: trap ölçümü, Bybit BTCUSD.P (kendi mumu, kendi akışı, kendi OI'si)", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "Hücreler Adım 36 ile aynı: başarı = stoptan (bölge ortası) önce hedef, 3 gün; 'her an' = aynı dönemden rastgele 20 an, aynı yön ve "
             "stop yüzdesi; fark = trap − her an (puan). Tepki = stoptan önceki en büyük lehte hareket (%).", "",
             f"Kategori eşikleri (keşif, Bybit OI payı): scalp ≥ %{100 * cuts[50]:.2f}, standart ≥ %{100 * cuts[80]:.2f}, whale ≥ %{100 * cuts[95]:.2f}. "
             f"Trap sayısı: {len(E)}.", "", "## 1. Bölge %2,5, ömür 14 gün", ""]
    lines += table(E, periods, cuts, "Kategori kategori")
    lines += ["## 2. Bölge genişliği (scalp ve üstü birlikte, eşikler kendi keşfinden)", "",
              "| bölge | dönem | yön | trap | 1R · 1,5R · 2R | her an · fark | tepki ort. / ortanca | stop | ort. sıkışan | OI payı |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for name, w in (("%2,5 (ana)", 10), ("%2", 8), ("%3", 12)):
        Ev = E if w == 10 else measure(trap_events(b5, flows, oi, width=w), b5, rng, periods)
        c50 = np.nanquantile(Ev[(Ev.time >= disc[0]) & (Ev.time < disc[1])].share, 0.5)
        for pname, (a, b) in periods.items():
            for side, sname in ((1, "short trap → long"), (-1, "long trap → short")):
                S = Ev[(Ev.time >= a) & (Ev.time < b) & (Ev.side == side) & (Ev.share >= c50)]
                lines.append(f"| {name} | {pname.split(' (')[0]} | {sname} " + row(S))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
