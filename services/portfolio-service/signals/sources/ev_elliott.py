r"""Elliott rules from the second Elliott video (MRNA walk-through, 6:42), tested before they are added to ELLIOTT.md.

Candidates (our wording):
  W2   E-10 as a trade: after a 0-1-2 (wave 2 confirmed by the swing threshold, retrace 0 < r2 < 1), long/short in the
       direction of wave 1; stop beyond the start of wave 1 (+0.1 %), the count's invalidation (E-01). Split by the depth
       of wave 2: ideal 0.382-0.618 (+-3 %) vs other.
  W3   wave 3 target band from the end of wave 2: 1.0 / 1.382 / 1.618 x [1] (the video uses 1-1.382 as the first band,
       E-11 says 1.618). Same entries as W2, one row per target.
  W4   end of wave 4 confirmed when price closes beyond the correction's inner b swing (lower-degree zigzag), with the
       pullback >= 0.236 of wave 3 and not inside wave 1's territory (E-04). Entry at that close, stop beyond the lowest
       point of wave 4 so far (+0.1 %); targets: beyond the end of wave 3 (the minimum 5th) and 5 = [1] from that low.

Everything is known at the entry close (swing points only after they are confirmed). Control: driftless random walk,
the chance that the target comes before the stop = risk / (risk + reward). Fee 0.11 % round trip off R. Out after 400
candles at the close. Periods: the last 3 years and the last year (perp BTCUSDT 1h / 4h; spot daily from 2017 for 1d).

  .\venv\Scripts\python.exe -m signals.sources.ev_elliott      -> signals/reports/ev-elliott.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.candles import Candle
from signals.data.perp_frames import frame, load_5m
from signals.sources.m45_all import _z_exp
from signals.sources.m4_visuals import spot_frame
from signals.structure.pivots import LOW
from signals.structure.zigzag import zigzag

OUT = Path(__file__).resolve().parents[1] / "reports" / "ev-elliott.md"
FEE = 0.11
CAP = 400
BUF = 0.001


def candles(df: pd.DataFrame) -> list[Candle]:
    return [Candle(t.to_pydatetime(), o, h, lo, c, v) for t, o, h, lo, c, v in
            zip(df.index, df.open, df.high, df.low, df.close, df.volume)]


def walk(h, l, c, e: int, sign: int, stop: float, target: float) -> tuple[float, float]:
    """(hit, exit price): stop first on the same candle; out at the close after CAP candles."""
    n = len(c)
    for j in range(e + 1, min(n, e + 1 + CAP)):
        if (sign == 1 and l[j] <= stop) or (sign == -1 and h[j] >= stop):
            return 0.0, stop
        if (sign == 1 and h[j] >= target) or (sign == -1 and l[j] <= target):
            return 1.0, target
    return np.nan, c[min(n - 1, e + CAP)]


def trade(h, l, c, e, sign, stop, target, tag: dict) -> dict | None:
    entry = c[e]
    risk, reward = sign * (entry - stop), sign * (target - entry)
    if risk <= 0 or reward <= 0 or e + 1 >= len(c):
        return None
    hit, px = walk(h, l, c, e, sign, stop, target)
    if np.isnan(hit) and e + CAP >= len(c):
        return None                                   # still open at the end of the data
    r = (sign * (px - entry) - FEE / 100 * entry) / risk
    return {**tag, "hit": 0.0 if np.isnan(hit) else hit, "p": risk / (risk + reward), "r": r}


def wave2(df: pd.DataFrame, mult: float) -> list[dict]:
    h, l, c = df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy()
    pts = zigzag(candles(df), mult)
    rows = []
    for k in range(len(pts) - 2):
        p0, p1, p2 = pts[k:k + 3]
        sign = 1 if p0.kind == LOW else -1
        w1 = sign * (p1.price - p0.price)
        r2 = sign * (p1.price - p2.price) / w1
        if not 0 < r2 < 1:
            continue
        e = p2.confirmed_at
        stop = p0.price * (1 - sign * BUF)
        ideal = 0.382 * 0.97 <= r2 <= 0.618 * 1.03
        for ext in (1.0, 1.382, 1.618):
            row = trade(h, l, c, e, sign, stop, p2.price + sign * ext * w1,
                        {"time": df.index[e], "ext": ext, "ideal": ideal, "long": sign == 1})
            if row:
                rows.append(row)
    return rows


def wave4(df: pd.DataFrame, mult: float) -> list[dict]:
    h, l, c = df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy()
    cs = candles(df)
    big, small = zigzag(cs, mult), zigzag(cs, mult / 2)
    rows = []
    for k in range(len(big) - 3):
        p0, p1, p2, p3 = big[k:k + 4]
        sign = 1 if p0.kind == LOW else -1
        if sign * (p2.price - p0.price) <= 0 or sign * (p3.price - p1.price) <= 0:
            continue
        w1, w3 = sign * (p1.price - p0.price), sign * (p3.price - p2.price)
        nxt = big[k + 4].confirmed_at if k + 4 < len(big) else len(c) - 1
        ext = p3.price                                  # most extreme point of wave 4 so far (low for an up impulse)
        for j in range(p3.confirmed_at, min(len(c), nxt + CAP)):
            if sign * (h[j] if sign == 1 else l[j]) > sign * p3.price:
                break                                   # wave 3 extended before a trigger: no wave 4 yet
            ext = min(ext, l[j]) if sign == 1 else max(ext, h[j])
            if sign * (ext - p1.price) <= 0:
                break                                   # inside wave 1's territory (E-04): not a wave 4
            if sign * (p3.price - ext) / w3 < 0.236 * 0.97:
                continue
            # inner b: the latest confirmed small swing against wave 4 after the end of wave 3, known at j
            bs = [s for s in small if p3.index < s.index and s.confirmed_at <= j and s.kind != p0.kind]
            if not bs:
                continue
            b = bs[-1]
            if sign * (c[j] - b.price) > 0 and sign * (c[j - 1] - b.price) <= 0:
                stop = ext * (1 - sign * BUF)
                tag = {"time": df.index[j], "long": sign == 1, "r4": sign * (p3.price - ext) / w3}
                for name, tgt in (("beyond 3", p3.price), ("5 = [1]", ext + sign * w1)):
                    row = trade(h, l, c, j, sign, stop, tgt, {**tag, "target": name})
                    if row:
                        rows.append(row)
                break
    return rows


def line(X: pd.DataFrame, label: str) -> str:
    if len(X) < 5:
        return f"| {label} | {len(X)} | — | — | — |"
    z = _z_exp(X.hit, X.p)
    return (f"| {label} | {len(X)} | %{100 * X.hit.mean():.0f} (beklenen %{100 * X.p.mean():.0f}) · z {z:+.1f} | "
            f"{X.r.mean():+.2f} | {X.r.sum():+.1f} |")


def block(X: pd.DataFrame, end: pd.Timestamp, label: str) -> list[str]:
    return [line(X[X.time >= end - pd.Timedelta(days=3 * 365)], f"{label} · son 3 yıl"),
            line(X[X.time >= end - pd.Timedelta(days=365)], f"{label} · son 1 yıl")]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    frames = {"1h": frame(bars5, "1h"), "4h": frame(bars5, "4h"), "1d (spot)": spot_frame("1d")}
    head = "| kural · dönem | n | hedefe stoptan önce (beklenen) · z | ort. R | toplam R |"
    lines = ["# İkinci Elliott videosundan aday kurallar: BTC testi", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "Kontrol: rastgele yürüyüşte hedefin stoptan önce gelme olasılığı (risk / (risk + ödül)). "
             "Komisyon %0,11. Swing eşiği ATR × 3 (W4'te iç yapı ATR × 1,5).", ""]
    for name, df in frames.items():
        end = df.index[-1]
        W2 = pd.DataFrame(wave2(df, 3.0))
        W4 = pd.DataFrame(wave4(df, 3.0))
        lines += [f"## {name}", "", head, "|---|---|---|---|---|"]
        for ext in (1.0, 1.382, 1.618):
            X = W2[W2.ext == ext]
            lines += block(X, end, f"W3 hedef {ext} × [1], hepsi")
            lines += block(X[X.ideal], end, f"— 2 ideal (0,382–0,618)")
            lines += block(X[~X.ideal], end, f"— 2 ideal dışı")
        for tgt in ("beyond 3", "5 = [1]"):
            X = W4[W4.target == tgt] if len(W4) else W4
            lines += block(X, end, f"W4 b kırılımı → {'3 aşılır' if tgt == 'beyond 3' else '5 = [1]'}")
        lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[6:]))


if __name__ == "__main__":
    main()
