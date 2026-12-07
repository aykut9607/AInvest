r"""M4 / M5 rule pictures on our own data (Binance BTCUSDT perp), no statistics: examples picked mechanically, drawn as inline SVG.

1. Scalp fib game (M4-14, M4-81, M5-18, M5-23): 1h, last low (pivot 5 / 5) -> reaction high (pivot), all ten levels; first touch decides
   which of the stop or TP1 came first. One example that reached its targets and one that was stopped.
2. Relong vs Golden Pocket (M5-18, M4-54): 4h leg, EQ 0.5, golden 0.618-0.65 and relong 0.788-0.884 bands as retracements of the leg.
3. Trend fib extensions (M4-79, M4-96, M4-56): 1d zigzag A (low) -> B (high) -> C (higher low), levels C + k x (B - A) for
   k = 1, 1.272, 1.618, 2.618, 3.618, 4.618.
4. Whisper rules: M4-112 pullback depth before a big 1d move, M4-113 drawdown from the running ATH (-20 / -25 %), M4-115 the
   relong -> SFP drop one must not short, M4-116 weekly RSI extreme and the pullback after, M5-52 previous month's low,
   M5-57 round level (100,000): wick below vs daily close below, M5-66 VWAP anchored at a 4h pivot low, M5-69 the move after
   the Sunday futures open and how much of it came back.
5. Spot history (2017-): M5-88 red monthly runs, M4-131 / M4-134 dip -> first bounce -> correction, M4-135 / M4-138 drop-game
   extensions (where the next low ended), M4-128 BTC major lows vs S&P (ES) pivot lows with a random-day control.
6. Perp: M5-96 previous month's VWAP on its first test, M5-96 / M4-124 first return to an untested daily POC with the day's open
   price as control. All counts, not tests.

  .\venv\Scripts\python.exe -m signals.sources.m4_visuals      -> signals/rules/m4-visuals.html
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.candles import Candle
from signals.data.perp_frames import frame, load_5m
from signals.rules.chart import CHART_CSS, Overlay, candle_svg

OUT = Path(__file__).resolve().parents[1] / "rules" / "m4-visuals.html"
SCALP = (("STOP", -0.412, "lred"), ("SFP 2", -0.270, "lamber"), ("SFP 1", -0.112, "lamber"), ("0 (dip)", 0.0, "lgray"),
         ("RELONG 1", 0.116, "lblue"), ("RELONG 2", 0.212, "lblue"), ("SCALP TP1", 0.722, "lgreen"), ("TP1", 0.902, "lgreen"),
         ("TP2", 1.236, "lgreen"), ("TP3", 1.618, "lgreen"), ("MARKET SELL", 1.952, "lgreen"))


def candles(df: pd.DataFrame) -> list[Candle]:
    return [Candle(i.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume, r.buy_volume) for i, r in df.iterrows()]


def atr(df: pd.DataFrame, n: int = 14) -> np.ndarray:
    pc = df.close.shift(1)
    tr = np.maximum(df.high - df.low, np.maximum((df.high - pc).abs(), (df.low - pc).abs()))
    return tr.ewm(alpha=1 / n, adjust=False).mean().to_numpy()


def pivots(x: np.ndarray, k: int, low: bool) -> np.ndarray:
    out = np.zeros(len(x), dtype=bool)
    for i in range(k, len(x) - k):
        w = x[i - k:i + k + 1]
        out[i] = x[i] == (w.min() if low else w.max())
    return out


def scalp_games(df: pd.DataFrame, since: pd.Timestamp) -> list[dict]:
    """Long games: pivot low L, the next pivot high H within 40 bars (no lower low in between, leg >= 3 ATR); after H is confirmed
    (5 bars), the first touch of RELONG 2 is the entry; then whichever of STOP / TP1 comes first, and the furthest TP reached."""
    hi, lo, a = df.high.to_numpy(), df.low.to_numpy(), atr(df)
    pl, ph = pivots(lo, 5, True), pivots(hi, 5, False)
    games = []
    for i in np.flatnonzero(pl):
        if df.index[i] < since:
            continue
        ks = [k for k in np.flatnonzero(ph) if i < k <= i + 40]
        if not ks:
            continue
        k = ks[0]
        L, H = lo[i], hi[k]
        if lo[i:k + 1].min() < L or H - L < 3 * a[i]:
            continue
        lv = {n: L + r * (H - L) for n, r, _ in SCALP}
        e = next((j for j in range(k + 6, min(len(df), k + 120)) if lo[j] <= lv["RELONG 2"]), None)
        if e is None or hi[k + 1:e].max() > H:
            continue
        res, last = None, e
        for j in range(e, min(len(df), e + 200)):
            if lo[j] <= lv["STOP"]:
                res, last = res or "stop", j
                break
            if hi[j] >= lv["TP1"] and res is None:
                res = "tp1"
            if res and lo[j] <= L + 0.212 * (H - L) - 1e-9 and j > e + 1 and hi[e:j].max() >= lv["TP1"]:
                last = j
                break
            last = j
        best = max((n for n, r, _ in SCALP if r > 0.5 and hi[e:last + 1].max() >= lv[n]), key=lambda n: dict((x, y) for x, y, _ in SCALP)[n],
                   default=None)
        games.append({"i": i, "k": k, "e": e, "last": last, "res": res, "best": best, "L": L, "H": H, "lv": lv})
    return games


def scalp_card(df: pd.DataFrame, g: dict, title: str) -> str:
    a, b = max(0, g["i"] - 15), min(len(df), g["last"] + 25)
    win = df.iloc[a:b]
    n = b
    ov = Overlay()
    ov.boxes += [(g["k"], g["lv"]["RELONG 1"], n, g["lv"]["RELONG 2"], "zblue"), (g["k"], g["lv"]["SFP 2"], n, g["lv"]["SFP 1"], "zred")]
    ov.lines += [(g["k"], g["lv"][name], n, g["lv"][name], css, f"{name} {r:g}") for name, r, css in SCALP]
    ov.lines += [(g["i"], g["L"], g["k"], g["H"], "lgray", "")]
    ov.marks += [(g["i"], g["L"], "0", "down"), (g["k"], g["H"], "1", "up"), (g["e"], g["lv"]["RELONG 2"], "giriş", "down")]
    svg = candle_svg(candles(win), ov, a, date="%d.%m %Hh")
    end = {"stop": "stop", "tp1": "TP1 önce"}.get(g["res"], "açık")
    head = (f"{title}: {df.index[g['i']]:%d.%m.%Y %H:%M} dip {g['L']:,.0f} → tepki {g['H']:,.0f} (bacak %{100 * (g['H'] / g['L'] - 1):.1f}); "
            f"giriş relong 0,212 · ilk sonuç: {end} · ulaşılan en uzak hedef: {g['best'] or '—'}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def leg_card(df: pd.DataFrame, since: pd.Timestamp) -> str:
    """The most recent 4h long leg (pivot low -> pivot high, >= 8 %) after which price came back into the relong band."""
    hi, lo = df.high.to_numpy(), df.low.to_numpy()
    pl, ph = pivots(lo, 6, True), pivots(hi, 6, False)
    pick = None
    for i in np.flatnonzero(pl):
        if df.index[i] < since:
            continue
        ks = [k for k in np.flatnonzero(ph) if i < k <= i + 60]
        if not ks:
            continue
        k = ks[0]
        L, H = lo[i], hi[k]
        if lo[i:k + 1].min() < L or H / L - 1 < 0.08:
            continue
        rl_top = H - 0.788 * (H - L)
        e = next((j for j in range(k + 7, min(len(df), k + 120)) if lo[j] <= rl_top), None)
        if e is not None and hi[k + 1:e].max() <= H:
            pick = (i, k, e, L, H)
    if pick is None:
        return ""
    i, k, e, L, H = pick
    a, b = max(0, i - 10), min(len(df), e + 50)
    r = lambda x: H - x * (H - L)                                                    # noqa: E731  retracement of the long leg
    ov = Overlay()
    ov.boxes += [(k, r(0.65), b, r(0.618), "zgreen"), (k, r(0.884), b, r(0.788), "zblue")]
    ov.lines += [(k, r(0.5), b, r(0.5), "lgray", "EQ 0,5"), (k, r(0.618), b, r(0.618), "lgreen", "Golden 0,618"),
                 (k, r(0.65), b, r(0.65), "lgreen", "0,65"), (k, r(0.788), b, r(0.788), "lblue", "relong 0,788 (=0,212)"),
                 (k, r(0.884), b, r(0.884), "lblue", "relong 0,884 (=0,116)"), (k, L, b, L, "lgray", "0 (dip)"),
                 (i, L, k, H, "lgray", "")]
    ov.marks += [(i, L, "dip", "down"), (k, H, "tepki ucu", "up")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m")
    head = (f"Relong ile Golden Pocket (4h): {df.index[i]:%d.%m.%Y} dip {L:,.0f} → {df.index[k]:%d.%m.%Y} tepe {H:,.0f}; "
            f"yeşil = golden (0,618–0,65), mavi = relong (0,788–0,884); fiyat {df.index[e]:%d.%m.%Y} günü relong bandına girdi")
    return f"<section><h2>{head}</h2>{svg}</section>"


def zigzag(df: pd.DataFrame, pct: float) -> list[tuple[int, float, str]]:
    hi, lo = df.high.to_numpy(), df.low.to_numpy()
    pts, d, ext, ei = [], 0, lo[0], 0
    for j in range(1, len(df)):
        if d >= 0 and hi[j] > ext and d == 1:
            ext, ei = hi[j], j
        elif d <= 0 and lo[j] < ext and d == -1:
            ext, ei = lo[j], j
        if d == 0:
            if hi[j] >= lo[0] * (1 + pct):
                pts.append((0, lo[0], "L")); d, ext, ei = 1, hi[j], j
            continue
        if d == 1 and lo[j] <= ext * (1 - pct):
            pts.append((ei, ext, "H")); d, ext, ei = -1, lo[j], j
        elif d == -1 and hi[j] >= ext * (1 + pct):
            pts.append((ei, ext, "L")); d, ext, ei = 1, hi[j], j
    return pts


def trend_card(df: pd.DataFrame) -> str:
    """Last A (low) -> B (high) -> C (higher low) on 1d whose continuation went beyond B."""
    pts = zigzag(df, 0.12)
    hi = df.high.to_numpy()
    pick = None
    for u in range(len(pts) - 2):
        (ia, A, ta), (ib, B, tb), (ic, C, tc) = pts[u:u + 3]
        if (ta, tb, tc) == ("L", "H", "L") and C > A and hi[ic:].max() > B:
            pick = (ia, A, ib, B, ic, C)
    if pick is None:
        return ""
    ia, A, ib, B, ic, C = pick
    after = hi[ic:]
    top = ic + int(np.argmax(after[: next((m for m in range(1, len(after)) if after[m] < after[:m].max() * 0.75), len(after))]))
    a, b = max(0, ia - 10), min(len(df), top + 40)
    ov = Overlay()
    levels = [(1.0, "1"), (1.272, "1,272"), (1.618, "1,618"), (2.618, "2,618"), (3.618, "3,618"), (4.618, "4,618 (TP4)")]
    ov.lines += [(ia, A, ib, B, "lgray", ""), (ib, B, ic, C, "lgray", "")]
    ov.lines += [(ic, C + k * (B - A), b, C + k * (B - A), "lgreen" if k > 1 else "lgray", f"uzantı {t}") for k, t in levels
                 if C + k * (B - A) <= hi[a:b].max() * 1.15]
    ov.marks += [(ia, A, "A", "down"), (ib, B, "B", "up"), (ic, C, "C", "down"), (top, hi[top], "zirve", "up")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m.%y")
    reached = [t for k, t in levels if hi[ic:top + 1].max() >= C + k * (B - A)]
    head = (f"Trend fib uzantısı (1d): A {df.index[ia]:%d.%m.%Y} {A:,.0f} → B {B:,.0f} → C {df.index[ic]:%d.%m.%Y} {C:,.0f}; "
            f"seviyeler C + k × (B − A); zirve {hi[top]:,.0f} ({df.index[top]:%d.%m.%Y}); ulaşılan: {', '.join(reached) or '—'}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def rsi(close: pd.Series, n: int = 14) -> pd.Series:
    """Wilder RSI."""
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def pullback_card(df: pd.DataFrame) -> str:
    """M4-112: 1d zigzag L -> H -> L -> H' with H' > H (a big move followed); how deep was the pullback before it, in fib terms."""
    pts = zigzag(df, 0.15)
    pick = None
    for u in range(len(pts) - 3):
        (ia, A, ta), (ib, B, tb), (ic, C, tc), (idd, D, td) = pts[u:u + 4]
        if (ta, tb, tc, td) == ("L", "H", "L", "H") and C > A and D > B and (D - C) > (B - A):
            pick = (ia, A, ib, B, ic, C, idd, D)
    if pick is None:
        return ""
    ia, A, ib, B, ic, C, idd, D = pick
    a, b = max(0, ia - 10), min(len(df), idd + 20)
    r = lambda x: B - x * (B - A)                                                    # noqa: E731  retracement of A -> B
    ov = Overlay()
    ov.boxes += [(ib, r(0.65), b, r(0.618), "zgreen")]
    ov.lines += [(ib, r(0.5), b, r(0.5), "lgray", "EQ 0,5"), (ib, r(0.618), b, r(0.618), "lgreen", "golden 0,618"),
                 (ib, r(0.65), b, r(0.65), "lgreen", "0,65"), (ib, r(0.786), b, r(0.786), "lgray", "0,786"),
                 (ia, A, ib, B, "lgray", ""), (ib, B, ic, C, "lgray", ""), (ic, C, idd, D, "lgray", "")]
    ov.marks += [(ia, A, "bacak dibi", "down"), (ib, B, "bacak tepesi", "up"), (ic, C, f"geri çekilme {(B - C) / (B - A):.3f}", "down"),
                 (idd, D, "büyük hareket", "up")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m.%y")
    head = (f"M4-112, büyük hareketten önce geri çekilme (1d): bacak {df.index[ia]:%d.%m.%Y} {A:,.0f} → {df.index[ib]:%d.%m.%Y} {B:,.0f}; "
            f"geri çekilme {df.index[ic]:%d.%m.%Y} {C:,.0f} = bacağın {(B - C) / (B - A):.3f}'ü; sonra {df.index[idd]:%d.%m.%Y} {D:,.0f} "
            f"(yeşil = golden 0,618–0,65)")
    return f"<section><h2>{head}</h2>{svg}</section>"


def drawdown_card(df: pd.DataFrame) -> str:
    """M4-113: the last time BTC fell >= 20 % below its running all-time high (within our data), and what came after."""
    hi, lo = df.high.to_numpy(), df.low.to_numpy()
    peak = np.maximum.accumulate(hi)
    dd = 1 - lo / peak
    hits = np.flatnonzero(dd >= 0.20)
    if not len(hits):
        return ""
    # first day of the latest drawdown episode that reached 20 %
    j = hits[-1]
    p = int(np.flatnonzero(hi[:j + 1] == peak[j])[-1])
    first = next(k for k in range(p, j + 1) if dd[k] >= 0.20)
    trough = p + int(np.argmin(lo[p:min(len(df), p + 400)]))
    a, b = max(0, p - 20), min(len(df), trough + 60)
    P = hi[p]
    ov = Overlay()
    ov.boxes += [(p, P * 0.75, b, P * 0.80, "zgreen")]
    ov.lines += [(p, P, b, P, "lgray", f"zirve {P:,.0f}"), (p, P * 0.80, b, P * 0.80, "lgreen", "−%20"),
                 (p, P * 0.75, b, P * 0.75, "lgreen", "−%25")]
    ov.marks += [(p, P, "zirve", "up"), (first, P * 0.80, "−%20'ye ilk değiş", "down"), (trough, lo[trough], f"dip −%{100 * (1 - lo[trough] / P):.0f}", "down")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m.%y")
    head = (f"M4-113, zirveden %20–25 düşüş (1d): zirve {df.index[p]:%d.%m.%Y} {P:,.0f}; −%20'ye ilk {df.index[first]:%d.%m.%Y}; "
            f"en derin {df.index[trough]:%d.%m.%Y} {lo[trough]:,.0f} (−%{100 * (1 - lo[trough] / P):.0f}); yeşil bant = swing alım bölgesi (−%20 … −%25)")
    return f"<section><h2>{head}</h2>{svg}</section>"


def no_short_card(df: pd.DataFrame, games: list[dict]) -> str:
    """M4-115: a scalp game whose price went from the relong band down into the SFP zone (the small drop one is tempted to short)
    and then reached TP1; the drop is marked."""
    lo = df.low.to_numpy()
    pick = None
    for g in games:
        if g["res"] != "tp1":
            continue
        seg = lo[g["e"]:g["last"] + 1]
        m = g["e"] + int(np.argmin(seg))
        if g["lv"]["STOP"] < lo[m] <= g["lv"]["SFP 1"]:
            pick = (g, m)
    if pick is None:
        return ""
    g, m = pick
    a, b = max(0, g["i"] - 15), min(len(df), g["last"] + 25)
    ov = Overlay()
    ov.boxes += [(g["k"], g["lv"]["RELONG 1"], b, g["lv"]["RELONG 2"], "zblue"), (g["k"], g["lv"]["SFP 2"], b, g["lv"]["SFP 1"], "zred")]
    ov.lines += [(g["k"], g["lv"][name], b, g["lv"][name], css, f"{name} {r:g}") for name, r, css in SCALP]
    ov.lines += [(g["e"], g["lv"]["RELONG 2"], m, lo[m], "lred", "short açılmaz")]
    ov.marks += [(g["i"], g["L"], "0", "down"), (g["k"], g["H"], "1", "up"), (m, lo[m], "SFP'den dönüş", "down")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m %Hh")
    drop = 100 * (1 - lo[m] / g["lv"]["RELONG 2"])
    head = (f"M4-115, relong bölgesinde short yok (1h): {df.index[g['e']]:%d.%m.%Y %H:%M} fiyat relong'a girdi, SFP bölgesine kadar %{drop:.1f} "
            f"indi ({df.index[m]:%d.%m %H:%M}), sonra TP1'e gitti; kırmızı çizgi = cazip görünen ama açılmayan short")
    return f"<section><h2>{head}</h2>{svg}</section>"


def rsi_card(df: pd.DataFrame) -> str:
    """M4-116: weekly RSI at an extreme (the highest of 80 / 75 / 70 that occurs), the latest such episode, and the pullback after it."""
    r = rsi(df.close)
    hi, lo = df.high.to_numpy(), df.low.to_numpy()
    for level in (80.0, 75.0, 70.0):
        hot = np.flatnonzero(r.to_numpy() >= level)
        hot = hot[hot >= 30]                                                    # Wilder warm-up
        if len(hot):
            break
    else:
        return ""
    last = hot[-1]
    first = last
    while first - 1 in hot:
        first -= 1
    top = first + int(np.argmax(hi[first:min(len(df), last + 4)]))
    after = min(len(df), top + 40)
    bot = top + int(np.argmin(lo[top:after]))
    a, b = max(0, first - 25), min(len(df), bot + 15)
    ov = Overlay()
    ov.marks += [(k, hi[k], f"RSI {r.iloc[k]:.0f}", "up") for k in range(first, last + 1)]
    ov.marks += [(bot, lo[bot], f"−%{100 * (1 - lo[bot] / hi[top]):.0f}", "down")]
    ov.lines += [(top, hi[top], bot, lo[bot], "lred", "")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m.%y")
    head = (f"M4-116, aşırı RSI'dan sonra geri çekilme (1w, BTC; altın verimiz 1w için kısa): haftalık RSI ≥ {level:.0f} "
            f"{df.index[first]:%d.%m.%Y}–{df.index[last]:%d.%m.%Y}, en yüksek {r.iloc[first:last + 1].max():.0f}; zirve {hi[top]:,.0f} → "
            f"{df.index[bot]:%d.%m.%Y} {lo[bot]:,.0f} (−%{100 * (1 - lo[bot] / hi[top]):.0f}); ilk 30 hafta RSI ısınması için atlandı")
    return f"<section><h2>{head}</h2>{svg}</section>"


def month_low_card(df: pd.DataFrame) -> str:
    """M5-52: previous month's low drawn in each month; the latest month that tested it and closed above it."""
    month = df.index.tz_localize(None).to_period("M")
    lows = df.low.groupby(month).min()
    lo, cl = df.low.to_numpy(), df.close.to_numpy()
    pick = None
    months = list(lows.index)
    for u in range(1, len(months) - 1):
        m, prev = months[u], lows.iloc[u - 1]
        idx = np.flatnonzero(month == m)
        touch = [k for k in idx if lo[k] <= prev * 1.003]
        if touch and cl[idx[-1]] > prev:
            pick = (u, touch[0])
    if pick is None:
        return ""
    u, t = pick
    show = [months[v] for v in range(max(1, u - 2), min(len(months), u + 2))]
    idx_all = np.flatnonzero(month.isin(show))
    a, b = int(idx_all[0]), int(idx_all[-1]) + 1
    ov = Overlay()
    for m in show:
        v = months.index(m)
        idx = np.flatnonzero(month == m)
        ov.lines += [(int(idx[0]), lows.iloc[v - 1], int(idx[-1]) + 1, lows.iloc[v - 1], "lblue", f"önceki ay dibi ({months[v - 1].strftime('%m.%Y')})")]
    ov.marks += [(t, lo[t], "test", "down")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m.%y")
    head = (f"M5-52, önceki ayın dibi (1d): her ayın içinde mavi çizgi = bir önceki ayın en düşüğü; {months[u].strftime('%m.%Y')} ayında "
            f"{df.index[t]:%d.%m.%Y} günü test edildi ({lows.iloc[u - 1]:,.0f}), ay üstünde kapandı ({cl[np.flatnonzero(month == months[u])[-1]]:,.0f})")
    return f"<section><h2>{head}</h2>{svg}</section>"


def round_card(df: pd.DataFrame, prefer: int = 100_000) -> str:
    """M5-57: a round level (multiple of 10,000); days that only wicked below vs days that closed below, around the level with most events."""
    lo, cl, op = df.low.to_numpy(), df.close.to_numpy(), df.open.to_numpy()
    best = None
    for lvl in [prefer] + [x for x in range(30_000, 130_000, 10_000) if x != prefer]:
        wick = [k for k in range(1, len(df)) if lo[k] < lvl <= min(op[k], cl[k])]
        close = [k for k in range(1, len(df)) if cl[k] < lvl <= cl[k - 1]]
        close = [k for k in close if k + 30 < len(df)]
        if wick and close and (best is None or len(wick) + len(close) > best[0] or lvl == prefer):
            best = (len(wick) + len(close), lvl, wick, close)
            if lvl == prefer:
                break
    if best is None:
        return ""
    _, lvl, wick, close = best
    k0 = close[-1]
    a, b = max(0, k0 - 60), min(len(df), k0 + 40)
    ov = Overlay()
    ov.lines += [(a, lvl, b, lvl, "lgray", f"{lvl:,.0f}")]
    ov.marks += [(k, lo[k], "fitil", "down") for k in wick if a <= k < b]
    ov.marks += [(k, cl[k], "altında kapanış", "down") for k in close if a <= k < b]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m.%y")
    after = cl[k0 + 30]
    head = (f"M5-57, yuvarlak seviye {lvl:,.0f} (1d): 3 yılda {len(wick)} gün yalnız fitil attı, {len(close)} kez altında kapandı; "
            f"son altında kapanış {df.index[k0]:%d.%m.%Y} {cl[k0]:,.0f}, 30 gün sonra {after:,.0f}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def vwap_card(df: pd.DataFrame) -> str:
    """M5-66: VWAP anchored at a 4h pivot low (10 / 10) after which price rose >= 10 %; touches that held (low <= VWAP < close)
    and the first close below it."""
    hi, lo, cl = df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy()
    tp = (df.high + df.low + df.close).to_numpy() / 3
    vol = df.volume.to_numpy()
    pl = pivots(lo, 10, True)
    pick = None
    for i in np.flatnonzero(pl):
        end = min(len(df), i + 300)
        if hi[i:min(len(df), i + 60)].max() < lo[i] * 1.10:
            continue
        vw = np.cumsum(tp[i:end] * vol[i:end]) / np.cumsum(vol[i:end])
        held = [i + j for j in range(5, end - i) if lo[i + j] <= vw[j] < cl[i + j]]
        brk = next((i + j for j in range(5, end - i) if cl[i + j] < vw[j]), None)
        if len(held) >= 2 and brk is not None and brk > held[0]:
            pick = (i, vw, held, brk)
    if pick is None:
        return ""
    i, vw, held, brk = pick
    a, b = max(0, i - 10), min(len(df), brk + 40, i + len(vw))
    ov = Overlay()
    ov.lines += [(i + j, vw[j], i + j + 1, vw[j + 1], "lblue", "") for j in range(0, b - i - 1)]
    ov.marks += [(i, lo[i], "anchor dip", "down")] + [(k, lo[k], "tuttu", "down") for k in held if k < brk][:6]
    ov.marks += [(brk, cl[brk], "altında kapanış", "down")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m")
    after = cl[min(len(df) - 1, brk + 30)]
    head = (f"M5-66, dipten başlatılan VWAP (4h): dip {df.index[i]:%d.%m.%Y} {lo[i]:,.0f}; mavi = o dipten VWAP; "
            f"{sum(k < brk for k in held)} test tuttu, {df.index[brk]:%d.%m.%Y %H:%M} altında kapandı ({cl[brk]:,.0f}), 30 mum sonra {after:,.0f}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def sunday_open_card(df: pd.DataFrame) -> str:
    """M5-69: the first 3 hours after the Sunday futures open (22:00 UTC; the CME session opens then in summer, 23:00 in winter);
    moves >= 1.5 % and how much of them came back within the next 24 hours."""
    rows = []
    idx = df.index
    for k in np.flatnonzero((idx.day_of_week == 6) & (idx.hour == 22)):
        if k + 27 >= len(df):
            continue
        o = df.open.iloc[k]
        c3 = df.close.iloc[k + 2]
        move = c3 / o - 1
        if abs(move) < 0.015:
            continue
        nxt = df.iloc[k + 3:k + 27]
        back = ((c3 - nxt.low.min()) if move > 0 else (nxt.high.max() - c3)) / abs(c3 - o)
        rows.append((k, move, back))
    if not rows:
        return ""
    half = sum(r[2] >= 0.5 for r in rows)
    k, move, back = rows[-1]
    a, b = max(0, k - 24), min(len(df), k + 40)
    o, c3 = df.open.iloc[k], df.close.iloc[k + 2]
    ov = Overlay()
    ov.lines += [(k, o, b, o, "lgray", "Pazar açılışı"), (k, (o + c3) / 2, b, (o + c3) / 2, "lamber", "hareketin yarısı")]
    ov.marks += [(k, o, "22:00 UTC", "down" if move > 0 else "up"), (k + 2, c3, f"3 saat {100 * move:+.1f}%", "up" if move > 0 else "down")]
    svg = candle_svg(candles(df.iloc[a:b]), ov, a, date="%d.%m %Hh")
    head = (f"M5-69, Pazar açılışı (1h): 3 yılda açılıştan sonraki 3 saatte ≥ %1,5 hareket {len(rows)} kez; {half}'inde (%{100 * half / len(rows):.0f}) "
            f"24 saat içinde en az yarısı geri alındı (sayım, ölçüm değil). Son örnek {df.index[k]:%d.%m.%Y}: {100 * move:+.1f}%, "
            f"geri alınan {back:.0%}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def spot_frame(timeframe: str) -> pd.DataFrame:
    """Binance BTCUSDT spot from 2017 (signals.data.candles), for the rules that need a longer history than the perp data."""
    from signals.data.candles import load_series
    rows = [(c.time, c.open, c.high, c.low, c.close, c.volume, c.taker_buy_volume or 0.0) for c in load_series("BTCUSDT", timeframe).candles]
    df = pd.DataFrame(rows, columns=["time", "open", "high", "low", "close", "volume", "buy_volume"]).set_index("time")
    return df


def red_months_card(m: pd.DataFrame, run: int = 4) -> str:
    """M5-88: runs of >= `run` red monthly candles in a row, and the next two months after each run."""
    red = (m.close < m.open).to_numpy()
    runs, k = [], 0
    while k < len(m):
        if red[k]:
            j = k
            while j + 1 < len(m) and red[j + 1]:
                j += 1
            if j - k + 1 >= run:
                runs.append((k, j))
            k = j + 1
        else:
            k += 1
    if not runs:
        return ""
    after = [(m.close.iloc[min(len(m) - 1, j + 2)] / m.close.iloc[j] - 1) for k, j in runs if j + 2 < len(m)]
    k, j = runs[-1]
    a, b = max(0, k - 6), min(len(m), j + 7)
    ov = Overlay()
    ov.marks += [(t, m.high.iloc[t], "kırmızı", "up") for t in range(k, j + 1)]
    svg = candle_svg(candles(m.iloc[a:b]), ov, a, date="%m.%y")
    ups = sum(x > 0 for x in after)
    head = (f"M5-88, art arda kırmızı aylık mumlar (BTC spot, 2017'den): en az {run} kırmızı ay üst üste {len(runs)} kez; "
            f"bitişten 2 ay sonra fiyat {ups}/{len(after)} kez daha yukarıda (sayım). Son seri {m.index[k]:%m.%Y}–{m.index[j]:%m.%Y} "
            f"({j - k + 1} ay)")
    return f"<section><h2>{head}</h2>{svg}</section>"


def dip_cycle_card(d: pd.DataFrame) -> str:
    """M4-131 / M4-134: after a major 1d low (25 % zigzag), the first bounce, the pullback (higher low or new low) and the next high;
    the latest major low drawn, the counts in the heading."""
    big = [p for p in zigzag(d, 0.25) if p[2] == "L"]
    small = zigzag(d, 0.08)
    lo, hi = d.low.to_numpy(), d.high.to_numpy()
    higher, newlow, sfp_first, cases, depth, beyond = 0, 0, 0, [], [], 0
    for i0, L, _ in big:
        seq = [p for p in small if p[0] > i0][:3]          # bounce high, pullback low, next high
        if len(seq) < 3 or seq[0][2] != "H" or seq[1][2] != "L":
            continue
        (ih1, H1, _), (il2, L2, _), (ih2, H2, _) = seq
        # SFP before the rally: the low itself swept an earlier low within 30 days by < 3 % and closed back above it that day
        prior = lo[max(0, i0 - 30):max(0, i0 - 3)]
        if len(prior) and prior.min() > L and (prior.min() - L) / prior.min() < 0.03 and d.close.iloc[i0] > prior.min():
            sfp_first += 1
        if L2 > L:
            higher += 1
        else:
            newlow += 1
        depth.append((H1 - L2) / (H1 - L))                    # share of the first bounce given back
        beyond += H2 > H1
        cases.append((i0, L, ih1, H1, il2, L2, ih2, H2))
    if not cases:
        return ""
    i0, L, ih1, H1, il2, L2, ih2, H2 = cases[-1]
    a, b = max(0, i0 - 40), min(len(d), ih2 + 20)
    ov = Overlay()
    ov.lines += [(i0, L, ih1, H1, "lgray", ""), (ih1, H1, il2, L2, "lgray", ""), (il2, L2, ih2, H2, "lgray", ""),
                 (i0, L, b, L, "lgray", "dip")]
    ov.marks += [(i0, L, "dip", "down"), (ih1, H1, "ilk tepki", "up"), (il2, L2, "düzeltme", "down"), (ih2, H2, "sonraki tepe", "up")]
    svg = candle_svg(candles(d.iloc[a:b]), ov, a, date="%d.%m.%y")
    n = higher + newlow
    med = float(np.median(depth))
    head = (f"M4-131 / M4-134, dip → ilk tepki → düzeltme (BTC spot 1d, 2017'den): %25'lik {n} büyük dipte ilk tepkinin (≥ %8) "
            f"ortanca {med:.0%}'i geri verildi, sonraki tepe {beyond}/{n} kez ilk tepkiyi geçti; büyük dibin kendisi {sfp_first} kez önceki "
            f"dibin SFP'siydi (sayım, ölçüm değil; dip geriye bakarak seçildiği için düzeltme onu kıramaz). Son örnek: dip "
            f"{d.index[i0]:%d.%m.%Y} {L:,.0f}, ilk tepki {H1:,.0f}, düzeltme {L2:,.0f}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def asset_frame(asset: str, timeframe: str) -> pd.DataFrame:
    """Any asset from signals.data.candles (BTCUSDT spot from 2017, ES / GC futures from Yahoo)."""
    from signals.data.candles import load_series
    rows = [(c.time, c.open, c.high, c.low, c.close, c.volume, c.taker_buy_volume or 0.0) for c in load_series(asset, timeframe).candles]
    return pd.DataFrame(rows, columns=["time", "open", "high", "low", "close", "volume", "buy_volume"]).set_index("time")


def drop_tp_card(d: pd.DataFrame) -> str:
    """M4-135 / M4-138: the drop game. 1d zigzag (12 %) A (high) -> B (low) -> C (lower high), extensions C - k x (A - B); where the
    next low D ended, as k = (C - D) / (A - B). Counts only; the latest case drawn."""
    pts = zigzag(d, 0.12)
    ks, cases = [], []
    for u in range(len(pts) - 3):
        (ia, A, ta), (ib, B, tb), (ic, C, tc), (idd, D, td) = pts[u:u + 4]
        if (ta, tb, tc, td) == ("H", "L", "H", "L") and C < A:
            k = (C - D) / (A - B)
            ks.append(k)
            cases.append((ia, A, ib, B, ic, C, idd, D, k))
    if not cases:
        return ""
    bands = [("< 1", lambda k: k < 1), ("1–1,272", lambda k: 1 <= k < 1.272), ("1,272–1,618", lambda k: 1.272 <= k < 1.618),
             ("1,618–2,618", lambda k: 1.618 <= k < 2.618), ("≥ 2,618", lambda k: k >= 2.618)]
    dist = ", ".join(f"{t}: {sum(f(k) for k in ks)}" for t, f in bands)
    ia, A, ib, B, ic, C, idd, D, k = cases[-1]
    a, b = max(0, ia - 10), min(len(d), idd + 30)
    lo_win = d.low.iloc[a:b].min()
    ov = Overlay()
    ov.lines += [(ia, A, ib, B, "lgray", ""), (ib, B, ic, C, "lgray", ""), (ic, C, idd, D, "lgray", "")]
    ov.lines += [(ic, C - m * (A - B), b, C - m * (A - B), "lgreen" if m > 1 else "lgray", f"düşüş uzantısı {t}")
                 for m, t in [(1.0, "1"), (1.272, "1,272"), (1.618, "1,618"), (2.618, "2,618")] if C - m * (A - B) >= lo_win * 0.85]
    ov.marks += [(ia, A, "A", "up"), (ib, B, "B", "down"), (ic, C, "C", "up"), (idd, D, "D (sonraki dip)", "down")]
    svg = candle_svg(candles(d.iloc[a:b]), ov, a, date="%d.%m.%y")
    head = (f"M4-135 / M4-138, düşüş oyununun uzantıları (BTC spot 1d, 2017'den, %12 zigzag): tepe A → dip B → alçalan tepe C, "
            f"seviyeler C − k × (A − B). {len(ks)} örnekte sonraki dip D'nin k'si: {dist}; ortanca {np.median(ks):.2f} (sayım, ölçüm değil). "
            f"Son örnek: C {d.index[ic]:%d.%m.%Y} {C:,.0f}, D {d.index[idd]:%d.%m.%Y} {D:,.0f}, k = {k:.2f}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def btc_es_card(btc: pd.DataFrame, es: pd.DataFrame, days: int = 7) -> str:
    """M4-128: BTC major lows (1d, 20 % zigzag) and whether the S&P future (ES) made a 10 / 10 pivot low within +-days;
    control = the same share for every BTC day."""
    es_lo = es.low.to_numpy()
    es_piv = es.index[pivots(es_lo, 10, True)].normalize()
    piv_days = pd.DatetimeIndex(es_piv)
    lows = [p for p in zigzag(btc, 0.20) if p[2] == "L" and btc.index[p[0]] >= es.index[0] + pd.Timedelta(days=30)]

    def near(t: pd.Timestamp) -> bool:
        return bool(len(piv_days) and np.min(np.abs((piv_days - t.normalize()).days)) <= days)

    hits = [p for p in lows if near(btc.index[p[0]])]
    span = btc.index[(btc.index >= es.index[0] + pd.Timedelta(days=30)) & (btc.index <= es.index[-1] - pd.Timedelta(days=15))]
    base = np.mean([near(t) for t in span]) if len(span) else float("nan")
    if not lows:
        return ""
    i0, L, _ = lows[-1]
    a, b = max(0, i0 - 60), min(len(btc), i0 + 60)
    ov = Overlay()
    ov.marks += [(i0, L, "BTC büyük dip", "down")]
    for t in piv_days[(piv_days >= btc.index[a]) & (piv_days < btc.index[b - 1])]:
        j = btc.index.searchsorted(t)
        if a <= j < b:
            ov.marks.append((j, btc.high.iloc[j], "ES dibi", "up"))
    svg = candle_svg(candles(btc.iloc[a:b]), ov, a, date="%d.%m.%y")
    head = (f"M4-128, BTC dipleri ile S&P dipleri (1d): {len(lows)} büyük BTC dibinin (%20 zigzag) {len(hits)}'inde (%{100 * len(hits) / len(lows):.0f}) "
            f"±{days} gün içinde S&P vadelisinin 10/10 dibi var; rastgele bir günde bu oran %{100 * base:.0f} (sayım, ölçüm değil). "
            f"Son büyük dip {btc.index[i0]:%d.%m.%Y} {L:,.0f}; üstte işaretli = ES dipleri")
    return f"<section><h2>{head}</h2>{svg}</section>"


def month_vwap_card(h: pd.DataFrame, move: float = 0.03, horizon: int = 120) -> str:
    """M5-96: the previous month's VWAP as resistance / support. First test in the new month (from the side the month opened on);
    'tuttu' = price moved `move` away from the level before closing `move` through it, within `horizon` 1h bars."""
    tp = (h.high + h.low + h.close) / 3
    per = h.index.tz_localize(None).to_period("M") if h.index.tz is not None else h.index.to_period("M")
    pv = (tp * h.volume).groupby(per).sum() / h.volume.groupby(per).sum()
    hi, lo, cl = h.high.to_numpy(), h.low.to_numpy(), h.close.to_numpy()
    res = {"direnç": [0, 0], "destek": [0, 0]}
    examples = []
    months = pv.index
    for m_prev, m in zip(months[:-1], months[1:]):
        lvl = pv[m_prev]
        idx = np.flatnonzero(per == m)
        if len(idx) < 10:
            continue
        s = idx[0]
        side = "direnç" if h.open.iloc[s] < lvl else "destek"
        t = next((j for j in idx if (hi[j] >= lvl if side == "direnç" else lo[j] <= lvl)), None)
        if t is None or t == s:
            continue
        out = None
        for j in range(t, min(len(h), t + horizon)):
            away = lo[j] <= lvl * (1 - move) if side == "direnç" else hi[j] >= lvl * (1 + move)
            thru = cl[j] >= lvl * (1 + move) if side == "direnç" else cl[j] <= lvl * (1 - move)
            if thru:
                out = "kırıldı"; break
            if away:
                out = "tuttu"; break
        if out is None:
            continue
        res[side][0 if out == "tuttu" else 1] += 1
        examples.append((t, lvl, side, out, s, idx[-1]))
    if not examples:
        return ""
    held = [e for e in examples if e[3] == "tuttu"]
    t, lvl, side, out, s, e_end = (held or examples)[-1]
    a, b = max(0, s - 24), min(len(h), t + 96)
    ov = Overlay()
    ov.lines += [(s, lvl, b, lvl, "lblue", "geçen ayın VWAP'ı")]
    ov.marks += [(t, hi[t] if side == "direnç" else lo[t], f"ilk test: {out}", "up" if side == "direnç" else "down")]
    svg = candle_svg(candles(h.iloc[a:b]), ov, a, date="%d.%m %Hh")
    r, sp = res["direnç"], res["destek"]
    head = (f"M5-96, geçen ayın VWAP'ı (1h perp): ayın ilk testinde, %{100 * move:.0f} uzaklaşma ile %{100 * move:.0f} öte kapanıştan hangisi önce; "
            f"direnç olarak {r[0]} tuttu / {r[1]} kırıldı, destek olarak {sp[0]} tuttu / {sp[1]} kırıldı (sayım, ölçüm değil). "
            f"Örnek {h.index[t]:%d.%m.%Y %H:%M}: seviye {lvl:,.0f}, {side}")
    return f"<section><h2>{head}</h2>{svg}</section>"


def npoc_card(bars: pd.DataFrame, h: pd.DataFrame, move: float = 0.01, horizon: int = 24, within: int = 30) -> str:
    """M5-96 / M4-124: daily POC from 5m bars (0.1 % price bins of typical price, volume-weighted); naked until the first later 1h bar
    whose range contains it (within `within` days). Reaction = `move` away from the approach side before a 1h close `move` through it.
    Control: the same day's open price as the level, same rules."""
    tp = ((bars.high + bars.low + bars.close) / 3).to_numpy()
    vol = bars.volume.to_numpy()
    day = bars.index.normalize()
    hi, lo, cl, op = h.high.to_numpy(), h.low.to_numpy(), h.close.to_numpy(), h.open.to_numpy()
    hday = h.index.normalize()

    def outcome(level: float, after: int) -> tuple[str, int] | None:
        end = min(len(h), after + within * 24)
        t = next((j for j in range(after, end) if lo[j] <= level <= hi[j]), None)
        if t is None or t == 0:
            return None
        above = cl[t - 1] > level                        # came from above -> support test
        for j in range(t, min(len(h), t + horizon)):
            up, dn = hi[j] >= level * (1 + move), lo[j] <= level * (1 - move)
            if (cl[j] < level * (1 - move)) if above else (cl[j] > level * (1 + move)):
                return "kırıldı", t
            if (up if above else dn) and not (dn if above else up):
                return "tepki", t
        return None

    poc_res, ctl_res, pick = [0, 0], [0, 0], None
    days = pd.unique(day)
    starts = np.searchsorted(day, days)
    ends = np.append(starts[1:], len(day))
    for dd, s, e in zip(days, starts, ends):
        if e - s < 200:
            continue
        p0 = op_day = bars.open.iloc[s]
        bins = np.round(np.log(tp[s:e] / p0) / 0.001)
        vb = pd.Series(vol[s:e]).groupby(bins).sum()
        poc = p0 * np.exp(vb.idxmax() * 0.001)
        after = int(np.searchsorted(hday, dd + pd.Timedelta(days=1)))
        if after >= len(h) - 48:
            continue
        o = outcome(poc, after)
        if o:
            poc_res[0 if o[0] == "tepki" else 1] += 1
            if o[0] == "tepki":
                pick = (dd, poc, after, o[1])
        c = outcome(op_day, after)
        if c:
            ctl_res[0 if c[0] == "tepki" else 1] += 1
    if pick is None:
        return ""
    dd, poc, after, t = pick
    s0 = int(np.searchsorted(hday, dd))
    a, b = max(0, s0 - 6), min(len(h), t + 30)
    ov = Overlay()
    ov.lines += [(s0, poc, b, poc, "lblue", f"günlük POC {dd:%d.%m}")]
    ov.marks += [(t, poc, "ilk dönüş", "down" if cl[t - 1] > poc else "up")]
    svg = candle_svg(candles(h.iloc[a:b]), ov, a, date="%d.%m %Hh")
    pr = poc_res[0] / max(1, sum(poc_res))
    cr = ctl_res[0] / max(1, sum(ctl_res))
    head = (f"M5-96 / M4-124, test edilmemiş günlük POC'a ilk dönüş (perp, POC 5m'den): %{100 * move:.0f} tepki mi, %{100 * move:.0f} öte kapanış mı "
            f"({horizon} saatte): POC'ta {poc_res[0]} tepki / {poc_res[1]} kırılım (%{100 * pr:.0f}); aynı günün açılış fiyatında "
            f"{ctl_res[0]} / {ctl_res[1]} (%{100 * cr:.0f}) (sayım, ölçüm değil)")
    return f"<section><h2>{head}</h2>{svg}</section>"


def main() -> None:
    bars = load_5m("BTCBN")
    h1, h4, d1 = frame(bars, "1h"), frame(bars, "4h"), frame(bars, "1d")
    w1 = frame(bars, "1w")
    end = h1.index[-1]
    since = end - pd.Timedelta(days=365)
    games = scalp_games(h1, since)
    won = [g for g in games if g["res"] == "tp1" and g["best"] in ("TP2", "TP3", "MARKET SELL")]
    lost = [g for g in games if g["res"] == "stop"]
    cards = []
    if won:
        cards.append(scalp_card(h1, won[-1], "Scalp fib oyunu, hedefe giden örnek (1h)"))
    if lost:
        cards.append(scalp_card(h1, lost[-1], "Scalp fib oyunu, stop olan örnek (1h)"))
    cards += [leg_card(h4, since), trend_card(d1)]
    cards += [pullback_card(d1), drawdown_card(d1), no_short_card(h1, games), rsi_card(w1), month_low_card(d1), round_card(d1)]
    cards += [vwap_card(h4), sunday_open_card(h1)]
    sd = spot_frame("1d")
    cards += [red_months_card(spot_frame("1M")), dip_cycle_card(sd)]
    cards += [drop_tp_card(sd), btc_es_card(sd, asset_frame("ES", "1d")), month_vwap_card(h1), npoc_card(bars, h1)]
    css = (":root{--bg:#fff;--fg:#1d1d1f;--muted:#6e6e73;--grid:#e5e5ea;--good:#1a7f37;--bad:#c62828;--motive:#1f6feb;--guide:#b26a00;--corr:#8e8e93}"
           "@media (prefers-color-scheme:dark){:root{--bg:#141414;--fg:#f2f2f2;--muted:#a1a1a6;--grid:#2c2c2e}}"
           "body{background:var(--bg);color:var(--fg);font:14px system-ui;margin:16px;max-width:820px}h2{font-size:14px;line-height:1.4}"
           "svg{width:100%;height:auto}" + CHART_CSS)
    intro = ("<p>Binance BTCUSDT perp, kendi verimizle çizildi; örnekler kuralla otomatik seçildi (istatistik değil, yalnız kuralın görünüşü). "
             f"Scalp oyunlarında son 1 yılda {len(games)} oyun bulundu: TP1 önce {sum(g['res'] == 'tp1' for g in games)}, "
             f"stop önce {sum(g['res'] == 'stop' for g in games)} (ölçüm değil, sayım; backtest ayrıca yapılacak).</p>")
    page = (f"<!doctype html><html lang='tr'><meta charset='utf-8'><title>M4 M5 fib örnekleri</title><style>{css}</style>"
            "<h1>M4 / M5 kuralları: fib örnekleri</h1>" + intro + "".join(c for c in cards if c) + "</html>")
    OUT.write_text(page, encoding="utf-8")
    print(OUT, len([c for c in cards if c]), "grafik;", len(games), "oyun")


if __name__ == "__main__":
    main()
