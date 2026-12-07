r"""Step 39 (Aykut, 6 Dec 2026: "trap şimdilik bırak, başka kurallara bak"). The third round of research rules, N-29 ... N-40
(`signals/rules/RESEARCH_RULES.md`), one by one, on the research algorithm's trades as it stands (variant C, N-25 included) over all the
data (2020 - today; the old bars and metrics joined as in step 33). Thresholds and the GOOD side from the discovery years only (the first
2 of the last 3). Screen, fixed before any result: discovery |z| >= 1.5, the last year at least 5 points better on the same side, AND the old
data (01.09.2020 - 26.11.2023, never seen) at least 3 points better on the same side. Win rate on decisive trades (|r| > 0.1R).
Every condition is known at the decision (the signal candle's close).

Also: N-25 restricted to v1 and M1 Pazartesi? Exam on the old data only (variant B trades of H, HL and M2 golden, wick >= 50 % or not).

  .\venv\Scripts\python.exe -m signals.sources.step39_new_rules3     -> signals/reports/adim39-yeni-kurallar-3.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import v1
from signals.sources import combine4, m45_all
from signals.sources.scenario_test2 import stats
from signals.sources.step28_new_rules import M5, STEP, last_at, win, z
from signals.sources.step33_old_data import OOS, all_bars, all_metrics

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim39-yeni-kurallar-3.md"
CACHE = Path(__file__).resolve().parents[2] / "data" / "work"
NAMES = {"N29": "Kapanış yeri (işlem yönündeki üçte bir)", "N30": "Büyük sinyal mumu", "N31": "Küçük sinyal mumu", "N32": "Geç uç",
         "N33": "Uzun bacak (24 saat)", "N34": "Hızlı bacak (4 saat)", "N35": "Aynı yönde önceki sinyal (24 saat)",
         "N36": "Ters yönde yakın sinyal (24 saat)", "N37": "Haftalık trend lehte", "N38": "Yüksek 30 günlük oynaklık",
         "N39": "Düşük 30 günlük oynaklık", "N40": "Hacim patlaması"}
LEN = {"15m": 3, "1h": 12}
INTRO = ("Kurallar `signals/rules/RESEARCH_RULES.md` (üçüncü tur, sonuçlardan önce yazıldı). İşlemler: bugünkü araştırma algoritması (C, N-25 "
         "dahil), 2020'den bugüne. Eşik ve iyi taraf yalnız keşiften (son 3 yılın ilk 2'si). Geçmek için üçü birden: keşifte |z| ≥ 1,5; son "
         "yılda aynı tarafta ≥ 5 puan; eski veride (01.09.2020 – 26.11.2023) aynı tarafta ≥ 3 puan. Kazanma = sonuçlanan işlemler (|R| > 0,1).")


def trades(variant: str, bars: pd.DataFrame, M: pd.DataFrame) -> pd.DataFrame:
    p = CACHE / f"algo-trades-{variant}-2020.pkl"
    if p.exists():
        return pd.read_pickle(p)
    combine4.load_5m = lambda pair: bars
    m45_all.metrics = lambda: M
    X, _ = combine4.algorithm_trades(variant)
    X.to_pickle(p)
    return X


def atr(G: pd.DataFrame, n: int = 14) -> pd.Series:
    pc = G.close.shift()
    tr = pd.concat([G.high - G.low, (G.high - pc).abs(), (G.low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def signal_candles(X: pd.DataFrame, F: dict) -> tuple[pd.DataFrame, np.ndarray]:
    fr = X.src.map(lambda s: "1h" if s in STEP else "15m").to_numpy()
    cols = ["open", "high", "low", "close", "volume", "atr", "vol20"]
    G = pd.DataFrame(np.nan, index=X.index, columns=cols)
    for f in ("15m", "1h"):
        m = fr == f
        H = F[f].copy()
        H["atr"] = atr(H)
        H["vol20"] = H.volume.rolling(20).mean().shift()
        G.loc[m, cols] = H.reindex(X.time[m])[cols].to_numpy()
    return G, fr


def features3(X: pd.DataFrame, b5: pd.DataFrame, F: dict, disc: np.ndarray) -> pd.DataFrame:
    dt = pd.DatetimeIndex(X.time + X.src.map(lambda s: STEP.get(s, pd.Timedelta("15min"))))
    short = ~X.long.to_numpy()
    sgn = np.where(short, 1.0, -1.0)                   # +1: the move against the trade is UP
    n = b5.index.searchsorted(dt - M5, side="right")   # 5m bars closed by the decision: [.., n)
    close5, high5, low5 = b5.close.to_numpy(), b5.high.to_numpy(), b5.low.to_numpy()
    G, fr = signal_candles(X, F)
    out = pd.DataFrame(index=X.index)
    q = lambda v, p: np.nanquantile(v[disc], p)

    rng = (G.high - G.low).replace(0, np.nan).to_numpy()
    loc = (G.close.to_numpy() - G.low.to_numpy()) / rng            # 0 = closed at the low
    out["N29"] = np.where(short, loc <= 1 / 3, loc >= 2 / 3)

    size = rng / G.atr.to_numpy()
    out["N30"] = size >= q(size, 0.7)
    out["N31"] = size <= q(size, 0.3)

    late = np.zeros(len(X), dtype=bool)
    for i in range(len(X)):
        k = LEN[fr[i]]
        a, b = n[i] - k, n[i]
        if a < 0:
            continue
        seg = high5[a:b] if short[i] else -low5[a:b]
        late[i] = int(np.argmax(seg)) == k - 1
    out["N32"] = late

    H1 = F["1h"]
    a1 = last_at(atr(H1), dt - pd.Timedelta("1h"))                 # the last closed 1h candle's ATR (stamped at its open)
    p_now = close5[np.maximum(n - 1, 0)]
    for key, bars_back in (("N33", 288), ("N34", 48)):
        p0 = close5[np.maximum(n - 1 - bars_back, 0)]
        leg = (p_now - p0) * sgn / a1
        out[key] = leg >= q(leg, 0.7)

    t = dt.as_unit("ns").asi8
    dirs = X.long.to_numpy()
    day = pd.Timedelta("24h").value
    same, opp = np.zeros(len(X), dtype=bool), np.zeros(len(X), dtype=bool)
    order = np.argsort(t)
    ts = t[order]
    for i in range(len(X)):
        lo, hi = np.searchsorted(ts, t[i] - day, side="left"), np.searchsorted(ts, t[i], side="right")
        js = order[lo:hi]
        js = js[js != i]
        same[i] = (dirs[js] == dirs[i]).any()
        opp[i] = (dirs[js] != dirs[i]).any()
    out["N35"], out["N36"] = same, opp

    W = b5.close.resample("W-MON", label="left", closed="left").last()
    sma = W.rolling(20).mean()
    below = (W < sma).astype(float).where(sma.notna())
    wk = (dt - M5).floor("1D") - pd.to_timedelta((dt - M5).day_of_week, unit="D") - pd.Timedelta(days=7)   # the last closed week
    b = below.reindex(wk).to_numpy()
    out["N37"] = np.where(short, b == 1, b == 0)

    D = b5.close.resample("1D").last()
    vol30 = D.pct_change().rolling(30).std().shift()                 # the 30 closed days before that day
    v30 = vol30.reindex((dt - M5).floor("1D")).to_numpy()
    out["N38"] = v30 >= q(v30, 0.7)
    out["N39"] = v30 <= q(v30, 0.3)

    vr = G.volume.to_numpy() / G.vol20.to_numpy()
    out["N40"] = vr >= q(vr, 0.7)
    return out


def wick(X: pd.DataFrame, F: dict) -> np.ndarray:
    G, _ = signal_candles(X, F)
    rng = (G.high - G.low).replace(0, np.nan)
    upper = (G.high - G[["open", "close"]].max(axis=1)) / rng
    lower = (G[["open", "close"]].min(axis=1) - G.low) / rng
    return np.where(X.long.to_numpy(), lower.to_numpy(), upper.to_numpy())


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars = all_bars()
    M = all_metrics()
    X = trades("C", bars, M)
    end = X.time.max()
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    F = v1.frames_of(bars)
    X = X[X.time >= OOS[0]].reset_index(drop=True)
    old = ((X.time >= OOS[0]) & (X.time < OOS[1])).to_numpy()
    disc = ((X.time >= s3) & (X.time < s1)).to_numpy()
    last = (X.time >= s1).to_numpy()
    Fe = features3(X, bars, F, disc)
    lines = ["# Adım 39: araştırma kuralları N-29 … N-40, tek tek (üç sınav)", "", INTRO, "",
             f"Algoritma (C): eski veri {stats(X[old])}; keşif {stats(X[disc])}; son yıl {stats(X[last])}.", "",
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
    lines += ["", f"Elemeden geçen: {', '.join(passed) if passed else 'yok'}.", ""]

    # N-25 restricted: variant B trades (no wick filter) of H, HL, M2 golden
    B = trades("B", bars, M)
    B = B[B.time >= OOS[0]].reset_index(drop=True)
    wk = wick(B, F) >= 0.5
    lines += ["## N-25 yalnız v1 ve M1 Pazartesi'ye mi? (B işlemleri, fitil ≥ %50 / değil)", "",
              "| kurulum | eski veri: fitilli | fitilsiz | keşif: fitilli / fitilsiz | son yıl: fitilli / fitilsiz |", "|---|---|---|---|---|"]
    bo = ((B.time >= OOS[0]) & (B.time < OOS[1])).to_numpy()
    bd = ((B.time >= s3) & (B.time < s1)).to_numpy()
    bl = (B.time >= s1).to_numpy()
    for src in ("v1", "M1 Pazartesi", "H", "HL", "M2 golden"):
        s = (B.src == src).to_numpy()
        lines.append(f"| {src} | {stats(B[s & bo & wk])} | {stats(B[s & bo & ~wk])} | {stats(B[s & bd & wk])} / {stats(B[s & bd & ~wk])} | "
                     f"{stats(B[s & bl & wk])} / {stats(B[s & bl & ~wk])} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-8:]))


if __name__ == "__main__":
    main()
