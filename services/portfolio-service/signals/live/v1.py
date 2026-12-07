r"""4.4 v1 (Aykut, 30 Nov 2026): the one setup that held on keşif and kontrol when counted like the engine trades
(one trade at a time, the real exit time; signals/reports/iki-kurulum.md: keşif 105 trades +14.5 R, kontrol 55 trades +12.8 R).

  N.U (short) only, on 15m, Binance BTCUSDT perp (price, RSI and CVD from the same venue):
    1. RSI and CVD divergence on the same 15m candle: a higher high than the previous candle with the indicator below the previous
       candle's (rule 1), or the indicator turned two candles back (rule 2, confirmed inside the candle on 5m); RSI 14 at the close,
       CVD = cumulative aggressive buys - sells (USDT) at the close
    2. that candle is a wick SFP of a broken 15m support: a 15m pivot low (5 candles each side) that two closes broke, price came back up
       to it, the wick went above it and the candle closed back under it (signals/divergence/levels.py: "S/R flip · SFP fitil")
  Trade (TRADE_SPEC v1): entry at that close; stop = its high + 0.729 % (the 15m SFP room measured in backtest 2), no trade if the stop is
  over 5 %; plan C: 30 % at 1.5 R (the stop goes to the entry), 30 % at 2 R (the stop goes to 1.5 R), 20 % at 3 R (the stop goes to 2 R),
  20 % at 5 R. P.U (long): off, no rule held in the last year.

  H, the second setup (Aykut, 30 Nov 2026; signals/reports/v1-ve-1h.md), on 1h, short:
    at the 5m moment of the hour's extreme: RSI divergence on the 1h, the 30m and the 15m candle containing it and CVD divergence on that
    15m candle (Aykut's rule 1 or 2), no confirmed 4h leg in use (trigger_v2.leg_arrays: no re-short window of the 4h zigzag), and the
    last funding between 0 and 0.01 % (longs not crowded, shorts not either); entry at the hour's close, stop = its high + 1.747 % (the 1h SFP room), plan C.
  v1 and H are two slots: each has at most one open trade, so two shorts may be open at once.

  L4, the third slot (Aykut, 30 Nov 2026; signals/reports/4h-adaylar.md), on 4h, LONG: a 4h candle with a lower low than the previous one,
  RSI divergence on it (rule 1, or rule 2 confirmed on 1h), and the 4h trend down (the last two confirmed 4h swings: lower tops and lower
  bottoms; table.trend_at); entry at its close, stop = its low - 3.423 % (the 4h SFP room), at most 10 %, plan C.
  Veto of v1 (step 1, 30 Nov; signals/reports/adim1-veto.md): no v1 trade when the 15m signal candle's high is at a volume-profile level
  (the previous day / week / month POC, VAH, VAL, VWAP or a naked POC, within 0.3 ATR of 15m; the rule tree's shared levels,
  scoring/confirm.shared_levels). Last year: 54 trades 46 % +20.7 R -> 50 trades 48 % +22.2 R.
  Take-profit (30 Nov, signals/reports/plan-kurulum.md): v1 and H use the far plan (30 % at 1.5 R, 30 % at 3 R, 20 % at 5 R, 20 % at 8 R;
  the stop to the entry, then to the previous take-profit), L4 plan C.
Every function reads only candles that had closed by the decision: the live engine and the replay use the same code.

  .\venv\Scripts\python.exe -m signals.live.v1 year      -> signals/live/year.json (the last 365 days, shown on the screen)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame
from signals.divergence.backtest2 import rule2_flags
from signals.divergence.levels import Frame as LevelFrame
from signals.divergence.levels import events, levels
from signals.divergence.measure import SHORT
from signals.live import plan as planning

ASSET = "BTCUSDT"
FRAME, LOWER = "15m", "5m"
H_FRAME, H_ROOM = "1h", 1.747
FUNDING_MAX = 0.0001
CONFIRM = {"1h": "30m", "30m": "15m", "15m": "5m"}
SPAN = pd.Timedelta("15min")
ROOM_PERCENT = 0.729
MAX_STOP = 5.0
KIND = "SCALP_SWING"
LADDER = ((1.5, 30.0), (2.0, 30.0), (3.0, 20.0), (5.0, 20.0))          # plan C: (R, units of 100)
FAR = ((1.5, 30.0), (3.0, 30.0), (5.0, 20.0), (8.0, 20.0))             # the far plan
L4_FRAME, L4_ROOM, L4_MAX_STOP = "4h", 3.423, 10.0
V1_VETO = True          # step 1: no v1 trade at a volume-profile level
# the setups the engine trades (Aykut, 30 Nov 2026: L4 off, it lost 2.2 R in the last year of the engine's own replay on 15m candles)
ACTIVE = ("v1", "H")
MARGIN = 1500          # 15m candles read before the first one judged: pivots and levels older than this are dead (a level lives 300 candles)
YEAR = Path(__file__).with_name("year.json")


def frames_of(bars5: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """5m bars (open, high, low, close, volume, buy_volume, sell_volume, quote_volume, buy_quote_volume, trades) -> the 5m and 15m frames
    with delta, CVD and RSI (signals/data/perp_frames.frame, the same as the research data)."""
    return {f: frame(bars5, f) for f in (LOWER, FRAME, "30m", H_FRAME, "4h")}


def divergence(D: pd.DataFrame, L: pd.DataFrame, idx: np.ndarray, col: str, side: int = SHORT) -> np.ndarray:
    """Rule 1 or rule 2 of a divergence of `col` at the candles idx (short: a higher high with a lower indicator; long: mirrored)."""
    h, l, v = D["high"].to_numpy(), D["low"].to_numpy(), D[col].to_numpy()
    prev = np.maximum(idx - 1, 0)
    if side == SHORT:
        r1 = (idx >= 1) & (h[idx] > h[prev]) & (v[idx] < v[prev])
    else:
        r1 = (idx >= 1) & (l[idx] < l[prev]) & (v[idx] > v[prev])
    r2 = np.zeros(len(idx), dtype=bool)
    rest = np.flatnonzero(~r1)
    if len(rest):
        r2[rest] = rule2_flags(D, side, col, L, idx[rest])
    return r1 | r2


def flip_sfp(D: pd.DataFrame) -> set[int]:
    """15m candles that confirmed a wick SFP of a broken 15m support (short)."""
    lv = [x for x in levels(FRAME, D) if x.source == "pivot"]
    ev = events(LevelFrame(FRAME, D), lv)
    if ev.empty:
        return set()
    m = (ev.phase == "flip") & (ev.kind == "SFP fitil") & (ev.side == SHORT)
    return set(ev.loc[m, "e"].astype(int))


def signals(D: pd.DataFrame, L: pd.DataFrame, first: int = 0) -> list[int]:
    """15m candle indexes >= first where v1 fires. Only the candles from first - MARGIN on are read for the levels."""
    start = max(0, first - MARGIN)
    part = D.iloc[start:]
    sfp = {start + e for e in flip_sfp(part)}
    idx = np.array(sorted(j for j in sfp if j >= first), dtype=int)
    if not len(idx):
        return []
    ok = divergence(D, L, idx, "rsi") & divergence(D, L, idx, "cvd")
    return [int(j) for j in idx[ok]]


def volume_profile_hits(bars5: pd.DataFrame, js: list[int]) -> set[int]:
    """The 15m candles among js whose high is at a volume-profile level (short), exactly as the rule tree's "Hacim profili" category in the
    table (signals/divergence/table.py, the trigger frame's tags): the levels of scoring/confirm.shared_levels, a hit within 0.3 ATR(14) of
    15m at the candle's close. Heavy (every frame is built), so it is only run for the signals there are."""
    if not js:
        return set()
    from signals.data.candles import TIMEFRAMES, Candle
    from signals.scoring.confirm import shared_levels
    from signals.scoring.rule_events import Context
    from signals.scoring.turns import ts
    cache = {}
    for f in TIMEFRAMES:
        df = frame(bars5, f)
        cache[(ASSET, f)] = [Candle(t.to_pydatetime(), o, h, lo, c, v, b) for t, o, h, lo, c, v, b in
                             zip(df.index, df["open"], df["high"], df["low"], df["close"], df["volume"], df["buy_volume"])]
    levels = {n: lv for n, lv in shared_levels(ASSET, cache)["levels"].items() if n.startswith("Hacim profili")}
    x = Context(ASSET, FRAME, cache)
    out = set()
    for j in js:
        tol = 0.3 * float(x.bars.atr[j - 1])
        when = ts(x.times[j]) + 900.0
        if any(lv.hit(SHORT, when, float(x.candles[j].high), tol) for lv in levels.values()):
            out.add(int(j))
    return out


def funding_series(get=None) -> pd.Series:
    """Binance BTCUSDT perp funding (every 8 h): the stored file and, after it, the public endpoint (fapi.binance.com/fapi/v1/fundingRate)."""
    import json
    import urllib.request

    from signals.data import derivatives
    rows = derivatives.load("funding")
    s = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    if s.index.tz is None:
        s.index = s.index.tz_localize("UTC")
    get = get or (lambda url: json.load(urllib.request.urlopen(url, timeout=10)))          # noqa: S310  (fixed https host)
    start = int(s.index[-1].timestamp() * 1000) + 1
    while True:
        got = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&startTime={start}&limit=1000")
        if not got:
            break
        new = pd.Series([float(x["fundingRate"]) for x in got], index=pd.to_datetime([int(x["fundingTime"]) for x in got], unit="ms", utc=True))
        s = pd.concat([s, new[new.index > s.index[-1]]])
        if len(got) < 1000:
            break
        start = int(s.index[-1].timestamp() * 1000) + 1
    return s.sort_index()


def h_signals(F: dict[str, pd.DataFrame], funding: pd.Series, first: int = 0) -> list[int]:
    """1h candle indexes >= first where H fires (short)."""
    from signals.divergence.backtest2 import closes
    from signals.divergence.trigger_v2 import leg_arrays
    H, five = F[H_FRAME], F[LOWER]
    h = H["high"].to_numpy()
    j = np.arange(max(first, 1), len(H))
    j = j[h[j] > h[j - 1]]
    if not len(j):
        return []
    hct = closes(H)
    # the 5m moment of each hour's high
    k = H.index.searchsorted(five.index, side="right") - 1
    best = pd.Series(five["high"].to_numpy()).groupby(k).idxmax()
    pos = np.full(len(H), -1)
    keep = best.index >= 0
    pos[best.index[keep]] = best.to_numpy()[keep]
    pos = pos[j]
    j, pos = j[pos >= 0], pos[pos >= 0]
    tm = five.index[pos]
    ok = np.ones(len(j), dtype=bool)
    for g, inds in (("1h", ("rsi",)), ("30m", ("rsi",)), ("15m", ("rsi", "cvd"))):
        G = F[g]
        c = G.index.searchsorted(tm, side="right") - 1
        ok &= (c >= 3) & (closes(G)[np.clip(c, 0, len(G) - 1)] <= hct[j])
        for ind in inds:
            v = np.zeros(len(j), dtype=bool)
            idx = np.flatnonzero(ok)
            if len(idx):
                v[idx] = divergence(G, F[CONFIRM[g]], c[idx], ind)
            ok &= v
    one, _ = leg_arrays(H, F["4h"], "4h", SHORT)
    ok &= np.isnan(one[j])
    fv = funding.reindex(funding.index.union(hct[j])).ffill().reindex(hct[j]).to_numpy()
    ok &= ~np.isnan(fv) & (fv >= 0) & (fv <= FUNDING_MAX)          # the table's "≤ %0,01" branch: negative funding was its own branch
    return [int(x) for x in j[ok]]


def h_plan(H: pd.DataFrame, j: int) -> planning.Plan | None:
    return plan(H, j, room=H_ROOM, frame=H_FRAME, setup="H")


def l4_signals(F: dict[str, pd.DataFrame], first: int = 0) -> list[int]:
    """4h candle indexes >= first where L4 fires (long)."""
    from signals.divergence.backtest2 import closes
    from signals.divergence.measure import LONG
    from signals.divergence.table import swing_state, trend_at
    D = F[L4_FRAME]
    lo = D["low"].to_numpy()
    j = np.arange(max(first, 3), len(D))
    j = j[lo[j] < lo[j - 1]]
    if not len(j):
        return []
    j = j[divergence(D, F[H_FRAME], j, "rsi", LONG)]
    known, pts = swing_state(D, L4_FRAME)
    ct = closes(D)
    return [int(x) for x in j if trend_at(known, pts, ct[x].value) == "aşağı"]


def l4_plan(D: pd.DataFrame, j: int) -> planning.Plan | None:
    from signals.divergence.measure import LONG
    return plan(D, j, room=L4_ROOM, frame=L4_FRAME, setup="L4", side=LONG, ladder=LADDER, max_stop=L4_MAX_STOP)


def plan(D: pd.DataFrame, j: int, room: float = ROOM_PERCENT, frame: str = FRAME, setup: str = "v1", side: int = SHORT,
         ladder: tuple = FAR, max_stop: float = MAX_STOP) -> planning.Plan | None:
    """The trade of a signal at candle j of D (None if the stop would be over max_stop %). Short: stop above the high; long: below the low."""
    entry = float(D["close"].iloc[j])
    if side == SHORT:
        stop = float(D["high"].iloc[j]) * (1 + room / 100)
        risk = stop - entry
    else:
        stop = float(D["low"].iloc[j]) * (1 - room / 100)
        risk = entry - stop
    stop_percent = 100 * risk / entry
    if risk <= 0 or stop_percent > max_stop:
        return None
    sign = -1 if side == SHORT else 1
    prices = [round(entry + sign * k * risk, 2) for k, _ in ladder]
    steps = []
    for n, ((k, units), price) in enumerate(zip(ladder, prices)):
        stop_to = None if n == len(ladder) - 1 else (entry if n == 0 else prices[n - 1])
        steps.append({"zone": f"TP_{k:g}R", "price": price, "units": units, "moves_stop": False, "stop_to": stop_to})
    when = (D.index[j] + pd.Timedelta(frame.replace("m", "min"))).timestamp()
    rsi, cvd = D["rsi"].iloc[j], D["cvd"].iloc[j]
    return planning.Plan(
        ASSET, "SHORT" if side == SHORT else "LONG", KIND, when, 100.0, entry, round(stop, 2), round(stop_percent, 3), planning.leverage_of(stop_percent, KIND),
        steps, {"redrawn": False, "note": "hedefler R ile (" + ", ".join(f"{k:g}R" for k, _ in ladder).replace(".", ",") + ")"}, frame, *TEXTS[setup],
        {frame: [f"RSI {rsi:.1f}", f"CVD {cvd / 1e6:,.1f}M USDT"]}, {"proven": False, "rule": setup})


TEXTS = {
    "v1": (["RSI uyumsuzluğu (15m)", "CVD uyumsuzluğu (15m)", "Kırılmış 15m desteğine fitilli dönüş (S/R flip SFP)"],
           {"Uyumsuzluk": {"points": 50.0, "frame": "15m", "rule": "Uyumsuzluk|RSI + CVD|aynı mumda", "also": []},
            "S/R flip": {"points": 50.0, "frame": "15m", "rule": "Price action|S/R flip|kırılmış desteğe fitilli dönüş (SFP)", "also": []}}),
    "H": (["RSI uyumsuzluğu 1h + 30m + 15m (aynı anda)", "CVD uyumsuzluğu (15m)", "4h'de aktif bacak yok", "Funding normal (≤ %0,01)"],
          {"Uyumsuzluk": {"points": 60.0, "frame": "1h", "rule": "Uyumsuzluk|RSI 1h + 30m + 15m, CVD 15m|aynı anda", "also": ["30m", "15m"]},
           "Piyasa": {"points": 40.0, "frame": "4h", "rule": "Piyasa|4h bacak yok, funding normal|", "also": []}}),
    "HL": (["RSI + CVD uyumsuzluğu (1h, dipte)", "Funding ≤ 0", "OI fiyatla birlikte düştü"],
           {"Uyumsuzluk": {"points": 60.0, "frame": "1h", "rule": "Uyumsuzluk|RSI + CVD|1h dipte", "also": []},
            "Piyasa": {"points": 40.0, "frame": "1h", "rule": "Piyasa|funding ≤ 0, OI düştü|", "also": []}}),
    "L4": (["RSI uyumsuzluğu (4h, dipte)", "4h trendi aşağı (düşüşte tepki)"],
           {"Uyumsuzluk": {"points": 60.0, "frame": "4h", "rule": "Uyumsuzluk|RSI|4h dipte", "also": []},
            "Piyasa": {"points": 40.0, "frame": "4h", "rule": "Piyasa|4h trend aşağı|", "also": []}}),
}


def rehearse(F: dict, funding: pd.Series, days: int, setups: tuple[str, ...] = ACTIVE, bars5: pd.DataFrame | None = None,
             veto: bool = V1_VETO) -> tuple[list[dict], dict, np.ndarray]:
    """The last `days` with the chosen setups from one account of 1000 USD, each setup its own slot (signals/live/replay.play)."""
    from signals.live.replay import curve, play, stats

    D, L = F[FRAME], F[LOWER]
    first = int(D.index.searchsorted(D.index[-1] - pd.Timedelta(days=days)))
    t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()[first:]          # open times in seconds, whatever the index unit
    todo = []
    if "v1" in setups:
        js = signals(D, L, first)
        if veto and bars5 is not None:
            hit = volume_profile_hits(bars5, js)
            js = [j for j in js if j not in hit]
        todo += [p for p in (plan(D, j) for j in js) if p]
    if "H" in setups:
        H = F[H_FRAME]
        h_first = int(H.index.searchsorted(D.index[first]))
        todo += [p for p in (h_plan(H, j) for j in h_signals(F, funding, h_first)) if p]
    if "L4" in setups:
        D4 = F[L4_FRAME]
        todo += [p for p in (l4_plan(D4, j) for j in l4_signals(F, int(D4.index.searchsorted(D.index[first])))) if p]
    series = {ASSET: (t.astype(float), *(D[c].to_numpy()[first:] for c in ("open", "high", "low", "close")))}
    trades = play(todo, series)
    part = {"all": stats(trades), **{k: stats([x for x in trades if x["kind"] == k]) for k in planning.KINDS},
            **{f"setup {s_}": stats([x for x in trades if x.get("rule") == s_]) for s_ in setups}, "account": curve(trades)}
    return trades, part, t


def year(days: int = 365) -> None:
    """year.json (the screen): the last year with v1, H and L4, three slots; and the last 1 and 3 years of each setup in the report."""
    from signals.data.perp_frames import load_5m

    bars5 = load_5m("BTCBN")
    F = frames_of(bars5)
    funding = funding_series()
    trades, part, t = rehearse(F, funding, days, bars5=bars5)
    names: dict[str, int] = {}
    rows = [x | {"confirmations": {f: [names.setdefault(c, len(names)) for c in v] for f, v in x["confirmations"].items()}} for x in trades]
    out = {"from": int(t[0]), "to": {ASSET: int(t[-1])}, "real": {ASSET: part, "ALL": part}, "shuffled": {}, "trades": rows, "names": list(names), "rule": "+".join(ACTIVE)}
    YEAR.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":"), default=float), encoding="utf-8", newline="\n")
    lines = ["# 4.4 provası: v1 + H (short, uzak plan; motorda açık) ve L4 (4h long, C planı; kapalı, yalnız karşılaştırma için); Binance BTCUSDT perp, 1.000 $ tek kasa, her kurulum kendi yuvası", "",
             "| dönem | kurulum | işlem | kazanan | R/işlem | toplam R | kâr faktörü | en uzun kayıp serisi | kasa | en büyük düşüş |", "|---|---|---|---|---|---|---|---|---|---|"]
    for span, label in ((365, "son 1 yıl"), (3 * 365, "son 3 yıl")):
        for setups in (("v1",), ("H",), ("L4",), ("v1", "H"), ("v1", "H", "L4")):
            tr, pt, _ = rehearse(F, funding, span, setups, bars5=bars5)
            a = pt["all"]
            total = sum(x["resultR"] for x in tr if x["status"] == "CLOSED")
            lines.append(f"| {label} | {' + '.join(setups)} | {a.get('n', 0)} | %{100 * (a.get('winRate') or 0):.0f} | {a.get('averageR') or 0:+.3f} | {total:+.1f} | "
                         f"{a.get('profitFactor')} | {a.get('longestLosingStreak')} | {pt['account']['end']:,.0f} $ ({pt['account']['percent']:+.1f} %) | %{pt['account']['maxDrawdownPercent']} |")
            print(label, setups, a.get("n"), a.get("averageR"), round(total, 1), pt["account"], flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


REPORT = Path(__file__).resolve().parents[1] / "reports" / "v1-h-prova.md"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "year" in sys.argv:
        year()
