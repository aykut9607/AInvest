r"""SFP: enter at once or wait n candles? (Aykut, 29 Nov 2026). Events: levels.py (SFP fitil, SFP 2 mum; level and flip).

Wait n = entry at the close n candles after the SFP's own confirming close (n = 0: at once), only if none of those n candles closed
beyond the SFP's extreme (else no trade). Stop = the SFP's extreme + 0.25 ATR(14) of the frame; 1 R = entry -> stop.
  worked    X % from the entry before a close beyond the extreme (the success test of every backtest so far)
  R, 1R     the whole position at +1 R or the stop
  R, Aykut  half at +0.5 R and the stop to the entry, the other half at 2 R (score_r.simulate, class SCALP_SWING)
100 candles at most; a candle reaching the stop and a target counts as the stop; net = minus a 0.11 % round-trip fee.
Per 100 SFPs: a cancelled wait is 0 (no trade).

  .\venv\Scripts\python.exe -m signals.divergence.sfp_wait     -> signals/reports/sfp-bekleme.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.divergence.backtest2 import rule2_flags
from signals.divergence.levels import Frame, events, level_frames, levels
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.signal_success import LOWER, WINDOW, X
from signals.divergence.sr_sfp import LTF, HTF, TRADE, label
from signals.divergence.trigger_v2 import LAST_YEAR, outcomes
from signals.divergence.turns import load

WAITS = (0, 1, 2, 3, 5)
STOP_ATR = 0.25
FEE_PCT = 0.11
REPORT = Path(__file__).resolve().parents[1] / "reports" / "sfp-bekleme"


def first(mask: np.ndarray) -> np.ndarray:
    """Index of the first True per row, WINDOW where none."""
    return np.where(mask.any(axis=1), mask.argmax(axis=1), WINDOW)


def r_trades(D: pd.DataFrame, entry: np.ndarray, stop: np.ndarray, side: int, half_at: float | None, target: float) -> tuple[np.ndarray, np.ndarray]:
    """(gross R, risk % of the entry) of each trade. half_at None: all at `target` or the stop. Otherwise score_r.simulate's management:
    half at half_at R and the stop to the entry, the rest at `target`; same candle order (stop first, then half, then target)."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    px = c[entry]
    risk = np.abs(px - stop)
    sg = -1.0 if side == SHORT else 1.0
    wh, wl = sliding_window_view(h, WINDOW)[entry + 1], sliding_window_view(l, WINDOW)[entry + 1]
    end = np.minimum(entry + WINDOW, len(D) - 1)
    rest = sg * (c[end] - px) / risk
    fav, adv = (wl, wh) if side == SHORT else (wh, wl)
    reach = lambda lvl: (fav <= lvl[:, None]) if side == SHORT else (fav >= lvl[:, None])          # noqa: E731
    hit = lambda lvl: (adv >= lvl[:, None]) if side == SHORT else (adv <= lvl[:, None])            # noqa: E731
    s0 = first(hit(stop))
    tgt = px + sg * target * risk
    if half_at is None:
        t0 = first(reach(tgt))
        r = np.where(s0 <= t0, np.where(s0 < WINDOW, -1.0, rest), target)          # stop first on the same candle
        r = np.where((s0 == WINDOW) & (t0 == WINDOW), rest, r)
        return r, 100 * risk / px
    hk = first(reach(px + sg * half_at * risk))
    out = np.where(s0 < WINDOW, -1.0, rest)          # the half never came before the stop
    got = hk < s0          # half reached on a candle before the original stop (stop checked first on the same candle)
    k = np.arange(WINDOW)[None, :]
    after_h = k > hk[:, None]
    be = first(hit(px) & after_h)          # back to the entry, from the candle after the half
    tk = first(reach(tgt) & (k >= hk[:, None]))
    full = got & (tk < WINDOW) & (tk < be)
    back = got & ~full & (be < WINDOW)
    timeout = got & ~full & ~back
    out = np.where(full, 0.5 * half_at + 0.5 * target, out)
    out = np.where(back, 0.5 * half_at, out)
    out = np.where(timeout, 0.5 * half_at + 0.5 * np.maximum(rest, 0.0), out)
    return out, 100 * risk / px


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    names = set(TRADE) | {"5m"} | {L for F in TRADE for L in level_frames(F)}
    frames = {f: load("BTC", f) for f in names}
    lv = {L: levels(L, frames[L]) for L in {L for F in TRADE for L in level_frames(F)}}
    res, rows = {}, []
    for F in TRADE:
        D = frames[F]
        fr = Frame(F, D)
        ev = label(pd.concat([events(fr, lv[L]) for L in level_frames(F)], ignore_index=True))
        ev = ev[ev.kind.str.startswith("SFP")].drop_duplicates(["side", "e"])
        ev = ev[ev.e + max(WAITS) + WINDOW < len(D)]
        c = D["close"].to_numpy()
        lower = frames[LOWER[F]] if F in LOWER else None
        for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
            e = ev[ev.side == side]
            if not len(e):
                continue
            a, en, ext = e.a.to_numpy(), e.e.to_numpy(), e.ext.to_numpy()
            hi_ = D["high"].to_numpy() if side == SHORT else -D["low"].to_numpy()
            top = np.where(hi_[en] > hi_[a], en, a)
            div = divergences(D, side, "RSI")[top] | divergences(D, side, "CVD")[top]
            for col in ("rsi", "cvd"):
                rest = np.flatnonzero(~div)
                if len(rest) and lower is not None:
                    div[rest] |= rule2_flags(D, side, col, lower, top[rest])
            stop = ext + (STOP_ATR * fr.atr[top] if side == SHORT else -STOP_ATR * fr.atr[top])
            last = D.index[en] >= LAST_YEAR
            for n in WAITS:
                held = np.ones(len(e), dtype=bool)
                for k in range(1, n + 1):
                    held &= (c[en + k] <= ext) if side == SHORT else (c[en + k] >= ext)
                ent = en + n
                w, _, _ = outcomes(D, ent, ext, side, X[F])
                r1, risk = r_trades(D, ent, stop, side, None, 1.0)
                ra, _ = r_trades(D, ent, stop, side, 0.5, 2.0)
                # an entry already beyond the stop (a wait that drifted past it) cannot be taken either
                ok = held & ((c[ent] < stop) if side == SHORT else (c[ent] > stop))
                for i in range(len(e)):
                    rows.append((F, name, n, bool(div[i]), bool(last[i]), bool(ok[i]), bool(w[i]), r1[i] - FEE_PCT / risk[i], ra[i] - FEE_PCT / risk[i], risk[i]))
        print("  ", F, len(ev), flush=True)
    T = pd.DataFrame(rows, columns=["F", "side", "wait", "div", "last", "ok", "worked", "r1", "ra", "risk"])
    lines = ["# SFP: hemen mi, n mum bekleyerek mi? (BYBIT:BTCUSD.P, 3 yıl)", "", __doc__.split("\n\n")[1].replace("\n", " "), "",
             "Sütunlar: açılan = bekleme sırasında uçta kapanış olmayan / bütün SFP'ler; başarılı = açılanların; R = açılan işlem başına net ortalama; "
             "100 SFP'de = bütün SFP'ler başına toplam net R (iptal 0); risk = girişten stopa medyan %.", ""]
    for flt, title in ((True, "uyumsuzluğu olan SFP'ler (motorun şartı)"), (False, "bütün SFP'ler")):
        lines += [f"## {title}", ""]
        for name in ("N.U", "P.U"):
            lines += [f"### {name}", "", "| Grup | bekleme | SFP | açılan | başarılı | R (1R hedef) | R (yarısı 0,5R + 2R) | 100 SFP'de R (1R / Aykut) | risk | son 1 yıl: R Aykut |",
                      "|---|---|---|---|---|---|---|---|---|---|"]
            for grp, frs in (("LTF 15m–1h", LTF), ("HTF 2h–1d", HTF)) + tuple((f, (f,)) for f in TRADE):
                for n in WAITS:
                    s = T[(T.side == name) & (T.wait == n) & T.F.isin(frs) & ((T["div"]) if flt else True)]
                    o = s[s.ok]
                    if len(s) < 30 or not len(o):
                        continue
                    ol = o[o["last"]]
                    key = f"{title}|{name}|{grp}|{n}"
                    res[key] = {"n": len(s), "open": len(o) / len(s), "worked": float(o.worked.mean()), "r1": float(o.r1.mean()), "ra": float(o.ra.mean()),
                                "per100_r1": float(100 * o.r1.sum() / len(s)), "per100_ra": float(100 * o.ra.sum() / len(s)), "risk": float(o.risk.median()),
                                "last_ra": float(ol.ra.mean()) if len(ol) else None}
                    v = res[key]
                    bold = "**" if grp.startswith(("LTF", "HTF")) else ""
                    lines.append(f"| {bold}{grp}{bold} | {n} | {len(s)} | %{100 * v['open']:.0f} | %{100 * v['worked']:.0f} | {v['r1']:+.2f} | {v['ra']:+.2f} | "
                                 f"{v['per100_r1']:+.0f} / {v['per100_ra']:+.0f} | %{v['risk']:.2f} | " + (f"{v['last_ra']:+.2f} ({len(ol)})" if len(ol) else "–") + " |")
            lines.append("")
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
