r"""M1 Monday range method (signals/rules/another_source/M1.md, "Pazartesi aralığı yöntemi" and "R ve risk sistemi").

Range: the Monday UTC day's high H, low L, EQ = (H + L) / 2, size s = H - L; known at Tuesday 00:00 UTC, valid until Sunday's end.
Zones (his extensions, 0 = H, 1 = L): long zone = L - 0.114 s ... L - 0.214 s (first deviation); short zone = H + 0.114 s ... H + 0.214 s.
Deeper zone (variant): 1.618 = L - 0.618 s (long) / H + 0.618 s (short).
Trigger, 15m bars (Binance BTCUSDT perp): a bar's wick reaches the zone (long: low <= L - 0.114 s); within the next 2 bars (his "~30 min") a
bar closes back above the zone's top (L - 0.114 s) -> entry at that close. A close below the zone's bottom (L - 0.214 s) first = no trade
(break). Stop = the lowest low since the wick, minus 0.1 % (his "iğne altı"). At most 5 % stop. One entry per side per week (first touch).
Management (his R system): 1R = entry -> stop. TP1 = his "normal VWAP" (the UTC-day VWAP at the entry bar) when it is above the entry,
otherwise Monday EQ: 50 % closed (KMS), stop to entry. TP2 = the opposite side (H): 25 %, stop to TP1. TP3 = the opposite side's first
deviation (H + 0.114 s): 25 %. The stop also goes to entry as soon as a 15m bar closes back inside the range (above L), his rule 8. Whatever
is left is closed at Sunday's last close. Fee 0.11 % round trip. Shorts mirrored.
Days: main = entries Tuesday-Thursday (his "prime" days); control = Friday-Sunday (his manipulation / low-volume days). A second control:
the same method on the TUESDAY range (entries Wednesday-Sunday): is the effect Monday's?
Reported: (1) TP1 before the stop (his success), (2) the opposite side reached, (3) total R and win rate (net R > 0); last 3 years and last
year. His claim: "80-90 % if applied the same every week".

  .\venv\Scripts\python.exe -m signals.sources.m1_monday     -> signals/reports/m1-pazartesi.md (+ m1-pazartesi.json: every trade)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m

FEE = 0.11
ROOM = 0.1
MAX_STOP = 5.0
WAIT = 2
REPORT = Path(__file__).resolve().parents[1] / "reports" / "m1-pazartesi.md"


def day_vwap(bars5: pd.DataFrame, index15: pd.DatetimeIndex) -> pd.Series:
    """The UTC-day VWAP known at each 15m bar's close (from the 5m quote and base volume since 00:00 UTC)."""
    day = bars5.index.floor("1D")
    q = bars5["quote_volume"].groupby(day).cumsum()
    v = bars5["volume"].groupby(day).cumsum()
    vw = (q / v).rename("vwap")
    close_time = bars5.index + pd.Timedelta("5min")
    vw.index = close_time
    return vw.reindex(index15 + pd.Timedelta("15min"), method="ffill").set_axis(index15)


def ranges(D: pd.DataFrame, weekday: int) -> pd.DataFrame:
    """The range of every `weekday` (0 = Monday) UTC day: H, L; trading window = the next day 00:00 until Sunday's end."""
    daily = D.resample("1D").agg({"high": "max", "low": "min"}).dropna()
    rows = []
    for t, r in daily.iterrows():
        if t.weekday() != weekday:
            continue
        start = t + pd.Timedelta("1D")
        end = t + pd.Timedelta(days=7 - weekday)          # Monday 00:00 of the next week
        rows.append({"day": t, "H": r["high"], "L": r["low"], "start": start, "end": end})
    return pd.DataFrame(rows)


