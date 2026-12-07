r"""Step 36 (Aykut, 6 Dec 2026: "açılan poz büyüklüğüne göre tepki ve başarı oranı; scalp / standart / whale trap; bölgeyi iyi
kategorileştir"). The trap study of signals/rules/TRAPS.md: estimated shorts / longs opened by price zone (2.5 %, two grids), the moments
a 15m close leaves a zone so its openers are trapped, their size as a share of the total OI, and what price did next.

Main measure on Binance (OI + its own aggressor flow), 2020-09 .. 2026-11: the old years (never used to choose anything here), the
discovery years (the first 2 of the research 3) and the last year. Size categories from the discovery years only. Then Binance + Bybit OI
on the research years, and the sensitivity to the zone width (2 %, 3 %) and the stock's lifetime (7, 30 days).

  .\venv\Scripts\python.exe -m signals.sources.step36_traps     -> signals/reports/adim36-trap.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data import bybit_oi
from signals.live import algo
from signals.sources.step33_old_data import OOS, all_bars
from signals.sources.traps import build_flows, first_hits, trap_events

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim36-trap.md"
SAVE = Path(__file__).resolve().parents[2] / "data" / "work" / "trap-olaylari.pkl"
CATS = (("küçük (< %50)", 0.0, 0.5), ("**scalp trap** (%50–80)", 0.5, 0.8), ("**standart trap** (%80–95)", 0.8, 0.95), ("**whale trap** (≥ %95)", 0.95, 1.01))
DRAWS = 20
WARM = pd.Timedelta(days=14)


def usd_oi(s: pd.Series, b5: pd.DataFrame) -> pd.Series:
    """OI (BTC) at each snapshot in USD at the close of the 5m bar ending then."""
    px = b5.close.reindex(s.index - pd.Timedelta("5min")).to_numpy()
    return pd.Series(s.to_numpy() * px, index=s.index).dropna()


def measure(E: pd.DataFrame, b5: pd.DataFrame, rng: np.random.Generator, periods: dict) -> pd.DataFrame:
    high, low, close = b5.high.to_numpy(), b5.low.to_numpy(), b5.close.to_numpy()
    E = E.copy()
    E["risk"] = (E.entry - E.mid).abs()
    E["riskPct"] = 100 * E.risk / E.entry
    o = first_hits(high, low, E.bar.to_numpy(), E.entry.to_numpy(), E.risk.to_numpy(), E.side.to_numpy())
    for k, v in o.items():
        E[k] = v
    # the control: for each event, DRAWS random 15m closes of the same period, same side, same risk in %
    ends = b5.index + pd.Timedelta("5min")
    c15 = np.flatnonzero(ends.minute % 15 == 0)
    base = np.full(len(E), np.nan)
    base_r = np.full(len(E), np.nan)
    for name, (a, b) in periods.items():
        m = ((E.time >= a) & (E.time < b)).to_numpy()
        if not m.any():
            continue
        pool = c15[(ends[c15] >= a) & (ends[c15] < b) & (c15 < len(b5) - 3 * 288 - 1)]
        idx = np.flatnonzero(m)
        st = rng.choice(pool, size=(len(idx), DRAWS))
        ent = close[st]
        rk = ent * (E.riskPct.to_numpy()[idx][:, None] / 100)
        sd = np.repeat(E.side.to_numpy()[idx][:, None], DRAWS, axis=1)
        h = first_hits(high, low, st.ravel(), ent.ravel(), rk.ravel(), sd.ravel(), targets=(1.5,))
        base[idx] = h["t1.5"].reshape(len(idx), DRAWS).mean(axis=1)
        base_r[idx] = h["react"].reshape(len(idx), DRAWS).mean(axis=1)
    E["base15"] = base
    E["base_react"] = base_r
    return E


def row(T: pd.DataFrame) -> str:
    if len(T) < 1:
        return "| — | — | — | — | — | — | — |"
    p, pb = T["t1.5"].mean(), T.base15.mean()
    zz = (p - pb) / np.sqrt(max(pb * (1 - pb), 1e-9) / len(T))
    return (f"| {len(T)} | %{100 * T['t1.0'].mean():.0f} · %{100 * p:.0f} · %{100 * T['t2.0'].mean():.0f} | %{100 * pb:.0f} · **{100 * (p - pb):+.0f}** "
            f"(z {zz:+.1f}) | %{T.react.mean():.2f} / %{T.react.median():.2f} (her an %{T.base_react.mean():.2f}) | %{T.riskPct.median():.2f} | "
            f"{T.stock.mean() / 1e6:,.1f} M $ | %{100 * T.share.median():.2f} |")


HEAD = ("| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |",
        "|---|---|---|---|---|---|---|---|")


def table(E: pd.DataFrame, periods: dict, cuts: np.ndarray, title: str) -> list[str]:
    lines = [f"### {title}", ""]
    for pname, (a, b) in periods.items():
        P = E[(E.time >= a) & (E.time < b)]
        lines += [f"**{pname}**", "", *HEAD]
        for side, sname in ((1, "short trap → long"), (-1, "long trap → short")):
            S = P[P.side == side]
            for cname, q0, q1 in CATS:
                lo_, hi_ = cuts[int(round(q0 * 100))], cuts[min(100, int(round(q1 * 100)))] if q1 <= 1 else np.inf
                C = S[(S.share >= lo_) & (S.share < (hi_ if q1 < 1.01 else np.inf))]
                lines.append(f"| {sname} · {cname} " + row(C))
        lines.append("")
    return lines


def run(b5, ois, tot, width=10, tau=14.0):
    E = trap_events(b5, build_flows(b5, ois), tot, width=width, tau_days=tau)
    return E


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rng = np.random.default_rng(36)
    bars = all_bars()
    b5 = bars[bars.index >= pd.Timestamp("2020-09-01", tz="UTC")]
    oi_bn = algo.oi_series()
    oi_bn = oi_bn[oi_bn.index <= b5.index[-1] + pd.Timedelta("5min")]
    end = b5.index[-1]
    disc = (end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365))
    periods = {"eski veri (09.2020 – 11.2023, hiç görülmemiş)": (OOS[0] + WARM, OOS[1]), "keşif (araştırmanın ilk 2 yılı)": disc,
               "son yıl": (disc[1], end + pd.Timedelta("1h"))}
    tot_bn = usd_oi(oi_bn, b5)
    E = run(b5, [oi_bn], tot_bn)
    print("olay", len(E), flush=True)
    E = measure(E, b5, rng, periods)
    D = E[(E.time >= disc[0]) & (E.time < disc[1])]
    cuts = np.nanquantile(D.share, np.linspace(0, 1, 101))
    cuts[0] = 0.0
    E["cat"] = pd.cut(E.share, [0, cuts[50], cuts[80], cuts[95], np.inf], labels=["küçük", "scalp", "standart", "whale"], right=False)
    SAVE.parent.mkdir(parents=True, exist_ok=True)
    E.to_pickle(SAVE)

    lines = ["# Adım 36: trap (sıkışan pozisyon) ölçümü", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "Tanımlar: `signals/rules/TRAPS.md` (sonuçlara bakılmadan yazıldı). Hücreler: başarı = stoptan (bölge ortası) önce hedef, 3 gün içinde; "
             "'her an' = aynı dönemden rastgele 20 an, aynı yön ve aynı stop yüzdesiyle; fark = trap − her an (puan), z = binom. Tepki = stoptan önceki "
             "en büyük lehte hareket (%). OI payı = bölgede sıkışan / toplam OI.", "",
             f"Kategori eşikleri (keşif, OI payı): scalp ≥ %{100 * cuts[50]:.2f}, standart ≥ %{100 * cuts[80]:.2f}, whale ≥ %{100 * cuts[95]:.2f}. "
             f"Trap sayısı: {len(E)} (09.2020 – 11.2026).", "", "## 1. Binance (OI + kendi akışı), bölge %2,5, ömür 14 gün", ""]
    lines += table(E, periods, cuts, "Kategori kategori")

    # 2. Binance + Bybit OI, research years
    oi_by = bybit_oi.load()
    oi_by = oi_by[oi_by.index <= b5.index[-1] + pd.Timedelta("5min")]
    r5 = b5[b5.index >= oi_by.index[0]]
    tot2 = (usd_oi(oi_bn, b5).reindex(oi_by.index).fillna(0) + usd_oi(oi_by, b5)).dropna()
    E2 = measure(run(r5, [oi_bn, oi_by], tot2), r5, rng, {k: v for k, v in periods.items() if not k.startswith("eski")})
    D2 = E2[(E2.time >= disc[0]) & (E2.time < disc[1])]
    cuts2 = np.nanquantile(D2.share, np.linspace(0, 1, 101))
    cuts2[0] = 0.0
    lines += ["## 2. Binance + Bybit OI (araştırma yılları)", "",
              f"Eşikler (kendi keşfinden): scalp ≥ %{100 * cuts2[50]:.2f}, standart ≥ %{100 * cuts2[80]:.2f}, whale ≥ %{100 * cuts2[95]:.2f}.", ""]
    lines += table(E2, {k: v for k, v in periods.items() if not k.startswith("eski")}, cuts2, "Kategori kategori")
    print("bybit tamam", flush=True)

    # 3. sensitivity: scalp and above together, per period and side
    lines += ["## 3. Duyarlılık (Binance; scalp ve üstü birlikte, eşikler her çeşidin kendi keşfinden)", "",
              "| çeşit | dönem | yön | trap | 1R · 1,5R · 2R | her an · fark | tepki ort. / ortanca | stop | ort. sıkışan | OI payı |", "|---|---|---|---|---|---|---|---|---|---|"]
    for name, w, tau in (("bölge %2,5, ömür 14 gün (ana)", 10, 14.0), ("bölge %2", 8, 14.0), ("bölge %3", 12, 14.0), ("ömür 7 gün", 10, 7.0), ("ömür 30 gün", 10, 30.0)):
        Ev = E if (w, tau) == (10, 14.0) else measure(run(b5, [oi_bn], tot_bn, width=w, tau=tau), b5, rng, periods)
        Dv = Ev[(Ev.time >= disc[0]) & (Ev.time < disc[1])]
        c50 = np.nanquantile(Dv.share, 0.5)
        for pname, (a, b) in periods.items():
            for side, sname in ((1, "short trap → long"), (-1, "long trap → short")):
                S = Ev[(Ev.time >= a) & (Ev.time < b) & (Ev.side == side) & (Ev.share >= c50)]
                lines.append(f"| {name} | {pname.split(' (')[0]} | {sname} " + row(S))
        print(name, flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:60]))


if __name__ == "__main__":
    main()
