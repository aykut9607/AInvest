r"""The last look at Elliott before new rules (Aykut, 5 Dec 2026 night: "eksik bir şey var mı: alternatif yol, puanlama..."). What the
completed tracker (`sources/scenario_test2.py`) had not yet been asked:

A. Alternative path: when the main path dies, the next alive scenario becomes the main one. Does the promoted one reach its zone more
   often than a promoted control twin? Main path by recency (new) and by fit (old). Reach = touch before death / expiry.
B. Scoring: is the fit score calibrated? Reach and the zone reaction by fit tertile, real vs twin; and with the inner tag.
C. Is "trades against the 4h main path win 69 %" Elliott, or just "against the last 4h swing"? A naive proxy: the direction of the
   last confirmed 4h zigzag swing (ATR x 3; a confirmed low = up expected). Same split of the algorithm's trades.
D. The inner structure with a finer lower degree (ATR x 1.5 instead of 3): how many scenarios become "ok", reach and reaction of the ok ones,
   and the main path taken only among scenarios whose inner structure is not broken.
E. The algorithm's own degree: 1h scenarios (inner by 15m), the same "against the main path" split.
Win rate of the algorithm's trades on decisive ones (|r| > 0.1R); periods: last 3 years, discovery (first 2), last year.

  .\venv\Scripts\python.exe -m signals.sources.scenario_test3     -> signals/reports/senaryo-takibi-3.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.patterns.inner import Inner
from signals.rules.scenario_track import edge, frame_table, track
from signals.sources.combine4 import algorithm_trades
from signals.sources.elliott_guides import Tape
from signals.sources.ev_elliott import candles
from signals.sources.m45_all import _z_two
from signals.sources.m4_visuals import spot_frame
from signals.sources.scenario_test import react_trade
from signals.sources.scenario_test2 import SAVE, stats, zline
from signals.structure.pivots import LOW
from signals.structure.zigzag import zigzag

OUT = Path(__file__).resolve().parents[1] / "reports" / "senaryo-takibi-3.md"
STEP = {"1h": pd.Timedelta("1h"), "4h": pd.Timedelta("4h"), "1d": pd.Timedelta("1D")}


def reach(D: pd.DataFrame) -> str:
    return f"%{100 * (D.how == 'touch').mean():.0f} (n {len(D)})" if len(D) >= 5 else f"— (n {len(D)})"


def zr(A: pd.DataFrame, B: pd.DataFrame) -> str:
    return f"z {_z_two((A.how == 'touch').astype(float), (B.how == 'touch').astype(float)):+.1f}" if len(A) >= 5 and len(B) >= 5 else "—"


def promoted(S: pd.DataFrame, degree: str, real: bool, by: str) -> pd.DataFrame:
    """Scenarios that became the main path because the main one died. by = 'recent' (born, then fit) or 'fit'."""
    D = S[(S.degree == degree) & (S.real == real)].reset_index(drop=True)
    key = (lambda A: A.sort_values(["born", "fit"], ascending=False)) if by == "recent" else (lambda A: A.sort_values("fit", ascending=False))
    out = []
    for s in D[D.how == "dead"].itertuples():
        T = s.end
        alive = D[(D.born <= T) & (D.end >= T)]
        ranked = key(alive)
        if not len(ranked) or ranked.index[0] != s.Index:
            continue                                   # the dead one was not the main path
        rest = ranked.drop(index=s.Index)
        rest = rest[rest.end > T]
        if len(rest):
            out.append(rest.index[0])
    return D.loc[sorted(set(out))]


def main_dir_of(S: pd.DataFrame, degree: str, t: pd.Timestamp, only=None) -> int:
    A = S[S.real & (S.degree == degree) & (S.born <= t) & (S.end + STEP[degree] > t)]
    if only is not None:
        A = A[only(A)]
    if not len(A):
        return 0
    return int(A.sort_values(["born", "fit"], ascending=False).iloc[0].dir)


def against(X: pd.DataFrame, S: pd.DataFrame, degree: str, only=None) -> np.ndarray:
    return np.array([(d := main_dir_of(S, degree, t.time, only)) != 0 and (d == 1) != t.long for t in X.itertuples()])


def split_rows(X: pd.DataFrame, per, label: str, m: np.ndarray) -> list[str]:
    return [f"| {label} | " + " | ".join(stats(X[m & p]) for _, p in per) + f" | {zline(X[m], X[~m])} |",
            f"| geri kalanlar | " + " | ".join(stats(X[~m & p]) for _, p in per) + " | |"]


def reactions(tape: Tape, S: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in S[S.how == "touch"].itertuples():
        out = react_trade(tape, edge(r), r.end, turn_up=r.dir == -1)
        if out:
            rows.append({**r._asdict(), **out})
    return pd.DataFrame(rows)


def rate(R: pd.DataFrame, C: pd.DataFrame) -> str:
    if len(R) < 5:
        return f"— (n {len(R)})"
    return f"%{100 * R.win.mean():.0f} / %{100 * C.win.mean():.0f} (n {len(R)}, z {_z_two(R.win, C.win):+.1f})"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S = pd.read_pickle(SAVE)
    tape = Tape()
    end = tape.F.index[-1]
    s3 = end - pd.Timedelta(days=3 * 365)
    S3 = S[S.born >= s3]
    lines = ["# Senaryo takibi 3: Elliott'a son bakış (alternatif yol, puan, saf vekil, ince iç yapı, 1h derecesi)", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), ""]

    # A. alternative paths
    lines += ["## A. Alternatif yol: ana yol ölünce yerine geçen bölgesine ulaşıyor mu (son 3 yıl)", "",
              "| derece | ana yol kuralı | gerçek: ulaşma | kontrol ikizi: ulaşma | z |", "|---|---|---|---|---|"]
    for deg in ("4h", "1d"):
        lines.append(f"| {deg} | (bütün senaryolar) | {reach(S3[S3.real & (S3.degree == deg)])} | {reach(S3[~S3.real & (S3.degree == deg)])} | "
                     f"{zr(S3[S3.real & (S3.degree == deg)], S3[~S3.real & (S3.degree == deg)])} |")
        for by in ("recent", "fit"):
            R, C = promoted(S3, deg, True, by), promoted(S3, deg, False, by)
            lines.append(f"| {deg} | {'en yeni' if by == 'recent' else 'uyum puanı'} | {reach(R)} | {reach(C)} | {zr(R, C)} |")
            Ro, Co = R[R.inner == "ok"], C[C.inner == "ok"]
            lines.append(f"| {deg} | {'en yeni' if by == 'recent' else 'uyum puanı'}, iç yapı ok | {reach(Ro)} | {reach(Co)} | {zr(Ro, Co)} |")
    lines.append("")
    print("\n".join(lines[-12:]), flush=True)

    # B. scoring
    T = reactions(tape, S)
    T3 = T[T.time >= s3]
    lines += ["## B. Puan (fit) kalibrasyonu (son 3 yıl): ulaşma ve bölgede dönüş, gerçek / kontrol", "",
              "| grup | ulaşma: gerçek | kontrol | dönüş: gerçek / kontrol |", "|---|---|---|---|"]
    cuts = S3[S3.real].fit.quantile([1 / 3, 2 / 3]).to_numpy()
    for name, f in (("düşük puan", lambda D: D.fit < cuts[0]), ("orta puan", lambda D: (D.fit >= cuts[0]) & (D.fit < cuts[1])),
                    ("yüksek puan", lambda D: D.fit >= cuts[1]),
                    ("yüksek puan + iç yapı ok", lambda D: (D.fit >= cuts[1]) & (D.inner == "ok")),
                    ("iç yapı bozuk (her puan)", lambda D: D.inner == "bad")):
        R, C = S3[S3.real], S3[~S3.real]
        lines.append(f"| {name} | {reach(R[f(R)])} | {reach(C[f(C)])} | {rate(T3[T3.real & f(T3)], T3[~T3.real & f(T3)])} |")
    lines += ["", f"Puan sınırları (gerçek senaryoların üçte birlikleri): {cuts[0]:.1f} / {cuts[1]:.1f}.", ""]
    print("\n".join(lines[-9:]), flush=True)

    # C. naive proxy for "against the 4h main path"
    X, _ = algorithm_trades()
    xend = X.time.max()
    xs3, xs1 = xend - pd.Timedelta(days=3 * 365), xend - pd.Timedelta(days=365)
    X = X[X.time >= xs3].reset_index(drop=True)
    per = (("son 3 yıl", np.ones(len(X), dtype=bool)), ("keşif", (X.time < xs1).to_numpy()), ("son 1 yıl", (X.time >= xs1).to_numpy()))
    f4 = spot_frame("4h")
    f4 = f4[f4.index >= "2019-01-01"]
    pts = zigzag(candles(f4), 3.0)
    known = np.array([f4.index[p.confirmed_at] + STEP["4h"] for p in pts])
    up = np.array([p.kind == LOW for p in pts])
    pos = known.searchsorted(X.time.to_numpy(), side="right") - 1
    naive = np.where(pos >= 0, up[np.maximum(pos, 0)] != X.long.to_numpy(), False)
    el4 = against(X, S, "4h")
    head = ["| grup | son 3 yıl | keşif | son 1 yıl | geri kalanlara göre (3 yıl) |", "|---|---|---|---|---|"]
    lines += ["## C. '4h ana yoluna ters' Elliott mı, yoksa son 4h salınımına ters olmak mı?", "", *head,
              *split_rows(X, per, "4h ana yoluna (en yeni senaryo) ters", el4),
              *split_rows(X, per, "saf vekil: son teyitli 4h salınımına ters", naive),
              *split_rows(X, per, "Elliott ters ama saf vekil ters değil", el4 & ~naive),
              *split_rows(X, per, "saf vekil ters ama Elliott ters değil", naive & ~el4),
              "", f"İki işaretin örtüşmesi: Elliott-ters {int(el4.sum())}, vekil-ters {int(naive.sum())}, ikisi {int((el4 & naive).sum())}.", ""]
    print("\n".join(lines[-14:]), flush=True)

    # D. finer inner structure + main path among the not-broken
    tables = []
    for degree, sub in (("4h", "1h"), ("1d", "4h")):
        df = spot_frame(degree)
        df = df[df.index >= "2020-01-01"]
        s = spot_frame(sub)
        tables.append(frame_table(df, track(df, degree, inner=Inner(s[s.index >= "2019-06-01"], candles, 1.5), log_over=0.25)))
        print(degree, "x1.5 tracked", flush=True)
    S15 = pd.concat(tables, ignore_index=True)
    T15 = reactions(tape, S15)
    T15 = T15[T15.time >= s3]
    S15_3 = S15[S15.born >= s3]
    lines += ["## D. İç yapı alt eşiği ATR × 1,5 (× 3 yerine), son 3 yıl", "",
              f"Gerçek senaryo: iç yapı ok {int((S15_3.real & (S15_3.inner == 'ok')).sum())}, bozuk {int((S15_3.real & (S15_3.inner == 'bad')).sum())}, "
              f"bilinmez {int((S15_3.real & (S15_3.inner == '?')).sum())} (× 3'te: ok {int((S3.real & (S3.inner == 'ok')).sum())}, "
              f"bozuk {int((S3.real & (S3.inner == 'bad')).sum())}, bilinmez {int((S3.real & (S3.inner == '?')).sum())}).", "",
              "| grup | ulaşma: gerçek | kontrol | dönüş: gerçek / kontrol |", "|---|---|---|---|"]
    for name, f in (("hepsi", lambda D: D.index == D.index), ("iç yapı ok", lambda D: D.inner == "ok"), ("iç yapı bozuk", lambda D: D.inner == "bad"),
                    ("impulse, iç yapı ok", lambda D: (D.kind == "impulse") & (D.inner == "ok")),
                    ("after5, iç yapı ok", lambda D: (D.kind == "after5") & (D.inner == "ok")),
                    ("abc, iç yapı ok", lambda D: (D.kind == "abc") & (D.inner == "ok"))):
        R, C = S15_3[S15_3.real], S15_3[~S15_3.real]
        lines.append(f"| {name} | {reach(R[f(R)])} | {reach(C[f(C)])} | {rate(T15[T15.real & f(T15)], T15[~T15.real & f(T15)])} |")
    lines += ["", *head,
              *split_rows(X, per, "4h ana yoluna ters (× 1,5 iç yapı; yalnız iç yapısı bozuk olmayanlar ana yol olabilir)",
                          against(X, S15, "4h", lambda A: A.inner != "bad")),
              *split_rows(X, per, "4h ana yoluna ters (aynı, × 3 iç yapı)", against(X, S, "4h", lambda A: A.inner != "bad")), ""]
    print("\n".join(lines[-18:]), flush=True)

    # E. the algorithm's own degree: 1h scenarios, inner by 15m
    h1 = spot_frame("1h")
    h1 = h1[h1.index >= "2022-06-01"]
    m15 = spot_frame("15m")
    S1 = frame_table(h1, track(h1, "1h", inner=Inner(m15[m15.index >= "2022-05-01"], candles, 3.0), log_over=0.25))
    print("1h tracked", flush=True)
    S1_3 = S1[S1.born >= s3]
    a1 = against(X, S1, "1h")
    lines += ["## E. Algoritmanın derecesi: 1h senaryoları (iç yapı 15m)", "",
              f"Ulaşma son 3 yıl: gerçek {reach(S1_3[S1_3.real])}, kontrol {reach(S1_3[~S1_3.real])} ({zr(S1_3[S1_3.real], S1_3[~S1_3.real])}); "
              f"iç yapı ok gerçek {reach(S1_3[S1_3.real & (S1_3.inner == 'ok')])}, kontrol {reach(S1_3[~S1_3.real & (S1_3.inner == 'ok')])}.", "",
              *head, *split_rows(X, per, "1h ana yoluna (en yeni senaryo) ters", a1),
              *split_rows(X, per, "1h ve 4h ana yoluna ters", a1 & el4), ""]
    print("\n".join(lines[-10:]), flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
