r"""4.4 algorithm of 5 Dec 2026 for the live engine and its replay (signals/reports/ADIMLAR.md "SON HÂL"): the same signal code as the research
(`signals/sources/combine4.algorithm_trades`), turned into plans that `manage.Position` follows candle by candle.

  v1   15m short, S/R flip SFP + RSI/CVD divergence, volume-profile veto (step 1), stop room 0.911 % (step 4), far plan;
       filters (5 Dec): no trade with a naked daily POC within 1.86 %, none when the big accounts' long/short <= 1.351
  H    1h short (+ 30m CVD, step 9), stop room 1.747 %, far plan; big-accounts filter
  HL   1h long, funding <= 0, OI fell with the price (step 13 + 17), stop room 1.547 %, far plan
  M1   Monday range deviation (range >= 3 %, 1.114-1.214, stop >= 1.5 %, Tue-Thu): 50 % at TP1 (VWAP / EQ) -> stop entry + 0.15 %,
       25 % at the opposite side -> stop TP1, 25 % at its first deviation; a close back inside the range -> stop entry + 0.15 %; out at
       the week's end (improvement 2)
  M2   golden + 0.786 on 4h legs >= 8.7 %: two halves filled at 0.64 and 0.786 (no fill in the candle that confirmed the leg), stop the
       planned average +/- 2.5 %, all at 0.382 of the leg, out at the setup's end (14 days); no VWAP take-profit (improvement 1, plan B);
       each half is its own position (slot per leg and half), sized on the average's risk
  EW   Elliott Wave impulse completion on 4h (Aykut, 23 Dec 2026; `elliott`): 5 % zigzag, E-01..E-04 checked, counter-trend entry at close
       of wave 5 bar, stop = wave 5 extreme + 2 % room, far plan, 100-candle hold (~17 days; 300 caused overlapping DD); N-25 / N-54
       skipped (reversal candles differ from breakout ones); divergence gate skipped (the impulse IS the confirmation);
       3-year backtest: 19 trades, 73.7 % win, +13.9R (combined motor+EW: $5,725 IQ 50, DD 7.5 %)
Sizing: plan.ALGO_RISK (1.52 %) x the setup's WEIGHT (step 24, 5 Dec 2026 night) of the account per trade, M1 / M2 with our 15m RSI / CVD
divergence at the wick (M1) / on the candle before the fill (M2, step 50) x2, at most 3 % per trade (1.25 % flat until 5 Dec evening, then 1.85 % flat). Every function reads only candles closed by the decision.
Research rules in the engine (Aykut, 7 Dec 2026): N-25 on every setup, no trade when the signal candle's wick on the trade's side is at
least half its range (`filters.wick_drop`); N-54, a signal candle whose body is at most 25 % of its range sizes the trade x 1.5
(`filters.small_body`). The signal candle is the research's: v1 / M1 the 15m candle of the decision, H / HL the 1h one, M2 golden the
15m candle that confirmed the leg.
Divergence gate (step 51, Aykut, 16 Dec 2026; `div_gate`): v1, M2 and M1 open only after a divergence in their direction, an intact 1h
turning point with RSI + CVD divergence on 15m-1h within 96 h, or (M2 / M1) their own x2 divergence. H and HL require one already.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.divergence.measure import LONG, SHORT
from signals.live import elliott, plan as planning
from signals.live import v1

KIND = v1.KIND
V1_ROOM = v1.ROOM_PERCENT * 1.25          # step 4
HL_ROOM = 1.547
M1_LOCK = 0.15                            # % beyond the entry when M1's stop moves to "the entry"
# step 24 (Aykut, 5 Dec 2026 night): risk by setup, from each setup's R per trade in the DISCOVERY years only (the first 2 of the last 3)
# divided by all trades' mean, clipped to 0.5-1.5. With plan.ALGO_RISK 1.52 the largest drawdown is today's (~11 %) and the account
# ends higher (last 3 years 7,682 $ vs 6,124 $, last year 2,092 $ vs 1,963 $; signals/reports/adim24-agirlik.md).
WEIGHT = {"v1": 1.5, "H": 1.5, "HL": 1.5, "M2 golden": 0.81, "M1 Pazartesi": 0.5, "EW": 1.0}
EW_MAX_STOP = 10.0
EW_HOLD_CANDLES = 100           # ~17 days on 4h; 300 (50 days) caused overlapping DD spikes
TEXTS = {
    "HL": (["RSI + CVD uyumsuzluğu (1h, dipte)", "Funding ≤ 0", "OI fiyatla birlikte düştü"],
           {"Uyumsuzluk": {"points": 60.0, "frame": "1h", "rule": "Uyumsuzluk|RSI + CVD|1h dipte", "also": []},
            "Piyasa": {"points": 40.0, "frame": "1h", "rule": "Piyasa|funding ≤ 0, OI düştü|", "also": []}}),
    "M1 Pazartesi": (["Pazartesi aralığı ≥ %3", "Aralık dışına sapma (1,114–1,214) ve geri dönüş", "Salı–Perşembe"],
                     {"Pazartesi": {"points": 100.0, "frame": "15m", "rule": "Kaynak|M1 Pazartesi aralığı|sapma", "also": []}}),
    "M2 golden": (["4h bacak ≥ %8,7", "Golden (0,618–0,66) ve 0,786 iki kademe"],
                  {"Golden": {"points": 100.0, "frame": "4h", "rule": "Kaynak|M2 golden + 0,786|iki kademe", "also": []}}),
    "EW": (["Elliott 5 dalga itkisi tamamlandı (4h)", "Karşı yön girişi"],
           {"Elliott": {"points": 100.0, "frame": "4h", "rule": "Elliott|5 dalga itkisi|4h tamamlanma", "also": []}}),
}


# step 49 (7 Dec 2026): the 5m OI value stamped t follows the trading of the bar that STARTS at t (|dOI| vs volume), so it is known only
# about 5 minutes after its stamp; the series is indexed by that moment
OI_KNOWN_AFTER = pd.Timedelta("5min")


def oi_series(get=None) -> pd.Series:
    """Binance BTCUSDT open interest (5m): the stored file and, after it, the public endpoint (last 30 days kept by Binance); indexed by
    the moment each value is known (its stamp + OI_KNOWN_AFTER)."""
    rows = load_deriv("oi_5m")
    s = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    if s.index.tz is None:
        s.index = s.index.tz_localize("UTC")
    s = _extend(s, get, "openInterestHist", "sumOpenInterest")
    return s.set_axis(s.index + OI_KNOWN_AFTER)


def ls_series(get=None) -> pd.Series:
    """Binance BTCUSDT big accounts' long / short ratio (positions, 5m): the stored metrics and, after them, the public endpoint."""
    from signals.sources.m45_all import metrics
    s = metrics().sum_toptrader_long_short_ratio
    return _extend(s, get, "topLongShortPositionRatio", "longShortRatio")


