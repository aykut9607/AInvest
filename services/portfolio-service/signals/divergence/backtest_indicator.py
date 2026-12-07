r"""The RSI Divergence indicator itself (SERS41 port, signals/indicators/rsi_divergence.py) as a trade (Aykut, 29 Nov 2026).

The label belongs to the RSI pivot but appears 5 candles later (confirmed_at). Trade at the open of the candle after the label (= the
close of the label candle), stop at the price of the divergent pivot (the low for P.U, the high for N.U), with a few SFP rooms beyond it.
Regular divergences only (P.U, N.U). No look-ahead: nothing after the label candle's close is used for the decision.
A signal whose entry is already beyond its stop (price went past the pivot's price in the 5 candles) is invalid and counted apart.
Per signal, over the next 100 candles: reach of 1 / 1.5 / 2 / 3 R before the stop; with a fixed target of 1.5 R or 2 R the trade's R
(target = +target R, stop = -1 R, neither = the close of candle 100 in R).
Reference: the same trade on every candle (long with the stop at the lowest low of the last 6 candles, short at the highest high), the
indicator's 5 + 1 candles, so the R figures can be compared with entering anywhere.

  .\venv\Scripts\python.exe -m signals.divergence.backtest_indicator     -> signals/reports/backtest-rsi-gosterge.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.data.candles import Candle
from signals.divergence.turns import load
from signals.indicators.rsi_divergence import REGULAR_BEARISH, REGULAR_BULLISH, rsi_divergences

FRAMES = ("5m", "15m", "30m", "45m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")          # Aykut's 13 (29 Nov)
WINDOW = 100
ROOMS = (0.0, 0.25, 0.5, 1.0)          # % beyond the pivot's price
REACH = (1.0, 1.5, 2.0, 3.0)
TARGETS = (1.5, 2.0)
SPLIT = 0.7
REF_SAMPLE = 20_000
REPORT = Path(__file__).resolve().parents[1] / "reports" / "backtest-rsi-gosterge"


def trades(df: pd.DataFrame, entry: np.ndarray, stop: np.ndarray, side: int) -> dict[str, np.ndarray]:
    """side +1 long, -1 short. entry = index of the candle whose close is the entry; stop = price."""
    h, l, c = df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy()
    keep = (entry + WINDOW < len(df)) & ((c[entry] > stop) if side == 1 else (c[entry] < stop))
    entry, stop = entry[keep], stop[keep]
    px = c[entry]
    risk = np.abs(px - stop)
    wh, wl = sliding_window_view(h, WINDOW)[entry + 1], sliding_window_view(l, WINDOW)[entry + 1]
    if side == 1:
        hit = wl <= stop[:, None]
        fav = (wh - px[:, None]) / risk[:, None]
    else:
        hit = wh >= stop[:, None]
        fav = (px[:, None] - wl) / risk[:, None]
    stopped = hit.any(axis=1)
    k = np.where(stopped, hit.argmax(axis=1), WINDOW)
    run = np.maximum.accumulate(fav, axis=1)
    rows = np.arange(len(entry))
    before = np.where(k > 0, run[rows, np.maximum(k - 1, 0)], 0.0)          # cautious: the stop candle counts as stopped first
    end_r = ((c[entry + WINDOW] - px) / risk) * side
    out = {"n": len(entry), "entry": entry, "risk_pct": risk / px * 100, "stopped": stopped, "mfe_r": np.maximum(before, 0)}
    for t in TARGETS:
        # first candle reaching the target, against the stop candle
        reach_t = np.where((fav >= t).any(axis=1), (fav >= t).argmax(axis=1), WINDOW)
        win = reach_t < k
        out[f"r_{t}"] = np.where(win, t, np.where(stopped, -1.0, end_r))
    return out


def describe(o: dict) -> dict:
    if not o or o["n"] == 0:
        return {"n": 0}
    d = {"n": int(o["n"]), "risk_p50": round(float(np.median(o["risk_pct"])), 3), "stop": round(float(o["stopped"].mean()), 3)}
    for r in REACH:
        d[f"reach_{r}"] = round(float((o["mfe_r"] >= r).mean()), 3)
    for t in TARGETS:
        d[f"avg_r_{t}"] = round(float(o[f"r_{t}"].mean()), 3)
        d[f"win_{t}"] = round(float((o[f"r_{t}"] == t).mean()), 3)
    return d


def part(o: dict, mask: np.ndarray) -> dict:
    return {k: (v[mask] if isinstance(v, np.ndarray) else v) for k, v in o.items()} | {"n": int(mask.sum())}


def run_frame(df: pd.DataFrame) -> dict:
    candles = [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume) for t, r in df.iterrows()]
    divs = [d for d in rsi_divergences(candles) if d.kind in (REGULAR_BULLISH, REGULAR_BEARISH)]
    cut = int(len(df) * SPLIT)
    res = {}
    rng = np.random.default_rng(3)
    h, l = df["high"].to_numpy(), df["low"].to_numpy()
    for kind, side in ((REGULAR_BULLISH, 1), (REGULAR_BEARISH, -1)):
        sel = [d for d in divs if d.kind == kind]
        name = "P.U (long)" if side == 1 else "N.U (short)"
        entry = np.array([d.confirmed_at for d in sel], dtype=int)
        price = np.array([d.price for d in sel], dtype=float)
        valid = {}
        for room in ROOMS:
            stop = price * (1 - room / 100) if side == 1 else price * (1 + room / 100)
            o = trades(df, entry, stop, side)
            valid[str(room)] = describe(o) | {"early": describe(part(o, o["entry"] < cut)) if o["n"] else {},
                                              "late": describe(part(o, o["entry"] >= cut)) if o["n"] else {}}
        n_total = int(sum(1 for d in sel if d.confirmed_at + WINDOW < len(df)))
        res[name] = {"signals": n_total, "rooms": valid}
        # reference: every candle, stop at the extreme of the last 6 candles
        idx = np.arange(6, len(df) - WINDOW - 1)
        idx = rng.choice(idx, size=min(REF_SAMPLE, len(idx)), replace=False)
        ext = sliding_window_view(l, 6).min(axis=1) if side == 1 else sliding_window_view(h, 6).max(axis=1)
        stop = ext[idx - 5]          # window ending at idx
        o = trades(df, idx, stop, side)
        res[name]["reference"] = describe(o)
    return res


def fmt(d: dict) -> str:
    if not d.get("n"):
        return "| – | – | – | – | – | – | – |"
    return (f"| {d['n']} | %{d['risk_p50']:.2f} | %{100 * d['reach_1.0']:.0f} | %{100 * d['reach_2.0']:.0f} | %{100 * d['reach_3.0']:.0f} | "
            f"{d['avg_r_1.5']:+.2f} R (%{100 * d['win_1.5']:.0f}) | {d['avg_r_2.0']:+.2f} R (%{100 * d['win_2.0']:.0f}) |")


def main() -> None:
    """With frame names as arguments only those are run and merged into the existing JSON; the report is rebuilt from all of them."""
    sys.stdout.reconfigure(encoding="utf-8")
    only = [a for a in sys.argv[1:] if a in FRAMES]
    out = {}
    if only and REPORT.with_suffix(".json").exists():
        out = json.loads(REPORT.with_suffix(".json").read_text(encoding="utf-8"))
    for f in only or FRAMES:
        out[f] = run_frame(load("BTC", f))
        print("  ", f, "bitti", flush=True)
    out = {f: out[f] for f in FRAMES if f in out}
    lines = ["# RSI Divergence göstergesi (etiket 5 mum sonra) işlem olarak", "",
             "BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026. Sinyal: göstergenin P.U / N.U'su (gizli uyumsuzluk hariç), etiket pivottan 5 mum sonra. "
             "Giriş = etiket mumunun kapanışı (sonraki mumun açılışı). Stop = pivotun fiyatı (P.U dip, N.U tepe) ve ötesine %0,25 / %0,5 / %1. "
             "Geçersiz: giriş anında fiyat stopu zaten geçmiş. Sonraki 100 mum; R = giriş–stop mesafesi. 'Hedef 1,5R / 2R': hedef gelirse +hedef, stop gelirse −1, "
             "hiçbiri gelmezse 100. mum kapanışı (aynı mumda ikisi: stop). Referans: her mumda aynı işlem, stop son 6 mumun dibi / tepesi.", ""]
    lines += ["## Özet (stop = pivotun fiyatı)", "",
              "| Dilim | P.U n | P.U ≥1R | P.U kazanma 1,5R / 2R | P.U ort. R (2R hedef) | referans long ort. R | N.U n | N.U ≥1R | N.U kazanma 1,5R / 2R | N.U ort. R (2R hedef) | referans short ort. R |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for f in out:
        cells = []
        for name in ("P.U (long)", "N.U (short)"):
            r = out[f].get(name, {})
            d, ref = r.get("rooms", {}).get("0.0", {}), r.get("reference", {})
            if d.get("n"):
                cells += [f"{d['n']}", f"%{100 * d['reach_1.0']:.0f}", f"%{100 * d['win_1.5']:.0f} / %{100 * d['win_2.0']:.0f}",
                          f"{d['avg_r_2.0']:+.2f}", f"{ref.get('avg_r_2.0', float('nan')):+.2f}"]
            else:
                cells += ["0", "–", "–", "–", "–"]
        lines.append(f"| {f} | " + " | ".join(cells) + " |")
    lines.append("")
    for f in out:
        for name, r in out[f].items():
            lines += [f"## {f} · {name} · sinyal {r['signals']}", "",
                      "| Stop | n (geçerli) | risk % (medyan) | ≥1R | ≥2R | ≥3R | hedef 1,5R: ort. R (kazanma) | hedef 2R: ort. R (kazanma) | ilk %70 / son %30: hedef 2R ort. R |",
                      "|---|---|---|---|---|---|---|---|---|"]
            for room, d in r["rooms"].items():
                e, la = d.get("early", {}), d.get("late", {})
                sp = f"{e.get('avg_r_2.0', float('nan')):+.2f} / {la.get('avg_r_2.0', float('nan')):+.2f}" if e.get("n") and la.get("n") else "–"
                lines.append(f"| pivot {'+%' + room if room != '0.0' else ''} " + fmt(d) + f" {sp} |")
            lines.append("| **referans (her mum)** " + fmt(r["reference"]) + " – |")
            lines.append("")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
