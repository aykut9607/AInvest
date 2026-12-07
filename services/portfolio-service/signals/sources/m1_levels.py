r"""M1: reactions at period levels, one table for several of his rules (M1.md).

Levels (Binance BTCUSDT perp, UTC): day = open (DO), previous day high / low / EQ (PDH, PDL, PDEQ), active during the day; week = open (WO),
previous week high / low / EQ, active during the week (Monday 00:00 UTC); month = open (MO), previous month high / low / EQ.
A touch: a 15m bar whose range holds the level while the previous close was on one side of it (above = a support test -> long, below = a
resistance test -> short). A new touch counts only after price went at least 0.3 % away from the level since the last one.
Reaction (his "iğne + ~30 dk"): within the touch bar and the next 2 bars, a close back on the original side -> entry at that close. A close
0.3 % or more through the level first = broken, no entry.
Outcome (independent of any stop choice): +1 % before -1 % from the entry (15m highs / lows, the adverse side first in the same bar, within
24 h), and the same with 0.8 % (his "first touch: take 0.8–1 %", M1-34).
Rules looked at:
  M1-26 / M1-34 / O-1   first touch best, every new touch weaker                -> by touch number
  M1-33 / M1-19 / O-2   Tue–Thu prime, Fri / Mon manipulation, weekends weak    -> by weekday
  M1-35                 OI not following the move into the level = weakness       -> by OI change over the 4 h before the touch
  M1-03 / M1-36         above the daily open / PDEQ = long bias, below = short     -> trade with / against that bias
  M1-14                 repeated WO rejections with falling volume = weakness       -> WO by touch number and volume trend

  .\venv\Scripts\python.exe -m signals.sources.m1_levels     -> signals/reports/m1-seviyeler.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame, load_5m

AWAY, BREAK, WAIT, HORIZON = 0.3, 0.3, 2, 96
REPORT = Path(__file__).resolve().parents[1] / "reports" / "m1-seviyeler.md"


def period_levels(D: pd.DataFrame) -> list[tuple[str, pd.Timestamp, pd.Timestamp, float]]:
    """(name, start, end, price) for every period level."""
    out = []
    day = D.index.floor("1D")
    keys = {"gün": day, "hafta": day - pd.to_timedelta(D.index.day_of_week, unit="D"),           # Monday 00:00 UTC
            "ay": pd.DatetimeIndex(D.index.tz_localize(None).to_period("M").start_time).tz_localize("UTC")}
    for tag, key in keys.items():
        g = D.groupby(key).agg({"open": "first", "high": "max", "low": "min"}).dropna()
        starts = list(g.index)
        for n in range(1, len(starts)):
            s = starts[n]
            e = starts[n + 1] if n + 1 < len(starts) else D.index[-1] + pd.Timedelta("15min")
            prev = g.iloc[n - 1]
            o = g.iloc[n]["open"]
            code = {"gün": ("DO", "PDH", "PDL", "PDEQ"), "hafta": ("WO", "PWH", "PWL", "PWEQ"), "ay": ("MO", "PMH", "PML", "PMEQ")}[tag]
            for name, p in zip(code, (o, prev["high"], prev["low"], (prev["high"] + prev["low"]) / 2)):
                out.append((name, s, e, float(p)))
    return out


def touches(D: pd.DataFrame, levels) -> pd.DataFrame:
    h, l, c, v = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy(), D["volume"].to_numpy()
    idx = D.index
    rows = []
    for name, s, e, p in levels:
        a, b = idx.searchsorted(s), idx.searchsorted(e)
        n, armed, last_vol = 0, False, []          # a level is tested only after price first went AWAY % from it (an open sits on price)
        for k in range(max(a, 1), b):
            if not armed:
                if abs(c[k] - p) / p * 100 >= AWAY:
                    armed = True
                continue
            if not (l[k] <= p <= h[k]) or c[k - 1] == p:
                continue
            side = 1 if c[k - 1] > p else -1
            n += 1
            armed = False
            entry = None
            for q in range(k, min(k + 1 + WAIT, b)):
                if (p - c[q]) * side / p * 100 >= BREAK:
                    break
                if (c[q] - p) * side > 0:
                    entry = q
                    break
            last_vol.append(v[k])
            rows.append({"level": name, "price": p, "k": k, "touch": n, "side": side, "entry": entry,
                         "volTrend": (last_vol[-1] < last_vol[-2]) if len(last_vol) > 1 else None})
    return pd.DataFrame(rows)


def outcome(D: pd.DataFrame, T: pd.DataFrame, pct: float) -> np.ndarray:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out = np.full(len(T), np.nan)
    for i, (e, side) in enumerate(zip(T["entry"], T["side"])):
        if e is None or np.isnan(e):
            continue
        e = int(e)
        px = c[e]
        up, dn = px * (1 + pct / 100), px * (1 - pct / 100)
        res = np.nan
        for k in range(e + 1, min(e + 1 + HORIZON, len(c))):
            good = h[k] >= up if side == 1 else l[k] <= dn
            bad = l[k] <= dn if side == 1 else h[k] >= up
            if bad:
                res = 0.0
                break
            if good:
                res = 1.0
                break
        out[i] = res
    return out


def cell(S: pd.DataFrame, col: str = "w1") -> str:
    S = S[S[col].notna()]
    if len(S) < 5:
        return f"{len(S)}"
    p = S[col].mean()
    se = (p * (1 - p) / len(S)) ** 0.5
    return f"{len(S)} · %{100 * p:.1f} (±{196 * se:.1f})"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    end = D.index[-1]
    T = touches(D, period_levels(D))
    T = T[T.entry.notna()].reset_index(drop=True)
    T["entry"] = T["entry"].astype(int)
    T["time"] = D.index[T.entry]
    T["w1"] = outcome(D, T, 1.0)
    T["w08"] = outcome(D, T, 0.8)
    T["dow"] = T.time.dt.day_of_week
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    t_touch = D.index[T.k] + pd.Timedelta("15min")
    oi_now = oi.reindex(t_touch, method="ffill").to_numpy()
    oi_before = oi.reindex(t_touch - pd.Timedelta("4h"), method="ffill").to_numpy()
    px_now = D["close"].to_numpy()[T.k]
    px_before = D["close"].reindex(D.index[T.k] - pd.Timedelta("4h"), method="ffill").to_numpy()
    T["oiChg"] = 100 * (oi_now / oi_before - 1)
    T["pxChg"] = 100 * (px_now / px_before - 1)
    day_open = D["open"].resample("1D").first()
    do = day_open.reindex(T.time.dt.floor("1D")).to_numpy()
    T["withDO"] = np.where(T.side == 1, T.price >= do, T.price <= do)
    last = (T.time >= end - pd.Timedelta(days=365)).to_numpy()
    lines = ["# M1: periyot seviyelerinde tepki", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: tepki (giriş) sayısı · +%1, −%1'den önce gelme oranı (±%95 aralık). Taban: aynı tanımla bütün seviyeler.", "",
             f"Taban: son 3 yıl {cell(T)} · son 1 yıl {cell(T[last])}; +%0,8 hedefle: {cell(T, 'w08')} / {cell(T[last], 'w08')}", ""]

    def table(title, groups):
        nonlocal lines
        lines += [f"## {title}", "", "| grup | son 3 yıl (+%1) | son 1 yıl (+%1) | son 3 yıl (+%0,8) |", "|---|---|---|---|"]
        for name, m in groups:
            m = np.asarray(m, bool)
            lines.append(f"| {name} | {cell(T[m])} | {cell(T[m & last])} | {cell(T[m], 'w08')} |")
        lines.append("")

    table("İlk test (M1-26, M1-34, O-1): kaçıncı temas", [(f"{n}. temas", T.touch == n) for n in (1, 2, 3)] + [("4.+ temas", T.touch >= 4)])
    for kind, names in (("günlük", ("DO", "PDH", "PDL", "PDEQ")), ("haftalık", ("WO", "PWH", "PWL", "PWEQ")), ("aylık", ("MO", "PMH", "PML", "PMEQ"))):
        table(f"İlk test, {kind} seviyeler", [(f"{nm} · 1. temas", (T.level == nm) & (T.touch == 1)) for nm in names]
              + [(f"{nm} · 2.+ temas", (T.level == nm) & (T.touch >= 2)) for nm in names])
    names = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
    table("Gün (M1-33, M1-19, O-2)", [(names[d], T.dow == d) for d in range(7)]
          + [("Salı–Perşembe", T.dow.isin([1, 2, 3])), ("Cuma + Pazartesi", T.dow.isin([0, 4])), ("hafta sonu", T.dow.isin([5, 6]))])
    table("İlk test × gün", [("1. temas, Salı–Perşembe", (T.touch == 1) & T.dow.isin([1, 2, 3])),
                             ("1. temas, Cuma–Pazartesi + hafta sonu", (T.touch == 1) & ~T.dow.isin([1, 2, 3])),
                             ("2.+ temas, Salı–Perşembe", (T.touch >= 2) & T.dow.isin([1, 2, 3]))])
    toward = np.where(T.side == 1, T.pxChg < 0, T.pxChg > 0)          # price came INTO the level over the last 4 h
    oi_fall = T.oiChg < 0
    table("OI (M1-35): seviyeye gelirken son 4 saatte OI", [
        ("long, düşerek gelmiş, OI düşmüş (fomocular elenmiş)", (T.side == 1) & toward & oi_fall),
        ("long, düşerek gelmiş, OI artmış", (T.side == 1) & toward & ~oi_fall),
        ("short, yükselerek gelmiş, OI düşmüş / eşlik etmemiş", (T.side == -1) & toward & oi_fall),
        ("short, yükselerek gelmiş, OI artmış", (T.side == -1) & toward & ~oi_fall)])
    table("Günlük açılış eğilimi (M1-03): işlem yönü günlük açılışa göre", [
        ("long, seviye günlük açılışın üstünde (eğilimle)", (T.side == 1) & T.withDO), ("long, altında (eğilime karşı)", (T.side == 1) & ~T.withDO),
        ("short, seviye günlük açılışın altında (eğilimle)", (T.side == -1) & T.withDO), ("short, üstünde (eğilime karşı)", (T.side == -1) & ~T.withDO)])
    wo = T.level == "WO"
    table("Haftalık açılış (M1-07, M1-14)", [("WO 1. temas", wo & (T.touch == 1)), ("WO 2. temas", wo & (T.touch == 2)), ("WO 3.+ temas", wo & (T.touch >= 3)),
                                            ("WO 2.+ temas, temas hacmi bir öncekinden düşük", wo & (T.touch >= 2) & (T.volTrend == True)),   # noqa: E712
                                            ("WO 2.+ temas, hacmi yüksek", wo & (T.touch >= 2) & (T.volTrend == False)),                      # noqa: E712
                                            ("WO short (direnç testi)", wo & (T.side == -1)), ("WO long (destek testi)", wo & (T.side == 1))])
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[6:10]))
    print(REPORT)


if __name__ == "__main__":
    main()
