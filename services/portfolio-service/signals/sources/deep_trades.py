r"""Deep look at the algorithm's trades (Aykut, 5 Dec 2026: "kârı düşürmeden %65"; "ihtiyacın olan veri ne, neden").

Why this data: exit changes trade profit for win rate (steps 3 and 6 showed a monotone frontier), so a higher win rate at the same profit
can only come from WHICH trades are taken. Two kinds of data are built for every trade of the algorithm (v1 and H with the far plan,
the profit-first plan; M2 golden plan B; M1 Monday V2; HL):
1. The path after the entry, in R (v1 / H): the most it went our way before the stop (MFE), whether it touched 1R, came back to entry
   and still reached 3R. -> why exit tweaks cost profit, measured.
2. Context known at the entry (only closed candles before it): stop size, volatility regime (1h ATR as a percentile of the last 90 days),
   daily and 4h trend, last 24 h return, 1h / 4h RSI, hour, weekday, funding, 4 h OI change, distance to the week's / day's open, the
   previous trade of the same setup (won / lost, finished before this entry). -> which conditions hold the losers.
Test design against luck: a feature split counts only if it works in BOTH the first two years (discovery) and the last year (control),
in win rate AND R; the same search on randomly shuffled outcomes (100 times) says how many such splits luck alone produces.

  .\venv\Scripts\python.exe -m signals.sources.deep_trades     -> signals/reports/derin-islemler.md (+ derin-islemler.pkl)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame
from signals.divergence import step11_third as s11
from signals.divergence.plan_per_setup import W
from signals.divergence.step10_cvd import current
from signals.live import v1
from signals.sources.combine4 import algorithm_trades
from signals.sources.plans import FAR, FAR_STOPS, trades as plan_trades
from signals.sources.prova_final import rehearse

OUT = Path(__file__).resolve().parents[1] / "reports" / "derin-islemler.md"


def rsi(close: pd.Series, n: int = 14) -> pd.Series:
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def paths(D: pd.DataFrame, js: list[int], room: float) -> pd.DataFrame:
    """For each v1 / H signal taken by the far plan: MFE before the stop, touched 1R, came back to entry after 1R, later reached 3R."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    rows = []
    for j in js:
        if j + W + 1 >= len(D):
            continue
        px = c[j]
        risk = h[j] * (1 + room / 100) - px
        if risk <= 0 or 100 * risk / px > 5:
            continue
        fav, adv = (px - l[j + 1:j + 1 + W]) / risk, (h[j + 1:j + 1 + W] - px) / risk
        stop_k = int(np.argmax(adv >= 1)) if (adv >= 1).any() else W
        mfe = float(fav[:stop_k].max()) if stop_k > 0 else 0.0
        t1 = int(np.argmax(fav >= 1)) if (fav >= 1).any() else W
        back = t1 < W and (adv[t1:] >= 0).any()
        kb = t1 + int(np.argmax(adv[t1:] >= 0)) if back else W
        later3 = back and (fav[kb:] >= 3).any() and (not (adv[kb:] >= 1).any() or np.argmax(fav[kb:] >= 3) < np.argmax(adv[kb:] >= 1))
        rows.append({"time": D.index[j], "mfe": mfe, "t1R": t1 < stop_k, "back_after_1R": bool(back and t1 < stop_k), "then_3R": bool(later3)})
    return pd.DataFrame(rows)


