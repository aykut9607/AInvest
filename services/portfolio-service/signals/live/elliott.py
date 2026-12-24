"""Elliott Wave setup for the 4.4 algorithm (Aykut, 23 Dec 2026).

0-4 impulse counts on 1h (ATR x 1.5 zigzag, fit >= 40): wave 4 confirmed, wave 5 expected.
Entry at the 15m bar that closes after the 1h confirmation bar, only when a 15m RSI divergence
is present (lookback 20 bars). Stop beyond wave 4 with 0.5 % room, far plan, 100 x 1h hold.

3-year replay (standalone): 27 trades, 55.6 % win, +13.8R.
Motor + EW: 243 trades, 65.4 % win, +145.0R, $5,612 (IQ 50), DD 7.5 %.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from signals.patterns.elliott import UP, impulse_counts
from signals.sources.ev_elliott import candles
from signals.structure.zigzag import zigzag
from signals.live import plan as planning, v1

MULT = 1.5
MIN_FIT = 40
ROOM_PCT = 0.5
HOLD_H = 100
RSI_PERIOD = 14
RSI_LOOKBACK = 20
RSI_ZONE = 5

ASSET = v1.ASSET
KIND = v1.KIND


def _rsi(close: np.ndarray) -> np.ndarray:
    d = np.diff(close, prepend=close[0])
    up, dn = np.maximum(d, 0.0), np.maximum(-d, 0.0)
    ru = pd.Series(up).ewm(span=RSI_PERIOD, adjust=False).mean().to_numpy()
    rd = pd.Series(dn).ewm(span=RSI_PERIOD, adjust=False).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(rd == 0, 100.0, 100.0 - 100.0 / (1.0 + ru / rd))


def _has_rsi_div(rsi_arr: np.ndarray, price_arr: np.ndarray, idx: int, direction: str) -> bool:
    if idx < RSI_LOOKBACK + 2 or idx >= len(rsi_arr):
        return False
    zone = slice(max(0, idx - RSI_ZONE), idx + 1)
    if direction == UP:
        recent_idx = zone.start + int(np.argmin(price_arr[zone]))
        prev = slice(max(0, recent_idx - RSI_LOOKBACK), max(0, recent_idx - 2))
        if prev.stop <= prev.start:
            return False
        prev_idx = prev.start + int(np.argmin(price_arr[prev]))
        return bool(price_arr[recent_idx] < price_arr[prev_idx] and rsi_arr[recent_idx] > rsi_arr[prev_idx])
    else:
        recent_idx = zone.start + int(np.argmax(price_arr[zone]))
        prev = slice(max(0, recent_idx - RSI_LOOKBACK), max(0, recent_idx - 2))
        if prev.stop <= prev.start:
            return False
        prev_idx = prev.start + int(np.argmax(price_arr[prev]))
        return bool(price_arr[recent_idx] > price_arr[prev_idx] and rsi_arr[recent_idx] < rsi_arr[prev_idx])


def signals(H1: pd.DataFrame, D: pd.DataFrame, since: pd.Timestamp | None = None) -> list[planning.Plan]:
    q1h = pd.Timedelta("1h")
    epoch = pd.Timestamp(0, tz="UTC")
    h1_close_ts = ((H1.index + q1h - epoch) // pd.Timedelta("1s")).to_numpy().astype(float)
    t_15m = ((D.index - epoch) // pd.Timedelta("1s")).to_numpy().astype(float)
    d_close = D["close"].to_numpy()
    d_high = D["high"].to_numpy()
    d_low = D["low"].to_numpy()
    rsi_15m = _rsi(d_close)

    pts = zigzag(candles(H1), MULT)
    imps = impulse_counts(pts)

    out: list[planning.Plan] = []
    seen: set[int] = set()
    hold_sec = HOLD_H * 3600

    for c in imps:
        if c.complete or c.wave5_zone is None or c.fit < MIN_FIT:
            continue
        key = c.points[-1].index
        if key in seen:
            continue
        seen.add(key)
        if c.known_at >= len(h1_close_ts):
            continue

        ts = h1_close_ts[c.known_at]
        j = int(np.searchsorted(t_15m, ts, side="left"))
        if j >= len(d_close):
            continue

        price_arr = d_low if c.direction == UP else d_high
        if not _has_rsi_div(rsi_15m, price_arr, j, c.direction):
            continue

        entry_time = float(t_15m[j]) + 900.0
        if since is not None and entry_time <= since.timestamp():
            continue

        side = 1 if c.direction == UP else -1
        px = float(d_close[j])
        w4 = c.points[4].price
        stop = w4 * (1 - side * ROOM_PCT / 100)
        risk = abs(px - stop)
        if risk <= 0:
            continue

        sp = 100 * risk / px
        # the stop follows 1.5R behind the target taken, so 3.5R after 5R; the far plan's 3R was measured worse by 0.2R (ADIMLAR.md, step 52)
        targets = [(1.5, 30), (3.0, 30), (5.0, 20), (8.0, 20)]
        steps = [{"zone": f"TP_{m}R", "price": round(px + side * m * risk, 2), "units": float(u),
                  "moves_stop": False, "stop_to": round(px if m == 1.5 else px + side * (m - 1.5) * risk, 2)}
                 for m, u in targets]
        steps.append({"zone": "TIME_LIMIT", "price": 0.0, "units": 0.0, "moves_stop": False, "at": entry_time + hold_sec})

        slot = f"EW 1h {key}"
        out.append(planning.Plan(
            ASSET, "LONG" if c.direction == UP else "SHORT", KIND, entry_time, 100.0,
            round(px, 2), round(stop, 2), round(sp, 3), planning.leverage_of(sp, KIND), steps,
            {"redrawn": False, "note": "EW"}, "1h",
            ["Elliott impulse 1h (wave 4\u21925)", "RSI uyumsuzlu\u011fu (15m)"],
            {"Elliott": {"points": 60.0, "frame": "1h", "rule": "Elliott|5 dalga|4. dalga onayı", "also": []},
             "RSI": {"points": 40.0, "frame": "15m", "rule": "RSI|uyumsuzluk|15m", "also": []}},
            {}, {"proven": False, "rule": "EW", "risk_percent": sp, "size": 1.0, "slot": slot}))

    return out
