r"""Step 38 (Aykut, 6 Dec 2026: "önerini dene"). The trap study with the second definition written in TRAPS.md before any result was
seen: first the break the trapped side wanted, then the way back. A short trap = a 15m close below the short zone's bottom (the shorts
are in profit), then within 24 h a 15m close above the zone's top (now they are trapped) -> long; the mirror for longs. Everything else
as steps 36 / 37: the same position estimate, zones, sizes (discovery percentiles), stop (zone middle), targets and random control.
Binance BTCUSDT perp (2020-09 - today: old data, discovery, last year) and Bybit BTCUSD.P (its own bars, flow and OI; discovery, last year).

  .\venv\Scripts\python.exe -m signals.sources.step38_traps_reclaim     -> signals/reports/adim38-trap-geri-alma.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data import bybit_oi
from signals.data.perp_frames import load_5m
from signals.live import algo
from signals.sources.step33_old_data import OOS, all_bars
from signals.sources.step36_traps import HEAD, WARM, measure, row, table, usd_oi
from signals.sources.traps import build_flows, trap_events

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim38-trap-geri-alma.md"
INTRO = ("Tanım (TRAPS.md'de sonuçlardan önce yazıldı): short trap = short bölgesinin altına 15m kapanış (short açanlar kârda), sonra 24 saat "
         "içinde bölgenin üstüne 15m kapanış (artık sıkıştılar) → long; long trap için aynası. Pozisyon tahmini, bölgeler, büyüklük "
         "(keşif yüzdelikleri), stop (bölge ortası), hedefler ve rastgele kontrol Adım 36/37 ile aynı. Binance BTCUSDT perp (eski veri, keşif, "
         "son yıl) ve Bybit BTCUSD.P (kendi mumu, akışı, OI'si; keşif, son yıl).")
SAVE = Path(__file__).resolve().parents[2] / "data" / "work" / "trap-geri-alma.pkl"


def cuts_of(E: pd.DataFrame, disc: tuple) -> np.ndarray:
    D = E[(E.time >= disc[0]) & (E.time < disc[1])]
    c = np.nanquantile(D.share, np.linspace(0, 1, 101))
    c[0] = 0.0
    return c


def all_rows(E: pd.DataFrame, periods: dict) -> list[str]:
    """Every reclaim event, whatever its size, against the control."""
    lines = ["| dönem · yön " + HEAD[0][len("| grup "):], "|---" + HEAD[1][len("|---"):]]
    for pname, (a, b) in periods.items():
        for side, sname in ((1, "short trap → long"), (-1, "long trap → short")):
            S = E[(E.time >= a) & (E.time < b) & (E.side == side)]
            lines.append(f"| {pname.split(' (')[0]} · {sname} " + row(S))
    return lines + [""]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rng = np.random.default_rng(38)
    lines = ["# Adım 38: trap, ikinci tanım (önce kırılım, sonra geri alma)", "", INTRO, "",
             "Hücreler Adım 36 ile aynı: başarı = stoptan (bölge ortası) önce hedef, 3 gün; 'her an' = aynı dönemden rastgele 20 an, aynı yön ve "
             "stop yüzdesi; fark = trap − her an (puan), z = binom. Tepki = stoptan önceki en büyük lehte hareket (%).", ""]

    # Binance
    bars = all_bars()
    b5 = bars[bars.index >= pd.Timestamp("2020-09-01", tz="UTC")]
    oi = algo.oi_series()
    oi = oi[oi.index <= b5.index[-1] + pd.Timedelta("5min")]
    end = b5.index[-1]
    disc = (end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365))
    periods = {"eski veri (09.2020 – 11.2023, hiç görülmemiş)": (OOS[0] + WARM, OOS[1]), "keşif (araştırmanın ilk 2 yılı)": disc,
               "son yıl": (disc[1], end + pd.Timedelta("1h"))}
    E = trap_events(b5, build_flows(b5, [oi]), usd_oi(oi, b5), mode="reclaim")
    print("binance olay", len(E), flush=True)
    E = measure(E, b5, rng, periods)
    cuts = cuts_of(E, disc)
    lines += ["## 1. Binance BTCUSDT perp", "", f"Olay: {len(E)}. Eşikler (keşif, OI payı): scalp ≥ %{100 * cuts[50]:.2f}, "
              f"standart ≥ %{100 * cuts[80]:.2f}, whale ≥ %{100 * cuts[95]:.2f}.", "", "### Hepsi (büyüklükten bağımsız)", ""]
    lines += all_rows(E, periods)
    lines += table(E, periods, cuts, "Kategori kategori")

    # Bybit BTCUSD.P
    y5 = load_5m("BTC")
    yoi = bybit_oi.load("BTCUSD")
    yoi = yoi[yoi.index <= y5.index[-1] + pd.Timedelta("5min")]
    y5 = y5[y5.index >= yoi.index[0]]
    yend = y5.index[-1]
    ydisc = (yend - pd.Timedelta(days=3 * 365), yend - pd.Timedelta(days=365))
    yper = {"keşif (araştırmanın ilk 2 yılı)": ydisc, "son yıl": (ydisc[1], yend + pd.Timedelta("1h"))}
    Y = trap_events(y5, build_flows(y5, [yoi], in_usd=[True]), yoi, mode="reclaim")
    print("bybit olay", len(Y), flush=True)
    Y = measure(Y, y5, rng, yper)
    ycuts = cuts_of(Y, ydisc)
    lines += ["## 2. Bybit BTCUSD.P (kendi mumu, akışı, OI'si)", "", f"Olay: {len(Y)}. Eşikler (keşif): scalp ≥ %{100 * ycuts[50]:.2f}, "
              f"standart ≥ %{100 * ycuts[80]:.2f}, whale ≥ %{100 * ycuts[95]:.2f}.", "", "### Hepsi (büyüklükten bağımsız)", ""]
    lines += all_rows(Y, yper)
    lines += table(Y, yper, ycuts, "Kategori kategori")

    SAVE.parent.mkdir(parents=True, exist_ok=True)
    pd.concat([E.assign(venue="binance"), Y.assign(venue="bybit")]).to_pickle(SAVE)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
