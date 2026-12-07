r"""Divergence + place, on the 1h unit (Aykut, 30 Nov 2026). Table: data/work/tablo-1h.pkl (every new-high / new-low 1h candle).

Three starts: no divergence required; the steadiest divergence (RSI on 1h); the best with the CVD (RSI on 1h + 30m + 15m and CVD on 15m).
From each, gates are added by event_search.run: counted per event (the first signal of signals less than 12 h apart), chosen on keşif
only and only if they help in both of its years; kontrol (the last year) is only reported. TRADE_SPEC v1 on 1h (stop = the extreme +
1.75 % / 1.55 %, plan C).

  .\venv\Scripts\python.exe -m signals.divergence.place_search     -> signals/reports/yer-arama.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.divergence import event_search
from signals.divergence.table import OUT

STARTS = (("şartsız (bütün yeni tepe 1h mumları)", None), ("RSI 1h", "eş zamanlı|RSI 1h"),
          ("RSI 1h + 30m + 15m ve CVD 15m", "eş zamanlı|RSI 1h+30m+15m ve CVD 15m"))
REPORT = Path(__file__).resolve().parents[1] / "reports" / "yer-arama.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    unit = next((a for a in sys.argv[1:] if a in ("30m", "4h")), "1h")
    T = pd.read_pickle(OUT.with_name(f"tablo-{unit}.pkl"))
    starts = STARTS
    if unit != "1h":
        from signals.divergence.table import SIMF
        small = SIMF[unit][-1]
        starts = ((f"şartsız (bütün yeni tepe {unit} mumları)", None), (f"RSI {' + '.join(SIMF[unit])}", "eş zamanlı|RSI hepsi"),
                  (f"RSI {' + '.join(SIMF[unit])} ve CVD {small}", f"eş zamanlı|RSI hepsi ve CVD {small}"), (f"RSI {unit}", f"eş zamanlı|RSI {unit}"))
    report = REPORT if unit == "1h" else REPORT.with_name(f"yer-arama-{unit}.md")
    event_search.MIN_EVENTS = 30
    lines = [f"# Uyumsuzluk + yer, {unit} biriminde (olay bazında, motor gibi)", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    for side in ("N.U", "P.U"):
        for title, tag in starts:
            S = T if tag is None else T[T.tags.map(lambda v, tag=tag: tag in v)]
            lines += [f"## {side} · başlangıç: {title}", "", "| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |", "|---|---|---|---|"]
            lines += event_search.run(S, side) + [""]
            print("  ", side, title, flush=True)
    report.write_text("\n".join(lines), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