def trades(D: pd.DataFrame, vw: pd.Series, R: pd.DataFrame, depth: float = 0.114, deep: float = 0.214, min_stop: float = 0.0,
           inside_closes: int = 0, tp1_mode: str = "vwap", carry_days: int = 0, min_range: float = 0.0,
           inside_be: bool = True, be_lock: float = 0.0) -> list[dict]:
    """inside_closes > 0: his 23.01.2024 rule instead of the 30-min one — after the wick, `inside_closes` 15m closes in a row back inside the
    range (long: above L) within 8 bars; entry at the last of them.
    Improvement step 2 (5 Dec 2026): inside_be = his rule 8 (a close back inside the range moves the stop to entry); be_lock = when the
    stop moves to entry it is put this many % of price beyond it (covering the fee), so a break-even exit is not a small loss."""
    h, l, c, o = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy(), D["open"].to_numpy()
    idx = D.index
    vwa = vw.to_numpy()
    out = []
    for _, w in R.iterrows():
        H, L = w["H"], w["L"]
        s = H - L
        if s <= 0:
            continue
        EQ = (H + L) / 2
        if 100 * s / L < min_range:
            continue
        a = idx.searchsorted(w["start"])
        bw = idx.searchsorted(w["end"])                                     # entries only inside the range's own week
        b = min(len(idx), idx.searchsorted(w["start"] + pd.Timedelta(days=carry_days))) if carry_days else bw   # exits may run longer
        for side in (1, -1):
            if side == 1:
                top, bottom, inside, opp, opp_ext = L - depth * s, L - deep * s, L, H, H + 0.114 * s
            else:
                top, bottom, inside, opp, opp_ext = H + depth * s, H + deep * s, H, L, L - 0.114 * s
            j = a
            while j < bw:
                touched = l[j] <= top if side == 1 else h[j] >= top
                if not touched:
                    j += 1
                    continue
                ext = l[j] if side == 1 else h[j]
                entry_at = None
                run = 0
                for k in range(j, min(j + 1 + (8 if inside_closes else WAIT), b)):
                    ext = min(ext, l[k]) if side == 1 else max(ext, h[k])
                    broke = c[k] < bottom if side == 1 else c[k] > bottom
                    if broke:
                        break
                    if inside_closes:
                        run = run + 1 if (c[k] - inside) * side > 0 else 0
                        if run >= inside_closes:
                            entry_at = k
                            break
                        continue
                    back = c[k] > top if side == 1 else c[k] < top
                    if back:
                        entry_at = k
                        break
                if entry_at is None:
                    break                              # first touch failed: no trade on this side this week
                px = c[entry_at]
                stop = ext * (1 - ROOM / 100) if side == 1 else ext * (1 + ROOM / 100)
                floor = px * (1 - side * min_stop / 100)          # his stop distances: 0.8 % (good entry) ... 1.5 % ... ~2 % (R-3)
                stop = min(stop, floor) if side == 1 else max(stop, floor)
                risk = (px - stop) * side
                if risk <= 0 or 100 * risk / px > MAX_STOP:
                    break
                v = vwa[entry_at]
                tp1 = EQ if tp1_mode == "eq" else (v if (v - px) * side > 0 else EQ)
                rec = simulate(h, l, c, idx, entry_at, b, side, px, stop, risk, tp1, opp, opp_ext, inside, w["day"], inside_be, be_lock, o)
                rec.update({"ext": float(ext), "wick": idx[j], "H": float(H), "L": float(L)})
                out.append(rec)
                break                                  # one entry per side per week
    return out


def simulate(h, l, c, idx, e, b, side, px, stop, risk, tp1, tp2, tp3, inside, day, inside_be: bool = True, be_lock: float = 0.0,
             o=None) -> dict:
    """o (the opens; audit 5 Dec 2026): a candle that opens beyond the stop fills at its open, as in the live engine. It matters when the
    stop is moved to a price the market is already beyond (e.g. TP1 just above the entry, the stop then to entry + 0.15 %): before, such a
    stop was filled at its own price, a price the market was not at."""
    stop0 = stop
    be = px * (1 + side * be_lock / 100)                  # the break-even stop (entry, or a little beyond it)
    left, realized, step = 1.0, 0.0, 0
    reached_tp1 = reached_opp = False
    exit_k = b - 1
    why = "week end"
    for k in range(e + 1, b):
        hit_stop = l[k] <= stop if side == 1 else h[k] >= stop
        if hit_stop:
            fill = o[k] if o is not None and (o[k] - stop) * side < 0 else stop
            realized += left * (fill - px) * side / risk
            left, exit_k = 0.0, k
            why = "stop" if stop == stop0 else ("break-even before TP1" if not reached_tp1 else "stop after TP1")
            break
        fav = h[k] if side == 1 else l[k]
        for n, (tp, part) in enumerate(((tp1, 0.5), (tp2, 0.25), (tp3, 0.25))):
            if step == n and (fav - tp) * side >= 0:
                realized += part * (tp - px) * side / risk
                left -= part
                step += 1
                if n == 0:
                    reached_tp1 = True
                    stop = be if (be - stop) * side > 0 else stop
                elif n == 1:
                    reached_opp = True
                    stop = tp1
        if left <= 1e-9:
            exit_k = k
            why = "TP3"
            break
        if inside_be and (c[k] - inside) * side > 0 and (be - stop) * side > 0:
            stop = be                                  # back inside the range: stop to entry
    if left > 1e-9:
        realized += left * (c[exit_k] - px) * side / risk
    net = realized - FEE / (100 * risk / px)
    return {"time": idx[e], "day": day, "side": "LONG" if side == 1 else "SHORT", "entry": float(px), "stopPct": round(100 * risk / px, 3),
            "tp1": reached_tp1, "opposite": reached_opp, "r": float(net), "stop": float(stop0), "tp1Price": float(tp1), "tp2Price": float(tp2),
            "tp3Price": float(tp3), "exitTime": idx[exit_k], "exit": why}


