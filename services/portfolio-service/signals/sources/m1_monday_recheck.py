r"""M1 Monday range: recheck (Aykut: "high success + bad R = we computed or understood it wrong"). Non-losing ~71 % but R ~ 0.

Candidates, one at a time, on the main setup (first deviation 1.114–1.214, Tuesday–Thursday, stop at least 1.5 %):
  TP1 = Monday EQ (instead of the day's VWAP at the entry, often right next to the entry)
  carry the rest 14 days (instead of closing at Sunday's end; his "haftalık plan" swings)
  only wide Monday ranges (range >= the median, >= 3 %)
and their combinations.

  .\venv\Scripts\python.exe -m signals.sources.m1_monday_recheck     -> signals/reports/m1-pazartesi-kontrol.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.sources.m1_monday import day_vwap, ranges, trades

REPORT = Path(__file__).resolve().parents[1] / "reports" / "m1-pazartesi-kontrol.md"


def cell(T: pd.DataFrame) -> str:
    if T.empty:
        return "0"
    return (f"{len(T)} · TP1 %{100 * T.tp1.mean():.0f} · net %{100 * (T.r > 0).mean():.0f} · zararsız %{100 * (T.r > -0.25).mean():.0f} · "
            f"{T.r.sum():+.1f}R ({T.r.mean():+.2f})")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    vw = day_vwap(bars5, D.index)
    end = D.index[-1]
    R = ranges(D, 0)
    med = float((100 * (R.H - R.L) / R.L).median())
    variants = {"bugünkü (TP1 VWAP, hafta sonunda kapat)": {}, "TP1 = Monday EQ": {"tp1_mode": "eq"}, "kalanı 14 gün taşı": {"carry_days": 14},
                f"yalnız geniş aralık (≥ medyan %{med:.1f})": {"min_range": med}, "yalnız aralık ≥ %3": {"min_range": 3.0},
                "TP1 EQ + 14 gün": {"tp1_mode": "eq", "carry_days": 14}, "TP1 EQ + 14 gün + geniş aralık": {"tp1_mode": "eq", "carry_days": 14, "min_range": med}}
    lines = ["# M1 Pazartesi: yeniden kontrol", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "| çeşit | son 3 yıl | son 1 yıl |", "|---|---|---|"]
    for name, kw in variants.items():
        T = pd.DataFrame(trades(D, vw, R, 0.114, 0.214, 1.5, 0, **kw))
        T = T[T.time.dt.day_of_week.isin({1, 2, 3})]
        lines.append(f"| {name} | {cell(T)} | {cell(T[T.time >= end - pd.Timedelta(days=365)])} |")
        print(name, cell(T), flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
