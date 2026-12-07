r"""BTC: where may the decline from 126,200 end? Four Elliott scenarios with Fibonacci targets, confirmations and invalidations.

Data: Binance BTCUSDT spot daily (to the last archived day); the perp low 41,690 (4 Dec 2026 23:00 UTC) is noted in the text.

  .\venv\Scripts\python.exe -m signals.rules.btc_bottom_scenarios    -> signals/rules/btc-dip-senaryolari.html
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from signals.rules.chart import CHART_CSS, Overlay, candle_svg
from signals.rules.elliott_draw import page, section
from signals.sources.ev_elliott import candles
from signals.sources.m4_visuals import spot_frame

OUT = Path(__file__).resolve().parent / "btc-dip-senaryolari.html"

COMMON = [("5 / 0", "2025-10-06", 126200, "up"), ("A", "2026-07-01", 57800, "down"), ("B", "2026-09-21", 87396, "up"),
          ("3", "2026-11-21", 55130, "down"), ("4", "2026-11-23", 64603, "up"), ("42.000", "2026-12-04", 42000, "down")]
BEAR = [("0", "2025-10-06", 126200, "up"), ("1", "2026-07-01", 57800, "down"), ("2", "2026-09-21", 87396, "up"),
        ("3?", "2026-12-04", 42000, "down")]

SCENARIOS = [
    {"name": "S1 · Dip geldi: 41.690 / 42.000",
     "count": COMMON, "zone": (41690, 42000), "lines": [(45938, "ilk teyit 45.938", "lgray"), (52762, "teyit 52.762", "lgreen"),
                                                         (41690, "geçersiz: 41.690 altı", "lred")],
     "text": "Zigzag A-B-C bitti. C beşli: 1 = 75.690, 2 = 81.188, 3 = 55.130, 4 = 64.603–61.500 yatay, 5 = 61.500 → 42.000. "
             "5 = 0,614 × (0→3) ✓ 0,618. Aynı noktada W-X-Y-X-Z okuması da biter: Z = W (aritmetik) 41.796, perp dibi 41.690 (%0,3). "
             "Zayıf yer: 5'in 1 saatlik içi tam beşli görünmüyor. Teyit sırası: 45.938 üstü kapanış, sonra 52.762 (5'in içindeki 4) üstü. "
             "Geçersiz: 41.690'ın altı (S2'ye geçer)."},
    {"name": "S2 · Bir dip daha: 39.200 – 41.800",
     "count": COMMON, "zone": (39171, 41796), "lines": [(39359, "(v) = 0,618 × (i) 39.359", "lamber"), (40028, "C = A log 40.028", "lamber"),
                                                         (38555, "geçersiz: 38.555 altı", "lred")],
     "text": "C'nin 5. dalgası sürüyor: (i) 61.500 → 50.855, (ii) 55.060, (iii) 42.000, (iv) 45.938 tepkisi (ya da hâlâ yatay), "
             "(v) önde. Hedefler üst üste: (v) = 0,618 × (i) 39.359, C = A log 40.028, haftalık naked POC 39.988 (22 Oca 2024 haftası), "
             "bütün boğanın aritmetik 0,786'sı 39.171, Z = W 41.796. Yeni dip sonrası teyit yine 45.938 → 52.762. "
             "Geçersiz: 38.555'in (boğadaki 3'ün (ii)'si) altında kapanış (S3'e geçer)."},
    {"name": "S3 · Daha derin: 34.500 – 38.600",
     "count": COMMON, "zone": (34500, 38555), "lines": [(37112, "aylık nPOC 37.112", "lamber"), (35293, "(v) = (i) 35.293", "lamber"),
                                                         (34500, "boğanın log 0,618'i 34.500", "lred")],
     "text": "5'in son dalgası uzar ya da düzeltme bir birleşik yapıya (W-X-Y) döner. Hedefler: boğadaki 3'ün (ii)'si 38.555, "
             "aylık naked POC (Kasım 2023) 37.112, (v) = (i) 35.293, bütün boğanın log 0,618'i 34.500. Bu bölgenin altı boğa "
             "yapısının büyük düzeltmesini 2023 seviyelerine taşır; o zaman yeniden sayılır."},
    {"name": "S4 · Ayı itkisi: şimdiki 3, sonra 4 tepkisi ve yeni dip",
     "count": BEAR, "zone": (32370, 36500), "lines": [(57800, "ayı geçersiz: 57.800 üstü (4, 1'e girer)", "lred"),
                                                       (52474, "4 = 3'ün 0,236'sı 52.474", "lgray")],
     "text": "126.200 → 57.800 = 1, 87.396 = 2, 87.396 → 41.690 = 3 (log ölçekte 3 ≈ 0,95 × 1). Şimdiki tepki 4 olur; 4, 1'in sonu "
             "olan 57.800'e giremez (E-04). Sonra 41.690'ın altında 5: log ölçekte 5 = 0,618 × 1, 4'ün bittiği yere göre yaklaşık 32–36,5k. "
             "Bu senaryoyu geçersiz kılan tek ve net seviye: 57.800'ün üstü. Tepki 57.800'ü aşarsa itki elenir, S1/S2 güçlenir."},
]


def main() -> None:
    D = spot_frame("1d")
    D = D[D.index >= "2025-09-01"]
    cs = candles(D)
    at = lambda d: int(D.index.searchsorted(pd.Timestamp(d, tz=D.index.tz), side="right") - 1)   # noqa: E731
    figs = []
    for s in SCENARIOS:
        o = Overlay()
        pts = [(at(d), p) for _, d, p, _ in s["count"]]
        for (i0, p0), (i1, p1) in zip(pts, pts[1:]):
            o.lines.append((i0, p0, i1, p1, "lblue", ""))
        for lab, d, p, where in s["count"]:
            o.marks.append((at(d), p, lab, where))
        i_b = at("2026-09-21")
        lo, hi = s["zone"]
        o.boxes.append((i_b, lo, len(cs) + 1, hi, "zgreen"))
        for k, (price, label, css) in enumerate(s["lines"]):
            o.lines.append((i_b - 260 + 85 * k, price, i_b - 240 + 85 * k, price, css, label))
            o.lines.append((i_b, price, len(cs) - 1, price, css, ""))
        svg = candle_svg(cs, o, 0, log=True, date="%m.%y", size=(1100, 520))
        figs.append(f'<figure class="card wide"><h3>{s["name"]}</h3>{svg}<p class="note">{s["text"]}</p></figure>')
    lead = (f"Binance BTCUSDT spot, günlük, log ölçek; veri {D.index[-1].date()} kapanışına kadar (perp dibi 41.690, 4 Ara 23:00 UTC). "
            "Yeşil kutu = senaryonun dip bölgesi; çizgiler hedef, teyit (yeşil) ve geçersizlik (kırmızı). Önceki tahmin 52,9–57,8k idi ve "
            "tutmadı; aynı tablodaki 'Z = W aritmetik 41.796' tuttu. Hangi senaryonun geçerli olduğunu ilk ayıran seviyeler: "
            "41.690 altı (S1 biter), 45.938 ve 52.762 üstü (dip teyidi), 57.800 üstü (ayı itkisi elenir), 38.555 altı (S3).")
    OUT.write_text(page("BTC dip senaryoları (126.200'den düşüş)", section("Dört senaryo", figs), lead)
                   .replace("</style>", CHART_CSS + "</style>"), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
