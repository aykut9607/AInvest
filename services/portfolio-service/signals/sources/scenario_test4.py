r"""Can mechanical Elliott be fixed? Three ideas, each against the control twins (Aykut, 5 Dec 2026 night: "sence nasıl çözerdik, test et").

1. ROBUST COUNT. A count depends on the swing threshold (ATR x 3). A zone is "agreed" when a real scenario of the same degree and
   direction at ATR x 2 OR x 4.5 has an overlapping zone and is alive at the touch. The twin of a real scenario carries its tag.
2. LOCATION + TIMING. The zone says where, not when. After a touch, wait (at most 24 h) for a 15m RSI regular divergence in the turn's
   direction (P.U for a turn up) whose pivot is within 3 % of the zone edge; enter at its confirmation close, stop 0.5 % beyond the
   pivot, target 2R, 15m candles, stop first, fee 0.11 %. Baseline: the same divergence trade anywhere (every 15m P.U / N.U).
3. THE ZONE AS RISK. Enter at the first touch of the zone's near edge, stop 1 % beyond its far edge, target 2R: Elliott may be worth its
   risk definition rather than its forecast.
Periods: the last 3 years (touches), split into discovery (first 2) and the last year.

  .\venv\Scripts\python.exe -m signals.sources.scenario_test4     -> signals/reports/senaryo-takibi-4.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.indicators.rsi_divergence import REGULAR_BEARISH, REGULAR_BULLISH, rsi_divergences
from signals.rules.scenario_track import edge, frame_table, track
from signals.sources.elliott_guides import Tape
from signals.sources.ev_elliott import candles
from signals.sources.m45_all import _z_two
from signals.sources.m4_visuals import spot_frame
from signals.sources.npoc_test import first_touch
from signals.sources.scenario_test2 import SAVE

OUT = Path(__file__).resolve().parents[1] / "reports" / "senaryo-takibi-4.md"
FEE = 0.0011
CAP = 30 * 96


def walk(tape: Tape, e: int, entry: float, stop: float, long: bool) -> float | None:
    """R of a 2R trade from candle e+1 on (stop first in the same candle); None if neither is reached in 30 days."""
    risk = abs(entry - stop)
    if risk <= 0:
        return None
    tgt = entry + 2 * risk if long else entry - 2 * risk
    fee_r = FEE * entry / risk
    for j in range(e + 1, min(len(tape.cl), e + 1 + CAP)):
        if (long and tape.lo[j] <= stop) or (not long and tape.hi[j] >= stop):
            return -1.0 - fee_r
        if (long and tape.hi[j] >= tgt) or (not long and tape.lo[j] <= tgt):
            return 2.0 - fee_r
    return None


def cell(R: pd.Series) -> str:
    R = R.dropna()
    if len(R) < 5:
        return f"— (n {len(R)})"
    return f"%{100 * (R > 0).mean():.0f} · {R.mean():+.2f}R (n {len(R)})"


def zcell(A: pd.Series, B: pd.Series) -> str:
    A, B = A.dropna(), B.dropna()
    return f"z {_z_two((A > 0).astype(float), (B > 0).astype(float)):+.1f}" if len(A) >= 5 and len(B) >= 5 else "—"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S = pd.read_pickle(SAVE)
    assert (S.real.to_numpy()[0::2]).all() and (~S.real.to_numpy()[1::2]).all(), "real / twin pairs expected in order"
    tape = Tape()
    end = tape.F.index[-1]
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)

    # 1. agreement across thresholds
    other = []
    for degree in ("4h", "1d"):
        df = spot_frame(degree)
        df = df[df.index >= "2020-01-01"]
        for mult in (2.0, 4.5):
            T = frame_table(df, track(df, degree, mult=mult))
            other.append(T[T.real])
    O = pd.concat(other, ignore_index=True)
    print("thresholds tracked", flush=True)
    agreed = np.zeros(len(S), dtype=bool)
    for i in range(0, len(S), 2):
        r = S.iloc[i]
        cand = O[(O.degree == r.degree) & (O.dir == r.dir) & (O.born <= r.end) & (O.end >= r.end) & (O.born <= r.born + (r.end - r.born))]
        tol = 0.01 * r.lo
        ok = ((cand.lo <= r.hi + tol) & (cand.hi >= r.lo - tol)).any()
        agreed[i] = agreed[i + 1] = bool(ok)
    S["agreed"] = agreed

    # touches: exact 15m time and index
    rows = []
    for r in S[S.how == "touch"].itertuples():
        x = edge(r)
        s = int(tape.F.index.searchsorted(r.end))
        t = first_touch(tape.lo, tape.hi, x, s)
        if t < 0:
            continue
        rows.append({"i": r.Index, "real": r.real, "degree": r.degree, "kind": r.kind, "inner": r.inner, "agreed": r.agreed,
                     "dir": r.dir, "lo": r.lo, "hi": r.hi, "x": x, "t": t, "time": tape.F.index[t]})
    T = pd.DataFrame(rows)
    T = T[T.time >= s3].reset_index(drop=True)

    # 3. zone as risk
    def zone_trade(r) -> float | None:
        up = r.dir == -1                                    # zone below: price falls into it, the turn is up
        far = r.lo if up else r.hi
        stop = far * (0.99 if up else 1.01)
        return walk(tape, r.t, r.x, stop, up)
    T["zoneR"] = [zone_trade(r) for r in T.itertuples()]

    # 2. location + timing: 15m RSI divergences
    divs = rsi_divergences(candles(tape.F))
    conf = np.array([d.confirmed_at for d in divs])
    print("divergences", len(divs), flush=True)

    def div_trade(r) -> float | None:
        up = r.dir == -1
        want = REGULAR_BULLISH if up else REGULAR_BEARISH
        a, b = conf.searchsorted(r.t, side="left"), conf.searchsorted(r.t + 96, side="right")
        for d in divs[a:b]:
            if d.kind != want or abs(d.price / r.x - 1) > 0.03:
                continue
            stop = d.price * (0.995 if up else 1.005)
            return walk(tape, d.confirmed_at, tape.cl[d.confirmed_at], stop, up)
        return None
    T["divR"] = [div_trade(r) for r in T.itertuples()]
    base = []
    for d in divs:
        if d.kind in (REGULAR_BULLISH, REGULAR_BEARISH) and tape.F.index[d.confirmed_at] >= s3:
            up = d.kind == REGULAR_BULLISH
            base.append({"time": tape.F.index[d.confirmed_at],
                         "R": walk(tape, d.confirmed_at, tape.cl[d.confirmed_at], d.price * (0.995 if up else 1.005), up)})
    B = pd.DataFrame(base)

    lines = ["# Senaryo takibi 4: mekanik Elliott düzeltilebilir mi (üç fikir)", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Eşikler arası uyuşan gerçek senaryo: {int(S[S.real].agreed.sum())} / {int(S.real.sum())}.", ""]
    for name, m in (("Son 3 yıl", T.time >= s3), ("Keşif (ilk 2 yıl)", T.time < s1), ("Son 1 yıl", T.time >= s1)):
        P = T[m]
        Bm = B[(B.time >= s3) if name == "Son 3 yıl" else ((B.time < s1) if name.startswith("Keşif") else (B.time >= s1))]
        lines += [f"## {name}", "",
                  "| grup | bölge = risk: gerçek | kontrol | z | bölge + 15m RSI uyumsuzluğu: gerçek | kontrol | z |",
                  "|---|---|---|---|---|---|---|"]
        for g, f in (("hepsi", lambda D: D.index == D.index), ("eşikler uyuşuyor", lambda D: D.agreed),
                     ("eşikler uyuşmuyor", lambda D: ~D.agreed), ("iç yapı ok", lambda D: D.inner == "ok"),
                     ("uyuşuyor + iç yapı ok", lambda D: D.agreed & (D.inner == "ok")), ("abc", lambda D: D.kind == "abc"),
                     ("impulse (5. dalga)", lambda D: D.kind == "impulse"), ("4h", lambda D: D.degree == "4h"), ("1d", lambda D: D.degree == "1d")):
            R, C = P[P.real & f(P)], P[~P.real & f(P)]
            lines.append(f"| {g} | {cell(R.zoneR)} | {cell(C.zoneR)} | {zcell(R.zoneR, C.zoneR)} | {cell(R.divR)} | {cell(C.divR)} | "
                         f"{zcell(R.divR, C.divR)} |")
        lines += ["", f"Temel: aynı 15m RSI uyumsuzluk işlemi her yerde: {cell(Bm.R)}.", ""]
        print("\n".join(lines[-14:]), flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
