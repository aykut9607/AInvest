r"""Elliott check AFTER the engine fires (Aykut, 5 Dec 2026): is the trade consistent with an Elliott reading, and how do those
trades do?

At each trade of the step-18 algorithm, on 1h and on 4h (perp candles, ATR x 3 swings): the swing points confirmed by the entry
plus the running extreme since the last one (the trade's own top / bottom, not confirmed yet). For a short the running extreme is a
high (a long: a low); the hard rules of our detector / checker decide which readings are possible for it:
  end5    the end of wave 5 of an impulse (0-1-2-3-4 + the extreme), hard rules pass
  endC    the end of C of a zigzag / flat (S-A-B + the extreme)
  w2B     wave 2 or B: the extreme retraces 0.382-0.886 of the previous leg and does not pass its start (3 / C expected next)
  top3    the top of wave 3 of an impulse (0-1-2 + the extreme beyond 1): wave 4 against it expected next
A trade is "consistent" if at least one reading exists; the readings are reported one by one (a trade can have several), plus
the trades with none. Compared with the trades of the other group (two-proportion z) in the last 3 years and the last year.

  .\venv\Scripts\python.exe -m signals.sources.elliott_trade_check     -> signals/reports/elliott-islem-uyumu.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame
from signals.patterns.elliott import abc_counts, impulse_counts
from signals.patterns.inner import Inner
from signals.sources.combine4 import algorithm_trades
from signals.sources.ev_elliott import candles
from signals.sources.m45_all import _z_two
from signals.structure.pivots import HIGH, LOW
from signals.structure.zigzag import SwingPoint, zigzag

SUB_MULT = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].replace('.', '', 1).isdigit() else 3.0      # swing threshold (x ATR) of the lower degree
OUT = Path(__file__).resolve().parents[1] / "reports" / ("elliott-islem-uyumu.md" if SUB_MULT == 3.0 else f"elliott-islem-uyumu-alt{SUB_MULT:g}.md")
KINDS = ("end5", "endC", "w2B", "top3")
TR = {"end5": "5. dalganın sonu", "endC": "C'nin sonu", "w2B": "2. dalga / B", "top3": "3. dalganın tepesi (4 gelir)"}


def readings(pts: list[SwingPoint], prov: SwingPoint) -> set[str]:
    P = pts + [prov]
    out = set()
    if len(P) >= 6 and any(c.complete and c.points[-1] is prov for c in impulse_counts(P[-6:])):
        out.add("end5")
    if len(P) >= 4 and any(len(c.points) == 4 and c.points[-1] is prov for c in abc_counts(P[-4:])):
        out.add("endC")
    if len(P) >= 3:
        s, a, e = P[-3].price, P[-2].price, prov.price
        leg = abs(a - s)
        if leg > 0 and (e - a) * (s - a) > 0 and 0.382 * 0.97 <= abs(e - a) / leg <= 0.886 * 1.03:
            out.add("w2B")
        # wave 3 top: 0 = P[-4], 1 = P[-3], 2 = P[-2], extreme beyond 1, 2 not beyond 0
        if len(P) >= 4:
            z, one, two = P[-4].price, P[-3].price, P[-2].price
            up = prov.kind == HIGH
            if (up and two > z and e > one and one > z) or (not up and two < z and e < one and one < z):
                out.add("top3")
    return out


FIVE = {"5", "5d"}


def strict(P: list[SwingPoint], base: set[str], ty) -> set[str]:
    """The same readings, kept only if the inner structure allows them (E-05/E-06/E-32/E-40). ty(i) = type of leg P[i] -> P[i+1]."""
    out = set()
    if "end5" in base and ty(-4) == "5" and ty(-2) in FIVE and ty(-5) not in FIVE and ty(-3) not in FIVE:
        out.add("end5")
    if "endC" in base and ty(-4) in FIVE | {"3"} and ty(-3) not in FIVE and ty(-2) in FIVE:
        out.add("endC")
    if "w2B" in base and ty(-2) == "3":
        out.add("w2B")
    if "top3" in base and ty(-4) in FIVE and ty(-3) == "3" and ty(-2) == "5":
        out.add("top3")
    return out


def tag(tf_frame: pd.DataFrame, X: pd.DataFrame, inner: Inner | None = None) -> pd.DataFrame:
    pts = zigzag(candles(tf_frame), 3.0)
    step = tf_frame.index[1] - tf_frame.index[0]
    H, L = tf_frame.high.to_numpy(), tf_frame.low.to_numpy()
    conf = np.array([p.confirmed_at for p in pts])
    rows = []
    for t in X.itertuples():
        j = int(tf_frame.index.searchsorted(t.time - step, side="right")) - 1     # last candle closed by the entry
        if j < 30:
            rows.append(set())
            continue
        known = [p for p, c in zip(pts, conf) if c <= j]
        if len(known) < 3:
            rows.append(set())
            continue
        last = known[-1]
        want = HIGH if not t.long else LOW                    # a short sits on a top, a long on a bottom
        if last.kind == want:
            rows.append({"after"})                            # the extreme was already confirmed: price has turned already
            continue
        seg = slice(last.index + 1, j + 1)
        if seg.start > j:
            rows.append(set())
            continue
        k = seg.start + (int(np.argmax(H[seg])) if want == HIGH else int(np.argmin(L[seg])))
        prov = SwingPoint(want, k, float(H[k] if want == HIGH else L[k]), j)
        base = readings(known, prov)
        if inner is None:
            rows.append(base)
            continue
        P = known + [prov]
        cache: dict[int, str] = {}

        def ty(i: int, P=P, cache=cache, t=t) -> str:
            a, b = len(P) + i, len(P) + i + 1
            if a < 0 or b >= len(P):
                return "?"
            if a not in cache:
                cache[a] = inner.leg(tf_frame.index[P[a].index], P[a].kind, P[a].price, tf_frame.index[P[b].index], P[b].kind,
                                     P[b].price, step, t.time)
            return cache[a]
        rows.append(strict(P, base, ty) | {"legs:" + ty(-2)})     # the last leg's type, for the distribution
    return pd.Series(rows, index=X.index)


def stats(T: pd.DataFrame) -> str:
    if not len(T):
        return "0"
    return f"{len(T)} · %{100 * (T.r > 0).mean():.1f} · {(T.r * T['size']).sum():+.1f}R"


def zline(A: pd.DataFrame, B: pd.DataFrame) -> str:
    return f"z {_z_two((A.r > 0).astype(float), (B.r > 0).astype(float)):+.1f}" if len(A) >= 5 and len(B) >= 5 else "—"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    sub = {"1h": "15m", "4h": "1h"}
    for tf in ("1h", "4h"):
        X[f"el_{tf}"] = tag(frame(bars5, tf), X, Inner(frame(bars5, sub[tf]), candles, SUB_MULT))
    end = X.time.max()
    lines = ["# Motor işlemi açtıktan sonra Elliott'a uyum: işlemlerin başarısı", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), " ".join(__doc__.strip().split("\n\n")[2].split()), "",
             "'after' = işlemin tepesi/dibi girişte zaten teyit edilmiş (fiyat dönmüş); Elliott okuması o uç için yapılmadı.",
             "**İç yapılı (katı) sürüm:** her okuma ancak alt derecenin (1h için 15m, 4h için 1h) tepe/dipleri izin veriyorsa sayılır: "
             "5'in sonu = 3 ve 5 beşli, 2 ve 4 beşli değil; C'nin sonu = C beşli, B beşli değil; 2/B = son bacak üçlü; "
             "3'ün tepesi = 1 ve 3 beşli, 2 üçlü (`signals/patterns/inner.py`).", ""]
    for name, days in (("Son 3 yıl", 3 * 365), ("Son 1 yıl", 365)):
        P = X[X.time >= end - pd.Timedelta(days=days)]
        lines += [f"## {name} (bugünkü algoritma: {stats(P)})", ""]
        for tf in ("1h", "4h"):
            col = P[f"el_{tf}"]
            some = col.map(lambda s: bool(s & set(KINDS)))
            none = col.map(lambda s: not (s & set(KINDS)) and "after" not in s)
            legs = col.map(lambda s: next((x[5:] for x in s if x.startswith("legs:")), None)).value_counts().to_dict()
            lines += [f"### {tf} swing'leri", "",
                      f"İşlemin son bacağının ({tf}) iç yapısı: beşli {legs.get('5', 0)}, diyagonal {legs.get('5d', 0)}, "
                      f"üçlü {legs.get('3', 0)}, bilinmez {legs.get('?', 0)}.", "",
                      "| grup | işlem · kazanma · R | geri kalanlara göre |", "|---|---|---|",
                      f"| en az bir uyumlu okuma | {stats(P[some])} | {zline(P[some], P[~some])} |",
                      f"| hiç okuma yok | {stats(P[none])} | {zline(P[none], P[~none])} |",
                      f"| uç girişte zaten teyitli (after) | {stats(P[col.map(lambda s: 'after' in s)])} | |"]
            for k in KINDS:
                m = col.map(lambda s, k=k: k in s)
                lines.append(f"| {TR[k]} | {stats(P[m])} | {zline(P[m], P[~m])} |")
            only = col.map(lambda s: s & set(KINDS) == {"top3"})
            lines.append(f"| yalnız '3'ün tepesi' (5 ya da C değil) | {stats(P[only])} | {zline(P[only], P[~only])} |")
            lines.append("")
        both = P.el_1h.map(lambda s: bool(s & {"end5", "endC"})) & P.el_4h.map(lambda s: bool(s & {"end5", "endC", "w2B"}))
        lines += [f"1h'te 5 / C sonu **ve** 4h'te 5 / C / 2-B: {stats(P[both])} ({zline(P[both], P[~both])}).", ""]
        lines += ["| algoritmaya etkisi | işlem · kazanma · R |", "|---|---|",
                  f"| bugün | {stats(P)} |",
                  f"| yalnız 1h'te 5 ya da C sonu olanlar | {stats(P[P.el_1h.map(lambda s: bool(s & {'end5', 'endC'}))])} |",
                  f"| 1h'te hiç okuma olmayanlar çıkarılırsa | {stats(P[~P.el_1h.map(lambda s: not (s & set(KINDS)) and 'after' not in s)])} |",
                  f"| 1h'te 5 ya da C sonu olanlar 2 kat | {stats(P.assign(size=np.where(P.el_1h.map(lambda s: bool(s & {'end5', 'endC'})), P['size'] * 2, P['size'])))} |",
                  ""]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
