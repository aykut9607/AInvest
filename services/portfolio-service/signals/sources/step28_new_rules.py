r"""Step 28 (Aykut, 6 Dec 2026): the research rules N-01 ... N-14 (`signals/rules/RESEARCH_RULES.md`), one by one, on the algorithm's trades.

Each rule is a condition known at the trade's decision (the close of its signal candle: 15m for v1 / M1 / M2, 1h for H / HL). Thresholds
from the discovery years only (the first 2 of the last 3); the GOOD side (condition present or absent) also chosen in discovery, then
checked in the last year, which is not used for anything else. Screen: discovery z >= 1.5 and the last year at least 5 points better on
the same side. Win rate on decisive trades (|r| > 0.1R).

  .\venv\Scripts\python.exe -m signals.sources.step28_new_rules     -> signals/reports/adim28-yeni-kurallar.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.sources.audit_algo import _inputs
from signals.sources.combine4 import algorithm_trades
from signals.sources.m45_all import _z_two
from signals.sources.m4_visuals import spot_frame
from signals.sources.scenario_test2 import stats

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim28-yeni-kurallar.md"
SAVE = Path(__file__).resolve().parents[2] / "data" / "work" / "yeni-kurallar.pkl"
STEP = {"H": pd.Timedelta("1h"), "HL": pd.Timedelta("1h")}
M5 = pd.Timedelta("5min")
NAMES = {"N01": "Akış tükenmesi", "N02": "Emilim", "N03": "Çeyrek saat açılış akışı", "N04": "Funding kalabalığı",
         "N05": "Sıkışan pozisyon", "N06": "Tasfiye izi", "N07": "Oynaklık rejimi (yüksek)", "N08": "Gerilme",
         "N09": "ABD açılışı", "N10": "Hafta sonu", "N11": "Perp primi", "N12": "Büyük oyuncu kalabalığı",
         "N13": "Önceki gün seviyesi", "N14": "Funding saati"}


def win(T: pd.DataFrame) -> float:
    d = T[T.r.abs() > 0.1]
    return 100 * (d.r > 0).mean() if len(d) else float("nan")


def z(A: pd.DataFrame, B: pd.DataFrame) -> float:
    a, b = A[A.r.abs() > 0.1], B[B.r.abs() > 0.1]
    return _z_two((a.r > 0).astype(float), (b.r > 0).astype(float))


def last_at(s: pd.Series, t: pd.DatetimeIndex, lag: pd.Timedelta = pd.Timedelta(0)) -> np.ndarray:
    """The last value of s stamped at or before t - lag (NaN if none)."""
    pos = s.index.searchsorted(t - lag, side="right") - 1
    return np.where(pos >= 0, s.to_numpy()[np.maximum(pos, 0)], np.nan)


def features(X: pd.DataFrame, b5: pd.DataFrame, F: dict, funding: pd.Series, oi: pd.Series, ls: pd.Series, disc: np.ndarray) -> pd.DataFrame:
    dt = X.time + X.src.map(lambda s: STEP.get(s, pd.Timedelta("15min")))
    dt = pd.DatetimeIndex(dt)
    short = ~X.long.to_numpy()
    sgn = np.where(short, 1.0, -1.0)                   # +1: the move against the trade is UP
    n = b5.index.searchsorted(dt - M5, side="right")   # 5m bars closed by the decision: [.., n)
    cb, cs, cv = (np.concatenate([[0.0], np.cumsum(b5[c].to_numpy())]) for c in ("buy_volume", "sell_volume", "volume"))
    cq = np.concatenate([[0.0], np.cumsum(b5.quote_volume.to_numpy())])
    close5 = b5.close.to_numpy()

    def window(k: int):
        a = np.maximum(n - k, 0)
        return cb[n] - cb[a], cs[n] - cs[a], cv[n] - cv[a]
    out = pd.DataFrame(index=X.index)

    # N01 flow exhaustion: last hour's imbalance against the trade, strong
    b, s, v = window(12)
    imb = (b - s) / v
    out["imb1h"] = imb
    q = np.nanquantile(np.abs(imb[disc]), 0.7)
    out["N01"] = (np.sign(imb) == sgn) & (np.abs(imb) >= q)

    # N02 absorption: the signal candle's volume >= 2x the last 24h mean, its range below the last 24h median
    fr = X.src.map(lambda s: "1h" if s in STEP else "15m").to_numpy()
    n02 = np.zeros(len(X), dtype=bool)
    for f, k in (("15m", 96), ("1h", 24)):
        G = F[f]
        rng = (G.high - G.low).to_numpy()
        vol = G.volume.to_numpy()
        m = fr == f
        pos = G.index.searchsorted(X.time[m])
        for j, p in zip(np.flatnonzero(m), pos):
            if p < k or p >= len(G) or G.index[p] != X.time.iloc[j]:
                continue
            n02[j] = vol[p] >= 2 * vol[p - k:p].mean() and rng[p] < np.median(rng[p - k:p])
    out["N02"] = n02

    # N03 quarter-hour openings over the last 4h, volume-weighted imbalance in the trade's direction
    qmask = np.isin(b5.index.minute, [0, 15, 30, 45]).astype(float)
    qb = np.concatenate([[0.0], np.cumsum((b5.buy_volume - b5.sell_volume).to_numpy() * qmask)])
    qv = np.concatenate([[0.0], np.cumsum(b5.volume.to_numpy() * qmask)])
    a = np.maximum(n - 48, 0)
    qimb = (qb[n] - qb[a]) / (qv[n] - qv[a])
    out["N03"] = np.sign(qimb) == -sgn

    # N04 funding crowd against the trade
    fd = funding[(funding.index >= X.time[disc].min()) & (funding.index <= X.time[disc].max())]
    f = last_at(funding, dt)
    out["N04"] = (short & (f >= fd.quantile(0.9))) | (~short & (f <= fd.quantile(0.1)))

    # N05 trapped positions: price moved against the trade over 4h with a strong OI build-up
    p_now, p_4h = close5[np.maximum(n - 1, 0)], close5[np.maximum(n - 49, 0)]
    o_now, o_4h = last_at(oi, dt, M5), last_at(oi, dt - pd.Timedelta("4h"), M5)
    doi = o_now / o_4h - 1
    out["N05"] = (np.sign(p_now - p_4h) == sgn) & (doi >= np.nanquantile(doi[disc], 0.7))

    # N06 liquidation trace: the largest 10 % 1h OI drops (threshold from the discovery series)
    oid = oi[(oi.index >= X.time[disc].min()) & (oi.index <= X.time[disc].max())]
    q06 = (oid / oid.shift(12) - 1).quantile(0.1)
    out["N06"] = (last_at(oi, dt, M5) / last_at(oi, dt - pd.Timedelta("1h"), M5) - 1) <= q06

    # N07 high-volatility regime: std of 15m log returns over the last 24h in the discovery top 10 %
    G = F["15m"]
    lr = np.log(G.close).diff()
    rv = lr.rolling(96).std()
    rv_d = rv[(rv.index >= X.time[disc].min()) & (rv.index <= X.time[disc].max())]
    out["N07"] = last_at(rv, dt - pd.Timedelta("15min")) >= rv_d.quantile(0.9)       # rv stamped at the candle's open

    # N08 stretch from the 24h VWAP in 1h ATR units, in the move's direction
    a = np.maximum(n - 288, 0)
    vwap = (cq[n] - cq[a]) / (cv[n] - cv[a])
    H1 = F["1h"]
    tr = pd.concat([H1.high - H1.low, (H1.high - H1.close.shift()).abs(), (H1.low - H1.close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean()
    st = (p_now - vwap) / last_at(atr, dt - pd.Timedelta("1h")) * sgn
    out["N08"] = st >= np.nanquantile(st[disc], 0.7)

    # N09 / N10 / N14 clock
    out["N09"] = np.isin(dt.hour, [13, 14, 15])
    out["N10"] = np.isin(dt.dayofweek, [5, 6])
    mins = dt.hour * 60 + dt.minute
    d14 = np.min([np.abs(((mins - h * 60) + 720) % 1440 - 720) for h in (0, 8, 16)], axis=0)
    out["N14"] = d14 <= 60

    # N11 perp premium over spot (last closed 15m candle)
    sp = spot_frame("15m").close
    pp = F["15m"].close
    prem = (pp / sp.reindex(pp.index) - 1).dropna()
    pd_ = prem[(prem.index >= X.time[disc].min()) & (prem.index <= X.time[disc].max())]
    pr = last_at(prem, dt - pd.Timedelta("15min"))
    out["N11"] = (short & (pr >= pd_.quantile(0.9))) | (~short & (pr <= pd_.quantile(0.1)))

    # N12 top-trader long/short crowd against the trade
    lsd = ls[(ls.index >= X.time[disc].min()) & (ls.index <= X.time[disc].max())]
    l = last_at(ls, dt, M5)
    out["N12"] = (short & (l >= lsd.quantile(0.9))) | (~short & (l <= lsd.quantile(0.1)))

    # N13 the signal candle's extreme at / beyond the previous UTC day's high (short) or low (long), 0.3 %
    D1 = b5.resample("1D").agg({"high": "max", "low": "min"})
    prev_h = D1.high.shift().reindex(X.time.dt.floor("1D")).to_numpy()
    prev_l = D1.low.shift().reindex(X.time.dt.floor("1D")).to_numpy()
    ext_h, ext_l = np.full(len(X), np.nan), np.full(len(X), np.nan)
    for f in ("15m", "1h"):
        m = fr == f
        G = F[f]
        ext_h[m] = G.high.reindex(X.time[m]).to_numpy()
        ext_l[m] = G.low.reindex(X.time[m]).to_numpy()
    out["N13"] = (short & (ext_h >= prev_h * 0.997)) | (~short & (ext_l <= prev_l * 1.003))
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, _ = algorithm_trades()
    end = X.time.max()
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    X = X[X.time >= s3].reset_index(drop=True)
    disc = (X.time < s1).to_numpy()
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    Fe = features(X, bars5, F, funding, oi, ls, disc)
    SAVE.parent.mkdir(parents=True, exist_ok=True)
    pd.concat([X, Fe], axis=1).to_pickle(SAVE)
    last = ~disc
    lines = ["# Adım 28: araştırma kuralları N-01 … N-14, tek tek", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Algoritma: son 3 yıl {stats(X)}; keşif {stats(X[disc])}; son yıl {stats(X[last])}.", "",
             "| kural | koşul olan işlem (3 yıl) | keşif: var / yok · z | iyi taraf (keşiften) | son yıl: var / yok | son yılda tutuyor mu | eleme |",
             "|---|---|---|---|---|---|---|"]
    passed = []
    for k, name in NAMES.items():
        c = Fe[k].to_numpy().astype(bool)
        dv, dn = X[disc & c], X[disc & ~c]
        lv, ln = X[last & c], X[last & ~c]
        zd = z(dv, dn)
        good = "var" if win(dv) > win(dn) else "yok"
        diff_last = (win(lv) - win(ln)) * (1 if good == "var" else -1)
        ok = abs(zd) >= 1.5 and diff_last >= 5
        if ok:
            passed.append(k)
        lines.append(f"| {k} {name} | {stats(X[c])} | %{win(dv):.1f} / %{win(dn):.1f} · z {zd:+.1f} | {good} | %{win(lv):.1f} / %{win(ln):.1f} "
                     f"(n {len(lv)} / {len(ln)}) | {diff_last:+.1f} puan | {'**geçti**' if ok else 'geçmedi'} |")
        print(lines[-1], flush=True)
    lines += ["", f"Elemeden geçen: {', '.join(passed) if passed else 'yok'}."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