def context(X: pd.DataFrame, bars5: pd.DataFrame) -> pd.DataFrame:
    H1, H4, D1 = frame(bars5, "1h"), frame(bars5, "4h"), frame(bars5, "1d")
    out = pd.DataFrame(index=X.index)

    def last_closed(F: pd.DataFrame, s: pd.Series, t: pd.Series) -> np.ndarray:
        step = F.index[1] - F.index[0]
        pos = F.index.searchsorted(t - step, side="right") - 1          # the last candle CLOSED by t
        return np.where(pos >= 0, s.to_numpy()[np.maximum(pos, 0)], np.nan)

    t = X.time
    tr = pd.concat([H1.high - H1.low, (H1.high - H1.close.shift()).abs(), (H1.low - H1.close.shift()).abs()], axis=1).max(axis=1)
    atr = (tr.ewm(alpha=1 / 14, adjust=False).mean() / H1.close)
    atr_pct = atr.rolling(24 * 90, min_periods=24 * 30).rank(pct=True)
    out["vol_pct"] = last_closed(H1, atr_pct, t)
    out["trend_1d"] = last_closed(D1, D1.close / D1.close.ewm(span=50, adjust=False).mean() - 1, t)
    e20, e50 = H4.close.ewm(span=20, adjust=False).mean(), H4.close.ewm(span=50, adjust=False).mean()
    out["trend_4h"] = last_closed(H4, e20 / e50 - 1, t)
    out["ret_24h"] = last_closed(H1, H1.close / H1.close.shift(24) - 1, t)
    out["rsi_1h"] = last_closed(H1, rsi(H1.close), t)
    out["rsi_4h"] = last_closed(H4, rsi(H4.close), t)
    out["hour"] = t.dt.hour
    out["weekday"] = t.dt.day_of_week
    fund = v1.funding_series()
    pos = fund.index.searchsorted(t, side="right") - 1              # the last funding settled by the entry
    out["funding"] = np.where(pos >= 0, fund.to_numpy()[np.maximum(pos, 0)], np.nan)
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([x for x, _ in rows]))
    oi_now = oi.reindex(t, method="ffill").to_numpy()
    oi_b = oi.reindex(t - pd.Timedelta("4h"), method="ffill").to_numpy()
    out["oi_4h"] = oi_now / oi_b - 1
    wk = t.dt.floor("1D") - pd.to_timedelta(t.dt.day_of_week, unit="D")
    c5 = bars5.close
    o5 = bars5.open
    px = c5.reindex(t, method="ffill").to_numpy()
    out["to_week_open"] = px / o5.reindex(wk, method="bfill").to_numpy() - 1
    out["to_day_open"] = px / o5.reindex(t.dt.floor("1D"), method="bfill").to_numpy() - 1
    # --- positioning and order-flow data not used before (second round) ---
    from signals.divergence.turns import load as load_frame
    from signals.sources.m45_all import metrics
    from signals.sources.m4_visuals import spot_frame
    from signals.sources.npoc_test import first_touch, profile_poc
    M = metrics()
    pos = M.index.searchsorted(t, side="right") - 1
    ok = pos >= 0
    out["ls_top"] = np.where(ok, M.sum_toptrader_long_short_ratio.to_numpy()[np.maximum(pos, 0)], np.nan)     # big accounts' long / short
    out["ls_acc"] = np.where(ok, M.count_long_short_ratio.to_numpy()[np.maximum(pos, 0)], np.nan)             # all accounts' long / short
    S15 = spot_frame("15m")
    P15 = frame(bars5, "15m")
    sp, pp = last_closed(S15, S15.close, t), last_closed(P15, P15.close, t)
    out["basis"] = pp / sp - 1
    by, bn = load_frame("BTC", "1h"), load_frame("BTCBN", "1h")
    d_by = last_closed(by, by.delta.rolling(4).sum(), t)
    d_bn = last_closed(bn, bn.delta.rolling(4).sum(), t)
    out["cvd_agree"] = (np.sign(d_by) == np.sign(d_bn)).astype(float)
    out["bybit_delta"] = d_by / last_closed(by, by.volume.rolling(4).sum(), t)
    # nearest daily POC still naked at the entry (formed by a closed day, not traded through since)
    lo, hi, vol = P15.low.to_numpy(), P15.high.to_numpy(), P15.volume.to_numpy()
    days = P15.index.floor("1D")
    pocs = []
    for d0, idx in pd.Series(np.arange(len(P15)), index=days).groupby(level=0):
        ii = idx.to_numpy()
        if len(ii) < 90:
            continue
        s_, e_ = ii[0], ii[-1] + 1
        x = profile_poc(lo[s_:e_], hi[s_:e_], vol[s_:e_])
        k = first_touch(lo, hi, x, e_) if e_ < len(lo) else -1
        pocs.append((P15.index[e_ - 1] + pd.Timedelta("15min"), P15.index[k] if k >= 0 else pd.Timestamp.max.tz_localize("UTC"), x))
    pk = pd.DataFrame(pocs, columns=["known", "touched", "poc"])
    dist = []
    for ti, p in zip(t, px):
        live = pk[(pk.known <= ti) & (pk.touched > ti)]
        dist.append(float((live.poc / p - 1).abs().min()) if len(live) else np.nan)
    out["npoc_dist"] = dist
    return out


