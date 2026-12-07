r"""Checks on the scenario tracker (Aykut asked: "are we really trading against the scenarios?"), 5 Dec 2026.

A. Timing fixed: a scenario is usable only after the CLOSE of the candle that made it known; a touch counts at its exact 15m time.
B. The algorithm's trades against the main scenario of each degree, broken down: side, degree, kind, distance to the zone, what the
   scenario did afterwards (reached its zone / died), and the trade's own result.
C. Paths: does a scenario reach its zone more often than its shifted twin (paired: real reached & twin not vs the reverse)?
   Split by kind, degree, main / alternative at birth, and for the alternative that became the main path when the main one died.

  .\venv\Scripts\python.exe -m signals.sources.scenario_diag      -> signals/reports/senaryo-teshis.md
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.rules.scenario_track import edge, frame_table, track
from signals.sources.combine4 import algorithm_trades
from signals.sources.elliott_guides import Tape
from signals.sources.m4_visuals import spot_frame
from signals.sources.npoc_test import first_touch

OUT = Path(__file__).resolve().parents[1] / "reports" / "senaryo-teshis.md"


def stats(T: pd.DataFrame) -> str:
    if not len(T):
        return "0"
    return f"{len(T)} · %{100 * (T.r > 0).mean():.0f} · {(T.r * T['size']).sum():+.1f}R"


def mcnemar(a: pd.Series, b: pd.Series) -> str:
    """Paired: a = real reached, b = twin reached."""
    n10, n01 = int((a & ~b).sum()), int((~a & b).sum())
    z = (n10 - n01) / math.sqrt(n10 + n01) if n10 + n01 else float("nan")
    return f"yalnız gerçek {n10} · yalnız ikiz {n01} · z {z:+.1f}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    tape = Tape()
    parts = []
    for degree in ("4h", "1d"):
        df = spot_frame(degree)
        df = df[df.index >= "2020-01-01"]
        t = frame_table(df, track(df, degree))
        t["pair"] = np.arange(len(t)) // 2 + (0 if degree == "4h" else 10 ** 6)   # real and its twin are created together
        parts.append(t)
    S = pd.concat(parts, ignore_index=True)
    # exact touch time (15m) for touched scenarios
    exact = []
    for r in S.itertuples():
        if r.how == "touch":
            s = int(tape.F.index.searchsorted(r.end))
            k = first_touch(tape.lo, tape.hi, edge(r), s)
            exact.append(tape.F.index[k] + pd.Timedelta(minutes=15) if k >= 0 else r.end)
        else:
            exact.append(r.end)
    S["until"] = exact
    real = S[S.real].copy()

    X, _ = algorithm_trades()
    x_end = X.time.max()
    lines = ["# Senaryo takibi: teşhis", "", " ".join(__doc__.strip().split("\n\n")[1].split()), ""]

    # ---- B: against the main scenario ----
    recs = []
    for t in X.itertuples():
        rec = {"time": t.time, "long": t.long, "r": t.r, "size": t.size, "src": t.src}
        for deg in ("4h", "1d"):
            alive = real[(real.degree == deg) & (real.born <= t.time) & (real.until > t.time)]
            if len(alive):
                m = alive.loc[alive.fit.idxmax()]
                rec[f"{deg}_against"] = (m.dir == 1) != t.long
                rec[f"{deg}_kind"] = m.kind
                rec[f"{deg}_dist"] = abs(edge(m) / 1 - 0)                # filled below with the entry price
                rec[f"{deg}_edge"] = edge(m)
                rec[f"{deg}_how"] = m.how
                rec[f"{deg}_age_h"] = (t.time - m.born).total_seconds() / 3600
            else:
                rec[f"{deg}_against"] = None
        recs.append(rec)
    R = pd.DataFrame(recs)
    px = pd.Series(tape.cl, index=tape.F.index)
    R["entry"] = [px.iloc[max(0, int(px.index.searchsorted(t)) - 1)] for t in R.time]
    for deg in ("4h", "1d"):
        R[f"{deg}_dist"] = (R[f"{deg}_edge"] / R.entry - 1).abs() * 100
    lines += ["## B. Algoritmanın işlemleri ve ana senaryo (düzeltilmiş zamanlama)", "",
              f"İşlem: {len(R)} (short {int((~R.long).sum())}, long {int(R.long.sum())}). Ana senaryo yoksa o derece boş.", "",
              "| derece | ana senaryo olan işlem | ana senaryoya karşı | karşı olanlar | uyumlu olanlar |", "|---|---|---|---|---|"]
    for deg in ("4h", "1d"):
        has = R[R[f"{deg}_against"].notna()]
        ag = has[has[f"{deg}_against"].astype(bool)]
        al = has[~has[f"{deg}_against"].astype(bool)]
        lines.append(f"| {deg} | {len(has)} | {len(ag)} (%{100 * len(ag) / max(1, len(has)):.0f}) | {stats(ag)} | {stats(al)} |")
    lines += ["", "| derece · yön | karşı / hepsi | karşı olanların senaryosu sonra | bölgeye uzaklık (medyan) | senaryo yaşı (medyan) |",
              "|---|---|---|---|---|"]
    for deg in ("4h", "1d"):
        for side, lab in ((False, "short"), (True, "long")):
            has = R[R[f"{deg}_against"].notna() & (R.long == side)]
            ag = has[has[f"{deg}_against"].astype(bool)]
            how = ag[f"{deg}_how"].value_counts().to_dict()
            lines.append(f"| {deg} · {lab} | {len(ag)} / {len(has)} | bölgeye ulaştı {how.get('touch', 0)}, öldü {how.get('dead', 0)}, "
                         f"süre doldu {how.get('expired', 0)}, sürüyor {how.get(None, 0)} | %{ag[f'{deg}_dist'].median():.1f} | "
                         f"{ag[f'{deg}_age_h'].median() / 24:.0f} gün |")
    lines += ["", "| karşı olanlarda ana senaryonun türü (4h) | işlem |", "|---|---|"]
    ag4 = R[R["4h_against"].notna() & R["4h_against"].astype(bool)]
    for k, n in ag4["4h_kind"].value_counts().items():
        lines.append(f"| {k} | {n} · {stats(ag4[ag4['4h_kind'] == k])} |")
    near = ag4[ag4["4h_dist"] <= 3]
    lines += ["", f"Bölgesi %3'ten yakın olan 'karşı' işlemler (4h): {stats(near)}; uzak olanlar: {stats(ag4[ag4['4h_dist'] > 3])}.", ""]

    # ---- C: paths ----
    lines += ["## C. Senaryolar bölgesine ikizinden daha sık ulaşıyor mu? (eşleştirilmiş)", "",
              "| grup | senaryo | gerçek ulaştı | ikiz ulaştı | eşleştirilmiş fark |", "|---|---|---|---|---|"]
    S["reached"] = S.how == "touch"
    P = S.pivot_table(index="pair", columns="real", values="reached", aggfunc="first").dropna()
    P.columns = ["twin", "real"]
    meta = S[S.real].set_index("pair")
    P = P.join(meta[["kind", "degree", "born", "fit"]])
    P["real"], P["twin"] = P.real.astype(bool), P.twin.astype(bool)
    # main / alternative at birth: rank by fit among the alive real scenarios of the degree at that moment
    ranks = []
    for pr in P.itertuples():
        alive = real[(real.degree == pr.degree) & (real.born <= pr.born) & (real.until > pr.born)]
        ranks.append(int((alive.fit > pr.fit).sum()))
    P["rank_birth"] = ranks
    end = tape.F.index[-1]
    for name, days in (("son 3 yıl", 3 * 365), ("son 1 yıl", 365)):
        Q = P[P.born >= end - pd.Timedelta(days=days)]
        for lab, G in (("hepsi", Q), ("doğarken ana yol", Q[Q.rank_birth == 0]), ("doğarken alternatif", Q[Q.rank_birth >= 1]),
                       ("tür impulse", Q[Q.kind == "impulse"]), ("tür abc", Q[Q.kind == "abc"]), ("tür after5", Q[Q.kind == "after5"]),
                       ("tür wxyxz", Q[Q.kind == "wxyxz"]), ("4h", Q[Q.degree == "4h"]), ("1d", Q[Q.degree == "1d"])):
            if len(G) >= 5:
                lines.append(f"| {name} · {lab} | {len(G)} | %{100 * G.real.mean():.0f} | %{100 * G.twin.mean():.0f} | {mcnemar(G.real, G.twin)} |")
    # promoted alternative: born before the main one died, became the highest-fit alive right after that death
    promo = []
    for deg in ("4h", "1d"):
        Rd = real[real.degree == deg]
        for d in Rd[Rd.how == "dead"].itertuples():
            before = Rd[(Rd.born <= d.until) & (Rd.until > d.until - pd.Timedelta(seconds=1))]
            if not len(before) or before.fit.idxmax() != d.Index:
                continue                                         # the dead one was not the main path
            after = Rd[(Rd.born <= d.until) & (Rd.until > d.until) & (Rd.index != d.Index)]
            if len(after):
                promo.append(after.fit.idxmax())
    if promo:
        pairs = S.loc[promo, "pair"].unique()
        G = P.loc[P.index.intersection(pairs)]
        lines.append(f"| 3 yıl+ · ana yol ölünce yerine geçen alternatif | {len(G)} | %{100 * G.real.mean():.0f} | %{100 * G.twin.mean():.0f} | "
                     f"{mcnemar(G.real, G.twin)} |")
    # ---- C2: a fair control: the same % distances (zone, invalidation), direction and life at random other moments ----
    rng = np.random.default_rng(3)
    arrays = {}
    for deg in ("4h", "1d"):
        df = spot_frame(deg)
        df = df[df.index >= "2020-01-01"]
        arrays[deg] = (df.index, df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy(), df.index[1] - df.index[0])

    def reach(deg, i0, d, lo_p, hi_p, inv_p) -> float:
        idx, H, L, C, _ = arrays[deg]
        c0 = C[i0]
        lo, hi, inv = c0 * (1 + lo_p), c0 * (1 + hi_p), c0 * (1 + inv_p)
        for j in range(i0 + 1, min(len(C), i0 + 1 + 200)):
            if (d == 1 and L[j] <= inv) or (d == -1 and H[j] >= inv):
                return 0.0
            if (d == 1 and H[j] >= lo) or (d == -1 and L[j] <= hi):
                return 1.0
        return 0.0

    def fair(rows: pd.DataFrame) -> pd.DataFrame:
        out = []
        for r in rows.itertuples():
            idx, H, L, C, step = arrays[r.degree]
            i0 = int(idx.get_loc(r.born - step))
            c0 = C[i0]
            lo_p, hi_p, inv_p = r.lo / c0 - 1, r.hi / c0 - 1, r.invalid / c0 - 1
            real_hit = reach(r.degree, i0, r.dir, lo_p, hi_p, inv_p)
            span = int(pd.Timedelta(days=180) / step)
            ctrl = []
            while len(ctrl) < 5:
                j = int(rng.integers(max(30, i0 - span), min(len(C) - 2, i0 + span)))
                if abs(j - i0) > 5:
                    ctrl.append(reach(r.degree, j, r.dir, lo_p, hi_p, inv_p))
            out.append({"real": real_hit, "ctrl": float(np.mean(ctrl)), "born": r.born, "kind": r.kind, "degree": r.degree})
        return pd.DataFrame(out)

    lines += ["", "## C2. Adil kontrol: aynı yüzde uzaklıklar ve yön, ±180 gün içinde rastgele 5 başka an", "",
              "| grup | senaryo | gerçek ulaştı | kontrol ulaştı | fark · z |", "|---|---|---|---|---|"]
    RR = real[real.born <= real.born.max()].copy()
    RR = RR[RR.born >= end - pd.Timedelta(days=3 * 365)]
    Fq = fair(RR)
    Fq["rank_birth"] = [int(((real.degree == r.degree) & (real.born <= r.born) & (real.until > r.born) & (real.fit > r.fit)).sum())
                        for r in RR.itertuples()]
    Fq["pidx"] = RR.index.to_numpy()
    for name, days in (("son 3 yıl", 3 * 365), ("son 1 yıl", 365)):
        Q = Fq[Fq.born >= end - pd.Timedelta(days=days)]
        groups = [("hepsi", Q), ("doğarken ana yol", Q[Q.rank_birth == 0]), ("doğarken alternatif", Q[Q.rank_birth >= 1]),
                  ("ana yol ölünce yerine geçen", Q[Q.pidx.isin(promo)])]
        groups += [(f"tür {k}", Q[Q.kind == k]) for k in ("impulse", "abc", "after5", "wxyxz")]
        groups += [(d, Q[Q.degree == d]) for d in ("4h", "1d")]
        for lab, G in groups:
            if len(G) >= 5:
                diff = G.real - G.ctrl
                z = diff.mean() / (diff.std(ddof=1) / math.sqrt(len(G))) if diff.std(ddof=1) > 0 else float("nan")
                lines.append(f"| {name} · {lab} | {len(G)} | %{100 * G.real.mean():.0f} | %{100 * G.ctrl.mean():.0f} | "
                             f"{100 * diff.mean():+.0f} puan · z {z:+.1f} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    _ = x_end


if __name__ == "__main__":
    main()
