r"""Step 16 (Aykut, 30 Nov 2026): v1's long mirror, one recipe fixed before measuring.

  v1L (15m long)  a wick SFP of a broken 15m resistance on its flip retest (price dips below the old resistance, closes back above it;
                  levels.py "S/R flip · SFP fitil", side long) AND a positive RSI and CVD divergence on the same candle (rule 1 or rule 2
                  confirmed on 5m); the volume-profile veto mirrored (no entry when the candle's low is at a volume-profile level); stop =
                  low - 0.961 % (the 15m P.U SFP room 0.769 % x 1.25, the factor step 4 chose for v1), at most 5 %; far plan; entry at the
                  close; its own slot
Measured with the account rehearsal of step 14 (the slot frees once the trade is risk-free), together with the algorithm as accepted now
(v1, H, HL), 1000 USD. Criterion (Aykut): BOTH the total R AND the win rate rise over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step16_v1_long     -> signals/reports/adim16-v1-long.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.divergence.levels import Frame as LevelFrame
from signals.divergence.levels import events, levels
from signals.divergence.measure import LONG
from signals.divergence.step13_long import hl_signals
from signals.divergence.step14_slot import V1_ROOM, play_free
from signals.divergence.step9_confirm import extra
from signals.live import v1
from signals.live.replay import curve, stats

ROOM = 0.769 * 1.25
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim16-v1-long.md"


def flip_sfp_long(D: pd.DataFrame) -> set[int]:
    """15m candles that confirmed a wick SFP of a broken 15m resistance (long)."""
    lv = [x for x in levels(v1.FRAME, D) if x.source == "pivot"]
    ev = events(LevelFrame(v1.FRAME, D), lv)
    if ev.empty:
        return set()
    m = (ev.phase == "flip") & (ev.kind == "SFP fitil") & (ev.side == LONG)
    return set(ev.loc[m, "e"].astype(int))


def signals_long(D: pd.DataFrame, L: pd.DataFrame) -> list[int]:
    idx = np.array(sorted(flip_sfp_long(D)), dtype=int)
    if not len(idx):
        return []
    ok = v1.divergence(D, L, idx, "rsi", side=LONG) & v1.divergence(D, L, idx, "cvd", side=LONG)
    return [int(j) for j in idx[ok]]


def volume_profile_hits_long(bars5: pd.DataFrame, js: list[int]) -> set[int]:
    """v1.volume_profile_hits mirrored: the candle's low at a volume-profile level (long)."""
    if not js:
        return set()
    from signals.data.candles import TIMEFRAMES, Candle
    from signals.scoring.confirm import shared_levels
    from signals.scoring.rule_events import Context
    from signals.scoring.turns import ts
    cache = {}
    for f in TIMEFRAMES:
        df = frame(bars5, f)
        cache[(v1.ASSET, f)] = [Candle(t.to_pydatetime(), o, h, lo, c, v, b) for t, o, h, lo, c, v, b in
                                zip(df.index, df["open"], df["high"], df["low"], df["close"], df["volume"], df["buy_volume"])]
    lvls = {n: lv for n, lv in shared_levels(v1.ASSET, cache)["levels"].items() if n.startswith("Hacim profili")}
    x = Context(v1.ASSET, v1.FRAME, cache)
    out = set()
    for j in js:
        tol = 0.3 * float(x.bars.atr[j - 1])
        when = ts(x.times[j]) + 900.0
        if any(lv.hit(LONG, when, float(x.candles[j].low), tol) for lv in lvls.values()):
            out.add(int(j))
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    D, H = F[v1.FRAME], F[v1.H_FRAME]
    js = v1.signals(D, F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js)
    base = ([p for p in (v1.plan(D, j, room=V1_ROOM) for j in js if j not in hit) if p]
            + [p for p in (v1.plan(H, j, room=v1.H_ROOM, frame="1h", setup="H") for j in extra(F, H, v1.h_signals(F, funding, 0), "30m", ("cvd",), "15m")) if p]
            + [p for p in (v1.plan(H, j, room=1.547, frame="1h", setup="L4", side=LONG) for j in hl_signals(F, funding, lambda f: f <= 0)) if p])
    raw = signals_long(D, F[v1.LOWER])
    veto = volume_profile_hits_long(bars5, raw)
    js_l = [j for j in raw if j not in veto]
    # its own slot: v1's texts, slot name "v1L" set after building the plan
    new = []
    for j in js_l:
        p = v1.plan(D, j, room=ROOM, side=LONG)
        if p:
            p.evidence["rule"] = "v1L"
            new.append(p)
    lines = ["# Adım 16: v1'in long aynası (v1L)", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             f"Sinyal: {len(raw)} (vetodan önce), {len(js_l)} (vetodan sonra).", "",
             "| dönem | algoritma | işlem | kazanan | ort. kazanan | ort. kaybeden | toplam R | kasa | en büyük düşüş |", "|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for span, label in ((365, "son 1 yıl"), (3 * 365, "son 3 yıl")):
        first = int(D.index.searchsorted(D.index[-1] - pd.Timedelta(days=span)))
        t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()[first:].astype(float)
        series = {v1.ASSET: (t, *(D[c].to_numpy()[first:] for c in ("open", "high", "low", "close")))}
        for name, todo in (("v1L tek başına", new), ("bugün: v1 + H + HL", base), ("v1 + H + HL + v1L", base + new)):
            tr = play_free([p for p in todo if p.time >= t[0] + 900], series)
            a, acc = stats(tr), curve(tr)
            total = sum(x["resultR"] for x in tr if x["status"] == "CLOSED")
            res[(label, name)] = (a.get("winRate") or 0, total)
            lines.append(f"| {label} | {name} | {a.get('n', 0)} | %{100 * (a.get('winRate') or 0):.1f} | {a.get('averageWinR')}R | {a.get('averageLossR')}R | "
                         f"{total:+.1f} | {acc['end']:,.0f} $ ({acc['percent']:+.1f} %) | %{acc['maxDrawdownPercent']} |")
            print(label, name, a.get("n"), a.get("winRate"), round(total, 1), acc["end"], flush=True)
    ok = all(res[(lb, "v1 + H + HL + v1L")][0] > res[(lb, "bugün: v1 + H + HL")][0] and res[(lb, "v1 + H + HL + v1L")][1] > res[(lb, "bugün: v1 + H + HL")][1]
             for lb in ("son 1 yıl", "son 3 yıl"))
    lines += ["", f"Ölçüt (son 3 yıl VE son 1 yıl, hem R hem kazanma, toplamda): **{'geçti' if ok else 'geçmedi'}**.", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
