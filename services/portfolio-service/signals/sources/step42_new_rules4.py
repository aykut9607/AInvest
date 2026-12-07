r"""Step 42 (Aykut, 6 Dec 2026: "dördüncü tur kurallara bak"). The fourth round of research rules, N-41 ... N-52
(`signals/rules/RESEARCH_RULES.md`, written before any result), one by one, on the research algorithm's trades (variant E; its trades are
those of C, N-36 only changes the size, so the cached C trades are used) over all the data (2020 - today). Same screen as step 39, fixed
beforehand: thresholds and the GOOD side from the discovery years only (the first 2 of the last 3); discovery |z| >= 1.5, the last year at
least 5 points better on the same side, AND the old data (01.09.2020 - 26.11.2023) at least 3 points better on the same side. Win rate on
decisive trades (|r| > 0.1R). Every condition is known at the decision (the signal candle's close).

  .\venv\Scripts\python.exe -m signals.sources.step42_new_rules4     -> signals/reports/adim42-yeni-kurallar-4.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import v1
from signals.sources.scenario_test2 import stats
from signals.sources.step28_new_rules import M5, STEP, last_at, win, z
from signals.sources.step33_old_data import OOS, all_bars, all_metrics
from signals.sources.step39_new_rules3 import LEN, signal_candles, trades

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim42-yeni-kurallar-4.md"
NAMES = {"N41": "4h RSI uçta", "N42": "1d RSI uçta", "N43": "Yuvarlak sayı", "N44": "Ay dönümü", "N45": "OI'siz ters hareket (4 saat)",
         "N46": "Sönen hacim (4 saat)", "N47": "Sinyal mumunda akış lehte", "N48": "İkinci test (72 saat)", "N49": "Gün kapanışı (21–24 UTC)",
         "N50": "Kurulum sıcak (son 5'te ≥ 3)", "N51": "OI birikimi (24 saat)", "N52": "200 günlük ortalamadan uzak"}
INTRO = ("Kurallar `signals/rules/RESEARCH_RULES.md` (dördüncü tur, sonuçlardan önce yazıldı). İşlemler: bugünkü araştırma algoritması (E; "
         "işlemler C ile aynı, N-36 yalnız büyüklüğü değiştiriyor), 2020'den bugüne. Eşik ve iyi taraf yalnız keşiften (son 3 yılın ilk 2'si). "
         "Geçmek için üçü birden: keşifte |z| ≥ 1,5; son yılda aynı tarafta ≥ 5 puan; eski veride (01.09.2020 – 26.11.2023) aynı tarafta "
         "≥ 3 puan. Kazanma = sonuçlanan işlemler (|R| > 0,1).")


def rsi(close: pd.Series, n: int = 14) -> pd.Series:
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def round_near(price: np.ndarray, tol: float = 0.003) -> np.ndarray:
    step = np.where(price >= 20_000, 1_000.0, 500.0)
    return np.abs(price - np.round(price / step) * step) / price <= tol


def setup_hot(X: pd.DataFrame, dt: pd.DatetimeIndex, k: int = 5, need: int = 3) -> np.ndarray:
    """At least `need` of the same setup's last `k` trades closed before the decision were winners."""
    out = np.zeros(len(X), dtype=bool)
    ex = pd.DatetimeIndex(X.exitTime).as_unit("ns").asi8
    t = dt.as_unit("ns").asi8
    for src in X.src.unique():
        idx = np.flatnonzero((X.src == src).to_numpy())
        order = idx[np.argsort(ex[idx], kind="stable")]
        exs, wins = ex[order], (X.r.to_numpy()[order] > 0)
        for i in idx:
            m = np.searchsorted(exs, t[i], side="right")
            if m >= k:
                out[i] = wins[m - k:m].sum() >= need
    return out


