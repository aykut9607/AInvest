r"""Elliott with the weak points completed (Aykut, 5 Dec 2026 night: "eksikleri tamamla sonra test et"), the scenario tests redone.

What was added to the scenario tracker (`signals/rules/scenario_track.py`, ELLIOTT-ANALIZ.md 8):
  inner     every scenario's waves typed with the degree below (4h by 1h swings, 1d by 4h swings, ATR x 3, only swings known at its
            birth): motive waves must be fives, corrective ones must not ("ok"); a known type that breaks it = "bad"; else "?"
  recency   main path = the most recently born alive scenario (before: the best fit, so old structures could lead for weeks)
  degree    a 4h touch agrees when the 1d main path (by recency) alive at that moment expects the same direction as the 4h turn
  log       lengths and ratios in log prices when the scenario's swings span more than 25 %
Lag (swings confirmed by an ATR x 3 move) is unchanged: it is the price of not using the future.

1. Touches: Aykut's confirmation rule at the zone edge (a 4h close 3 % away in the turn's direction before price trades 3 % beyond the
   edge), real scenario vs its control twin (the same zone moved 5-15 %; the twin carries its real scenario's inner tag and is judged
   against the same 1d main path at its own touch). Groups fixed before looking: all, inner ok / bad / ?, main path by fit / by recency,
   inner ok AND main by recency, 4h agreeing with 1d, the three together.
2. The algorithm's trades (combine4.algorithm_trades): confirmed = a real scenario of a group touched its zone in the 12 hours before the
   entry and the trade is in the turn's direction; contradicted = the 4h / 1d main path by recency expects the opposite direction.
3. The candidate declared before this test: 1h "2 / B, last leg a three" (elliott_trade_check, lower degree ATR x 1.5): discovery
   years (the first 2 of 3) vs the last year.
Win rate of the trades on decisive ones (|r| > 0.1R). Acceptance as always: win rate AND R up in the last 3 years AND the last year.

  .\venv\Scripts\python.exe -m signals.sources.scenario_test2     -> signals/reports/senaryo-takibi-2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame
from signals.patterns.inner import Inner
from signals.rules.scenario_track import edge, frame_table, track
from signals.sources.combine4 import algorithm_trades
from signals.sources.elliott_guides import Tape
from signals.sources.elliott_trade_check import tag
from signals.sources.ev_elliott import candles
from signals.sources.m45_all import _z_two
from signals.sources.m4_visuals import spot_frame
from signals.sources.scenario_test import react_trade

OUT = Path(__file__).resolve().parents[1] / "reports" / "senaryo-takibi-2.md"
SUB = {"4h": "1h", "1d": "4h"}
LOG_OVER = 0.25


def rate(X: pd.DataFrame, C: pd.DataFrame, label: str) -> str:
    if len(X) < 5:
        return f"| {label} | {len(X)} | — | — | — |"
    return (f"| {label} | {len(X)} | **%{100 * X.win.mean():.0f}** | %{100 * C.win.mean():.0f} (n {len(C)}) · z {_z_two(X.win, C.win):+.1f} | "
            f"{X.r.sum():+.1f}R ({X.r.mean():+.2f}) |")


def win(T: pd.DataFrame) -> float:
    d = T[T.r.abs() > 0.1]
    return 100 * (d.r > 0).mean() if len(d) else float("nan")


def stats(T: pd.DataFrame) -> str:
    if not len(T):
        return "0"
    return f"{len(T)} · %{win(T):.1f} · {(T.r * T['size']).sum():+.1f}R"


def zline(A: pd.DataFrame, B: pd.DataFrame) -> str:
    a, b = A[A.r.abs() > 0.1], B[B.r.abs() > 0.1]
    return f"z {_z_two((a.r > 0).astype(float), (b.r > 0).astype(float)):+.1f}" if len(a) >= 5 and len(b) >= 5 else "—"


STEP = {"4h": pd.Timedelta("4h"), "1d": pd.Timedelta("1D")}
SAVE = Path(__file__).resolve().parents[2] / "data" / "work" / "scenarios2.pkl"


def main_dir(S: pd.DataFrame, degree: str, t: pd.Timestamp) -> int:
    """Direction of the main path (most recently born alive real scenario) of a degree at t; 0 if none.
    A scenario's end is the OPEN of the candle in which it touched / died; it is known to have ended only at that candle's close,
    so it still counts as alive until then (no look-ahead into the rest of the candle)."""
    A = S[S.real & (S.degree == degree) & (S.born <= t) & (S.end + STEP[degree] > t)]
    if not len(A):
        return 0
    return int(A.sort_values(["born", "fit"], ascending=False).iloc[0].dir)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    tape = Tape()
    tables = []
    for degree in ("4h", "1d"):
        df = spot_frame(degree)
        df = df[df.index >= "2020-01-01"]
        sub = spot_frame(SUB[degree])
        inner = Inner(sub[sub.index >= "2019-06-01"], candles, 3.0)
        tables.append(frame_table(df, track(df, degree, inner=inner, log_over=LOG_OVER)))
        print(degree, "tracked", flush=True)
    S = pd.concat(tables, ignore_index=True)
    SAVE.parent.mkdir(parents=True, exist_ok=True)
    S.to_pickle(SAVE)
    rows = []
    for r in S[S.how == "touch"].itertuples():
        out = react_trade(tape, edge(r), r.end, turn_up=r.dir == -1)
        if out:
            rows.append({**r._asdict(), **out})
    T = pd.DataFrame(rows)
    # degree consistency: the 4h turn (up when the zone was below) against the 1d main path at the touch
    T["agree"] = [(main_dir(S, "1d", t.time) == (1 if t.dir == -1 else -1)) if t.degree == "4h" else False for t in T.itertuples()]
    end = tape.F.index[-1]
    real = S[S.real]
    lines = ["# Senaryo takibi 2: eksikler tamamlandı (iç yapı, yeni ana yol, dereceler, log), testler yeniden", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "", " ".join(__doc__.strip().split("\n\n")[2].split()), "",
             f"Senaryo (gerçek): {len(real)}; iç yapı ok {int((real.inner == 'ok').sum())}, bozuk {int((real.inner == 'bad').sum())}, "
             f"bilinmez {int((real.inner == '?').sum())}. Sonuç: dokunuş {int((real.how == 'touch').sum())}, geçersiz "
             f"{int((real.how == 'dead').sum())}, süre doldu {int((real.how == 'expired').sum())}.", ""]
    groups = (("hepsi", lambda D: D.index == D.index),
              ("iç yapı ok", lambda D: D.inner == "ok"), ("iç yapı bozuk", lambda D: D.inner == "bad"),
              ("iç yapı bilinmez", lambda D: D.inner == "?"),
              ("ana yol (uyum puanı, eski)", lambda D: D["rank"] == 0), ("ana yol (en yeni)", lambda D: D["rank_recent"] == 0),
              ("iç yapı ok + ana yol (en yeni)", lambda D: (D.inner == "ok") & (D["rank_recent"] == 0)),
              ("4h, 1d ana yoluyla aynı yön", lambda D: D.agree),
              ("4h, 1d ana yoluna ters", lambda D: (D.degree == "4h") & ~D.agree),
              ("üçü birden (ok + en yeni + 1d ile aynı)", lambda D: (D.inner == "ok") & (D["rank_recent"] == 0) & D.agree))
    for name, a, b in (("Son 3 yıl", end - pd.Timedelta(days=3 * 365), end), ("Keşif (ilk 2 yıl)", end - pd.Timedelta(days=3 * 365),
                       end - pd.Timedelta(days=365)), ("Son 1 yıl", end - pd.Timedelta(days=365), end)):
        P = T[(T.time >= a) & (T.time <= b)]
        R, C = P[P.real], P[~P.real]
        lines += [f"## 1. {name}: hedef bölgesine dokunuşta dönüş", "",
                  "| grup | n | çalıştı | kontrol (kaydırılmış bölge) · z | işlem olarak R (ort.) |", "|---|---|---|---|---|"]
        lines += [rate(R[f(R)], C[f(C)], g) for g, f in groups]
        for kind in ("impulse", "abc", "after5", "wxyxz"):
            lines.append(rate(R[(R.kind == kind) & (R.inner == "ok")], C[(C.kind == kind) & (C.inner == "ok")], f"tür: {kind}, iç yapı ok"))
        lines.append("")
        print("\n".join(lines[-18:]), flush=True)

    # 2. the algorithm's trades
    X, bars5 = algorithm_trades()
    xend = X.time.max()
    s3, s1 = xend - pd.Timedelta(days=3 * 365), xend - pd.Timedelta(days=365)
    X = X[X.time >= s3].reset_index(drop=True)

    def conf(touches: pd.DataFrame) -> np.ndarray:
        out = []
        for t in X.itertuples():
            near = touches[(touches.time <= t.time) & (touches.time >= t.time - pd.Timedelta(hours=12))]
            out.append(bool(((near.dir == -1) == t.long).any()) if len(near) else False)
        return np.array(out)

    variants = {}
    for g, f in (("hepsi", groups[0][1]), ("iç yapı ok", groups[1][1]), ("ana yol (en yeni)", groups[5][1]),
                 ("iç yapı ok + ana yol (en yeni)", groups[6][1])):
        variants[g] = (conf(T[T.real & f(T)]), conf(T[~T.real & f(T)]))
    contra = np.array([any((d := main_dir(S, deg, t.time)) != 0 and (d == 1) != t.long for deg in ("4h", "1d")) for t in X.itertuples()])
    contra4 = np.array([(d := main_dir(S, "4h", t.time)) != 0 and (d == 1) != t.long for t in X.itertuples()])
    per = (("son 3 yıl", np.ones(len(X), dtype=bool)), ("keşif (ilk 2 yıl)", (X.time < s1).to_numpy()), ("son 1 yıl", (X.time >= s1).to_numpy()))
    lines += ["## 2. Algoritmanın işlemleri (Adım 24'teki algoritma, araştırma işlemleri)", "",
              "| grup | son 3 yıl (işlem · kazanma · R) | keşif | son 1 yıl | geri kalanlara göre (3 yıl) |", "|---|---|---|---|---|",
              f"| hepsi | " + " | ".join(stats(X[m]) for _, m in per) + " | |"]
    for g, (c, cc) in variants.items():
        lines.append(f"| onaylı: {g} | " + " | ".join(stats(X[c & m]) for _, m in per) + f" | {zline(X[c], X[~c])} |")
        lines.append(f"| kontrol (kaydırılmış bölge): {g} | " + " | ".join(stats(X[cc & m]) for _, m in per) + f" | {zline(X[cc], X[~cc])} |")
    lines.append(f"| 4h ya da 1d ana yolu (en yeni) ters | " + " | ".join(stats(X[contra & m]) for _, m in per) + f" | {zline(X[contra], X[~contra])} |")
    lines.append(f"| 4h ana yolu (en yeni) ters | " + " | ".join(stats(X[contra4 & m]) for _, m in per) + f" | {zline(X[contra4], X[~contra4])} |")
    lines += ["", "| algoritmaya etkisi | son 3 yıl | son 1 yıl | ölçüt (kazanma ve R iki dönemde de artmalı) |", "|---|---|---|---|"]
    m3, m1 = per[0][1], per[2][1]

    def accept(Y: pd.DataFrame) -> str:
        ok = all(win(Y[Y.time >= a]) > win(X[X.time >= a]) and (Y[Y.time >= a].r * Y[Y.time >= a]["size"]).sum() >
                 (X[X.time >= a].r * X[X.time >= a]["size"]).sum() for a in (s3, s1))
        return "geçti" if ok else "geçmedi"
    for label, Y in (("ana yol tersleri çıkarılırsa (4h ya da 1d)", X[~contra]), ("4h ana yol tersleri çıkarılırsa", X[~contra4]),
                     ("onaylı (iç yapı ok) 2 kat", X.assign(size=np.where(variants["iç yapı ok"][0], X["size"] * 2, X["size"]))),
                     ("onaylı (iç yapı ok + en yeni) 2 kat",
                      X.assign(size=np.where(variants["iç yapı ok + ana yol (en yeni)"][0], X["size"] * 2, X["size"])))):
        lines.append(f"| {label} | {stats(Y[Y.time >= s3])} | {stats(Y[Y.time >= s1])} | {accept(Y)} |")
    lines.append("")
    print("\n".join(lines[-20:]), flush=True)

    # 3. the pre-declared candidate
    el = tag(frame(bars5, "1h"), X, Inner(frame(bars5, "15m"), candles, 1.5))
    w2b = el.map(lambda s: "w2B" in s).to_numpy()
    lines += ["## 3. Önceden ilan edilen aday: 1h '2 / B, son bacak üçlü' (alt eşik ATR × 1,5)", "",
              "| grup | son 3 yıl | keşif (ilk 2 yıl) | son 1 yıl | geri kalanlara göre: keşif · son yıl |", "|---|---|---|---|---|",
              f"| 2 / B, son bacak üçlü | " + " | ".join(stats(X[w2b & m]) for _, m in per) +
              f" | {zline(X[w2b & per[1][1]], X[~w2b & per[1][1]])} · {zline(X[w2b & m1], X[~w2b & m1])} |",
              f"| geri kalanlar | " + " | ".join(stats(X[~w2b & m]) for _, m in per) + " | |", ""]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-7:]))


if __name__ == "__main__":
    main()
