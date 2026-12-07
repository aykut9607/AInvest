r"""Trigger v2 with a higher-frame trend filter (Aykut, 29 Nov 2026). Trigger frames 15m 30m 45m 1h (5m only confirms).

Trend at the entry (only what was known then):
  structure 4h / 1d: the last two CONFIRMED tops and bottoms of the frame's zigzag (4h 5 %, 1d 10 %): both higher = up (HH + HL),
                     both lower = down (LH + LL), otherwise range.
  EMA200 4h / 1d:    the last CLOSED candle of the frame above its EMA 200 = up, below = down.
Filters: "with the trend" = N.U only in a down trend, P.U only in an up trend; "not against" = also in a range.
"Against the trend" is measured too (the trades the filter removes).
Reported per filter: success (worked = X % from the entry before a close beyond the top; 15m 1.5, 30m 2, 45m 2.5, 1h 3 %) over 3 years and
the last year, the number of trades, and how many real tops / bottoms were caught.

  .\venv\Scripts\python.exe -m signals.divergence.trend_filter     -> signals/reports/trend-filtresi.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest1 import moment_of
from signals.divergence.backtest2 import closes
from signals.divergence.measure import LONG, SHORT
from signals.divergence.swings import TURN, zigzag, zigzag_confirmed
from signals.divergence.trigger_v2 import LAST_YEAR, LEGS, signals
from signals.divergence.turns import load

TRIGGERS = ("15m", "30m", "45m", "1h")
TURN_FRAMES = ("1h", "4h", "1d")
REPORT = Path(__file__).resolve().parents[1] / "reports" / "trend-filtresi.md"


def structure_state(H: pd.DataFrame, frame: str) -> tuple[pd.DatetimeIndex, np.ndarray]:
    """When the state changes (the close of each confirming candle) and the state from then on: +1 up, -1 down, 0 range."""
    pts = zigzag_confirmed(H["high"].to_numpy(), H["low"].to_numpy(), TURN[frame])
    ct = closes(H)
    tops, bots, times, states = [], [], [], []
    for i, kind, conf in pts:
        (tops if kind == 1 else bots).append(H["high"].iloc[i] if kind == 1 else H["low"].iloc[i])
        s = 0
        if len(tops) >= 2 and len(bots) >= 2:
            if tops[-1] > tops[-2] and bots[-1] > bots[-2]:
                s = 1
            elif tops[-1] < tops[-2] and bots[-1] < bots[-2]:
                s = -1
        times.append(ct[conf])
        states.append(s)
    return pd.DatetimeIndex(times), np.array(states)


def state_at(times: pd.DatetimeIndex, states: np.ndarray, when: pd.DatetimeIndex) -> np.ndarray:
    k = times.searchsorted(when, side="right") - 1
    return np.where(k >= 0, states[np.maximum(k, 0)], 0)


def ema_state(H: pd.DataFrame, when: pd.DatetimeIndex, length: int = 200) -> np.ndarray:
    ema = H["close"].ewm(span=length, adjust=False).mean().to_numpy()
    c = H["close"].to_numpy()
    k = closes(H).searchsorted(when, side="right") - 1          # the last candle closed by then
    s = np.sign(c[np.maximum(k, 0)] - ema[np.maximum(k, 0)])
    return np.where(k >= length, s, 0)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(TRIGGERS) | set(LEGS) | set(TURN_FRAMES) | {"5m", "30m", "15m", "4h", "1d"}}
    struct = {s: structure_state(frames[s], s) for s in ("4h", "1d")}

    def trend(kind: str, T: pd.DataFrame, entry: np.ndarray) -> np.ndarray:
        when = closes(T)[entry]
        if kind.startswith("yapı"):
            t, s = struct[kind.split()[1]]
            return state_at(t, s, when)
        return ema_state(frames[kind.split()[1]], when)

    filters = {"filtre yok": None}
    for kind in ("yapı 4h", "yapı 1d", "EMA200 4h", "EMA200 1d"):
        filters[f"{kind}: trend yönünde"] = (kind, "with")
        if kind.startswith("yapı"):
            filters[f"{kind}: trende karşı değil"] = (kind, "not_against")
        filters[f"{kind}: TRENDE KARŞI (filtrenin attığı)"] = (kind, "against")

    five = frames["5m"]
    tops = {}
    for top in TURN_FRAMES:
        F = frames[top]
        pts = zigzag(F["high"].to_numpy(), F["low"].to_numpy(), TURN[top])
        for side in (SHORT, LONG):
            tops[(top, side)] = [m for m in (moment_of(F, five, i, side == SHORT) for i, k in pts if (k == 1) == (side == SHORT)) if m is not None]

    lines = ["# Tetik v2 + trend filtresi (tetik dilimleri 15m, 30m, 45m, 1h)", "",
             "Başarılı = girişten X % (15m %1,5, 30m %2, 45m %2,5, 1h %3), sinyalin tepesi dışında kapanıştan önce. Trend girişte bilinen veriyle: "
             "yapı = son iki onaylanmış tepe ve dip (HH+HL yükseliş, LH+LL düşüş, diğer yatay); EMA200 = son kapanmış mum EMA200'ün üstünde / altında. "
             "'Trend yönünde': N.U yalnız düşüşte, P.U yalnız yükselişte. Yakalama: gerçek tepe/dipin tam anını içeren tetik mumunda işlem alındı mı.", "",
             "| Filtre | N.U 3 yıl | N.U son 1 yıl | P.U 3 yıl | P.U son 1 yıl | yakalanan 1h / 4h / 1d tepe | yakalanan 1h / 4h / 1d dip |",
             "|---|---|---|---|---|---|---|"]
    for label, spec in filters.items():
        cells, cover = [], {}
        for side in (SHORT, LONG):
            want = -1 if side == SHORT else 1

            def keep(T, entry, spec=spec, want=want):
                if spec is None:
                    return np.ones(len(entry), dtype=bool)
                kind, how = spec
                st = trend(kind, T, entry)
                return {"with": st == want, "not_against": st != -want, "against": st == -want}[how]

            w = n = wl = nl = 0
            taken = {}
            for f in TRIGGERS:
                r = signals(f, frames, side, keep)
                last = r["time"] >= LAST_YEAR
                w += int(r["worked"].sum()); n += len(r["worked"])
                wl += int(r["worked"][last].sum()); nl += int(last.sum())
                taken[f] = set(r["signal"].tolist())
            cells += [f"%{100 * w / n:.0f} ({n})" if n else "–", f"%{100 * wl / nl:.0f} ({nl})" if nl else "–"]
            cov = []
            for top in TURN_FRAMES:
                ms = tops[(top, side)]
                hit = np.zeros(len(ms), dtype=bool)
                for f in TRIGGERS:
                    T = frames[f]
                    hit |= np.array([(T.index.searchsorted(m, side="right") - 1) in taken[f] for m in ms])
                cov.append(f"%{100 * hit.mean():.0f}")
            cover[side] = " / ".join(cov)
        lines.append(f"| {label} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} | {cover[SHORT]} | {cover[LONG]} |")
        print("  ", label, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
