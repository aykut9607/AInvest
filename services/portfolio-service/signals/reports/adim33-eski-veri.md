# Adım 33: algoritma eski veride (hiç görülmemiş 2020–2023)

Reported per period: research trades (win rate on decisive trades, |r| > 0.1R; total R) and the account rehearsal of `prova_final` (1,000 $ at the start of each period, the live risk 1.52 % times `algo.WEIGHT`, cap 3 %). For comparison: variant B (without N-25) and "" (without the entry filters of 5-6 Dec), to see whether the filters chosen on the research years also help on the old years.

.\venv\Scripts\python.exe -m signals.sources.step33_old_data -> signals/reports/adim33-eski-veri.md

| dönem | algoritma (C, N-25 dahil): işlem · kazanma · R | kasa (1.000 $'dan) · en büyük düşüş | B (N-25 yok) | süzgeçsiz |
|---|---|---|---|---|
| **eski veri, hiç görülmemiş** (01.09.2020 – 26.11.2023) | 273 · %50.4 · +24.6R | **1,292 $** · %22.2 | 371 · %48.6 · +17.2R | 590 · %44.8 · +4.3R |
| — 01.09.2020 – 31.12.2021 | 114 · %51.5 · +6.5R | **989 $** · %18.1 | 156 · %48.5 · -3.3R | 294 · %44.4 · -8.3R |
| — 2022 | 116 · %49.0 · +8.8R | **1,201 $** · %17.1 | 155 · %46.3 · +2.0R | 178 · %45.9 · +9.7R |
| — 01.01.2023 – 26.11.2023 | 43 · %51.3 · +9.3R | **1,088 $** · %16.0 | 60 · %55.1 · +18.5R | 118 · %43.9 · +2.9R |
| araştırma: son 3 yıl (aynı çalıştırmada) | 253 · %62.9 · +102.9R | **7,072 $** · %10.9 | 314 · %59.2 · +104.9R | 415 · %56.0 · +116.8R |
| araştırma: son 1 yıl | 74 · %63.6 · +38.8R | **2,172 $** · %10.9 | 91 · %60.8 · +36.9R | 126 · %54.4 · +39.7R |

Kurulum kurulum (C):

| kurulum | eski veri (2020–2023) | araştırma son 3 yıl |
|---|---|---|
| M1 Pazartesi | 68 · %56.4 · +12.0R | 54 · %61.5 · +7.8R |
| H | 39 · %46.2 · +1.2R | 66 · %60.0 · +32.6R |
| M2 golden | 118 · %54.2 · +4.2R | 72 · %59.7 · +13.4R |
| v1 | 32 · %37.5 · -0.7R | 47 · %72.3 · +40.3R |
| HL | 16 · %43.8 · +7.8R | 14 · %64.3 · +8.7R |

Yönler (C, eski veri): short 175 · %49.7 · +21.8R · long 98 · %51.8 · +2.8R
