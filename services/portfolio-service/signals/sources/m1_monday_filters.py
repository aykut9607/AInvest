r"""M1 Monday range method: the filters he applies before pressing the button (M1.md, steps 4–5).

Base: the mechanical core of m1_monday.py (Monday range, first deviation zone 1.114–1.214, wick + a 15m close back within 30 min,
entries Tuesday–Thursday, his management), with his stop distances (at least 0.8 % and at least 1.5 %).
Filters, each measured alone (trades with / without):
  kesişim   how many other levels sit at the wick's tip (the rule tree's shared levels: daily / weekly / monthly / 3-6 month / yearly key
            levels, previous day / week / month open-high-low-EQ and VAH / POC / VAL / VWAP, naked POCs; within 0.3 ATR(14) of 15m). He
            presses "where the extension meets the most other things" (02.07.2025, 16.07.2025).
  OI        open interest change (Binance 5m) from the last 15m close inside the range to the wick's close. Long: a fall into the zone with
            OI falling = longs flushed ("fomocular eleniyor", good); OI rising into it = he does not buy (07.10.2025). Short mirrored:
            a rise into the zone that OI does not follow (good).
  CVD / RSI a divergence on the wick's 15m bar (our rule 1 / rule 2, 5m confirmation): his "CVD pozitif destekte" / "uyumsuzluk".
His AVWAP rule ("no second entry from the same support once price is below the AVWAP from its low") only governs re-entries: the base
already takes one entry per side per week, so it is in force.

  .\venv\Scripts\python.exe -m signals.sources.m1_monday_filters     -> signals/reports/m1-pazartesi-suzgec.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame, load_5m
from signals.divergence.measure import LONG, SHORT
from signals.live import v1
from signals.sources.m1_monday import day_vwap, ranges, trades

CONF_ATR = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].replace('.', '', 1).isdigit() else 0.3          # his levels are boxes: also run with 1.0
REPORT = Path(__file__).resolve().parents[1] / "reports" / ("m1-pazartesi-suzgec.md" if CONF_ATR == 0.3 else f"m1-pazartesi-suzgec-{CONF_ATR:g}atr.md")


def confluence(bars5: pd.DataFrame, T: pd.DataFrame) -> list[list[str]]:
    from signals.data.candles import TIMEFRAMES, Candle
    from signals.scoring.confirm import shared_levels
    from signals.scoring.rule_events import Context
    from signals.scoring.turns import ts
    cache = {}
    for f in TIMEFRAMES:
        df = frame(bars5, f)
        cache[(v1.ASSET, f)] = [Candle(t.to_pydatetime(), o, h, lo, c, v, b) for t, o, h, lo, c, v, b in
                                zip(df.index, df["open"], df["high"], df["low"], df["close"], df["volume"], df["buy_volume"])]
    levels = {n: lv for n, lv in shared_levels(v1.ASSET, cache)["levels"].items() if not n.startswith("EXT bandı|Pazartesi")}
    x = Context(v1.ASSET, "15m", cache)
    times = pd.DatetimeIndex([c.time for c in x.candles])
    out = []
    for _, t in T.iterrows():
        j = int(times.searchsorted(pd.Timestamp(t["wick"]).to_pydatetime()))
        tol = CONF_ATR * float(x.bars.atr[j - 1])
        when = ts(x.times[j]) + 900.0
        side = LONG if t["side"] == "LONG" else SHORT
        out.append([n for n, lv in levels.items() if lv.hit(side, when, float(t["ext"]), tol)])
    return out


def oi_change(oi: pd.Series, D: pd.DataFrame, t) -> float:
    c = D["close"]
    wick = pd.Timestamp(t["wick"])
    before = c[c.index < wick]
    inside = before[before >= t["L"]] if t["side"] == "LONG" else before[before <= t["H"]]
    start = inside.index[-1] + pd.Timedelta("15min") if len(inside) else wick - pd.Timedelta("1D")
    a, b = oi.asof(start), oi.asof(wick + pd.Timedelta("15min"))
    return float(100 * (b / a - 1)) if a and b and not np.isnan(a) and not np.isnan(b) else np.nan


def cell(T: pd.DataFrame) -> str:
    if T.empty:
        return "0"
    return f"{len(T)} · TP1 %{100 * T.tp1.mean():.0f} · kazanan %{100 * (T.r > 0).mean():.0f} · {T.r.sum():+.1f}R"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    L5 = frame(bars5, "5m")
    vw = day_vwap(bars5, D.index)
    end = D.index[-1]
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    lines = ["# M1: Pazartesi aralığı, süzgeçler", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · TP1'e stopsuz ulaşan · net kazanan · toplam R.", ""]
    for min_stop in (0.8, 1.5):
        T = pd.DataFrame(trades(D, vw, ranges(D, 0), 0.114, 0.214, min_stop))
        T = T[T.time.dt.day_of_week.isin({1, 2, 3})].reset_index(drop=True)
        conf = confluence(bars5, T)
        T["conf"] = [len(c) for c in conf]
        T["confNames"] = [", ".join(sorted(c)) for c in conf]
        T["oi"] = [oi_change(oi, D, t) for _, t in T.iterrows()]
        wick_idx = np.array([D.index.get_loc(pd.Timestamp(w)) for w in T.wick])
        for col in ("rsi", "cvd"):
            flags = np.zeros(len(T), dtype=bool)
            for side_name, side in (("LONG", LONG), ("SHORT", SHORT)):
                m = (T.side == side_name).to_numpy()
                if m.any():
                    flags[m] = v1.divergence(D, L5, wick_idx[m], col, side=side)
            T[col] = flags
        T["oiGood"] = np.where(T.side == "LONG", T.oi < 0, T.oi <= 0)
        last = T.time >= end - pd.Timedelta(days=365)
        groups = [("hepsi", np.ones(len(T), bool))]
        groups += [(f"kesişim {k}", (T.conf == k).to_numpy()) for k in (0, 1, 2)] + [("kesişim 3+", (T.conf >= 3).to_numpy())]
        groups += [("kesişim 1+", (T.conf >= 1).to_numpy()), ("kesişim 2+", (T.conf >= 2).to_numpy())]
        groups += [("OI uygun (long: düşerek gelmiş; short: yükselişe eşlik etmemiş)", T.oiGood.to_numpy()),
                   ("OI uygun değil", (~T.oiGood).to_numpy())]
        groups += [("RSI uyumsuzluğu var", T.rsi.to_numpy()), ("CVD uyumsuzluğu var", T.cvd.to_numpy()),
                   ("RSI veya CVD uyumsuzluğu", (T.rsi | T.cvd).to_numpy()), ("uyumsuzluk yok", (~(T.rsi | T.cvd)).to_numpy())]
        groups += [("kesişim 1+ ve OI uygun", ((T.conf >= 1) & T.oiGood).to_numpy()),
                   ("kesişim 1+ ve OI uygun ve uyumsuzluk", ((T.conf >= 1) & T.oiGood & (T.rsi | T.cvd)).to_numpy())]
        lines += [f"## stop en az %{min_stop:g}", "", "| süzgeç | **son 3 yıl** | **son 1 yıl** |", "|---|---|---|"]
        for name, m in groups:
            lines.append(f"| {name} | {cell(T[m])} | {cell(T[m & last.to_numpy()])} |")
        top = pd.Series([n for c in conf for n in c]).value_counts().head(8)
        lines += ["", "İğne ucunda en sık çakışan seviyeler: " + ", ".join(f"{n} ({v})" for n, v in top.items()), ""]
        print("stop", min_stop, cell(T), flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
