r"""Step 19 (Aykut, 4 Dec 2026): M6-04 as a daily context filter - no long while a 21-day fake reclaim is active.

Algorithm = the one accepted in step 18 (v1 + H + HL with OI + M2 golden + M1 Monday; source trades with our divergence at 2x).
Fake reclaim on BTC perp daily (M6-04): after a drop >= 10 % from the 30-day high with a close under the 21-day mean, the first close above
it; a close back under it within K days starts the window. The window ends at the first of: a low under the drop's low (the move came),
a daily close back above the 21-day mean, or 20 days. Long trades entered inside a window are dropped (shorts unchanged).
Accepted only if BOTH the win rate and the total R improve in the last 3 years AND in the last year.

  .\venv\Scripts\python.exe -m signals.sources.combine4     -> signals/reports/adim19-m6-04.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame, load_5m
from signals.divergence import step11_third as s11
from signals.divergence.measure import LONG
from signals.divergence.step10_cvd import current
from signals.divergence.step13_long import hl_signals, long_trades
from signals.live import v1
from signals.sources.combine import tags
from signals.sources.combine2 import div_at
from signals.sources.m1_monday import day_vwap, ranges, trades as monday_trades
from signals.sources.m2_rules import fib_setups
from signals.sources import filters
from signals.sources.plans import CHOSEN_FRONT, plan_with_front, trades as plan_trades

REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim19-m6-04.md"


def windows(Dd: pd.DataFrame, k_back: int, drop: float = 0.10) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """[start, end) of each active fake-reclaim window, as times (the start = the close of the fall-back day)."""
    c, l = Dd.close.to_numpy(), Dd.low.to_numpy()
    ma = Dd.close.rolling(21).mean().to_numpy()
    hi30 = Dd.high.rolling(30).max().to_numpy()
    step = pd.Timedelta(days=1)
    out, armed, low_i = [], False, None
    for i in range(30, len(Dd) - 1):
        if c[i] / hi30[i] - 1 <= -drop and c[i] < ma[i]:
            armed, low_i = True, l[i - 30:i + 1].min()
        if armed and c[i] > ma[i] and c[i - 1] <= ma[i - 1]:
            armed = False
            bk = next((j for j in range(i + 1, min(len(Dd), i + 1 + k_back)) if c[j] < ma[j]), None)
            if bk is None:
                continue
            end = min(len(Dd) - 1, bk + 20)
            for j in range(bk + 1, min(len(Dd), bk + 21)):
                if l[j] < low_i or c[j] > ma[j]:
                    end = j
                    break
            out.append((Dd.index[bk] + step, Dd.index[end] + step))
    return out


def summary(T: pd.DataFrame) -> str:
    pnl = T.r * T["size"]
    return f"{len(T)} · kazanan %{100 * (T.r > 0).mean():.1f} · {pnl.sum():+.1f}R"


def algorithm_trades(variant: str = "G", wick_on: frozenset | None = None, opposite: bool = False, oi_lag: str = "5min",
                     m2_div: str = "before") -> tuple[pd.DataFrame, pd.DataFrame]:
    """(trades of the research algorithm: time, r, long, src, size, exitTime, riskPct (stop distance, % of the entry), opened;
    perp 5m bars).
    variant: "G" (default since 7 Dec 2026, step 48: C + N-54, the live engine's rules; N-36 dropped, its edge was a look-ahead),
    "F" (7 Dec 2026: E + N-54, a trade whose signal candle's body is at most 25 % of its range is sized x 1.5),
    "E" (6 Dec 2026: C + N-36, a trade decided within 24 h after an opposite-direction decision of the algorithm is
    sized x 1.5), "C" (6 Dec 2026: B + the wick filter N-25 on every setup), "D" (step 35: C with the big accounts' ratio judged
    against its own last 30 days instead of the fixed level), "B" (5 Dec 2026: far plan + naked-POC filter on v1 + big
    accounts' ratio on v1 / H), "A" (naked POC only), "" (none).
    wick_on: the setups N-25 acts on in C / D / E (None = all; step 45 tries {"v1", "M1 Pazartesi"}). opposite: N-36 sizing on any variant
    (step 45: D + N-36). oi_lag (step 49, default 5 min as the live engine): an OI value is used only this long after its stamp. m2_div (step 49): where M2 golden's x2
    divergence is read: "fill" (the fill candle, known only at its close, after the limit order filled), "before" (the last candle closed
    before the fill; default since step 50, accepted 7 Dec 2026, as the live engine) or "none" (step 49)."""
    wk = lambda name: variant in ("C", "D", "E", "F", "G") and (wick_on is None or name in wick_on)     # noqa: E731
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    D, H, L5 = F["15m"], F["1h"], F["5m"]
    vw = day_vwap(bars5, D.index)
    G = pd.DataFrame(fib_setups(D, F["4h"], "4h", vw.to_numpy(), 0.382, "avg2.5", 8.7, hold=True, tp1=False))   # improvement 1 (B), 5 Dec 2026
    if m2_div == "none" or not len(G):
        G["div"] = False
    else:
        G["div"] = div_at(D, L5, G.fillTime - (pd.Timedelta("15min") if m2_div == "before" else pd.Timedelta(0)), G.side)
    M = pd.DataFrame(monday_trades(D, vw, ranges(D, 0), 0.114, 0.214, 1.5, 0, min_range=3.0, be_lock=0.15))   # improvement 2 (V2)
    M = M[M.time.dt.day_of_week.isin({1, 2, 3})].reset_index(drop=True)
    M["div"] = div_at(D, L5, M.wick, M.side)
    is_short = lambda s: str(s).upper() not in ("LONG", "1")     # noqa: E731
    # N-25 (step 31): the signal candle's wick on the trade's side >= half its range -> no trade
    if wk("M2 golden"):
        G = G[~filters.wick_drop(D, G.time, G.side.map(is_short))].reset_index(drop=True)
    if wk("M1 Pazartesi"):
        M = M[~filters.wick_drop(D, M.time, M.side.map(is_short))].reset_index(drop=True)
    funding = v1.funding_series()
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]) + pd.Timedelta(oi_lag))
    js_v1, js_h = current(F, bars5, funding)
    js_hl = hl_signals(F, funding, lambda f: f <= 0)
    if wk("HL"):
        js_hl = [j for j, d in zip(js_hl, filters.wick_drop(H, H.index[js_hl], np.zeros(len(js_hl), dtype=bool))) if not d]
    # the OI confirmation acts on the signals, before the one-at-a-time choice (until 5 Dec evening it acted after it, as a filter
    # on the trades of the unfiltered list: a signal without OI confirmation could block a confirmed one)
    tg = tags(bars5, F, "1h", js_hl, LONG, oi)
    ok_hl = set(tg[tg.oi.fillna(False).astype(bool)].time)
    hl = plan_trades(H, [j for j in js_hl if H.index[j] in ok_hl], 1.547, *plan_with_front(None), side=1)   # HL keeps the far plan (step 4)
    # v1 / H: the far plan (profit first) and the entry filters of 5 Dec 2026 (variant A: naked daily POC near a v1 entry; B adds the big
    # accounts' ratio on v1 / H). CHOSEN_FRONT (step 3, S2) stays available but is None: the filters reach the win rate without its cost.
    # The filters act on the SIGNALS, before the one-trade-at-a-time choice (a filtered signal is never taken, so it does not block the
    # next one; the live engine does the same). Until 5 Dec evening they acted after it, which let a filtered trade block later ones.
    pk = filters.naked_pocs(bars5) if variant in ("A", "B", "C", "D", "E", "F", "G") else None

    def keep(Dx: pd.DataFrame, js: list[int], is_v1: bool) -> list[int]:
        name = "v1" if is_v1 else "H"
        if variant not in ("A", "B", "C", "D", "E", "F", "G") or not js:
            return js
        t, px = Dx.index[js], Dx["close"].to_numpy()[js]
        drop = np.zeros(len(js), dtype=bool)
        if is_v1:
            drop |= filters.npoc_distance(t, px, pk) <= filters.NPOC_CUT
        if variant in ("B", "C", "E", "F", "G"):
            drop |= filters.ls_top_at(t) <= filters.LSTOP_CUT
        if variant == "D":
            drop |= filters.ls_top_low(t)
        if wk(name):
            drop |= filters.wick_drop(Dx, t, np.ones(len(js), dtype=bool))        # v1 / H are shorts
        return [j for j, d in zip(js, drop) if not d]

    vh = pd.concat([plan_trades(D, keep(D, js_v1, True), s11.V1_ROOM, *plan_with_front(CHOSEN_FRONT)).assign(src="v1"),
                    plan_trades(H, keep(H, js_h, False), v1.H_ROOM, *plan_with_front(CHOSEN_FRONT)).assign(src="H")]).reset_index(drop=True)
    is_long = lambda s: str(s).upper() in ("LONG", "1")          # noqa: E731
    X = pd.concat([
        vh[["time", "r", "exitTime", "riskPct"]].assign(long=False, src=vh.src, size=1.0),
        hl[["time", "r", "exitTime", "riskPct"]].assign(long=True, src="HL", size=1.0),
        G.assign(long=G.side.map(is_long), src="M2 golden", size=np.where(G["div"], 2.0, 1.0),
                 riskPct=100 * (G.avg - G.stopPx).abs() / G.avg)[["time", "r", "long", "src", "size", "exitTime", "riskPct"]],
        M.assign(long=M.side.map(is_long), src="M1 Pazartesi", size=np.where(M["div"], 2.0, 1.0),
                 riskPct=M.stopPct)[["time", "r", "long", "src", "size", "exitTime", "riskPct"]],
    ]).sort_values("time").reset_index(drop=True)
    # when the trade opened (known from then on): the signal close; M2 golden at the close of its first fill's candle
    step = X.src.map(lambda s: pd.Timedelta("1h") if s in filters.HOUR_SETUPS else pd.Timedelta("15min"))
    fill = X.time.map(G.set_index("time").fillTime.groupby(level=0).first()) if len(G) else pd.Series(pd.NaT, index=X.index)
    X["opened"] = np.where(X.src == "M2 golden", fill + pd.Timedelta("15min"), X.time + step)
    X["opened"] = pd.to_datetime(X["opened"], utc=True)
    if variant in ("E", "F") or opposite:  # N-36 (steps 39-40): sizing only, the trades themselves are those of C
        X["size"] = X["size"] * np.where(filters.opposite_recent(X), filters.OPP_BOOST, 1.0)
    if variant in ("F", "G"):       # N-54 (steps 43-45): sizing only, multiplies with N-36 (G: without N-36, step 48)
        X["size"] = X["size"] * np.where(filters.small_body(X, D, H), filters.BODY_BOOST, 1.0)
    return X, bars5


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    D, H, L5 = F["15m"], F["1h"], F["5m"]
    end = D.index[-1]
    vw = day_vwap(bars5, D.index)
    G = pd.DataFrame(fib_setups(D, F["4h"], "4h", vw.to_numpy(), 0.382, "avg2.5", 8.7))
    G["div"] = div_at(D, L5, G.fillTime, G.side)
    M = pd.DataFrame(monday_trades(D, vw, ranges(D, 0), 0.114, 0.214, 1.5, 0, min_range=3.0, be_lock=0.15))   # improvement 2 (V2)
    M = M[M.time.dt.day_of_week.isin({1, 2, 3})].reset_index(drop=True)
    M["div"] = div_at(D, L5, M.wick, M.side)
    funding = v1.funding_series()
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    js_v1, js_h = current(F, bars5, funding)
    js_hl = hl_signals(F, funding, lambda f: f <= 0)
    t_hl = long_trades(H, js_hl, 1.547, 5.0).merge(tags(bars5, F, "1h", js_hl, LONG, oi)[["time", "oi"]], on="time", how="left")
    is_long = lambda s: str(s).upper() in ("LONG", "1")          # noqa: E731
    X = pd.concat([
        s11.trades(D, js_v1, s11.V1_ROOM)[["time", "r"]].assign(long=False, src="v1", size=1.0),
        s11.trades(H, js_h, v1.H_ROOM)[["time", "r"]].assign(long=False, src="H", size=1.0),
        t_hl[t_hl.oi.fillna(False).astype(bool)][["time", "r"]].assign(long=True, src="HL", size=1.0),
        G.assign(long=G.side.map(is_long), src="M2 golden", size=np.where(G["div"], 2.0, 1.0))[["time", "r", "long", "src", "size"]],
        M.assign(long=M.side.map(is_long), src="M1 Pazartesi", size=np.where(M["div"], 2.0, 1.0))[["time", "r", "long", "src", "size"]],
    ]).sort_values("time").reset_index(drop=True)
    Dd = frame(bars5, "1d")
    last1 = end - pd.Timedelta(days=365)
    lines = ["# Adım 19: M6-04 günlük bağlam süzgeci — sahte 21 günlük geri alma varken long yok", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             f"Algoritmadaki long işlemler: {int(X.long.sum())} / {len(X)} (HL {int((X.src == 'HL').sum())}, M2 golden long "
             f"{int(((X.src == 'M2 golden') & X.long).sum())}, M1 Pazartesi long {int(((X.src == 'M1 Pazartesi') & X.long).sum())}).", "",
             "| süzgeç | pencere sayısı (3 yıl) | elenen long | son 3 yıl | son 1 yıl |", "|---|---|---|---|---|",
             f"| yok (Adım 18, bugün) | — | — | {summary(X)} | {summary(X[X.time >= last1])} |"]
    for k in (3, 5, 8):
        W = windows(Dd, k)
        inside = np.zeros(len(X), dtype=bool)
        for a, b in W:
            inside |= (X.time >= a).to_numpy() & (X.time < b).to_numpy()
        drop = inside & X.long.to_numpy()
        Y = X[~drop]
        gone = X[drop]
        lines.append(f"| {k} günde geri iniş | {len(W)} | {len(gone)} (kazanan {int((gone.r > 0).sum())}, {float((gone.r * gone['size']).sum()):+.1f}R) | "
                     f"{summary(Y)} | {summary(Y[Y.time >= last1])} |")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