def stats(T: pd.DataFrame) -> str:
    if T.empty:
        return "0 işlem"
    return (f"{len(T)} işlem · TP1 %{100 * T.tp1.mean():.0f} · karşı uç %{100 * T.opposite.mean():.0f} · kazanan %{100 * (T.r > 0).mean():.0f} · "
            f"{T.r.sum():+.1f}R ({T.r.mean():+.2f}R/işlem)")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    vw = day_vwap(bars5, D.index)
    end = D.index[-1]
    variants = {
        "Pazartesi, 1,114–1,214, Salı–Perşembe, stop iğne altı (ANA)": (0, 0.114, 0.214, {1, 2, 3}, 0.0),
        "aynı, stop en az %0,8 (M1: iyi giriş)": (0, 0.114, 0.214, {1, 2, 3}, 0.8),
        "aynı, stop en az %1,5 (M1: kötü giriş)": (0, 0.114, 0.214, {1, 2, 3}, 1.5),
        "aynı, stop en az %2 (M1 R-3: ortalamanın ~%2'si)": (0, 0.114, 0.214, {1, 2, 3}, 2.0),
        "Pazartesi, 1,114–1,214, Cuma–Pazar (kontrol: manipülasyon günleri), stop en az %0,8": (0, 0.114, 0.214, {4, 5, 6}, 0.8),
        "Pazartesi, derin 1,618 (±0,05), Salı–Perşembe, stop en az %0,8": (0, 0.568, 0.668, {1, 2, 3}, 0.8),
        "Salı aralığı (kontrol: Pazartesi'ye özgü mü?), Çarşamba–Pazar, stop en az %0,8": (1, 0.114, 0.214, {2, 3, 4, 5, 6}, 0.8),
        "Monday High / Low SFP'si (iğne H/L ötesi, 30 dk içinde içeri kapanış; 25.04.2025), Salı–Perşembe, stop en az %0,8": (0, 0.0, 0.214, {1, 2, 3}, 0.8),
        "Monday High / Low SFP'si, stop en az %1,5": (0, 0.0, 0.214, {1, 2, 3}, 1.5),
        "Sapmadan sonra aralık içinde 3 × 15m kapanış (23.01.2024), Salı–Perşembe, stop en az %0,8": (0, 0.0, 0.214, {1, 2, 3}, 0.8, 3),
        "aynı, stop en az %1,5": (0, 0.0, 0.214, {1, 2, 3}, 1.5, 3),
    }
    lines = ["# M1: Pazartesi aralığı yöntemi", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · TP1'e stopsuz ulaşan (M1'in başarısı) · karşı uca ulaşan · net kazanan · toplam R.", "",
             "| kurulum | yön | **son 3 yıl** | **son 1 yıl** |", "|---|---|---|---|"]
    dump = {}
    for name, (wd, d1, d2, days, min_stop, *extra) in variants.items():
        T = pd.DataFrame(trades(D, vw, ranges(D, wd), d1, d2, min_stop, *extra))
        T = T[T.time.dt.day_of_week.isin(days)] if not T.empty else T
        dump[name] = T
        for side in ("LONG", "SHORT", "ikisi"):
            S = T if side == "ikisi" else T[T.side == side]
            one = S[S.time >= end - pd.Timedelta(days=365)]
            lines.append(f"| {name} | {side} | {stats(S)} | {stats(one)} |")
        print(name, stats(T), flush=True)
    lines += ["", "Not: mekanik test; M1'in canlıda baktığı kesişim (confluence), OI / CVD tepkisi ve AVWAP ilk test şartı bu tabloda yok "
              "(sonraki satırlarda ayrı ayrı eklenecek).", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    main_t = dump["aynı, stop en az %0,8 (M1: iyi giriş)"]
    REPORT.with_suffix(".json").write_text(json.dumps([{**r, "time": str(r["time"]), "day": str(r["day"]), "exitTime": str(r["exitTime"]), "wick": str(r["wick"])}
                                                       for r in main_t.to_dict("records")], ensure_ascii=False), encoding="utf-8")
    examples(D, main_t, end)
    print(REPORT)


def examples(D: pd.DataFrame, T: pd.DataFrame, end: pd.Timestamp) -> None:
    """4 example weeks of the last year (2 winners, 2 losers) on 1h candles: Monday range, zones, entry / stop / targets / exit."""
    from signals.data.candles import Candle
    from signals.rules.chart import CHART_CSS, Overlay, candle_svg
    H1 = D.resample("1h").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum", "buy_volume": "sum"}).dropna()
    last = T[T.time >= end - pd.Timedelta(days=365)]
    pick = pd.concat([last[last.r > 0].nlargest(2, "r"), last[last.r <= 0].head(2)])
    cards = []
    for _, t in pick.iterrows():
        day = pd.Timestamp(t["day"])
        win = H1[(H1.index >= day) & (H1.index < day + pd.Timedelta(days=7))]
        cs = [Candle(i.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume, r.buy_volume) for i, r in win.iterrows()]
        mon = win[win.index < day + pd.Timedelta("1D")]
        Hh, Ll = mon.high.max(), mon.low.min()
        s = Hh - Ll
        n = len(cs)
        ie = win.index.searchsorted(t["time"].floor("1h"))
        ix = win.index.searchsorted(pd.Timestamp(t["exitTime"]).floor("1h"))
        ov = Overlay()
        ov.boxes += [(0, Ll, 24, Hh, "zblue"), (24, Ll - 0.214 * s, n, Ll - 0.114 * s, "zgreen"), (24, Hh + 0.114 * s, n, Hh + 0.214 * s, "zred")]
        ov.lines += [(0, Hh, n, Hh, "lgray", "Monday High"), (0, Ll, n, Ll, "lgray", "Monday Low"), (0, (Hh + Ll) / 2, n, (Hh + Ll) / 2, "lgray", "EQ"),
                     (ie, t["stop"], min(n, ix + 1), t["stop"], "lred", "stop"), (ie, t["tp1Price"], min(n, ix + 1), t["tp1Price"], "lgreen", "TP1")]
        ov.marks += [(ie, t["entry"], "giriş", "up" if t["side"] == "LONG" else "down")]
        svg = candle_svg(cs, ov, 0, date="%a %d.%m")
        head = (f"{day:%d.%m.%Y} haftası · {t['side']} · giriş {t['time']:%a %H:%M} UTC · stop %{t['stopPct']:.2f} · "
                f"TP1 {'✓' if t['tp1'] else '✗'} · karşı uç {'✓' if t['opposite'] else '✗'} · sonuç {t['r']:+.2f}R")
        cards.append(f"<section><h2>{head}</h2>{svg}</section>")
    css = (":root{--bg:#fff;--fg:#1d1d1f;--muted:#6e6e73;--grid:#e5e5ea;--good:#1a7f37;--bad:#c62828;--motive:#1f6feb;--guide:#b26a00;--corr:#8e8e93}"
           "@media (prefers-color-scheme:dark){:root{--bg:#141414;--fg:#f2f2f2;--muted:#a1a1a6;--grid:#2c2c2e}}"
           "body{background:var(--bg);color:var(--fg);font:14px system-ui;margin:16px;max-width:820px}h2{font-size:14px}svg{width:100%;height:auto}" + CHART_CSS)
    page = (f"<!doctype html><html lang='tr'><meta charset='utf-8'><title>M1 Pazartesi örnekleri</title><style>{css}</style>"
            "<h1>M1 Pazartesi aralığı: 4 örnek hafta (son 1 yıl)</h1>"
            "<p>1h mumlar, Binance BTCUSDT perp. Mavi kutu: Pazartesi aralığı; yeşil bant: long bölgesi (1,114–1,214); kırmızı bant: short bölgesi. "
            "Stop en az %0,8 çeşidi. Kendi verimizle çizildi.</p>" + "".join(cards) + "</html>")
    REPORT.with_name("m1-pazartesi-ornekler.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
