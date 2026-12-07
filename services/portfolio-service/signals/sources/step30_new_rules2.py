r"""Step 30 (Aykut, 6 Dec 2026: "N-05 aday olarak kalsın, başka kurallara bak"). The second round of research rules, N-15 ... N-28
(`signals/rules/RESEARCH_RULES.md`), one by one, on the algorithm's trades, with step 28's method: thresholds and the GOOD side from the
discovery years only (the first 2 of the last 3), checked in the last year. Screen: discovery z >= 1.5 and the last year at least 5 points
better on the same side. Win rate on decisive trades (|r| > 0.1R). Every condition is known at the decision (the signal candle's close).

  .\venv\Scripts\python.exe -m signals.sources.step30_new_rules2     -> signals/reports/adim30-yeni-kurallar-2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.sources.audit_algo import _inputs
from signals.sources.combine4 import algorithm_trades
from signals.sources.m45_all import metrics
from signals.sources.m4_visuals import spot_frame
from signals.sources.scenario_test2 import stats
from signals.sources.step28_new_rules import M5, STEP, last_at, win, z

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim30-yeni-kurallar-2.md"
NAMES = {"N15": "Spot onayı yok", "N16": "Küçük hesaplar kalabalık, büyükler değil", "N17": "İki borsanın akışı işlemin yönünde",
         "N18": "7 günün ucu", "N19": "Haftalık açılışa doğru", "N20": "Sıkışma sonrası", "N21": "Uzun seri",
         "N22": "Büyük ortalama işlem", "N23": "OI 30 günün tepesinde", "N24": "Funding yükseliyor (hareket yönünde)",
         "N25": "Ret fitili", "N26": "Önceki işlem kayıp", "N27": "Asya seansı", "N28": "Günlük trende karşı"}


def _disc_q(s: pd.Series, X: pd.DataFrame, disc: np.ndarray, q: float) -> float:
    lo, hi = X.time[disc].min(), X.time[disc].max()
    return float(s[(s.index >= lo) & (s.index <= hi)].quantile(q))


def features2(X: pd.DataFrame, b5: pd.DataFrame, F: dict, funding: pd.Series, oi: pd.Series, ls: pd.Series, disc: np.ndarray) -> pd.DataFrame:
    dt = pd.DatetimeIndex(X.time + X.src.map(lambda s: STEP.get(s, pd.Timedelta("15min"))))
    short = ~X.long.to_numpy()
    sgn = np.where(short, 1.0, -1.0)                   # +1: the move against the trade is UP
    fr = X.src.map(lambda s: "1h" if s in STEP else "15m").to_numpy()
    n = b5.index.searchsorted(dt - M5, side="right")   # 5m bars closed by the decision: [.., n)
    cd = np.concatenate([[0.0], np.cumsum((b5.buy_volume - b5.sell_volume).to_numpy())])
    close5 = b5.close.to_numpy()
    out = pd.DataFrame(index=X.index)

    # N15 perp-led move: over 4h the perp's taker delta is with the move (against the trade) but spot's is not
    sp = spot_frame("15m")
    sd = np.concatenate([[0.0], np.cumsum((2 * sp.buy_volume - sp.volume).to_numpy())])
    k = sp.index.searchsorted(dt - pd.Timedelta("15min"), side="right")
    spot_d = sd[k] - sd[np.maximum(k - 16, 0)]
    perp_d = cd[n] - cd[np.maximum(n - 48, 0)]
    out["N15"] = (np.sign(perp_d) == sgn) & (np.sign(spot_d) != sgn)

    # N16 retail crowded with the move (all-account ratio, discovery top / bottom 30 %) while top traders are not (below / above median)
    g = metrics().count_long_short_ratio
    gl, tl = last_at(g, dt, M5), last_at(ls, dt, M5)
    out["N16"] = (short & (gl >= _disc_q(g, X, disc, 0.7)) & (tl < _disc_q(ls, X, disc, 0.5))) | \
                 (~short & (gl <= _disc_q(g, X, disc, 0.3)) & (tl > _disc_q(ls, X, disc, 0.5)))

    # N17 both exchanges' last-hour taker delta in the trade's direction (Binance perp and Bybit inverse)
    by = load_5m("BTC")
    bd = np.concatenate([[0.0], np.cumsum((by.buy_volume - by.sell_volume).to_numpy())])
    nb = by.index.searchsorted(dt - M5, side="right")
    d_bn, d_by = cd[n] - cd[np.maximum(n - 12, 0)], bd[nb] - bd[np.maximum(nb - 12, 0)]
    out["N17"] = (np.sign(d_bn) == -sgn) & (np.sign(d_by) == -sgn)

    # N18 the signal candle's extreme is the last 7 days' extreme (high for a short, low for a long)
    hi7 = pd.Series(b5.high.to_numpy(), b5.index).rolling("7D").max()
    lo7 = pd.Series(b5.low.to_numpy(), b5.index).rolling("7D").min()
    h7, l7 = last_at(hi7, dt - M5), last_at(lo7, dt - M5)
    ext_h, ext_l = np.full(len(X), np.nan), np.full(len(X), np.nan)
    for f in ("15m", "1h"):
        m = fr == f
        ext_h[m] = F[f].high.reindex(X.time[m]).to_numpy()
        ext_l[m] = F[f].low.reindex(X.time[m]).to_numpy()
    out["N18"] = (short & (ext_h >= h7)) | (~short & (ext_l <= l7))

    # N19 the trade points toward this week's open (short above it, long below it)
    W = b5.open.resample("W-MON", label="left", closed="left").first()
    wopen = W.reindex(dt.floor("1D") - pd.to_timedelta(dt.day_of_week, unit="D")).to_numpy()
    p_now = close5[np.maximum(n - 1, 0)]
    out["N19"] = (short & (p_now > wopen)) | (~short & (p_now < wopen))

    # N20 squeeze before: the last 24h range over the median 24h range of the previous 30 days, discovery bottom 30 %
    D = b5.resample("1D").agg({"high": "max", "low": "min", "close": "last"})
    r24 = (pd.Series(b5.high.to_numpy(), b5.index).rolling("24h").max() - pd.Series(b5.low.to_numpy(), b5.index).rolling("24h").min())
    drange = ((D.high - D.low) / D.close).rolling(30).median().shift()
    ratio = last_at(r24, dt - M5) / p_now / drange.reindex(dt.floor("1D")).to_numpy()
    out["N20"] = ratio <= np.nanquantile(ratio[disc], 0.3)

    # N21 run: >= 4 consecutive closed 1h candles in the move's direction before the decision
    H1 = F["1h"]
    up = np.sign((H1.close - H1.open).to_numpy())
    pos = H1.index.searchsorted(dt - pd.Timedelta("1h"), side="right")   # 1h candles closed: [.., pos)
    run = np.array([np.all(up[max(p - 4, 0):p] == s) and p >= 4 for p, s in zip(pos, sgn)])
    out["N21"] = run

    # N22 large average trade: the signal candle's quote volume per trade, discovery top 30 %
    ct = np.concatenate([[0.0], np.cumsum(b5.trades.to_numpy())])
    cq = np.concatenate([[0.0], np.cumsum(b5.quote_volume.to_numpy())])
    w = np.where(fr == "1h", 12, 3)
    a = np.maximum(n - w, 0)
    avg = (cq[n] - cq[a]) / np.maximum(ct[n] - ct[a], 1)
    out["N22"] = avg >= np.nanquantile(avg[disc], 0.7)

    # N23 open interest within 2 % of its 30-day high
    oimax = oi.rolling("30D").max()
    out["N23"] = last_at(oi, dt, M5) >= 0.98 * last_at(oimax, dt, M5)

    # N24 the last three funding prints rise in the move's direction (short: rising, long: falling)
    fpos = funding.index.searchsorted(dt, side="right")
    fv = funding.to_numpy()
    rising = np.array([p >= 3 and fv[p - 1] > fv[p - 2] > fv[p - 3] for p in fpos])
    falling = np.array([p >= 3 and fv[p - 1] < fv[p - 2] < fv[p - 3] for p in fpos])
    out["N24"] = (short & rising) | (~short & falling)

    # N25 rejection wick on the trade's side >= half of the signal candle's range
    wick = np.full(len(X), np.nan)
    for f in ("15m", "1h"):
        m = fr == f
        G = F[f].reindex(X.time[m])
        rng = (G.high - G.low).replace(0, np.nan)
        upper = (G.high - G[["open", "close"]].max(axis=1)) / rng
        lower = (G[["open", "close"]].min(axis=1) - G.low) / rng
        wick[m] = np.where(short[m], upper.to_numpy(), lower.to_numpy())
    out["N25"] = wick >= 0.5

    # N26 the algorithm's previous trade (any setup) closed before this decision with a loss (research trades only)
    if "exitTime" not in X:
        out["N26"] = False
        out["N27"] = dt.hour < 8
        return _n28(out, D, dt, short)
    ex = pd.DatetimeIndex(X.exitTime)
    order = np.argsort(ex.asi8)
    ex_sorted, r_sorted = ex.asi8[order], X.r.to_numpy()[order]
    j = np.searchsorted(ex_sorted, dt.asi8, side="right") - 1
    out["N26"] = (j >= 0) & (r_sorted[np.maximum(j, 0)] < -0.1)

    # N27 Asian session: decision 00:00-07:59 UTC
    out["N27"] = dt.hour < 8

    return _n28(out, D, dt, short)


def _n28(out: pd.DataFrame, D: pd.DataFrame, dt: pd.DatetimeIndex, short: np.ndarray) -> pd.DataFrame:
    # N28 against the daily trend: the last closed day's close above its 50-day EMA (short) / below (long)
    ema = D.close.ewm(span=50, adjust=False).mean()
    above = (D.close > ema).shift().reindex(dt.floor("1D")).to_numpy().astype(float)
    out["N28"] = (short & (above == 1)) | (~short & (above == 0))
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
    Fe = features2(X, bars5, F, funding, oi, ls, disc)
    last = ~disc
    lines = ["# Adım 30: araştırma kuralları N-15 … N-28, tek tek", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Algoritma: son 3 yıl {stats(X)}; keşif {stats(X[disc])}; son yıl {stats(X[last])}.", "",
             "| kural | koşul olan işlem (3 yıl) | keşif: var / yok · z | iyi taraf (keşiften) | son yıl: var / yok | son yılda tutuyor mu | eleme |",
             "|---|---|---|---|---|---|---|"]
    passed = []
    for k, name in NAMES.items():
        c = Fe[k].fillna(False).to_numpy().astype(bool)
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