WINDOW_MS = 500 * 5 * 60 * 1000          # 500 rows of 5m


def _extend(s: pd.Series, get, path: str, field: str, now_ms: int | None = None) -> pd.Series:
    """Appends the public endpoint's rows after the stored series, window by window up to now. These endpoints IGNORE a lone startTime
    (they then return the newest rows), so every request carries startTime AND endTime (found 7 Dec 2026: before, the series got a gap
    and the loop asked for the same newest 500 rows forever)."""
    if get is None:
        return s.sort_index()
    import time
    now_ms = now_ms or int(time.time() * 1000)
    start = int(s.index[-1].timestamp() * 1000) + 1
    while start <= now_ms:
        end = start + WINDOW_MS - 1
        got = get(f"https://fapi.binance.com/futures/data/{path}?symbol=BTCUSDT&period=5m&limit=500&startTime={start}&endTime={end}") or []
        if got:
            new = pd.Series([float(x[field]) for x in got], index=pd.to_datetime([int(x["timestamp"]) for x in got], unit="ms", utc=True))
            s = pd.concat([s, new[new.index > s.index[-1]]])
        start = end + 1
    return s.sort_index()


def _plan(setup: str, side: int, when: float, entry: float, stop: float, steps: list[dict], frame: str, evidence: dict) -> planning.Plan:
    stop_percent = 100 * abs(entry - stop) / entry
    trigger, categories = TEXTS[setup]
    return planning.Plan(v1.ASSET, "LONG" if side == LONG else "SHORT", KIND, when, 100.0, round(entry, 2), round(stop, 2), round(stop_percent, 3),
                         planning.leverage_of(stop_percent, KIND), steps, {"redrawn": False, "note": setup}, frame, trigger, categories, {},
                         {"proven": False, "rule": setup} | evidence)