def scan(T: pd.DataFrame, feats: list[str], split: pd.Timestamp, last: pd.Timestamp, rng=None) -> list[dict]:
    """Every feature, cut at its terciles (computed on the discovery years only): drop one tercile. Kept if win rate and R per trade
    both rise in the discovery years AND in the last year."""
    y = T.copy()
    if rng is not None:
        y["r"] = rng.permutation(y.r.to_numpy())
    disc, ctrl = y[y.time < split], y[y.time >= last]
    found = []
    for f in feats:
        q = disc[f].quantile([1 / 3, 2 / 3]).to_numpy()
        for name, m in (("alt üçte bir", lambda d: d[f] <= q[0]), ("orta", lambda d: (d[f] > q[0]) & (d[f] <= q[1])), ("üst üçte bir", lambda d: d[f] > q[1])):
            ok = True
            res = []
            for part in (disc, ctrl):
                kept = part[~m(part).fillna(False)]
                if len(kept) < 10:
                    ok = False
                    break
                dw = (kept.r > 0).mean() - (part.r > 0).mean()
                dr = kept.r.mean() - part.r.mean()
                res.append((dw, dr, len(kept), len(part)))
                ok &= dw > 0 and dr > 0
            if ok:
                found.append({"feat": f, "drop": name, "cut": q.tolist(), "res": res})
    return found


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    F = v1.frames_of(bars5)
    js_v1, js_h = current(F, bars5, v1.funding_series())
    far = pd.concat([plan_trades(F["15m"], js_v1, s11.V1_ROOM, FAR, FAR_STOPS).assign(src="v1"),
                     plan_trades(F["1h"], js_h, v1.H_ROOM, FAR, FAR_STOPS).assign(src="H")]).assign(long=False, size=1.0)
    T = pd.concat([X[~X.src.isin(["v1", "H"])], far]).sort_values("time").reset_index(drop=True)
    end = T.time.max()
    last = end - pd.Timedelta(days=365)
    T = T.join(context(T, bars5))
    T["win"] = T.r > 0
    T.to_pickle(OUT.with_suffix(".pkl"))
    P = pd.concat([paths(F["15m"], js_v1, s11.V1_ROOM).assign(src="v1"), paths(F["1h"], js_h, v1.H_ROOM).assign(src="H")])
    P = P.merge(far[["time", "src", "r"]], on=["time", "src"])

    r3 = rehearse(T[T.time >= end - pd.Timedelta(days=3 * 365)].reset_index(drop=True))
    r1 = rehearse(T[T.time >= last].reset_index(drop=True))
    lines = ["# Derin inceleme: algoritmanın işlemleri, yolları ve girişteki bağlam", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), " ".join(__doc__.strip().split("\n\n")[2].split()), "",
             f"Temel (kâr öncelikli: v1 / H uzak plan, M2 golden B, M1 V2, HL): son 3 yıl {r3['n']} · %{r3['win']:.1f} · {r3['R']:+.1f}R · "
             f"{r3['eq']:,.0f} $ · düşüş %{r3['dd']:.1f}; son yıl {r1['n']} · %{r1['win']:.1f} · {r1['R']:+.1f}R · {r1['eq']:,.0f} $.", "",
             "## 1. Yol: çıkış ayarı neden kâr götürüyor (v1 + H, uzak plan, son 3 yıl)", ""]
    lo = P[P.r <= 0]
    lines += [f"- İşlem {len(P)}; kaybeden {len(lo)}.",
              f"- Kaybedenlerin stoptan önce lehine gittiği en çok mesafe (MFE): medyan {lo.mfe.median():.2f}R; ≥ 0,5R %{100 * (lo.mfe >= 0.5).mean():.0f}, "
              f"≥ 0,75R %{100 * (lo.mfe >= 0.75).mean():.0f}, ≥ 1R %{100 * (lo.mfe >= 1).mean():.0f}.",
              f"- 1R'ye dokunanlar {int(P.t1R.sum())}; bunların %{100 * P[P.t1R].back_after_1R.mean():.0f}'i sonra girişe döndü; girişe dönenlerin "
              f"%{100 * P[P.back_after_1R].then_3R.mean():.0f}'i yine de 3R'ye gitti (erken kâr + stop girişe bunları keser).",
              f"- Kazananların R'si: medyan {P[P.r > 0].r.median():+.2f}R, ortalama {P[P.r > 0].r.mean():+.2f}R; en iyi %20'si toplam kârın "
              f"%{100 * P[P.r > 0].r.nlargest(max(1, int(0.2 * (P.r > 0).sum()))).sum() / P[P.r > 0].r.sum():.0f}'ini getiriyor.", ""]
    feats = ["vol_pct", "trend_1d", "trend_4h", "ret_24h", "rsi_1h", "rsi_4h", "hour", "weekday", "funding", "oi_4h", "to_week_open",
             "to_day_open", "ls_top", "ls_acc", "basis", "cvd_agree", "bybit_delta", "npoc_dist"]
    T["stop_pct"] = np.nan
    split = T.time.min() + pd.Timedelta(days=730)
    lines += ["## 2. Girişteki bağlam: kaybedenler nerede toplanıyor?", "",
              "Her özellik keşif yıllarının (ilk 2 yıl) üçte birlik dilimlerine bölündü; bir dilimi atmak keşifte VE son yılda hem kazanma oranını hem "
              "işlem başı R'yi artırıyorsa listede. Bütün işlemler ve kurulum kurulum.", ""]
    rng = np.random.default_rng(0)
    for label, S in (("bütün işlemler", T), ("v1", T[T.src == "v1"]), ("H", T[T.src == "H"]), ("M2 golden", T[T.src == "M2 golden"]),
                     ("M1 Pazartesi", T[T.src == "M1 Pazartesi"])):
        real = scan(S, feats, split, last)
        luck = [len(scan(S, feats, split, last, rng)) for _ in range(100)]
        lines += [f"### {label} ({len(S)} işlem)", "", f"Bulunan: {len(real)}; karıştırılmış sonuçlarla ortalama {np.mean(luck):.1f} "
                  f"(%95'i ≤ {np.percentile(luck, 95):.0f}). " + ("**Şanstan fazla değil.**" if len(real) <= np.percentile(luck, 95) else "**Şanstan fazla.**"), ""]
        if real:
            lines += ["| özellik | atılan dilim | keşif: kazanma farkı · R farkı · kalan / hepsi | son yıl |", "|---|---|---|---|"]
            for r in real:
                (a, b, n1, m1), (c_, d, n2, m2) = r["res"]
                lines.append(f"| {r['feat']} | {r['drop']} | {100 * a:+.1f} puan · {b:+.2f}R · {n1}/{m1} | {100 * c_:+.1f} puan · {d:+.2f}R · {n2}/{m2} |")
            lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[5:]))


if __name__ == "__main__":
    main()
