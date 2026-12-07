r"""Score + R for trigger v2 (Aykut, 29 Nov 2026).

Score of a signal = the sum of the measured contributions (percentage points, signals/reports/htf-baglam.json) of the 4h / 1d context groups
present at it. A group counts only if it was measured on >= 100 signals and its last year points the same way (with >= the trigger's
last-year rate for a plus, <= for a minus); |contribution| < 2 points is ignored. NOTE: the weights come from the same 3 years.
Class: score < 5 SCALP, 5 ... 12 SCALP_SWING, >= 12 SWING.
Trade (Aykut's rule): entry = the trigger's entry (end of the 5-candle wait); stop = the signal's top (bottom) + the SFP room of the frame
(the 75th percentile of the measured SFP excursion, signals/reports/backtest2-uyumsuzluk.json); 1 R = entry -> stop.
  half closed at +0.5 R (+50 % on the margin) and the stop moved to the entry; the other half to 1 R (SCALP), 2 R (SCALP_SWING) or 3 R (SWING);
  100 candles at most, then the close; a candle touching the stop and a target counts as the stop. Net R = minus a 0.11 % round-trip fee.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence import rules_bridge as rb
from signals.divergence.backtest2 import closes
from signals.divergence.htf_measure import HTF, groups_of
from signals.divergence.measure import SHORT

REPORTS = Path(__file__).resolve().parents[1] / "reports"
TARGET = {"SCALP": 1.0, "SCALP_SWING": 2.0, "SWING": 3.0}
HALF_AT = 0.5
WINDOW = 100
FEE_PCT = 0.11


def weights() -> dict[str, dict[str, float]]:
    """{side name: {group: points}}."""
    res = json.loads((REPORTS / "htf-baglam.json").read_text(encoding="utf-8"))
    base_last = {"N.U": 0.29, "P.U": 0.26}          # the trigger's last-year rate (htf-baglam.md)
    out = {"N.U": {}, "P.U": {}}
    for key, d in res.items():
        side, level, group = key.split("|", 2)
        if level != "Grup" or d["n"] < 100 or d["last"] is None:
            continue
        diff = (d["with"] - d["without"]) * 100
        if abs(diff) < 2:
            continue
        if (diff > 0 and d["last"] >= base_last[side]) or (diff < 0 and d["last"] <= base_last[side]):
            out[side][group] = round(diff, 1)
    return out


def rooms() -> dict[str, dict[str, float]]:
    """{frame: {side name: SFP room %}} = the 75th percentile of the SFP excursion of the zone signals with a divergence (rule 1)."""
    res = json.loads((REPORTS / "backtest2-uyumsuzluk.json").read_text(encoding="utf-8"))["results"]
    out = {}
    for f in ("15m", "30m", "45m", "1h"):
        src = f if f != "45m" else "30m"          # backtest 2 had no 45m: the 30m room is used
        out[f] = {s: res[f"{src}|{s}|1. kural (RSI veya CVD)"]["sfp_p75"] for s in ("N.U", "P.U")}
    return out


def classify(score: float) -> str:
    return "SWING" if score >= 12 else "SCALP_SWING" if score >= 5 else "SCALP"


def score_of(groups: set[str], side_name: str, w: dict) -> tuple[float, list[tuple[str, float]]]:
    parts = [(g, w[side_name][g]) for g in sorted(groups) if g in w[side_name]]
    return round(sum(p for _, p in parts), 1), parts


def context(f: str, T: pd.DataFrame, j: int, ext: float, side: int) -> set[str]:
    when = closes(T)[j].timestamp()
    ltf = rb.tags(f, j, ext, side)
    htf = {h: rb.htf_tags(h, when, ext, side) for h in HTF}
    return groups_of(ltf, htf)[0]


def simulate(T: pd.DataFrame, e: int, ext: float, side: int, room_pct: float, cls: str) -> dict:
    """side SHORT (-1) / LONG (+1). Returns R (gross / net), the stop and target prices and the events."""
    h, l, c = T["high"].to_numpy(), T["low"].to_numpy(), T["close"].to_numpy()
    px = c[e]
    stop = ext * (1 + room_pct / 100) if side == SHORT else ext * (1 - room_pct / 100)
    risk = abs(px - stop)
    d_pct = risk / px * 100
    sgn = -1 if side == SHORT else 1
    half_px = px + sgn * HALF_AT * risk
    tgt_px = px + sgn * TARGET[cls] * risk
    half_done, stop_now, ev = False, stop, []
    for k in range(e + 1, min(e + 1 + WINDOW, len(T))):
        hit_stop = (h[k] >= stop_now) if side == SHORT else (l[k] <= stop_now)
        if hit_stop:          # cautious: the stop first on a candle that also reaches a target
            if not half_done:
                ev.append(("stop", k, stop_now))
                r = -1.0
            else:
                ev.append(("girişe dönüş", k, stop_now))
                r = 0.5 * HALF_AT + 0.5 * 0.0
            return {"r": r, "net": r - FEE_PCT / d_pct, "stop": stop, "half": half_px, "target": tgt_px, "risk_pct": d_pct, "events": ev, "end": k}
        reach = (l[k] <= half_px) if side == SHORT else (h[k] >= half_px)
        if not half_done and reach:
            half_done, stop_now = True, px
            ev.append(("yarısı +0,5R", k, half_px))
        if half_done and ((l[k] <= tgt_px) if side == SHORT else (h[k] >= tgt_px)):
            ev.append((f"hedef {TARGET[cls]:g}R", k, tgt_px))
            r = 0.5 * HALF_AT + 0.5 * TARGET[cls]
            return {"r": r, "net": r - FEE_PCT / d_pct, "stop": stop, "half": half_px, "target": tgt_px, "risk_pct": d_pct, "events": ev, "end": k}
    k = min(e + WINDOW, len(T) - 1)
    rest = sgn * (c[k] - px) / risk
    r = (0.5 * HALF_AT + 0.5 * max(rest, 0.0 if half_done else rest)) if half_done else rest
    ev.append(("süre doldu (100 mum)", k, c[k]))
    return {"r": r, "net": r - FEE_PCT / d_pct, "stop": stop, "half": half_px, "target": tgt_px, "risk_pct": d_pct, "events": ev, "end": k}