def _at(p: planning.Plan) -> pd.Timestamp:
    return pd.Timestamp(p.time, unit="s", tz="UTC")


HOLD_CANDLES = 300          # the research trades of v1 / H / HL end after 300 candles of their frame (plan_per_setup.W): the same here


def _sized(G: pd.DataFrame, times, setup: str, short) -> tuple[np.ndarray, np.ndarray]:
    """(N-25 drop, N-54 size factor) for signal candles of G opening at `times`."""
    from signals.sources import filters
    times = pd.DatetimeIndex(times)
    drop = filters.wick_drop(G, times, short)
    X = pd.DataFrame({"time": times, "src": setup})
    small = filters.small_body(X, G, G)
    return drop, np.where(small, filters.BODY_BOOST, 1.0)


def _risked(p: planning.Plan, size: float = 1.0, hold: int = HOLD_CANDLES) -> planning.Plan | None:
    """A plan with the algorithm's sizing and a time limit (default 300 candles of the trigger frame; EW uses 100)."""
    if p is None:
        return None
    span = pd.Timedelta(p.trigger_frame.replace("m", "min")).total_seconds()
    steps = list(p.steps) + [{"zone": "TIME_LIMIT", "price": 0.0, "units": 0.0, "moves_stop": False, "at": p.time + hold * span}]
    return planning.Plan(**(p.as_dict() | {"steps": steps, "evidence": p.evidence | {"risk_percent": p.stop_percent, "size": size}}))


