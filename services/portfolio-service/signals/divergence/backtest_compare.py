r"""The indicator's RSI divergence vs our RSI divergence, both inside the fib zone, measured the same way (Aykut, 29 Nov 2026).

  indicator + fib: the SERS41 RSI Divergence label (P.U / N.U, RSI pivots, the label 5 candles after the pivot); the pivot's price in the
                   zone; entry at the open after the label; stop at the pivot's price.
  ours + fib:      RSI against the previous candle (rule 1) or two back when RSI turned there, confirmed inside the candle (rule 2);
                   the candle's high (low) in the zone; entry at its close; stop at its high (low).
Both: the fib leg is the one CONFIRMED by the entry (backtest2.windows; no look-ahead); zone 0.5 ... 0.886 on 5m ... 2h (1h legs for
5m ... 1h, own legs for 2h), 0.34 ... 0.886 on 4h and up (own legs). Trade over the next 100 candles in R (backtest_indicator.trades):
stop first on a candle that touches both; target 2 R or 1.5 R; neither = the close of candle 100. Net R = minus a round-trip fee of
0.11 % (Bybit taker 0.055 % x 2) in R of each trade.

  .\venv\Scripts\python.exe -m signals.divergence.backtest_compare     -> signals/reports/karsilastirma-gosterge-bizim.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.candles import Candle
from signals.divergence.backtest2 import closes, rule2_flags, windows
from signals.divergence.backtest_indicator import SPLIT, describe, part, trades
from signals.divergence.cascade import CONFIRM
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.turns import load
from signals.indicators.rsi_divergence import REGULAR_BEARISH, REGULAR_BULLISH, rsi_divergences

FRAMES = ("5m", "15m", "30m", "45m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
ON_1H_LEGS = ("5m", "15m", "30m", "45m", "1h")
LTF = ("5m", "15m", "30m", "45m", "1h", "2h")
LOWER = CONFIRM | {"45m": "15m", "2h": "1h"}
FEE_PCT = 0.11
REPORT = Path(__file__).resolve().parents[1] / "reports" / "karsilastirma-gosterge-bizim"


def zone_of(ws: list[dict], when: pd.Timestamp, side: int, price: float, edge: float) -> tuple[bool, float | None]:
    """Is `price` in the zone of the leg that was confirmed and still in use at `when`?"""
    for w in ws:
        if w["side"] == side and w["start"] <= when <= w["stop"]:
            r = (price - w["zero"]) / (w["one"] - w["zero"])
            return bool(edge <= r <= 0.886), r
    return False, None


def net(o: dict, target: float = 2.0) -> float:
    return float(np.mean(o[f"r_{target}"] - FEE_PCT / o["risk_pct"])) if o["n"] else float("nan")


def one_frame(f: str) -> dict:
    T = load("BTC", f)
    struct = "1h" if f in ON_1H_LEGS else f
    S = T if struct == f else load("BTC", struct)
    edge = 0.5 if f in LTF else 0.34
    ws = sorted(windows(S, struct), key=lambda w: w["start"])
    ct = closes(T)
    h, l = T["high"].to_numpy(), T["low"].to_numpy()
    cut = int(len(T) * SPLIT)
    out = {}
    # indicator
    candles = [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume) for t, r in T.iterrows()]
    divs = [d for d in rsi_divergences(candles) if d.kind in (REGULAR_BULLISH, REGULAR_BEARISH)]
    lower = load("BTC", LOWER[f]) if f in LOWER else None
    for side, name in ((LONG, "P.U"), (SHORT, "N.U")):
        kind = REGULAR_BULLISH if side == LONG else REGULAR_BEARISH
        e, stop = [], []
        for d in divs:
            if d.kind != kind:
                continue
            ok, _ = zone_of(ws, ct[d.confirmed_at], side, d.price, edge)
            if ok:
                e.append(d.confirmed_at)
                stop.append(d.price)
        o_ind = trades(T, np.array(e, dtype=int), np.array(stop, dtype=float), 1 if side == LONG else -1)
        # ours
        new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
        cand = []
        for w in ws:
            if w["side"] != side:
                continue
            j0, j1 = ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right")
            span = np.arange(max(j0, 3), j1)
            if not len(span):
                continue
            ext = h[span] if side == SHORT else l[span]
            r = (ext - w["zero"]) / (w["one"] - w["zero"])
            cand.append(span[(r >= edge) & (r <= 0.886)])
        idx = np.unique(np.concatenate(cand)) if cand else np.empty(0, dtype=int)
        idx = idx[new[idx]]
        rsi = divergences(T, side, "RSI")[idx] | rule2_flags(T, side, "rsi", lower, idx)
        j = idx[rsi]
        o_our = trades(T, j, (h[j] if side == SHORT else l[j]), 1 if side == LONG else -1)
        for label, o in (("gösterge + fib", o_ind), ("bizim RSI + fib", o_our)):
            d = describe(o)
            if o["n"]:
                d |= {"net_2.0": round(net(o), 3), "net_1.5": round(net(o, 1.5), 3),
                      "early": describe(part(o, o["entry"] < cut)), "late": describe(part(o, o["entry"] >= cut))}
            out[f"{name}|{label}"] = d
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    res = {}
    for f in FRAMES:
        res[f] = one_frame(f)
        print("  ", f, "bitti", flush=True)
    lines = ["# Gösterge RSI + fib  ↔  bizim RSI + fib", "",
             "BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026, aynı fib bölgesi (giriş anında onaylanmış bacak), aynı ölçü. "
             "Gösterge: SERS41 RSI Divergence (pivot RSI'de, etiket 5 mum sonra), giriş etiketten sonraki açılış, stop pivotun fiyatı. "
             "Bizim: önceki mum (1. kural) veya onaylı iki önceki mum (2. kural), giriş mumun kapanışı, stop mumun tepesi/dibi. "
             "R = giriş–stop; 2R hedef: hedef +2, stop −1, 100 mumda hiçbiri: kapanış. Net = komisyon (gidiş-dönüş %0,11) düşülmüş.", ""]
    for name in ("P.U", "N.U"):
        lines += [f"## {name}", "",
                  "| Dilim | Yöntem | n | risk % (medyan) | ≥1R | kazanma 2R | ort. R (2R) | net R (2R) | ilk %70 / son %30 ort. R |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for f in FRAMES:
            for label in ("gösterge + fib", "bizim RSI + fib"):
                d = res[f].get(f"{name}|{label}", {})
                if not d.get("n"):
                    lines.append(f"| {f} | {label} | 0 | – | – | – | – | – | – |")
                    continue
                e, la = d.get("early", {}), d.get("late", {})
                sp = f"{e.get('avg_r_2.0', float('nan')):+.2f} / {la.get('avg_r_2.0', float('nan')):+.2f}" if e.get("n") and la.get("n") else "–"
                lines.append(f"| {f} | {label} | {d['n']} | %{d['risk_p50']:.2f} | %{100 * d['reach_1.0']:.0f} | %{100 * d['win_2.0']:.0f} | "
                             f"{d['avg_r_2.0']:+.2f} | {d['net_2.0']:+.2f} | {sp} |")
        lines.append("")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
