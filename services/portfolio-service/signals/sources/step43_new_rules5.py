r"""Step 43 (Aykut, 6 Dec 2026: "beşinci tur kurallara bak"). The fifth round of research rules, N-53 ... N-64
(`signals/rules/RESEARCH_RULES.md`, written before any result): the signal candle's shape and how the setups affect each other, the two
areas where rules held so far (N-25, N-36). Same trades and screen as step 42 (variant E = C's trades; discovery |z| >= 1.5, the last year
>= 5 points and the old data >= 3 points better on the same side; thresholds and the good side from discovery only).

  .\venv\Scripts\python.exe -m signals.sources.step43_new_rules5     -> signals/reports/adim43-yeni-kurallar-5.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import v1
from signals.sources.scenario_test2 import stats
from signals.sources.step28_new_rules import M5, STEP, win, z
from signals.sources.step33_old_data import OOS, all_bars, all_metrics
from signals.sources.step39_new_rules3 import atr, trades

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim43-yeni-kurallar-5.md"
NAMES = {"N53": "Çift ret", "N54": "Küçük gövde (≤ %25)", "N55": "Renk lehte", "N56": "Yutan mum", "N57": "Son 5m lehte",
         "N58": "Uzun fitil (ATR)", "N59": "Fitil kümesi (5 mumda ≥ 3)", "N60": "Önceki mumun SFP'si", "N61": "Aynı yönde açık işlem",
         "N62": "Ters yönde açık işlem", "N63": "Yakın teyit (4 saat, başka kurulum)", "N64": "Ters sinyal kaybetti (24 saat)"}
INTRO = ("Kurallar `signals/rules/RESEARCH_RULES.md` (beşinci tur, sonuçlardan önce yazıldı): mumun şekli ve kurulumların birbirine etkisi. "
         "İşlemler: bugünkü araştırma algoritması (E; işlemler C ile aynı), 2020'den bugüne. Eşik ve iyi taraf yalnız keşiften (son 3 yılın "
         "ilk 2'si). Geçmek için üçü birden: keşifte |z| ≥ 1,5; son yılda aynı tarafta ≥ 5 puan; eski veride (01.09.2020 – 26.11.2023) aynı "
         "tarafta ≥ 3 puan. Kazanma = sonuçlanan işlemler (|R| > 0,1).")


def candle_table(H: pd.DataFrame) -> pd.DataFrame:
    """Per candle: shape numbers of it and of the one before (everything known at its close)."""
    T = pd.DataFrame(index=H.index)
    rng = (H.high - H.low).replace(0, np.nan)
    top, bot = H[["open", "close"]].max(axis=1), H[["open", "close"]].min(axis=1)
    T["up_w"], T["dn_w"] = (H.high - top) / rng, (bot - H.low) / rng           # wick shares
    T["up_len"], T["dn_len"] = H.high - top, bot - H.low
    T["body"] = (top - bot) / rng
    T["atr"] = atr(H)
    T["red"] = H.close < H.open
    T["green"] = H.close > H.open
    for c in ("open", "close", "high", "low"):
        T[c] = H[c]
        T["p_" + c] = H[c].shift()
    T["p_up_w"], T["p_dn_w"] = T.up_w.shift(), T.dn_w.shift()
    T["up_cnt"] = (T.up_w >= 0.4).astype(float).rolling(5).sum()
    T["dn_cnt"] = (T.dn_w >= 0.4).astype(float).rolling(5).sum()
    return T


def interactions(X: pd.DataFrame, dt: pd.DatetimeIndex) -> pd.DataFrame:
    t = dt.as_unit("ns").asi8
    ex = pd.DatetimeIndex(X.exitTime).as_unit("ns").asi8
    lg, src, r = X.long.to_numpy().astype(bool), X.src.to_numpy(), X.r.to_numpy()
    h4, d1 = pd.Timedelta("4h").value, pd.Timedelta("24h").value
    out = {k: np.zeros(len(X), dtype=bool) for k in ("N61", "N62", "N63", "N64")}
    for i in range(len(X)):
        oth = np.arange(len(X)) != i
        before = oth & (t <= t[i])
        same, opp = lg == lg[i], lg != lg[i]
        open_now = before & (ex > t[i])
        out["N61"][i] = (open_now & same).any()
        out["N62"][i] = (open_now & opp).any()
        out["N63"][i] = (before & same & (src != src[i]) & (t > t[i] - h4)).any()
        out["N64"][i] = (before & opp & (t >= t[i] - d1) & (ex <= t[i]) & (r < 0)).any()
    return pd.DataFrame(out, index=X.index)


def features5(X: pd.DataFrame, b5: pd.DataFrame, F: dict, disc: np.ndarray) -> pd.DataFrame:
    dt = pd.DatetimeIndex(X.time + X.src.map(lambda s: STEP.get(s, pd.Timedelta("15min"))))
    short = ~X.long.to_numpy()
    fr = X.src.map(lambda s: "1h" if s in STEP else "15m").to_numpy()
    T = pd.DataFrame(index=X.index, columns=candle_table(F["15m"].iloc[:30]).columns, dtype=float)
    for f in ("15m", "1h"):
        m = fr == f
        T.loc[m] = candle_table(F[f]).reindex(X.time[m]).astype(float).to_numpy()
    side = lambda a, b: np.where(short, T[a].to_numpy(), T[b].to_numpy())
    out = pd.DataFrame(index=X.index)
    q = lambda v, p: np.nanquantile(v[disc], p)

    out["N53"] = side("p_up_w", "p_dn_w") >= 0.5
    out["N54"] = T.body.to_numpy() <= 0.25
    fav = side("red", "green") == 1
    out["N55"] = fav
    o, c, po, pc = (T[k].to_numpy() for k in ("open", "close", "p_open", "p_close"))
    out["N56"] = fav & (np.maximum(o, c) >= np.maximum(po, pc)) & (np.minimum(o, c) <= np.minimum(po, pc))

    n = b5.index.searchsorted(dt - M5, side="right")   # 5m bars closed by the decision: [.., n)
    o5, c5 = b5.open.to_numpy()[n - 1], b5.close.to_numpy()[n - 1]
    out["N57"] = np.where(short, c5 < o5, c5 > o5)

    wl = side("up_len", "dn_len") / T.atr.to_numpy()
    out["N58"] = wl >= q(wl, 0.7)
    out["N59"] = side("up_cnt", "dn_cnt") >= 3
    h, l, ph, pl = (T[k].to_numpy() for k in ("high", "low", "p_high", "p_low"))
    out["N60"] = np.where(short, (h > ph) & (c < ph), (l < pl) & (c > pl))
    return pd.concat([out, interactions(X, dt)], axis=1)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars = all_bars()
    X = trades("C", bars, all_metrics())
    end = X.time.max()
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    F = v1.frames_of(bars)
    X = X[X.time >= OOS[0]].reset_index(drop=True)
    old = ((X.time >= OOS[0]) & (X.time < OOS[1])).to_numpy()
    disc = ((X.time >= s3) & (X.time < s1)).to_numpy()
    last = (X.time >= s1).to_numpy()
    Fe = features5(X, bars, F, disc)
    Fe.to_pickle(Path(__file__).resolve().parents[2] / "data" / "work" / "yeni-kurallar-5.pkl")
    lines = ["# Adım 43: araştırma kuralları N-53 … N-64, tek tek (üç sınav)", "", INTRO, "",
             f"Algoritma: eski veri {stats(X[old])}; keşif {stats(X[disc])}; son yıl {stats(X[last])}.", "",
             "| kural | keşif: var / yok · z | iyi taraf | son yıl: var / yok | fark | eski veri: var / yok | fark | eleme |",
             "|---|---|---|---|---|---|---|---|"]
    passed = []
    for k, name in NAMES.items():
        c = Fe[k].fillna(False).to_numpy().astype(bool)
        dv, dn = X[disc & c], X[disc & ~c]
        zd = z(dv, dn)
        sg = 1 if win(dv) > win(dn) else -1
        cells, diffs = [], []
        for m in (last, old):
            a, b = X[m & c], X[m & ~c]
            d = (win(a) - win(b)) * sg
            diffs.append(d)
            cells += [f"%{win(a):.1f} / %{win(b):.1f} (n {len(a)} / {len(b)})", f"{d:+.1f}"]
        ok = abs(zd) >= 1.5 and diffs[0] >= 5 and diffs[1] >= 3
        passed += [k] if ok else []
        lines.append(f"| {k} {name} | %{win(dv):.1f} / %{win(dn):.1f} (n {len(dv)} / {len(dn)}) · z {zd:+.1f} | {'var' if sg > 0 else 'yok'} | "
                     + " | ".join(cells) + f" | {'**geçti**' if ok else 'geçmedi'} |")
        print(lines[-1], flush=True)
    lines += ["", f"Elemeden geçen: {', '.join(passed) if passed else 'yok'}."]
    for k in passed:
        c = Fe[k].fillna(False).to_numpy().astype(bool)
        lines += ["", f"### {k} kurulum kurulum (2020'den bugüne, var / yok)", "", "| kurulum | var | yok |", "|---|---|---|"]
        for src in sorted(X.src.unique()):
            s = (X.src == src).to_numpy()
            lines.append(f"| {src} | {stats(X[s & c])} | {stats(X[s & ~c])} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[-1])


if __name__ == "__main__":
    main()
