r"""Elliott guideline candidates tested before they are added (Aykut, 5 Dec 2026), BTC spot, last 3 years and last year.

  G5a  Y = W (= C = A): after S-W-X, the level X - [W] (W measured from S, laid from X).
  G5b  Z = W: after S-W-X1-Y-X2 (Y beyond W, X1 not beyond S, X2 not beyond X1), the level X2 - [W].
  G6   after a complete five (impulse, our detector), the first touch of its wave 4 (the previous fourth of one lesser
       degree relative to the whole five) is where the correction turns.
  G7   triangle (contracting, rules E-51/E-52 with real times): after E, the thrust reaches E +- the widest leg (|S-A|)
       before price goes back beyond E.
  PATH scenario zones known at the moment (running 0-4 -> wave-5 zone, S-A-B -> C zone; swings of 4h and 1d): the first
       touch of the zone's middle, where the "are we on the expected path?" check would confirm a turn.

Turns (G5, G6, PATH) use Aykut's confirmation rule of the nPOC test: at the first touch, a 4h close 3 % away from the
level in the reaction direction before price trades 3 % beyond it. If price runs beyond the structure's guard point first
(B / X2 / the end of 5 / the count's invalidation), there is no event. Control: the same construction with a random ratio
(0.5-1.6, not within 0.15 of the tested one) or a random level in the same band, same rule.
G7 is a target test: hit before stop vs the random-walk chance risk / (risk + reward).
Swings: ATR x 3 zigzag on 1h, 4h and 1d. Ratios in the arithmetic and the log scale.

  .\venv\Scripts\python.exe -m signals.sources.elliott_guides      -> signals/reports/elliott-kilavuz-testi.md
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.patterns.elliott import IMPULSE, abc_counts, impulse_counts
from signals.rules.elliott_check import check_triangle
from signals.sources.ev_elliott import candles, walk
from signals.sources.m45_all import _z_exp, _z_two
from signals.sources.m4_visuals import spot_frame
from signals.sources.npoc_test import first_touch, outcome
from signals.structure.pivots import HIGH
from signals.structure.zigzag import zigzag

OUT = Path(__file__).resolve().parents[1] / "reports" / "elliott-kilavuz-testi.md"
RNG = np.random.default_rng(11)
STEP = {"1h": pd.Timedelta(hours=1), "4h": pd.Timedelta(hours=4), "1d": pd.Timedelta(days=1)}


def lay(log: bool, base: float, a: float, b: float, k: float) -> float:
    """base moved by k x (b - a) in the chosen scale (b - a keeps its sign)."""
    return base * math.exp(k * math.log(b / a)) if log else base + k * (b - a)


def rand_k(k: float) -> float:
    while True:
        r = RNG.uniform(0.5, 1.6)
        if abs(r - k) >= 0.15:
            return r


class Tape:
    """15m spot arrays for the touch + reaction rule."""

    def __init__(self) -> None:
        F = spot_frame("15m")
        self.F = F[F.index >= "2020-01-01"]
        self.lo, self.hi, self.cl = self.F.low.to_numpy(), self.F.high.to_numpy(), self.F.close.to_numpy()
        t_end = self.F.index + pd.Timedelta(minutes=15)
        self.is4h = np.asarray((t_end.hour % 4 == 0) & (t_end.minute == 0))

    def react(self, x: float, since: pd.Timestamp, guard: float | None) -> dict | None:
        s = int(self.F.index.searchsorted(since))
        if s >= len(self.F) or x <= 0:
            return None
        support = x < self.cl[s - 1] if s > 0 else x < self.cl[s]
        t = first_touch(self.lo, self.hi, x, s)
        if t < 0:
            return None
        if guard is not None and t > s:
            beyond = self.hi[s:t].max() > guard if support else self.lo[s:t].min() < guard
            if beyond:
                return None
        win = outcome(self.lo, self.hi, self.cl, self.is4h, x, t, support)
        if np.isnan(win):
            return None
        return {"time": self.F.index[t], "win": win, "support": support}


def turn_tests(tape: Tape, df: pd.DataFrame, tf: str) -> list[dict]:
    pts = zigzag(candles(df), 3.0)
    known = lambda p: df.index[p.confirmed_at] + STEP[tf]   # noqa: E731
    rows = []

    def add(test, scale, real, x, since, guard):
        r = tape.react(x, since, guard)
        if r:
            rows.append({"test": test, "scale": scale, "real": real, "tf": tf, **r})

    for log in (False, True):
        sc = "log" if log else "aritmetik"
        for k in range(len(pts) - 2):
            S, W, X = pts[k:k + 3]
            if (X.price - S.price) * (W.price - S.price) > 0 and abs(X.price - W.price) < abs(S.price - W.price):
                for real, kk in ((True, 1.0), (False, rand_k(1.0))):
                    add("G5a Y = W", sc, real, lay(log, X.price, S.price, W.price, kk), known(X), X.price)
        for k in range(len(pts) - 4):
            S, W, X1, Y, X2 = pts[k:k + 5]
            down = S.kind == HIGH
            ok = (Y.price < W.price and X1.price < S.price and X2.price < X1.price) if down else \
                 (Y.price > W.price and X1.price > S.price and X2.price > X1.price)
            if ok:
                for real, kk in ((True, 1.0), (False, rand_k(1.0))):
                    add("G5b Z = W", sc, real, lay(log, X2.price, S.price, W.price, kk), known(X2), X2.price)
    for c in impulse_counts(pts):
        if c.complete and c.kind == IMPULSE:
            p0, p2, p4, p5 = c.points[0].price, c.points[2].price, c.points[4].price, c.points[5].price
            add("G6 beşliden sonra 4'ün bölgesi", "—", True, p4, known(c.points[5]), p5)
            lo_b, hi_b = sorted((p2, p5))
            for _ in range(2):
                x = RNG.uniform(lo_b, hi_b)
                if abs(x / p4 - 1) >= 0.01:
                    add("G6 beşliden sonra 4'ün bölgesi", "—", False, x, known(c.points[5]), p5)
    return rows


def triangle_tests(df: pd.DataFrame, tf: str) -> list[dict]:
    pts = zigzag(candles(df), 3.0)
    h, l, c = df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy()
    rows = []
    for k in range(1, len(pts) - 5):
        run = pts[k:k + 6]
        v = check_triangle([p.price for p in run], [p.index for p in run])
        if not v.possible:
            continue
        E = run[5]
        sign = 1 if E.kind != HIGH else -1                  # E a low -> thrust up
        widest = abs(run[0].price - run[1].price)
        e = E.confirmed_at
        stop = E.price * (1 - sign * 0.001)
        target = E.price + sign * widest
        hit, _ = walk(h, l, c, e, sign, stop, target)
        if np.isnan(hit):
            continue
        risk, reward = sign * (c[e] - stop), sign * (target - c[e])
        if risk <= 0 or reward <= 0:
            continue
        prior_up = pts[k - 1].kind == LOW_KIND
        rows.append({"time": df.index[e], "tf": tf, "hit": hit, "p": risk / (risk + reward),
                     "with_trend": (sign == 1) == prior_up})
    return rows


LOW_KIND = "low"


def path_tests(tape: Tape, df: pd.DataFrame, tf: str) -> list[dict]:
    pts = zigzag(candles(df), 3.0)
    rows = []
    seen = set()
    for c in impulse_counts(pts):
        if c.complete or c.wave5_zone is None or c.invalidation is None:
            continue
        key = c.points[-1].index
        if key in seen:
            continue                                         # the best fit only (sorted best first per end point)
        seen.add(key)
        mid = (c.wave5_zone.low + c.wave5_zone.high) / 2
        since = df.index[c.known_at] + STEP[tf]
        for real, x in ((True, mid), (False, mid * (1 + RNG.choice([-1, 1]) * RNG.uniform(0.05, 0.15)))):
            r = tape.react(x, since, c.points[4].price)   # wave 5 target: void if price falls back beyond the end of 4
            if r:
                rows.append({"test": "PATH 5. dalga bölgesi", "real": real, "tf": tf, **r})
    seen = set()
    for c in abc_counts(pts):
        if len(c.points) != 3 or c.c_zone is None or c.invalidation is None:
            continue
        key = c.points[-1].index
        if key in seen:
            continue
        seen.add(key)
        mid = (c.c_zone.low + c.c_zone.high) / 2
        since = df.index[c.known_at] + STEP[tf]
        for real, x in ((True, mid), (False, mid * (1 + RNG.choice([-1, 1]) * RNG.uniform(0.05, 0.15)))):
            r = tape.react(x, since, c.points[2].price)   # C target: void if price goes back beyond B
            if r:
                rows.append({"test": "PATH C bölgesi", "real": real, "tf": tf, **r})
    return rows


def rate_line(X: pd.DataFrame, label: str) -> str:
    R, C = X[X.real], X[~X.real]
    if len(R) < 5:
        return f"| {label} | {len(R)} | — | — |"
    return (f"| {label} | {len(R)} | **%{100 * R.win.mean():.0f}** | %{100 * C.win.mean():.0f} (n {len(C)}) · z {_z_two(R.win, C.win):+.1f} |")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    tape = Tape()
    end = tape.F.index[-1]
    turns, tris, paths = [], [], []
    for tf in ("1h", "4h", "1d"):
        df = spot_frame(tf)
        df = df[df.index >= "2020-01-01"]
        turns += turn_tests(tape, df, tf)
        tris += triangle_tests(df, tf)
        if tf != "1h":
            paths += path_tests(tape, df, tf)
    T, G, P = pd.DataFrame(turns), pd.DataFrame(tris), pd.DataFrame(paths)
    lines = ["# Elliott kılavuz adayları (G5, G6, G7) ve 'hangi yoldayız' (PATH) testi: BTC", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "", " ".join(__doc__.strip().split("\n\n")[2].split()), "",
             f"Veri: Binance BTCUSDT spot, sonu {end}.", ""]
    for name, days in (("Son 3 yıl", 3 * 365), ("Son 1 yıl", 365)):
        since = end - pd.Timedelta(days=days)
        lines += [f"## {name}", "", "### Dönüş seviyeleri (Aykut'un teyit kuralı)", "",
                  "| test · dilim · ölçek | n | çalıştı | kontrol · z |", "|---|---|---|---|"]
        Tp = T[T.time >= since]
        for test in ("G5a Y = W", "G5b Z = W", "G6 beşliden sonra 4'ün bölgesi"):
            for sc in sorted(Tp[Tp.test == test].scale.unique()):
                X = Tp[(Tp.test == test) & (Tp.scale == sc)]
                lines.append(rate_line(X, f"{test} · hepsi · {sc}"))
                for tf in ("1h", "4h", "1d"):
                    lines.append(rate_line(X[X.tf == tf], f"— {tf}"))
        Pp = P[P.time >= since] if len(P) else P
        for test in ("PATH 5. dalga bölgesi", "PATH C bölgesi"):
            X = Pp[Pp.test == test] if len(Pp) else Pp
            lines.append(rate_line(X, f"{test} · hepsi"))
            for tf in ("4h", "1d"):
                lines.append(rate_line(X[X.tf == tf], f"— {tf}"))
        Gp = G[G.time >= since] if len(G) else G
        lines += ["", "### G7 üçgen itmesi (hedef = E ± en geniş bacak, stop E'nin ötesi)", "",
                  "| dilim | n | hedefe stoptan önce (beklenen) · z |", "|---|---|---|"]
        for tf in ("1h", "4h", "1d", None):
            X = Gp if tf is None else Gp[Gp.tf == tf] if len(Gp) else Gp
            if len(X) < 5:
                lines.append(f"| {tf or 'hepsi'} | {len(X)} | — |")
            else:
                lines.append(f"| {tf or 'hepsi'} | {len(X)} | %{100 * X.hit.mean():.0f} (%{100 * X.p.mean():.0f}) · z {_z_exp(X.hit, X.p):+.1f} |")
        lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
