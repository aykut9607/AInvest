r"""M5 backtests (signals/rules/another_source/M5.md): the calendar, candle and VWAP rules. Binance BTCUSDT perp, 27.11.2023-27.11.2026,
results for the last 3 years and the last year, each with a control. (The fib / level / nPOC rules M5 shares with M4 are in m4_rules.py.)

1. Sessions (M5-46 "Asia pressure", M5-77): mean 1h-close return per session, UTC: Asia 00-08, Europe 08-13, US 13-21, late 21-24;
   t = mean / (sd / sqrt n).
2. Weekend (M5-26, M5-92): sign of Saturday+Sunday vs sign of Monday-Wednesday; share opposite (independent signs: ~50 %).
   M5-29: Sunday 20:00-24:00 UTC (New York evening) direction vs the Monday-Friday direction; share same.
   M5-69: a >= 1.5 % move in the 3 hours after Sunday 22:00 UTC, half of it back within 24 h; control: the same at 22:00 UTC on other days.
3. M5-52: share of months that trade below the previous month's low, and above its high; among months that close above the previous
   high, how many tested the previous low first.
4. M5-57: 10,000 $ levels, first daily close below (from above) vs a wick below with the close above; 10-day return after.
5. M5-48: a daily doji (body <= 10 % of range) after a 5-day rise >= 5 %; next 5 days; control: every day after such a rise.
6. M5-84: a daily drop <= -5 %; "V" = a close above that day's open within 3 days; new low below the drop day's low within 14 days, V vs no V.
7. M5-86: daily SFP of the 20-day low (low below it, close above it); confirmed = the next day closes above the SFP day's high;
   10-day return, confirmed vs not.
8. M5-66: VWAP anchored at a 4h pivot low (10 / 10) after a >= 10 % rise; first touches: 1 ATR back up before a close 1 ATR below
   (48 candles); control: the 4h SMA 50 with the same rule at the same times.
9. M5-64: shorts after a rise vs after a fall: every 1h close, the previous 4 h return > +1 % or < -1 %; the next 24 h return (short gains
   when negative). Mirror for longs.

  .\venv\Scripts\python.exe -m signals.sources.m5_rules      -> signals/reports/m5.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.sources.m4_visuals import atr, pivots

REPORT = Path(__file__).resolve().parents[1] / "reports" / "m5.md"


def tstat(x: pd.Series) -> float:
    x = x.dropna()
    return float(x.mean() / (x.std() / np.sqrt(len(x)))) if len(x) > 2 and x.std() > 0 else float("nan")


def pct(x) -> str:
    x = pd.Series(x).dropna()
    return f"%{100 * x.mean():.0f} ({len(x)})" if len(x) else "—"


def sessions(H: pd.DataFrame, cut) -> list[str]:
    r = H.close.pct_change() * 100
    hr = H.index.hour          # the candle's open hour, UTC; its return belongs to that hour
    names = (("Asya 00–08", (hr >= 0) & (hr < 8)), ("Avrupa 08–13", (hr >= 8) & (hr < 13)), ("ABD 13–21", (hr >= 13) & (hr < 21)),
             ("geç 21–24", hr >= 21))
    out = []
    for name, m in names:
        cells = []
        for c in cut:
            x = r[m & (H.index >= c)]
            daily = x.groupby(x.index.floor("D")).sum()          # the session's return per day
            cells.append(f"{daily.mean():+.3f} % · t {tstat(daily):+.1f} · pozitif %{100 * (daily > 0).mean():.0f} ({len(daily)})")
        out.append(f"| {name} | {cells[0]} | {cells[1]} |")
    return out


def weekend(D: pd.DataFrame, H: pd.DataFrame, cut) -> list[str]:
    ret = D.close.pct_change()
    dow = D.index.day_of_week
    rows = []
    for i in range(len(D)):
        if dow[i] != 6 or i + 3 >= len(D) or i < 2:          # Sunday
            continue
        we = D.close.iloc[i] / D.close.iloc[i - 2] - 1          # Saturday + Sunday
        mw = D.close.iloc[i + 3] / D.close.iloc[i] - 1          # Monday - Wednesday
        rows.append({"time": D.index[i], "opp": np.sign(we) != np.sign(mw), "we": we, "mw": mw})
    W = pd.DataFrame(rows)
    ctl = []          # control: the same 2-day vs next-3-day comparison ending on every other weekday
    for i in range(2, len(D) - 3):
        if dow[i] == 6:
            continue
        a2 = D.close.iloc[i] / D.close.iloc[i - 2] - 1
        n3 = D.close.iloc[i + 3] / D.close.iloc[i] - 1
        ctl.append({"time": D.index[i], "opp": np.sign(a2) != np.sign(n3)})
    C = pd.DataFrame(ctl)
    # M5-29: Sunday 20-24 UTC vs Monday-Friday
    s_rows = []
    for d in D.index[dow == 6]:
        h = H[(H.index >= d + pd.Timedelta(hours=20)) & (H.index < d + pd.Timedelta(hours=24))]
        wk = D[(D.index > d) & (D.index <= d + pd.Timedelta(days=5))]
        if len(h) < 4 or len(wk) < 5:
            continue
        ev = h.close.iloc[-1] / h.open.iloc[0] - 1
        wr = wk.close.iloc[-1] / wk.open.iloc[0] - 1
        s_rows.append({"time": d, "same": np.sign(ev) == np.sign(wr)})
    S = pd.DataFrame(s_rows)
    # M5-69 and its control
    o_rows = []
    for k in np.flatnonzero(H.index.hour == 22):
        if k + 27 >= len(H):
            continue
        o, c3 = H.open.iloc[k], H.close.iloc[k + 2]
        mv = c3 / o - 1
        if abs(mv) < 0.015:
            continue
        nxt = H.iloc[k + 3:k + 27]
        back = ((c3 - nxt.low.min()) if mv > 0 else (nxt.high.max() - c3)) / abs(c3 - o)
        o_rows.append({"time": H.index[k], "sunday": H.index[k].day_of_week == 6, "half": back >= 0.5})
    O = pd.DataFrame(o_rows)
    out = []
    for name, f in (("M5-26 / M5-92: hafta sonu yönünün Pzt–Çar'da tersine dönmesi", lambda c: pct(W[W.time >= c].opp)),
                    ("— kontrol: diğer günlerde 2 gün → sonraki 3 gün ters", lambda c: pct(C[C.time >= c].opp)),
                    ("M5-29: Pazar 20–24 UTC yönü = haftanın (Pzt–Cum) yönü", lambda c: pct(S[S.time >= c].same)),
                    ("M5-69: Pazar 22:00 UTC sonrası ≥ %1,5 hareketin yarısı 24 saatte geri", lambda c: pct(O[(O.time >= c) & O.sunday].half)),
                    ("— kontrol: diğer günler 22:00 UTC, aynı kural", lambda c: pct(O[(O.time >= c) & ~O.sunday].half))):
        out.append(f"| {name} | {f(cut[0])} | {f(cut[1])} |")
    return out


def months(D: pd.DataFrame) -> str:
    m = D.resample("MS").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    rows = []
    for i in range(1, len(m)):
        pl, ph = m.low.iloc[i - 1], m.high.iloc[i - 1]
        d = D[(D.index >= m.index[i]) & (D.index < m.index[i] + pd.offsets.MonthBegin(1))]
        below = (d.low < pl).to_numpy()
        above = (d.high > ph).to_numpy()
        first_low = int(np.argmax(below)) if below.any() else None
        first_high = int(np.argmax(above)) if above.any() else None
        rows.append({"below": below.any(), "above": above.any(), "close_up": m.close.iloc[i] > ph,
                     "low_first": first_low is not None and (first_high is None or first_low < first_high)})
    M = pd.DataFrame(rows)
    up = M[M.close_up]
    return (f"{len(M)} ay: önceki ayın dibinin altına geçen %{100 * M.below.mean():.0f}, tepesinin üstüne geçen %{100 * M.above.mean():.0f}; "
            f"önceki ayın tepesinin üstünde kapanan {len(up)} aydan önce önceki ayın dibini test eden: {int(up.low_first.sum())}.")


def round_levels(D: pd.DataFrame) -> str:
    cl, lo, op = D.close.to_numpy(), D.low.to_numpy(), D.open.to_numpy()
    close_below, wick = [], []
    for i in range(1, len(D) - 10):
        for lvl in range(10_000, 200_001, 10_000):
            prev_above = cl[i - 1] > lvl
            if not prev_above:
                continue
            fwd = cl[i + 10] / cl[i] - 1
            if cl[i] < lvl:
                close_below.append(fwd)
            elif lo[i] < lvl:
                wick.append(fwd)
    cb, wk = pd.Series(close_below), pd.Series(wick)
    return (f"10.000 $ katlarında: altında **günlük kapanış** {len(cb)} kez, sonraki 10 gün ortalama {100 * cb.mean():+.1f} % (düşen %"
            f"{100 * (cb < 0).mean():.0f}); yalnız **fitil** (kapanış üstte) {len(wk)} kez, {100 * wk.mean():+.1f} % (düşen %{100 * (wk < 0).mean():.0f}).")


def doji(D: pd.DataFrame) -> str:
    body = (D.close - D.open).abs()
    rng = (D.high - D.low)
    up5 = D.close / D.close.shift(5) - 1 >= 0.05
    fwd = D.close.shift(-5) / D.close - 1
    is_doji = body <= 0.1 * rng
    a, b = fwd[up5 & is_doji].dropna(), fwd[up5].dropna()
    return (f"5 günde ≥ %5 yükselişten sonra günlük doji {len(a)} kez: sonraki 5 gün ortalama {100 * a.mean():+.1f} % (düşen %"
            f"{100 * (a < 0).mean():.0f}); **kontrol** (aynı yükselişten sonraki bütün günler, {len(b)}): {100 * b.mean():+.1f} % (düşen %"
            f"{100 * (b < 0).mean():.0f}).")


def v_recovery(D: pd.DataFrame) -> str:
    r = D.close / D.open - 1
    rows = []
    for i in np.flatnonzero(r.to_numpy() <= -0.05):
        if i + 14 >= len(D):
            continue
        v = (D.close.iloc[i + 1:i + 4] > D.open.iloc[i]).any()
        newlow = (D.low.iloc[i + 1:i + 15] < D.low.iloc[i]).any()
        rows.append({"v": v, "newlow": newlow})
    X = pd.DataFrame(rows)
    a, b = X[X.v], X[~X.v]
    lo = D.low.to_numpy()
    base = np.mean([(lo[i + 1:i + 15] < lo[i]).any() for i in range(len(D) - 15)])
    return (f"Günlük ≤ −%5 mum {len(X)} kez: 3 günde V dönüşü olanlarda 14 gün içinde yeni dip %{100 * a.newlow.mean():.0f} ({len(a)}), "
            f"V olmayanlarda %{100 * b.newlow.mean():.0f} ({len(b)}); **kontrol:** herhangi bir günün dibinin 14 günde kırılması %{100 * base:.0f}.")


def sfp_confirm(D: pd.DataFrame) -> str:
    lo20 = D.low.rolling(20).min().shift(1)
    fwd = D.close.shift(-10) / D.close - 1
    rows = []
    for i in range(21, len(D) - 11):
        if D.low.iloc[i] < lo20.iloc[i] and D.close.iloc[i] > lo20.iloc[i]:
            conf = D.close.iloc[i + 1] > D.high.iloc[i]
            # measured from the close where each would be entered: SFP day (no confirmation) / the next day (confirmed)
            f = D.close.iloc[i + 11] / D.close.iloc[i + 1] - 1 if conf else fwd.iloc[i]
            rows.append({"conf": conf, "fwd": f})
    X = pd.DataFrame(rows)
    a, b = X[X.conf].fwd, X[~X.conf].fwd
    return (f"20 günlük dibin günlük SFP'si {len(X)} kez: ertesi gün SFP mumunun tepesinin üstünde kapanan (onaylı) {len(a)}, sonraki 10 gün "
            f"{100 * a.mean():+.1f} % (yükselen %{100 * (a > 0).mean():.0f}); onaysız {len(b)}, {100 * b.mean():+.1f} % (yükselen %{100 * (b > 0).mean():.0f}).")


def anchored_vwap(H4: pd.DataFrame) -> str:
    hi, lo, cl, vol = (H4[x].to_numpy() for x in ("high", "low", "close", "volume"))
    a = atr(H4)
    tp = (hi + lo + cl) / 3
    sma = pd.Series(cl).rolling(50).mean().to_numpy()
    res = {"vwap": [], "sma": []}
    for i in np.flatnonzero(pivots(lo, 10, True)):
        if hi[i:min(len(H4), i + 60)].max() < lo[i] * 1.10:
            continue
        end = min(len(H4), i + 300)
        vw = np.cumsum(tp[i:end] * vol[i:end]) / np.cumsum(vol[i:end])
        for name, line in (("vwap", lambda j: vw[j - i]), ("sma", lambda j: sma[j])):
            t = next((j for j in range(i + 11, end - 1) if cl[j - 1] > line(j - 1) and lo[j] <= line(j)), None)
            if t is None or np.isnan(line(t)):
                continue
            x, m, out = line(t), a[t], None
            for j in range(t + 1, min(end, t + 49)):
                if cl[j] < x - m:
                    out = 0
                    break
                if hi[j] >= x + m:
                    out = 1
                    break
            if out is not None:
                res[name].append(out)
    return (f"4h pivot dipten (≥ %10 yükseliş) başlatılan VWAP'a yukarıdan ilk temasta tutma (1 ATR yukarı, 1 ATR alt kapanıştan önce) "
            f"{pct(res['vwap'])}; **kontrol** aynı dönemde 50'lik SMA'ya ilk temas {pct(res['sma'])}.")


def rally_short(H: pd.DataFrame, cut) -> list[str]:
    r4 = H.close / H.close.shift(4) - 1
    f24 = H.close.shift(-24) / H.close - 1
    out = []
    for name, m in (("son 4 saat > +%1 (yükselişte)", r4 > 0.01), ("son 4 saat < −%1 (düşüşte)", r4 < -0.01), ("hepsi", r4.notna())):
        cells = []
        for c in cut:
            x = f24[m & (H.index >= c)].dropna()
            cells.append(f"{100 * x.mean():+.2f} % · t {tstat(x) / np.sqrt(24):+.1f} ({len(x)})")          # 24 h windows overlap: t / sqrt 24
        out.append(f"| {name} | {cells[0]} | {cells[1]} |")
    return out


def main() -> None:
    b = load_5m("BTCBN")
    H, H4, D = frame(b, "1h"), frame(b, "4h"), frame(b, "1d")
    last = H.index[-1] - pd.Timedelta(days=365)
    cut = (H.index[0], last)
    lines = ["# M5 backtest: takvim, mum ve VWAP kuralları", "",
             "Binance BTCUSDT perp, 27.11.2023–27.11.2026; tanımlar `signals/sources/m5_rules.py` başında. Her ölçünün yanında kontrolü var. "
             "M5'in M4 ile ortak fib / seviye / nPOC kuralları `m4.md`'de.", "",
             "## 1. Seanslar (M5-46, M5-77): seansın günlük getirisi", "", "| seans | son 3 yıl | son 1 yıl |", "|---|---|---|"]
    lines += sessions(H, cut)
    lines += ["", "## 2. Hafta sonu ve Pazar (M5-26, M5-92, M5-29, M5-69)", "", "| ölçü | son 3 yıl | son 1 yıl |", "|---|---|---|"]
    lines += weekend(D, H, cut)
    lines += ["", "## 3. Diğerleri (3 yıl; günlük örnekler az, son yıl ayrı verilmedi)", "",
              f"- **M5-52 (önceki ayın dibi):** {months(D)}", f"- **M5-57 (yuvarlak seviye):** {round_levels(D)}", f"- **M5-48 (doji):** {doji(D)}",
              f"- **M5-84 (V dönüşü):** {v_recovery(D)}", f"- **M5-86 (SFP + onay kapanışı):** {sfp_confirm(D)}",
              f"- **M5-66 (dipten VWAP):** {anchored_vwap(H4)}", "",
              "## 4. Yükselişte short, düşüşte long (M5-64): sonraki 24 saatin getirisi", "",
              "| giriş anı | son 3 yıl | son 1 yıl |", "|---|---|---|"]
    lines += rally_short(H, cut)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