def features4(X: pd.DataFrame, b5: pd.DataFrame, F: dict, oi: pd.Series, disc: np.ndarray) -> pd.DataFrame:
    dt = pd.DatetimeIndex(X.time + X.src.map(lambda s: STEP.get(s, pd.Timedelta("15min"))))
    short = ~X.long.to_numpy()
    sgn = np.where(short, 1.0, -1.0)                   # +1: the move against the trade is UP
    n = b5.index.searchsorted(dt - M5, side="right")   # 5m bars closed by the decision: [.., n)
    close5, high5, low5, vol5 = (b5[c].to_numpy() for c in ("close", "high", "low", "volume"))
    delta5 = (b5.buy_volume - b5.sell_volume).to_numpy()
    G, fr = signal_candles(X, F)
    ext = np.where(short, G.high.to_numpy(), G.low.to_numpy())   # the signal candle's extreme on the trade's side
    out = pd.DataFrame(index=X.index)
    q = lambda v, p: np.nanquantile(v[disc], p)

    for key, rule, lag in (("N41", "4h", pd.Timedelta("4h")), ("N42", "1D", pd.Timedelta("1D"))):
        r = last_at(rsi(b5.close.resample(rule).last().dropna()), dt, lag)   # stamped at the candle's open -> the last closed one
        rd = np.where(short, r, 100 - r)
        out[key] = rd >= q(rd, 0.7)

    out["N43"] = round_near(ext)

    day = (dt - M5)
    out["N44"] = (day.day <= 2) | (day.day >= day.days_in_month - 1)

    p_now = close5[np.maximum(n - 1, 0)]
    p4 = close5[np.maximum(n - 1 - 48, 0)]
    against = (p_now - p4) * sgn > 0
    oi_now, oi4, oi24 = last_at(oi, dt), last_at(oi, dt, pd.Timedelta("4h")), last_at(oi, dt, pd.Timedelta("24h"))
    out["N45"] = against & (oi_now < oi4)

    cv = np.concatenate([[0.0], np.cumsum(vol5)])
    v_last = cv[n] - cv[np.maximum(n - 48, 0)]
    v_prev = cv[np.maximum(n - 48, 0)] - cv[np.maximum(n - 96, 0)]
    out["N46"] = against & (v_last < v_prev)

    cd = np.concatenate([[0.0], np.cumsum(delta5)])
    k = np.array([LEN[f] for f in fr])
    d_sig = cd[n] - cd[np.maximum(n - k, 0)]
    out["N47"] = np.sign(d_sig) == -sgn

    n48 = np.zeros(len(X), dtype=bool)
    for i in range(len(X)):
        a, b = n[i] - 864, n[i] - 36
        if a < 0 or not np.isfinite(ext[i]):
            continue
        prior = high5[a:b].max() if short[i] else low5[a:b].min()
        n48[i] = abs(ext[i] - prior) / prior <= 0.003
    out["N48"] = n48

    out["N49"] = dt.hour >= 21

    out["N50"] = setup_hot(X, dt)

    ch = oi_now / oi24 - 1
    out["N51"] = ch >= q(ch, 0.7)

    D = b5.close.resample("1D").last()
    far = (D / D.rolling(200).mean() - 1).abs()
    fd = last_at(far, dt, pd.Timedelta("1D"))
    out["N52"] = fd >= q(fd, 0.7)
    return out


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
    oi = M.sum_open_interest.dropna()
    Fe = features4(X, bars, F, oi[oi > 0], disc)        # a few zero OI snapshots are feed gaps
    Fe.to_pickle(Path(__file__).resolve().parents[2] / "data" / "work" / "yeni-kurallar-4.pkl")
    lines = ["# Adım 42: araştırma kuralları N-41 … N-52, tek tek (üç sınav)", "", INTRO, "",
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
        lines += ["", f"### {k} kurulum kurulum (2020'den bugüne, iyi taraf / öbür taraf)", "", "| kurulum | var | yok |", "|---|---|---|"]
        for src in sorted(X.src.unique()):
            s = (X.src == src).to_numpy()
            lines.append(f"| {src} | {stats(X[s & c])} | {stats(X[s & ~c])} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[-1])


if __name__ == "__main__":
    main()
