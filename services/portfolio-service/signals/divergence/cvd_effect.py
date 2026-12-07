r"""RSI and CVD divergence (Aykut's rule): how often at the tops, and what happened after it (Aykut, 29 Nov 2026). Binance BTCUSDT perp.

Rule (cvd_rule.flags): rule 1 against the previous candle or rule 2 (two candles back, confirmed on the lower frame; 5m alone), RSI at the
close, CVD at the close.
  1. Usage: real tops / bottoms of 1h 2h 4h 6h 8h 12h 1d 3d 1w (zigzag), at their 5m moment, a divergence on any of 1h 45m 30m 15m 5m.
  2. At the moment: every candle of a frame making a higher high (lower low) than the previous one, grouped by the divergence on that
     candle (none / RSI only / CVD only / both). Entry = its close. worked = X % (5m 1, 15m 1.5, 30m 2, 45m 2.5, 1h 3, 2h 4, 4h 5, 6h 6,
     12h 8, 1d 10) from the entry before a close beyond the candle's extreme, within 100 candles; move = the largest move in the trade's
     direction before that close (or within the 100 candles).
  3. After the real tops: the size of the next zigzag leg (top -> next bottom, %), with / without the divergence.

  .\venv\Scripts\python.exe -m signals.divergence.cvd_effect     -> signals/reports/cvd-etki.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.divergence.cvd_rule import LOOK, TOPS, flags, prepare
from signals.divergence.div_frames import moments
from signals.divergence.measure import LONG, SHORT
from signals.divergence.signal_success import WINDOW, X
from signals.divergence.swings import TURN, zigzag
from signals.divergence.trigger_v2 import LAST_YEAR

MOMENT = ("5m", "15m", "30m", "45m", "1h", "2h", "4h", "6h", "12h", "1d")
LEG_TOPS = ("1h", "4h", "6h", "12h", "1d")
REPORT = Path(__file__).resolve().parents[1] / "reports" / "cvd-etki.md"
SIDES = ((SHORT, "N.U", "tepe"), (LONG, "P.U", "dip"))


def after(D: pd.DataFrame, e: np.ndarray, side: int, x: float) -> tuple[np.ndarray, np.ndarray]:
    """(worked, move %) from the close of candles e; the extreme to hold = the candle's own high (low)."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    worked, move = np.zeros(len(e), dtype=bool), np.zeros(len(e))
    for a in range(0, len(e), 20000):
        ee = e[a:a + 20000]
        px, ext = c[ee], (h if side == SHORT else l)[ee]
        wh, wl, wc = (sliding_window_view(v, WINDOW)[ee + 1] for v in (h, l, c))
        if side == SHORT:
            fav, brk, tgt = (px[:, None] - wl) / px[:, None] * 100, wc > ext[:, None], wl <= (px * (1 - x / 100))[:, None]
        else:
            fav, brk, tgt = (wh - px[:, None]) / px[:, None] * 100, wc < ext[:, None], wh >= (px * (1 + x / 100))[:, None]
        b = np.where(brk.any(axis=1), brk.argmax(axis=1), WINDOW)
        t = np.where(tgt.any(axis=1), tgt.argmax(axis=1), WINDOW)
        worked[a:a + 20000] = t < b
        k = np.arange(WINDOW)[None, :]
        move[a:a + 20000] = np.where(k < b[:, None], fav, -np.inf).max(axis=1, initial=0.0)
    return worked, np.maximum(move, 0.0)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = prepare()
    fl = flags(frames, look=tuple(f for f in X if f in set(LOOK) | set(MOMENT)))
    five = frames["5m"]
    lines = ["# RSI ve CVD uyumsuzluğu: tepelerde ne kadar var, olunca ne oldu (Binance BTCUSDT perp, 27.11.2023 – 27.11.2026)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]

    # ---------- 1. usage at the tops
    lines += ["## 1. Tepelerde kullanım: 1h, 45m, 30m, 15m, 5m'nin herhangi birinde", "",
              "Hücre: tepelerde % (sıradan yeni tepe mumlarında %).", ""]
    store = {}
    for side, name, word in SIDES:
        lines += [f"### {name}", "", f"| {word} dilimi | {word} | RSI | CVD | RSI ve CVD (dilimleri farklı olabilir) | RSI ve CVD aynı dilimde | ikisi de yok |",
                  "|---|---|---|---|---|---|---|"]
        for T in TOPS:
            F = frames[T]
            h, l = F["high"].to_numpy(), F["low"].to_numpy()
            pts = zigzag(h, l, TURN[T])
            turns = np.array([i for i, k in pts if (k == 1) == (side == SHORT)], dtype=int)
            new = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
            ref = np.setdiff1d(new, turns)
            mom = moments(F, five, side == SHORT)
            out = {}
            for label, cand in (("t", turns), ("r", ref)):
                pos = mom[cand]
                keep = pos >= 0
                tm = five.index[pos[keep]]
                g = {}
                for ind in ("RSI", "CVD (kapanış)"):
                    per = []
                    for f in LOOK:
                        c = frames[f].index.searchsorted(tm, side="right") - 1
                        v = np.zeros(len(tm), dtype=bool)
                        v[c >= 3] = fl[(f, side, ind)][c[c >= 3]]
                        per.append(v)
                    g[ind] = np.array(per)
                rsi, cvd = g["RSI"].any(axis=0), g["CVD (kapanış)"].any(axis=0)
                out[label] = {"RSI": rsi, "CVD": cvd, "ikisi": rsi & cvd, "aynı": (g["RSI"] & g["CVD (kapanış)"]).any(axis=0), "yok": ~rsi & ~cvd,
                              "idx": cand[keep]}
            store[(T, side)] = out
            t, r = out["t"], out["r"]
            lines.append(f"| {T} | {len(t['RSI'])} | " + " | ".join(f"%{100 * t[k].mean():.0f} (%{100 * r[k].mean():.0f})" for k in ("RSI", "CVD", "ikisi", "aynı", "yok")) + " |")
        lines.append("")
    print("  1 tamam", flush=True)

    # ---------- 2. at the moment
    lines += ["## 2. O anda girseydik: yeni tepe (dip) yapan mumlar, o mumdaki uyumsuzluğa göre", "",
              "Başarılı = girişten X %, mumun ucunun dışında kapanıştan önce. Hareket = o kapanıştan önce (ya da 100 mumda) gidilen en uzak yer, medyan. "
              "Kat = grubun başarısı / uyumsuzluksuz mumların başarısı.", ""]
    for side, name, word in SIDES:
        lines += [f"### {name}", "", "| Dilim (X) | grup | n | başarılı | kat | hareket medyan | hareket ortalama | son 1 yıl başarılı |", "|---|---|---|---|---|---|---|---|"]
        for f in MOMENT:
            D = frames[f]
            h, l = D["high"].to_numpy(), D["low"].to_numpy()
            new = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
            new = new[(new >= 3) & (new + WINDOW < len(D))]
            w, mv = after(D, new, side, X[f])
            rs, cv = fl[(f, side, "RSI")][new], fl[(f, side, "CVD (kapanış)")][new]
            last = D.index[new] >= LAST_YEAR
            base = w[~rs & ~cv].mean()
            for label, m in (("uyumsuzluk yok", ~rs & ~cv), ("yalnız RSI", rs & ~cv), ("yalnız CVD", ~rs & cv), ("RSI + CVD", rs & cv)):
                if m.sum() < 30:
                    continue
                ml = m & last
                lines.append(f"| {f} (%{X[f]:g}) | {label} | {int(m.sum())} | %{100 * w[m].mean():.0f} | {w[m].mean() / base:.2f} | %{np.median(mv[m]):.2f} | "
                             f"%{mv[m].mean():.2f} | " + (f"%{100 * w[ml].mean():.0f}" if ml.sum() else "–") + " |")
            print("  2", name, f, flush=True)
        lines.append("")

    # ---------- 3. after the real tops
    lines += ["## 3. Gerçek tepelerden (diplerden) sonraki hareket", "",
              "Bir sonraki zigzag bacağı (tepe → sonraki dip, %): medyan / ortalama, n. Uyumsuzluk = 1h … 5m'nin herhangi birinde.", ""]
    for side, name, word in SIDES:
        lines += [f"### {name}", "", f"| {word} dilimi | hepsi | RSI var | RSI yok | CVD var | CVD yok | ikisi | hiçbiri |", "|---|---|---|---|---|---|---|---|"]
        for T in LEG_TOPS:
            F = frames[T]
            h, l = F["high"].to_numpy(), F["low"].to_numpy()
            pts = zigzag(h, l, TURN[T])
            nxt = {i: j for (i, _), (j, _) in zip(pts, pts[1:])}
            t = store[(T, side)]["t"]
            def leg(i: int) -> float:
                if i not in nxt:
                    return np.nan
                return (h[i] - l[nxt[i]]) / h[i] * 100 if side == SHORT else (h[nxt[i]] - l[i]) / l[i] * 100

            legs = np.array([leg(int(i)) for i in t["idx"]])
            ok = ~np.isnan(legs)

            def s(m):
                m = m & ok
                return f"%{np.median(legs[m]):.1f} / %{legs[m].mean():.1f} ({int(m.sum())})" if m.sum() >= 5 else "–"

            lines.append(f"| {T} | {s(np.ones(len(legs), dtype=bool))} | {s(t['RSI'])} | {s(~t['RSI'])} | {s(t['CVD'])} | {s(~t['CVD'])} | {s(t['ikisi'])} | {s(t['yok'])} |")
        lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
