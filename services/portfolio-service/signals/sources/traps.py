r"""Trap study core (signals/rules/TRAPS.md, Aykut 6 Dec 2026): estimated open shorts / longs by price, and the moments price crosses a zone
where many of them were opened (the openers are now trapped).

  build_flows(b5, ois)       per 5m bar: VWAP, the new shorts / longs (USD) and the closings, from the OI change and the aggressor side
  trap_events(b5, flows, ..) the trap moments at 15m closes, with the zone's trapped stock
  outcomes(events, b5, ..)   1R / 1.5R / 2R before the stop (zone middle) and the reaction, on the 5m bars after the event
Only data known at each 15m close is used: a 5m bar's OI change is OI(bar end) - OI(bar open), both stamped at or before the close.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

FINE = 0.0025                  # fine price slice (log), 0.25 %
BAR_S = 300
DAY_BARS = 288


def build_flows(b5: pd.DataFrame, ois: list[pd.Series], in_usd: list[bool] | None = None) -> pd.DataFrame:
    """b5: 5m bars (open, high, low, close, volume, buy_volume, sell_volume, quote_volume), index = bar open. ois: open interest series
    (snapshots, 5m), in BTC unless in_usd says USD (an inverse contract such as Bybit BTCUSD counts USD). A BTC series' change over the bar
    is turned into USD at the bar's VWAP; every change gets its side from b5's aggressor delta (for another venue's OI that is an
    approximation: its own flow is not in our data)."""
    in_usd = in_usd or [False] * len(ois)
    t0, t1 = b5.index, b5.index + pd.Timedelta(seconds=BAR_S)
    vol = b5.volume.to_numpy()
    vwap = np.where(vol > 0, b5.quote_volume.to_numpy() / np.where(vol > 0, vol, 1), b5.close.to_numpy())
    usd = np.zeros(len(b5))
    for s, is_usd in zip(ois, in_usd):
        s = s[~s.index.duplicated()].sort_index()
        a, b = s.reindex(t0).to_numpy(), s.reindex(t1).to_numpy()
        d = np.where(np.isnan(b - a), 0.0, b - a)
        usd += d if is_usd else d * vwap
    delta = (b5.buy_volume - b5.sell_volume).to_numpy()
    seller, buyer = delta < 0, delta > 0
    return pd.DataFrame({"vwap": vwap, "new_short": np.where((usd > 0) & seller, usd, 0.0), "new_long": np.where((usd > 0) & buyer, usd, 0.0),
                         "close_short": np.where((usd < 0) & buyer, -usd, 0.0), "close_long": np.where((usd < 0) & seller, -usd, 0.0)},
                        index=b5.index)


def trap_events(b5: pd.DataFrame, flows: pd.DataFrame, total_oi_usd: pd.Series, width: int = 10, tau_days: float = 14.0,
                cooldown_h: float = 24.0, merge_h: float = 1.0, mode: str = "exit", window_h: float = 24.0) -> pd.DataFrame:
    """The trap moments (signals/rules/TRAPS.md 2-3). width = zone width in fine slices (10 = 2.5 %); two grids, the second shifted by half a
    zone. total_oi_usd: the venue's total OI in USD, stamped at the snapshot time, for the size share.
    mode "exit": a 15m close leaves the zone (above its top: shorts trapped; below its bottom: longs trapped).
    mode "reclaim" (step 38): first a break the trapped side wanted, then the way back within window_h: a 15m close below the zone's bottom
    (its shorts in profit) and later a 15m close above its top -> long; a close above its top and later below its bottom -> short."""
    lp = np.log(flows.vwap.to_numpy())
    lc = np.log(b5.close.to_numpy())
    step = math.log(1 + FINE)
    lo = int(np.floor(min(lp.min(), lc.min()) / step)) - 2 * width
    n_bins = int(np.ceil(max(lp.max(), lc.max()) / step)) - lo + 2 * width
    vb = np.floor(lp / step).astype(int) - lo
    short, long_ = np.zeros(n_bins), np.zeros(n_bins)
    decay = math.exp(-BAR_S / (tau_days * 86400))
    ns, nl, cs, cl = (flows[c].to_numpy() for c in ("new_short", "new_long", "close_short", "close_long"))
    ends = b5.index + pd.Timedelta(seconds=BAR_S)
    is15 = (ends.minute % 15 == 0)
    last_fire: dict = {}
    last_up: dict = {}             # (grid, boundary) -> time of the last 15m close that crossed it upward
    last_down: dict = {}
    window = pd.Timedelta(hours=window_h)
    toi = total_oi_usd[~total_oi_usd.index.duplicated()].sort_index()
    toi_at = toi.reindex(toi.index.union(ends)).ffill().reindex(ends).to_numpy()
    rows = []
    prev_c = None
    for i in range(len(b5)):
        short *= decay
        long_ *= decay
        if ns[i] > 0:
            short[vb[i]] += ns[i]
        if nl[i] > 0:
            long_[vb[i]] += nl[i]
        if cs[i] > 0:
            tot = short.sum()
            if tot > 0:
                short *= max(0.0, 1 - cs[i] / tot)
        if cl[i] > 0:
            tot = long_.sum()
            if tot > 0:
                long_ *= max(0.0, 1 - cl[i] / tot)
        if not is15[i]:
            continue
        c = lc[i]
        if prev_c is not None and c != prev_c:
            for g, off in enumerate((0, width // 2)):
                # zone k of grid g covers fine slices [lo_k, lo_k + width), lo_k = k * width + off (relative to lo)
                # boundary b of grid g sits at fine slice b * width + off: the bottom of zone b and the top of zone b - 1
                if c > prev_c:      # crossing a zone's TOP upward: its shorts are trapped -> long
                    k0 = int(np.ceil((prev_c / step - lo - off) / width))
                    k1 = int(np.floor((c / step - lo - off) / width))
                    crossed = [k for k in range(k0, k1 + 1) if prev_c <= (k * width + off + lo) * step < c]
                    side, book = 1, short
                    ks = [k - 1 for k in crossed]           # the zone whose top is that boundary
                    if mode == "reclaim":                   # ... after a close below that zone's bottom (boundary k) within the window
                        ks = [k for k in ks if (g, k) in last_down and ends[i] - last_down[(g, k)] <= window]
                    for k in crossed:
                        last_up[(g, k)] = ends[i]
                else:               # crossing a zone's BOTTOM downward: its longs are trapped -> short
                    k0 = int(np.ceil((c / step - lo - off) / width))
                    k1 = int(np.floor((prev_c / step - lo - off) / width))
                    crossed = [k for k in range(k0, k1 + 1) if c < (k * width + off + lo) * step <= prev_c]
                    side, book = -1, long_
                    ks = list(crossed)
                    if mode == "reclaim":                   # ... after a close above that zone's top (boundary k + 1) within the window
                        ks = [k for k in ks if (g, k + 1) in last_up and ends[i] - last_up[(g, k + 1)] <= window]
                    for k in crossed:
                        last_down[(g, k)] = ends[i]
                for k in ks:
                    a = k * width + off
                    if a < 0 or a + width > n_bins:
                        continue
                    key = (g, k, side)
                    if key in last_fire and (ends[i] - last_fire[key]) < pd.Timedelta(hours=cooldown_h):
                        continue
                    stock = float(book[a:a + width].sum())
                    if stock <= 0:
                        continue
                    last_fire[key] = ends[i]
                    bottom, top = math.exp((a + lo) * step), math.exp((a + width + lo) * step)
                    rows.append({"time": ends[i], "bar": i, "side": side, "grid": g, "bottom": bottom, "top": top, "mid": math.sqrt(bottom * top),
                                 "entry": float(b5.close.iloc[i]), "stock": stock, "share": stock / toi_at[i] if toi_at[i] > 0 else np.nan})
        prev_c = c
    E = pd.DataFrame(rows)
    if not len(E):
        return E
    # the two grids overlap: of the same side within merge_h, keep the larger stock
    E = E.sort_values(["side", "time", "stock"], ascending=[True, True, False]).reset_index(drop=True)
    keep = np.ones(len(E), dtype=bool)
    for s in (1, -1):
        idx = np.flatnonzero(E.side.to_numpy() == s)
        last_t, last_j = None, None
        for j in idx:
            t = E.time.iloc[j]
            if last_t is not None and (t - last_t) < pd.Timedelta(hours=merge_h):
                if E.stock.iloc[j] > E.stock.iloc[last_j]:
                    keep[last_j] = False
                    last_t, last_j = t, j
                else:
                    keep[j] = False
                continue
            last_t, last_j = t, j
    return E[keep].sort_values("time").reset_index(drop=True)


def first_hits(high: np.ndarray, low: np.ndarray, start: np.ndarray, entry: np.ndarray, risk: np.ndarray, side: np.ndarray,
               targets=(1.0, 1.5, 2.0), horizon: int = 3 * DAY_BARS, chunk: int = 4000) -> dict:
    """For trades entered at the close of bar start[k] (5m index): did each target (in R) come before the stop (entry - side * risk),
    within `horizon` bars? Same bar: stop first. Also the reaction: the largest favourable move (in % of entry) before the stop or the
    horizon. Returns arrays."""
    n = len(start)
    out = {f"t{t}": np.zeros(n, dtype=bool) for t in targets}
    out["react"] = np.zeros(n)
    out["stopped"] = np.zeros(n, dtype=bool)
    N = len(high)
    for c0 in range(0, n, chunk):
        sl = slice(c0, min(n, c0 + chunk))
        st = start[sl]
        idx = st[:, None] + 1 + np.arange(horizon)[None, :]
        valid = idx < N
        idx = np.minimum(idx, N - 1)
        H, L = high[idx], low[idx]
        e, r, s = entry[sl][:, None], risk[sl][:, None], side[sl][:, None]
        fav = np.where(s > 0, H - e, e - L) / r                 # in R
        adv = np.where(s > 0, e - L, H - e) / r
        stop_hit = (adv >= 1) & valid
        first_stop = np.where(stop_hit.any(axis=1), stop_hit.argmax(axis=1), horizon)
        before = np.arange(horizon)[None, :] < first_stop[:, None]
        fv = np.where(before & valid, fav, -np.inf)
        for t in targets:
            hit = fv >= t
            out[f"t{t}"][sl] = hit.any(axis=1)
        best = fv.max(axis=1)
        out["react"][sl] = np.where(np.isfinite(best), best, 0.0) * risk[sl] / entry[sl] * 100
        out["stopped"][sl] = first_stop < horizon
    return out
