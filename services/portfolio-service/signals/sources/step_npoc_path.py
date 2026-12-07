r"""The naked daily POC in the trade's way (Aykut, 5 Dec 2026: "kârı düşürmeden %65"; deep look).

Found in deep_trades / step_filters: v1 shorts with a naked daily POC within 1.86 % BELOW the entry won 31 % (29 trades, -4.7R in 3 years;
27 % last year), with one above 61 %. Reading: the short's target is below; an untested daily POC on the way acts as support and the move
stalls there before 1.5R. Stated without a fitted threshold: NO TRADE when a naked daily POC (a closed day's volume POC not traded through
since) lies between the entry and the first far-plan target (1.5R), on v1, H and HL. Naked = known by the entry. Far plan (profit first)
and S2; also with the big-accounts filter (lstop) of step_filters.

  .\venv\Scripts\python.exe -m signals.sources.step_npoc_path     -> signals/reports/iyilestirme8-npoc-yol.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame
from signals.divergence import step11_third as s11
from signals.divergence.step10_cvd import current
from signals.live import v1
from signals.sources.combine4 import algorithm_trades
from signals.sources.deep_trades import context
from signals.sources.npoc_test import first_touch, profile_poc
from signals.sources.plans import FAR, FAR_STOPS, plan_with_front, trades as plan_trades
from signals.sources.prova_final import rehearse

OUT = Path(__file__).resolve().parents[1] / "reports" / "iyilestirme8-npoc-yol.md"


def naked_pocs(bars5: pd.DataFrame) -> pd.DataFrame:
    P15 = frame(bars5, "15m")
    lo, hi, vol = P15.low.to_numpy(), P15.high.to_numpy(), P15.volume.to_numpy()
    rows = []
    for _, idx in pd.Series(np.arange(len(P15)), index=P15.index.floor("1D")).groupby(level=0):
        ii = idx.to_numpy()
        if len(ii) < 90:
            continue
        s_, e_ = ii[0], ii[-1] + 1
        x = profile_poc(lo[s_:e_], hi[s_:e_], vol[s_:e_])
        k = first_touch(lo, hi, x, e_) if e_ < len(lo) else -1
        rows.append((P15.index[e_ - 1] + pd.Timedelta("15min"), P15.index[k] if k >= 0 else pd.Timestamp.max.tz_localize("UTC"), x))
    return pd.DataFrame(rows, columns=["known", "touched", "poc"])


def blocked(T: pd.DataFrame, pk: pd.DataFrame, first_target: float = 1.5) -> np.ndarray:
    out = []
    for t in T.itertuples():
        live = pk[(pk.known <= t.time) & (pk.touched > t.time)].poc.to_numpy()
        tgt = t.entry * (1 + t.dir * -1 * 0 + (1 if t.dir == 1 else -1) * first_target * t.riskPct / 100)
        lo, hi = sorted((t.entry, tgt))
        out.append(bool(((live > lo) & (live < hi)).any()))
    return np.array(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1, js_h = current(F, bars5, funding)
    hl_t = set(X[X.src == "HL"].time)
    from signals.divergence.step13_long import hl_signals
    js_hl = [j for j in hl_signals(F, funding, lambda f: f <= 0) if F["1h"].index[j] in hl_t]
    src_trades = X[~X.src.isin(["v1", "H", "HL"])]
    pk = naked_pocs(bars5)
    end = X.time.max()
    start3, last = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    lines = ["# Yolda dokunulmamış günlük POC varsa işlem yok", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "| plan | süzgeç | son 3 yıl: işlem · kazanma · R · kasa · düşüş | son 1 yıl |", "|---|---|---|---|"]
    for pname, (plan, stops) in (("uzak plan", (FAR, FAR_STOPS)), ("S2 (%20 1R'de)", plan_with_front(1.0))):
        vh = pd.concat([plan_trades(F["15m"], js_v1, s11.V1_ROOM, plan, stops).assign(src="v1", long=False),
                        plan_trades(F["1h"], js_h, v1.H_ROOM, plan, stops).assign(src="H", long=False),
                        plan_trades(F["1h"], js_hl, 1.547, FAR, FAR_STOPS, side=1).assign(src="HL", long=True)]).assign(size=1.0)
        vh = vh.reset_index(drop=True)
        vh["blocked"] = blocked(vh, pk)
        vh = vh.join(context(vh, bars5)[["ls_top"]])
        disc = vh[(vh.time >= start3) & (vh.time < start3 + pd.Timedelta(days=730))]
        ls_cut = disc[disc.src.isin(["v1", "H"])].ls_top.quantile(1 / 3)
        for name, drop in (("yok", np.zeros(len(vh), bool)),
                           ("yolda nPOC (v1, H, HL)", vh.blocked.to_numpy()),
                           ("yolda nPOC yalnız v1", (vh.blocked & (vh.src == "v1")).to_numpy()),
                           ("yolda nPOC + büyük hesap", (vh.blocked | ((vh.ls_top <= ls_cut) & vh.src.isin(["v1", "H"]))).fillna(False).to_numpy())):
            A = pd.concat([src_trades, vh[~drop][X.columns.intersection(vh.columns)]]).sort_values("time").reset_index(drop=True)
            r3 = rehearse(A[A.time >= start3].reset_index(drop=True))
            r1 = rehearse(A[A.time >= last].reset_index(drop=True))
            lines.append(f"| {pname} | {name} | {r3['n']} · %{r3['win']:.1f} · {r3['R']:+.1f}R · {r3['eq']:,.0f} $ · %{r3['dd']:.1f} | "
                         f"{r1['n']} · %{r1['win']:.1f} · {r1['R']:+.1f}R · {r1['eq']:,.0f} $ · %{r1['dd']:.1f} |")
            print(lines[-1], flush=True)
        if pname == "uzak plan":
            B = vh[vh.blocked]
            lines += [f"| | (elenen işlemler, uzak plan: 3 yıl {len(B)} · %{100 * (B.r > 0).mean():.0f} · {B.r.sum():+.1f}R; "
                      f"kaynak: v1 {int((B.src == 'v1').sum())}, H {int((B.src == 'H').sum())}, HL {int((B.src == 'HL').sum())}) | | |"]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
