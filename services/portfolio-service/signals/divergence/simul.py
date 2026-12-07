r"""Divergences at the same time on 1h, 45m, 30m, 15m: which combination works best? (Aykut, 30 Nov 2026). Binance BTCUSDT perp.

Unit: every 1h candle that made a higher high (lower low) than the previous one; the decision is at its close. At the 5m moment of its
extreme, on each of 1h, 45m, 30m, 15m: the candle containing that moment (a 45m candle that closes after the hour is not known yet: no).
On it: RSI divergence and CVD divergence by Aykut's rule (rule 1 against the previous candle, or rule 2 confirmed on the lower frame).
For every combination "RSI on all of these frames" (and "CVD on all of those"):
  isabet   share of the marked candles that were a real 1h (4h) zigzag top (bottom); kat = against all new-high 1h candles
  yakalama share of all real 1h tops that the combination marked
  R        TRADE_SPEC v1 on 1h: entry at the close, stop = the high + 1.75 % (P.U: the low - 1.55 %), at most 5 %, plan C, 300 candles, fee
keşif = 27.11.2023 - 27.11.2025, kontrol = the last year. At least MIN_N candles in keşif.

  .\venv\Scripts\python.exe -m signals.divergence.simul     -> signals/reports/es-zamanli.md
"""

from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest2 import closes
from signals.divergence.cvd_rule import flags, prepare
from signals.divergence.div_frames import moments
from signals.divergence.manage_test import top_label
from signals.divergence.measure import LONG, SHORT
from signals.divergence.score_r import rooms
from signals.divergence.table import W, trade_r
from signals.divergence.trigger_v2 import LAST_YEAR

FR = ("1h", "45m", "30m", "15m")
MIN_N = 60
REPORT = Path(__file__).resolve().parents[1] / "reports" / "es-zamanli.md"


def subsets() -> list[tuple[str, ...]]:
    return [c for k in range(1, len(FR) + 1) for c in combinations(FR, k)]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = prepare()
    fl = flags(frames, look=FR + ("5m",))
    room = rooms()
    H, five = frames["1h"], frames["5m"]
    hct = closes(H)
    lines = ["# Uyumsuzluklar aynı anda: 1h, 45m, 30m, 15m (Binance BTCUSDT perp, 3 yıl)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: isabet % (kat) · yakalama % · R/işlem · n.", ""]
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        h, l = H["high"].to_numpy(), H["low"].to_numpy()
        j = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
        j = j[(j >= 50) & (j + W + 1 < len(H))]
        pos = moments(H, five, side == SHORT)[j]
        ok = pos >= 0
        j, pos = j[ok], pos[ok]
        tm = five.index[pos]
        feat = {}
        for g in FR:
            G = frames[g]
            c = G.index.searchsorted(tm, side="right") - 1
            known = closes(G)[np.clip(c, 0, len(G) - 1)] <= hct[j]
            for ind, key in (("RSI", "RSI"), ("CVD", "CVD (kapanış)")):
                v = np.zeros(len(j), dtype=bool)
                good = (c >= 3) & known
                v[good] = fl[(g, side, key)][c[good]]
                feat[(ind, g)] = v
        ext = h[j] if side == SHORT else l[j]
        r, _ = trade_r(H, j, ext, side, room["1h"][name])
        t1, t4 = top_label(frames, "1h", j, side, "1h"), top_label(frames, "1h", j, side, "4h")
        last = (H.index[j] >= LAST_YEAR)
        periods = {"keşif": ~last, "kontrol": last}
        base = {p: (t1[m].mean(), t4[m].mean(), np.nanmean(r[m]), t1[m].sum()) for p, m in periods.items()}

        def cell(m: np.ndarray, p: str) -> str:
            mm = m & periods[p]
            if mm.sum() == 0:
                return "–"
            b1, _, _, tops = base[p]
            return (f"%{100 * t1[mm].mean():.1f} ({t1[mm].mean() / b1:.1f}x) · yakalama %{100 * t1[mm].sum() / tops:.0f} · "
                    f"{np.nanmean(r[mm]):+.3f}R · {int(mm.sum())}")

        lines += [f"## {name}", "", f"Temel (bütün yeni-tepe 1h mumları): keşif {cell(np.ones(len(j), bool), 'keşif')} · kontrol {cell(np.ones(len(j), bool), 'kontrol')}", ""]
        rows = []
        for rs in subsets():
            mr = np.all([feat[("RSI", g)] for g in rs], axis=0)
            for cs in [()] + subsets():
                m = mr & (np.all([feat[("CVD", g)] for g in cs], axis=0) if cs else True)
                k = m & periods["keşif"]
                if k.sum() < MIN_N:
                    continue
                rows.append({"rsi": rs, "cvd": cs, "m": m, "prec": t1[k].mean() / base["keşif"][0], "r": np.nanmean(r[k]),
                             "prec_l": t1[m & last].mean() / base["kontrol"][0] if (m & last).sum() else np.nan,
                             "r_l": np.nanmean(r[m & last]) if (m & last).sum() else np.nan})
        for title, sel in (("Yalnız RSI (CVD şartı yok)", [x for x in rows if not x["cvd"]]), ("RSI + CVD", [x for x in rows if x["cvd"]])):
            for key, label in (("prec", "isabet katına göre (keşif)"), ("r", "R'ye göre (keşif)")):
                best = sorted(sel, key=lambda x: -x[key])[:12]
                lines += [f"### {name} · {title} · en iyi 12, {label}", "", "| RSI uyumsuzluğu | CVD uyumsuzluğu | keşif | kontrol |", "|---|---|---|---|"]
                for x in best:
                    lines.append(f"| {' + '.join(x['rsi'])} | {' + '.join(x['cvd']) or '–'} | {cell(x['m'], 'keşif')} | {cell(x['m'], 'kontrol')} |")
                lines.append("")
        # how many frames at once
        lines += [f"### {name} · kaç dilimde aynı anda", "", "| koşul | keşif | kontrol |", "|---|---|---|"]
        nr = np.sum([feat[("RSI", g)] for g in FR], axis=0)
        nb = np.sum([feat[("RSI", g)] & feat[("CVD", g)] for g in FR], axis=0)
        for k in range(0, 5):
            lines.append(f"| RSI tam {k} dilimde | {cell(nr == k, 'keşif')} | {cell(nr == k, 'kontrol')} |")
        for k in range(1, 5):
            lines.append(f"| RSI ve CVD aynı dilimde, en az {k} dilimde | {cell(nb >= k, 'keşif')} | {cell(nb >= k, 'kontrol')} |")
        lines.append("")
        print("  ", name, len(rows), "kombinasyon", flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
