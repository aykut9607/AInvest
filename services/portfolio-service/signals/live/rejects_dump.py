r"""Data dump (12 Dec 2026, read-only research helper; changes nothing in the engine): which candidate signals of signals/live/algo.py
were rejected, and by what.

  - filter rejects: algo.build is run with every filter off (all candidates), then with one filter on at a time; a candidate that a
    filter removes is rejected by it (a candidate can be rejected by more than one). Filters: WICK (N-25 signal-candle wick), VPROFILE
    (v1 volume-profile veto), NPOC (v1 naked daily POC within 1.86 %), LS (v1 / H big accounts' long/short <= 1.351), OI (HL: OI fell
    with the price).
  - SLOT_BUSY: a plan that passed every filter but was not opened because the same slot was still open (replay.play, the live rule).
  - each rejected plan is also played alone (as if it had been opened, IQ 100) for its would-be result.

  .\venv\Scripts\python.exe -m signals.live.rejects_dump local      -> stored data, last 3 years (rows tagged 1y / 3y)
  python -m signals.live.rejects_dump live 2026-12-07T10:13          -> Binance live feed since that time (the live engine's period)
Writes rejects-<mode>.csv next to this file's reports folder (signals/reports/veri-2026-12-12/).
"""

from __future__ import annotations

import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import signals.sources.combine as combine
from signals.live import algo, v1
from signals.live.replay import play
from signals.sources import filters

OUT = Path(__file__).resolve().parents[1] / "reports" / "veri-2026-12-12"
FILTERS = ("WICK", "VPROFILE", "NPOC", "LS", "OI")
ORIG = {"WICK": filters.wick_drop, "VPROFILE": v1.volume_profile_hits, "NPOC": filters.npoc_distance, "LS": filters.LSTOP_CUT,
        "OI": combine.tags}


def _tags_oi_on(*args, **kwargs):
    d = ORIG["OI"](*args, **kwargs).copy()
    d["oi"] = True
    return d


def set_filters(on: set[str]) -> None:
    filters.wick_drop = ORIG["WICK"] if "WICK" in on else (lambda G, times, short: np.zeros(len(times), dtype=bool))
    v1.volume_profile_hits = ORIG["VPROFILE"] if "VPROFILE" in on else (lambda bars5, js: set())
    filters.npoc_distance = ORIG["NPOC"] if "NPOC" in on else (lambda times, prices, pk: np.full(len(prices), 1.0))
    filters.LSTOP_CUT = ORIG["LS"] if "LS" in on else -np.inf
    combine.tags = ORIG["OI"] if "OI" in on else _tags_oi_on


def key(p) -> tuple:
    return int(p.time), p.direction, round(float(p.entry), 2), (p.evidence or {}).get("slot", (p.evidence or {}).get("rule"))


def rule_of(p) -> str:
    ev = p.evidence or {}
    return ev.get("rule") or str(ev.get("slot", "?")).split(" 1")[0].split(" 2")[0]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    mode = sys.argv[1] if len(sys.argv) > 1 else "local"
    if mode == "live":
        from signals.live.run_v1 import PerpFeed
        feed = PerpFeed()
        feed.refresh(datetime.now(timezone.utc))
        feed.refresh_funding()
        feed.refresh_positioning()
        F, bars5, funding, oi, ls = feed.frames(), feed.exchange_bars(), feed.funding, feed.oi, feed.ls
        since = pd.Timestamp(sys.argv[2], tz="UTC")
        one_year = since
    else:
        from signals.data.perp_frames import frame, load_5m
        bars5 = load_5m("BTCBN")
        F = v1.frames_of(bars5)
        F["4h"] = frame(bars5, "4h")
        funding, oi, ls = v1.funding_series(), algo.oi_series(), algo.ls_series()
        end = F["15m"].index[-1]
        since, one_year = end - pd.Timedelta(days=1095), end - pd.Timedelta(days=365)
    D = F["15m"]

    def run(on: set[str]) -> dict:
        set_filters(on)
        try:
            return {key(p): p for p in algo.build(F, bars5, funding, oi, ls, since) if p is not None and p.time >= since.timestamp()}
        finally:
            set_filters(set(FILTERS))

    everything = run(set())
    passed = run(set(FILTERS))
    reasons: dict[tuple, list[str]] = {}
    for f in FILTERS:
        kept = run({f})
        for k in everything:
            if k not in kept:
                reasons.setdefault(k, []).append(f)
    print(f"candidates {len(everything)}, passed all filters {len(passed)}, rejected by a filter {len(reasons)}", flush=True)

    t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy().astype(float)
    cols = [D[c].to_numpy() for c in ("open", "high", "low", "close")]

    def series_from(start: float) -> dict:
        m = t >= start - 900
        return {v1.ASSET: (t[m], *(c[m] for c in cols))}

    opened = play(list(passed.values()), series_from(since.timestamp()), iq=100)
    opened_keys = {(int(x["time"]), x["direction"], round(float(x["entry"]), 2)) for x in opened}
    for k, p in passed.items():
        if (int(p.time), p.direction, round(float(p.entry), 2)) not in opened_keys:
            reasons.setdefault(k, []).append("SLOT_BUSY")

    rows = []
    for k, why in sorted(reasons.items(), key=lambda kv: kv[0][0]):
        p = everything.get(k) or passed[k]
        m = (t >= p.time - 900) & (t <= p.time + 20 * 86400)
        alone = play([p], {v1.ASSET: (t[m], *(c[m] for c in cols))}, iq=100)
        a = alone[0] if alone else {}
        rows.append({"time_utc": datetime.fromtimestamp(p.time, timezone.utc).strftime("%Y-%m-%d %H:%M"),
                     "period": "1y" if p.time >= one_year.timestamp() else "3y", "setup": rule_of(p), "direction": p.direction,
                     "entry": round(float(p.entry), 2), "stop": round(float(p.stop), 2), "rejected_by": "+".join(why),
                     "alone_result_R": None if a.get("resultR") is None else round(float(a["resultR"]), 3), "alone_exit": a.get("exit")})
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"rejects-{mode}.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["time_utc"], delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {path}", flush=True)
    if mode == "live":          # the plans that passed every filter, and whether the replay opened them
        for p in sorted(passed.values(), key=lambda p: p.time):
            o = (int(p.time), p.direction, round(float(p.entry), 2)) in opened_keys
            print("passed", datetime.fromtimestamp(p.time, timezone.utc).strftime("%Y-%m-%d %H:%M"), rule_of(p), p.direction, p.entry, p.stop,
                  "opened in replay" if o else "slot busy", flush=True)


if __name__ == "__main__":
    main()