def build(F: dict, bars5: pd.DataFrame, funding: pd.Series, oi: pd.Series, ls: pd.Series, since: pd.Timestamp | None = None) -> list[planning.Plan]:
    """Every plan whose decision candle closed after `since` (None: the whole history), in time order."""
    from signals.data.perp_frames import frame
    from signals.divergence.step10_cvd import extra
    from signals.divergence.step13_long import hl_signals
    from signals.sources import filters
    from signals.sources.combine import tags
    from signals.sources.combine2 import div_at
    from signals.sources.m1_monday import day_vwap, ranges, trades as monday_trades
    from signals.sources.m2_rules import LIFE_DAYS, fib_setups

    D, L5, H = F["15m"], F["5m"], F["1h"]
    H4 = F["4h"] if "4h" in F else frame(bars5, "4h")
    q15, q1h = pd.Timedelta("15min"), pd.Timedelta("1h")
    after = lambda close: since is None or close > since          # noqa: E731
    first15 = 0 if since is None else max(0, int(D.index.searchsorted(since - q15)) - 1)
    first1h = 0 if since is None else max(0, int(H.index.searchsorted(since - q1h)) - 1)
    pk = filters.naked_pocs(bars5)

    def ls_at(t) -> np.ndarray:
        pos = ls.index.searchsorted(t, side="right") - 1
        return np.where(pos >= 0, ls.to_numpy()[np.maximum(pos, 0)], np.nan)

    out: list[planning.Plan] = []
    # --- v1
    js = v1.signals(D, F[v1.LOWER], first15)
    hit = v1.volume_profile_hits(bars5, js)
    js = [j for j in js if j not in hit]
    if js:
        t, px = D.index[js], D["close"].to_numpy()[js]
        wick, body = _sized(D, t, "v1", np.ones(len(js), dtype=bool))
        bad = (filters.npoc_distance(t, px, pk) <= filters.NPOC_CUT) | (ls_at(t) <= filters.LSTOP_CUT) | wick
        js, body = [j for j, b in zip(js, bad) if not b], body[~bad]
    out += [x for x in (_risked(v1.plan(D, j, room=V1_ROOM), WEIGHT["v1"] * k) for j, k in zip(js, body if js else [])) if x and after(_at(x))]
    # --- H
    jh = extra(F, H, v1.h_signals(F, funding, first1h), "30m", ("cvd",), "15m")
    if jh:
        wick, body = _sized(H, H.index[jh], "H", np.ones(len(jh), dtype=bool))
        bad = (ls_at(H.index[jh]) <= filters.LSTOP_CUT) | wick
        jh, body = [j for j, b in zip(jh, bad) if not b], body[~bad]
    out += [x for x in (_risked(v1.h_plan(H, j), WEIGHT["H"] * k) for j, k in zip(jh, body if jh else [])) if x and after(_at(x))]
    # --- HL
    jl = [j for j in hl_signals(F, funding, lambda f: f <= 0) if j >= first1h]
    body_hl = {}
    if jl:
        wick, body = _sized(H, H.index[jl], "HL", np.zeros(len(jl), dtype=bool))
        body_hl = {j: k for j, k, w in zip(jl, body, wick) if not w}
        jl = list(body_hl)
    if jl:
        ok = set(tags(bars5, F, "1h", jl, LONG, oi).loc[lambda d: d.oi.fillna(False).astype(bool), "time"])
        jl = [j for j in jl if H.index[j] in ok]
    out += [x for x in (_risked(v1.plan(H, j, room=HL_ROOM, frame="1h", setup="HL", side=LONG), WEIGHT["HL"] * body_hl[j]) for j in jl)
            if x and after(_at(x))]
    # --- M1 Monday
    vw = day_vwap(bars5, D.index)
    M = pd.DataFrame(monday_trades(D, vw, ranges(D, 0), 0.114, 0.214, 1.5, 0, min_range=3.0, be_lock=M1_LOCK))
    if len(M):
        M = M[M.time.dt.day_of_week.isin({1, 2, 3})].reset_index(drop=True)
        wick, M["body"] = _sized(D, M.time, "M1 Pazartesi", (M.side != "LONG").to_numpy())
        M = M[~wick].reset_index(drop=True)
        M["div"] = div_at(D, L5, M.wick, M.side)
        for r in M.itertuples():
            side = LONG if r.side == "LONG" else SHORT
            be = r.entry * (1 + side * M1_LOCK / 100)
            inside = r.L if side == LONG else r.H
            week_end = (pd.Timestamp(r.day) + pd.Timedelta(days=7)).timestamp()
            steps = [{"zone": "TP1", "price": r.tp1Price, "units": 50.0, "moves_stop": False, "stop_to": be},
                     {"zone": "TP2", "price": r.tp2Price, "units": 25.0, "moves_stop": False, "stop_to": r.tp1Price},
                     {"zone": "TP3", "price": r.tp3Price, "units": 25.0, "moves_stop": False, "stop_to": None},
                     {"zone": "INSIDE", "price": inside, "units": 0.0, "moves_stop": False, "on_close": True, "stop_to": be},
                     {"zone": "WEEK_END", "price": 0.0, "units": 0.0, "moves_stop": False, "at": week_end}]
            when = (r.time + q15).timestamp()
            if after(r.time + q15):
                out.append(_plan("M1 Pazartesi", side, when, r.entry, r.stop, steps, "15m",
                                 {"slot": "M1 Pazartesi", "risk_percent": r.stopPct, "size": WEIGHT["M1 Pazartesi"] * (2.0 if r.div else 1.0) * r.body,
                                  "div": bool(r.div)}))
    # --- M2 golden: one plan per filled half
    G = pd.DataFrame(fib_setups(D, H4, "4h", vw.to_numpy(), 0.382, "avg2.5", 8.7, hold=True, tp1=False))
    if len(G):
        wick, G["body"] = _sized(D, G.time, "M2 golden", (G.side != "LONG").to_numpy())
        G = G[~wick].reset_index(drop=True)
    if len(G):
        # step 50 (Aykut, 7 Dec 2026): x2 when our 15m RSI / CVD divergence is on the last candle CLOSED before the fill, known while the
        # order rests (step 49 had dropped the old x2, read on the fill candle itself, after the order had filled)
        G["div"] = div_at(D, L5, G.fillTime - q15, G.side)
        for r in G.itertuples():
            side = LONG if r.side == "LONG" else SHORT
            # the research's end: the close of candle legStart + LIFE (14 days of 15m candles), also when that is past the data
            end_at = (D.index[r.legStart] + (LIFE_DAYS["4h"] * 96 + 1) * q15).timestamp()
            risk_ref = 100 * abs(r.avg - r.stopPx) / r.avg
            for half, (j, px) in enumerate(zip(r.fillIdx, r.fillPx)):
                close = D.index[j] + q15
                if not after(close):
                    continue
                steps = [{"zone": "TARGET_0.382", "price": r.target, "units": 100.0, "moves_stop": False, "stop_to": None},
                         {"zone": "LIFE_END", "price": 0.0, "units": 0.0, "moves_stop": False, "at": end_at}]
                # the fill candle itself reached the stop (beyond the fill, so after it): stopped, as in the research (stop first)
                if (side == LONG and D["low"].iloc[j] <= r.stopPx) or (side == SHORT and D["high"].iloc[j] >= r.stopPx):
                    steps.insert(0, {"zone": "FILL_CANDLE_STOP", "price": r.stopPx, "units": 0.0, "moves_stop": False, "stop_now": True})
                out.append(_plan("M2 golden", side, close.timestamp(), px, r.stopPx, steps, "15m",
                                 {"slot": f"M2 golden {r.legStart} {half}", "risk_percent": risk_ref, "size": WEIGHT["M2 golden"] * 0.5 * (2.0 if r.div else 1.0) * r.body, "share": 0.5,
                                  "setup": int(r.legStart), "div": bool(r.div)}))
    # --- EW (Elliott Wave impulse completion on 4h): counter-trend entry after a completed 5-wave move
    q4h = pd.Timedelta("4h")
    first4h = 0 if since is None else max(0, int(H4.index.searchsorted(since - q4h)) - 1)
    for sig in elliott.signals(H4, first4h):
        w5 = sig["wave5_idx"]
        entry = float(H4["close"].iloc[w5])
        extreme = sig["wave5_extreme"]
        side = SHORT if sig["direction"] == 1 else LONG
        if side == SHORT:
            stop = extreme * (1 + elliott.ROOM_PCT / 100)
        else:
            stop = extreme * (1 - elliott.ROOM_PCT / 100)
        stop_pct = 100 * abs(entry - stop) / entry
        if stop_pct < elliott.MIN_STOP_PCT or stop_pct > EW_MAX_STOP:
            continue
        risk = abs(entry - stop)
        sign = 1 if side == LONG else -1
        prices = [round(entry + sign * k * risk, 2) for k, _ in v1.FAR]
        steps = []
        for n, ((k, units), price) in enumerate(zip(v1.FAR, prices)):
            stop_to = None if n == len(v1.FAR) - 1 else (entry if n == 0 else prices[n - 1])
            steps.append({"zone": f"TP_{k:g}R", "price": price, "units": units, "moves_stop": False, "stop_to": stop_to})
        when = (H4.index[w5] + q4h).timestamp()
        if after(H4.index[w5] + q4h):
            out.append(_risked(_plan("EW", side, when, entry, stop, steps, "4h",
                                     {"slot": "EW", "risk_percent": stop_pct, "size": WEIGHT["EW"]}), WEIGHT["EW"], hold=EW_HOLD_CANDLES))
    # --- step 51: the divergence gate (v1 / M2 / M1); events from a day before the window of the oldest plan that can still be returned
    from signals.live.div_gate import WINDOW, Gate
    gate = Gate({**F, "45m": F["45m"] if "45m" in F else frame(bars5, "45m")},
                0.0 if since is None else since.timestamp() - WINDOW - 86400)
    out = [p for p in out if gate.passes(p.evidence["rule"], p.time, LONG if p.direction == "LONG" else SHORT, p.evidence.get("div", False))]
    return sorted(out, key=lambda p: p.time)


