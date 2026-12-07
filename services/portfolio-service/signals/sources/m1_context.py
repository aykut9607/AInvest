r"""M1: context rules (M1.md M1-27, M1-28, M1-02, M1-10 / O-7).

M1-27  a 200-day average broken DOWN on high volume cannot be passed on its FIRST retest (he said it of QQQ, 10.11.2026).
       Break = a daily close below the 200-day SMA after a close above, on volume >= 1.5 x the 20-day average. First retest = the first
       later day whose high reaches the SMA, before any daily close back above it. Outcome: that day closes below the SMA (rejected), and the
       close 10 days later vs the retest close. Mirror (break UP, first retest from above holds) shown too. On S&P (ES, 2000–2026: many
       events) and BTC (2017–2026).
M1-28  the first touch of the 200-week average is support (he said it of Intel and silver). BTC weekly 2017–2026: every week whose low
       reaches the 200-week SMA after 26+ weeks above it, and the close 4 / 12 weeks later.
M1-02  sessions: the Asia session low / high (00:00–08:00 UTC) is a liquidity target for London / New York (08:00–20:00 UTC). Share of days
       whose Asia low / high is taken in London–NY, against a control: the 16:00–24:00 UTC low / high of the previous day taken in the next
       12 h (same lengths, other hours).
M1-10  Nasdaq / S&P context: BTC support reactions (m1_levels touches, long side) on days after the S&P fell >= 1 % vs other days.

  .\venv\Scripts\python.exe -m signals.sources.m1_context     -> signals/reports/m1-baglam.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.candles import load_series
from signals.data.perp_frames import frame, load_5m

REPORT = Path(__file__).resolve().parents[1] / "reports" / "m1-baglam.md"


def daily(asset: str, tf: str = "1d") -> pd.DataFrame:
    c = load_series(asset, tf).candles
    return pd.DataFrame({"high": [x.high for x in c], "low": [x.low for x in c], "close": [x.close for x in c], "volume": [x.volume for x in c]},
                        index=pd.DatetimeIndex([x.time for x in c]).normalize())


def ma200_retests(d: pd.DataFrame) -> pd.DataFrame:
    ma = d.close.rolling(200).mean()
    vol = d.volume.rolling(20).mean()
    rows = []
    c, h, l = d.close.to_numpy(), d.high.to_numpy(), d.low.to_numpy()
    m, v, av = ma.to_numpy(), d.volume.to_numpy(), vol.to_numpy()
    for i in range(201, len(d) - 11):
        for side in (-1, 1):                      # -1: break down, 1: break up
            crossed = (c[i] - m[i]) * side > 0 and (c[i - 1] - m[i - 1]) * side <= 0
            if not crossed or not (av[i] > 0 and v[i] >= 1.5 * av[i]):
                continue
            for k in range(i + 1, min(i + 120, len(d) - 10)):
                if (c[k] - m[k]) * side <= 0 and not ((h[k] >= m[k]) if side == -1 else (l[k] <= m[k])):
                    if (c[k] - m[k]) * side < 0:
                        break                       # closed back through before any retest: no first retest
                    continue
                if (h[k] >= m[k]) if side == -1 else (l[k] <= m[k]):
                    held = (c[k] - m[k]) * side > 0
                    rows.append({"break": d.index[i], "retest": d.index[k], "side": "aşağı kırılım → direnç" if side == -1 else "yukarı kırılım → destek",
                                 "held": bool(held), "ret10": float(100 * (c[k + 10] / c[k] - 1) * side)})
                    break
    return pd.DataFrame(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    lines = ["# M1: bağlam kuralları", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    lines += ["## M1-27: hacimli kırılan 200 günlük ortalamanın ilk geri testi", "",
              "| varlık | yön | olay | ilk geri testte tuttu (kapanış doğru tarafta) | 10 gün sonra kırılım yönünde ortalama getiri |", "|---|---|---|---|---|"]
    for asset in ("ES", "BTCUSDT"):
        E = ma200_retests(daily(asset))
        for side in E.side.unique() if not E.empty else []:
            S = E[E.side == side]
            lines.append(f"| {asset} | {side} | {len(S)} | %{100 * S.held.mean():.0f} | %{S.ret10.mean():+.2f} (pozitif oran %{100 * (S.ret10 > 0).mean():.0f}) |")
        if asset == "BTCUSDT" and not E.empty:
            lines.append("")
            lines.append("BTC olayları: " + "; ".join(f"{r.retest:%d.%m.%Y} {'↓' if 'aşağı' in r.side else '↑'} {'tuttu' if r.held else 'geçildi'} "
                                                      f"{r.ret10:+.1f}%" for r in E.itertuples()))
    lines += ["", "## M1-28: 200 haftalık ortalamaya ilk temas (BTC, haftalık)", ""]
    w = daily("BTCUSDT", "1w")
    ma = w.close.rolling(200).mean()
    above = (w.low > ma).astype(int)
    rows = []
    for i in range(226, len(w)):
        if w.low.iloc[i] <= ma.iloc[i] and above.iloc[i - 26:i].all():
            r4 = 100 * (w.close.iloc[min(i + 4, len(w) - 1)] / w.close.iloc[i] - 1)
            r12 = 100 * (w.close.iloc[min(i + 12, len(w) - 1)] / w.close.iloc[i] - 1)
            rows.append(f"{w.index[i]:%d.%m.%Y}: kapanış ortalamanın {'üstünde' if w.close.iloc[i] > ma.iloc[i] else 'altında'}, 4 hafta {r4:+.1f}%, 12 hafta {r12:+.1f}%")
    lines += (["- " + r for r in rows] if rows else ["- 2017'den beri 26+ hafta üstünde kaldıktan sonra temas yok (200 haftalık ortalama 2017+2021 verisiyle)."]) + [""]
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    day = D.index.floor("1D")
    hr = D.index.hour
    res = {"Asya dibi Londra–NY'de alındı": [], "Asya tepesi Londra–NY'de alındı": [], "kontrol: önceki gün 16–24 dibi sonraki 12 saatte": [],
           "kontrol: önceki gün 16–24 tepesi sonraki 12 saatte": []}
    for d0 in pd.unique(day):
        m_day = day == d0
        asia = D[m_day & (hr < 8)]
        ldn = D[m_day & (hr >= 8) & (hr < 20)]
        prev = D[(day == d0 - pd.Timedelta("1D")) & (hr >= 16)]
        nxt = D[m_day & (hr < 12)]
        if len(asia) < 30 or len(ldn) < 45 or len(prev) < 30 or len(nxt) < 45:
            continue
        res["Asya dibi Londra–NY'de alındı"].append(ldn.low.min() < asia.low.min())
        res["Asya tepesi Londra–NY'de alındı"].append(ldn.high.max() > asia.high.max())
        res["kontrol: önceki gün 16–24 dibi sonraki 12 saatte"].append(nxt.low.min() < prev.low.min())
        res["kontrol: önceki gün 16–24 tepesi sonraki 12 saatte"].append(nxt.high.max() > prev.high.max())
    lines += ["## M1-02: seans likiditesi (BTC perp, 15m, son 3 yıl)", "", "| ölçü | gün | oran |", "|---|---|---|"]
    lines += [f"| {k} | {len(v)} | %{100 * np.mean(v):.1f} |" for k, v in res.items()] + [""]
    from signals.sources.m1_levels import outcome, period_levels, touches
    T = touches(D, period_levels(D))
    T = T[T.entry.notna() & (T.side == 1)].reset_index(drop=True)
    T["entry"] = T["entry"].astype(int)
    T["time"] = D.index[T.entry]
    T["w1"] = outcome(D, T, 1.0)
    es = daily("ES")
    es_ret = 100 * es.close.pct_change()
    prev_day = (T.time.dt.floor("1D") - pd.Timedelta("1D")).dt.tz_localize(None)
    es_idx = es_ret.copy()
    es_idx.index = es_idx.index.tz_localize(None)
    r = es_idx.reindex(prev_day, method="ffill").to_numpy()
    T["esDown"] = r <= -1.0
    S = T[T.w1.notna()]
    lines += ["## M1-10 / O-7: S&P bağlamı (BTC destek tepkileri, long; +%1, −%1'den önce)", "",
              f"- önceki gün S&P −%1 ve daha kötü: {int(S.esDown.sum())} tepki, %{100 * S[S.esDown].w1.mean():.1f}",
              f"- diğer günler: {int((~S.esDown).sum())} tepki, %{100 * S[~S.esDown].w1.mean():.1f}", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[3:]))


if __name__ == "__main__":
    main()
