"""The divergence gate of the 4.4 algorithm (step 51, Aykut, 16 Dec 2026; research: signals/reports/ADIMLAR.md, "birleşik kural",
data in signals/reports/veri-2026-12-12/).

v1, M2 golden and M1 Pazartesi open only after a divergence in their direction ("first the divergence, then the trade"). H and HL already
require one in their own rule, so the gate leaves them alone. A plan passes when either
  (A) a divergence event armed within the last WINDOW (96 h) is still intact, or
  (B) its own 15m RSI / CVD divergence is there (M2 / M1: the x2 flag of step 50, `own=True`).

A divergence event: a closed 15m, 30m, 45m or 1h candle with BOTH an RSI and a CVD divergence (v1.divergence: rule 1 or rule 2, the rule 2
check read on the lower frame) whose extreme is a 1h turning point as far as known at that candle's close: its 5m extreme is the highest
(short) / lowest (long) point of its hour so far and beyond the previous hour's extreme. The event is armed at the candle's close and stays
valid while the price has not gone beyond that extreme since.

Every input is a closed candle at the decision: the hour is read from the 5m bars (an hour still forming is handled as live), the frames are
perp_frames.frame (a bar still forming is dropped). Audit of 13 Dec 2026 (BTC, last 3 years, IQ 100): 299 -> 216 trades, win rate 60.2 % ->
66.7 %, 9,274 $ -> 10,495 $; the live cut (data cut at every decision) gave the same answer for 225 of 225 plans.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from signals.divergence.backtest2 import closes
from signals.divergence.measure import LONG, SHORT
from signals.live import v1

WINDOW = 96 * 3600                       # seconds an event stays usable (48-120 h all passed the acceptance test; 96 h the best)
FRAMES = ("15m", "30m", "45m", "1h")
LOWER = {"1h": "30m", "45m": "15m", "30m": "15m", "15m": "5m"}          # where rule 2 of a divergence is confirmed
GATED = ("v1", "M2 golden", "M1 Pazartesi")


def _seconds(index) -> np.ndarray:
    return ((pd.DatetimeIndex(index) - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy().astype(float)


class Gate:
    """The divergence events of the frames F ("5m", "15m", "30m", "45m", "1h"), from candles closing after `since` (seconds; 0: all)."""

    def __init__(self, F: dict[str, pd.DataFrame], since: float = 0.0):
        five = F["5m"]
        self.t5, self.h5, self.l5 = _seconds(five.index), five["high"].to_numpy(), five["low"].to_numpy()
        self.hour = (self.t5 // 3600).astype(np.int64)
        self.run_high = pd.Series(self.h5).groupby(self.hour).cummax().to_numpy()
        self.run_low = pd.Series(self.l5).groupby(self.hour).cummin().to_numpy()
        self.hour_high = pd.Series(self.h5).groupby(self.hour).max().to_dict()
        self.hour_low = pd.Series(self.l5).groupby(self.hour).min().to_dict()
        self.events = {side: self._events(F, side, since) for side in (SHORT, LONG)}

    def _events(self, F: dict[str, pd.DataFrame], side: int, since: float) -> pd.DataFrame:
        rows = []
        for g in FRAMES:
            G = F[g]
            high, low = G["high"].to_numpy(), G["low"].to_numpy()
            c = np.arange(max(3, int(np.searchsorted(_seconds(G.index), since))), len(G))
            c = c[high[c] > high[c - 1]] if side == SHORT else c[low[c] < low[c - 1]]
            if not len(c):
                continue
            c = c[v1.divergence(G, F[LOWER[g]], c, "rsi", side) & v1.divergence(G, F[LOWER[g]], c, "cvd", side)]
            opened, closed = _seconds(G.index[c]), _seconds(closes(G)[c])
            first, end = np.searchsorted(self.t5, opened), np.searchsorted(self.t5, closed)
            for a, b, armed in zip(first, end, closed):
                if b <= a:
                    continue
                seg = self.h5[a:b] if side == SHORT else self.l5[a:b]
                pos = a + int(np.argmax(seg) if side == SHORT else np.argmin(seg))
                k = self.hour[pos]
                if k - 1 not in self.hour_high:
                    continue
                last = min(b, int(np.searchsorted(self.hour, k, side="right"))) - 1          # the hour's last 5m bar known at the close
                if side == SHORT:
                    turning = self.h5[pos] >= self.run_high[last] and self.h5[pos] > self.hour_high[k - 1]
                else:
                    turning = self.l5[pos] <= self.run_low[last] and self.l5[pos] < self.hour_low[k - 1]
                if turning:
                    rows.append((pos, self.h5[pos] if side == SHORT else self.l5[pos], armed))
        return pd.DataFrame(rows, columns=["pos", "extreme", "armed"]).sort_values("armed", kind="stable").reset_index(drop=True)

    def event_before(self, when: float, side: int) -> bool:
        """An event of this side armed in (when - WINDOW, when] whose extreme the price has not gone beyond up to `when`."""
        e = self.events[side]
        armed = e["armed"].to_numpy()
        i0, i1 = int(np.searchsorted(armed, when - WINDOW, side="left")), int(np.searchsorted(armed, when, side="right"))
        b = int(np.searchsorted(self.t5, when, side="left"))
        for pos, extreme in zip(e["pos"].to_numpy()[i0:i1], e["extreme"].to_numpy()[i0:i1]):
            a = int(pos) + 1
            if b <= a:
                return True
            if (side == SHORT and self.h5[a:b].max() <= extreme) or (side == LONG and self.l5[a:b].min() >= extreme):
                return True
        return False

    def passes(self, setup: str, when: float, side: int, own: bool = False) -> bool:
        return setup not in GATED or own or self.event_before(when, side)