def rehearse(days: int | None = None, iq: int = 100) -> tuple[list[dict], pd.Timestamp]:
    """The replay with the live code: every plan of the stored data, followed on 15m candles from one 1,000 USD account.
    iq: 100 = the research sizing (plan.ALGO_RISK); a lower IQ scales every trade down (plan.iq_risk_cap; the live demo account is IQ 50)."""
    from signals.data.perp_frames import frame, load_5m
    from signals.live.replay import play

    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    D = F["15m"]
    plans = build(F, bars5, v1.funding_series(), oi_series(), ls_series())
    begin = D.index[-1] - pd.Timedelta(days=days) if days else D.index[0]
    plans = [p for p in plans if p.time >= begin.timestamp()]
    t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy().astype(float)
    m = t >= begin.timestamp() - 900
    series = {v1.ASSET: (t[m], *(D[c].to_numpy()[m] for c in ("open", "high", "low", "close")))}
    return play(plans, series, iq=iq), D.index[-1]


def year(days: int = 365, iq: int = 50, name: str = "year.json") -> None:
    """year.json (the 4.4 screen's "last year"): the live algorithm replayed on the stored data from one 1,000 USD account at the live
    account's IQ (services.market.ACCOUNT_IQ), each setup in its own slot. Replaces the older v1 + H file (signals/live/v1.year)."""
    import json

    from signals.live.replay import YEAR, curve, stats

    trades, end = rehearse(days, iq=iq)
    part = {"all": stats(trades), **{f"setup {s}": stats([x for x in trades if x.get("rule") == s]) for s in WEIGHT}, "account": curve(trades)}
    names: dict[str, int] = {}
    rows = [x | {"confirmations": {f: [names.setdefault(c, len(names)) for c in v] for f, v in x["confirmations"].items()}} for x in trades]
    out = {"from": int((end - pd.Timedelta(days=days)).timestamp()), "to": {v1.ASSET: int(end.timestamp())}, "real": {v1.ASSET: part}, "shuffled": {},
           "trades": rows, "names": list(names), "rule": " + ".join(WEIGHT), "iq": iq}
    target = YEAR.with_name(name)
    target.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":"), default=float), encoding="utf-8", newline="\n")
    print(target, part["all"], part["account"])


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    # iq=N replays at another IQ (year_iqN.json / year3_iqN.json, the screen's balance by IQ); IQ 50 is the live account's
    iq = next((int(a[3:]) for a in sys.argv if a.startswith("iq=")), 50)
    suffix = "" if iq == 50 else f"_iq{iq}"
    if "year3" in sys.argv:
        # the same rehearsal over three years (year3.json, the 4.4 screen's "last three years")
        year(days=3 * 365, iq=iq, name=f"year3{suffix}.json")
    elif "year" in sys.argv:
        year(iq=iq, name=f"year{suffix}.json")
