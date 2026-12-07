# Adım 34: v1 ve H eski veride neden çalışmıyor

1. year by year, 2020-09 .. 2026-11 (is it one bad regime or the whole old period?); 2. how many signals per month and how many survive the entry filters (did a fixed threshold behave differently in the old years?); 3. the trades split by the market around them, old vs research: the daily trend (close vs 50-day EMA), the last 30 days' return, the 24h volatility, the stop width (and the fee's share of R), the funding, the big accounts' ratio, the hour; 4. how the trades end: full stops, small results, first target reached. Every split uses only what is known at the signal's close. Thresholds of the splits: terciles of all the trades together.

Hücre: işlem · kazanma (|R| > 0,1) · toplam R. 'eski' = 01.09.2020 – 26.11.2023 (hiç görülmemiş), 'araştırma' = son 3 yıl.

## 1. Yıl yıl

| yıl | v1 (süzgeçli) | v1 (süzgeçsiz) | H (süzgeçli) | H (süzgeçsiz) |
|---|---|---|---|---|
| 2020 | — | 13 · %31 · -1.2R | — | 10 · %10 · -7.5R |
| 2021 | 3 · %0 · -3.2R | 77 · %49 · +12.9R | — | 42 · %33 · -11.9R |
| 2022 | 26 · %42 · +1.9R | 53 · %38 · -0.5R | 31 · %58 · +9.6R | 40 · %55 · +14.6R |
| 2023 | 4 · %50 · +1.0R | 29 · %41 · -6.6R | 8 · %0 · -8.4R | 44 · %27 · -16.8R |
| 2024 | 14 · %71 · +6.0R | 50 · %52 · +12.0R | 20 · %55 · +8.2R | 39 · %59 · +18.1R |
| 2025 | 18 · %78 · +19.6R | 41 · %59 · +18.0R | 29 · %66 · +12.4R | 35 · %57 · +10.4R |
| 2026 | 14 · %64 · +14.3R | 44 · %52 · +21.7R | 17 · %56 · +12.1R | 28 · %52 · +12.8R |

## 2. Sinyal sayısı ve süzgeçler

| kurulum · dönem | ay başına sinyal | nPOC atar | büyük hesap atar | fitil atar | işlem (süzgeçli) | işlem (süzgeçsiz) |
|---|---|---|---|---|---|---|
| v1 · eski | 5.2 | %20 | %69 | %34 | 32 · %38 · -0.7R | 168 · %42 · +4.6R |
| v1 · araştırma | 4.8 | %33 | %29 | %37 | 47 · %72 · +40.3R | 138 · %54 · +51.4R |
| H · eski | 9.2 | %0 | %65 | %19 | 39 · %46 · +1.2R | 136 · %36 · -21.6R |
| H · araştırma | 11.1 | %0 | %24 | %17 | 66 · %60 · +32.6R | 102 · %56 · +41.3R |

## 3. Piyasa koşuluna göre (süzgeçli işlemler)

### v1

| koşul | eski | araştırma |
|---|---|---|
| hepsi | 32 · %38 · -0.7R | 47 · %72 · +40.3R |
| 1d düşüşte | 17 · %41 · -0.3R | 27 · %74 · +33.6R |
| 1d yükselişte (short trende karşı) | 15 · %33 · -0.4R | 20 · %70 · +6.7R |
| son 30 gün getiri ≤ -8% | 12 · %33 · -2.2R | 15 · %80 · +19.7R |
| son 30 gün getiri -8% – +7% | 7 · %43 · -1.1R | 19 · %63 · +16.2R |
| son 30 gün getiri > +7% | 13 · %38 · +2.6R | 13 · %77 · +4.3R |
| 24 saat oynaklık (15m) ≤ 0.19% | 5 · %80 · +3.3R | 22 · %68 · +19.7R |
| 24 saat oynaklık (15m) 0.19% – 0.33% | 11 · %27 · -3.6R | 15 · %73 · +6.9R |
| 24 saat oynaklık (15m) > 0.33% | 16 · %31 · -0.4R | 10 · %80 · +13.7R |
| stop genişliği % ≤ 1.20 | 6 · %67 · +1.7R | 21 · %71 · +15.2R |
| stop genişliği % 1.20 – 1.43 | 12 · %25 · -4.7R | 14 · %64 · +4.6R |
| stop genişliği % > 1.43 | 14 · %36 · +2.3R | 12 · %83 · +20.5R |
| komisyonun R'deki payı ≤ 0.08 | 14 · %36 · +2.3R | 13 · %85 · +20.9R |
| komisyonun R'deki payı 0.08 – 0.09 | 12 · %25 · -4.7R | 14 · %64 · +6.0R |
| komisyonun R'deki payı > 0.09 | 6 · %67 · +1.7R | 20 · %70 · +13.3R |
| funding ≤ 0.0036% | 12 · %50 · +3.3R | 15 · %67 · +12.1R |
| funding 0.0036% – 0.0100% | 16 · %31 · -2.7R | 30 · %77 · +28.9R |
| funding > 0.0100% | 4 · %25 · -1.4R | 2 · %50 · -0.7R |
| büyük hesap oranı ≤ 1.50 | 6 · %17 · -2.6R | 12 · %75 · +7.4R |
| büyük hesap oranı 1.50 – 1.92 | — | 17 · %71 · +13.5R |
| büyük hesap oranı > 1.92 | — | 18 · %72 · +19.4R |
| saat 00–07 UTC | 6 · %33 · -1.1R | 7 · %71 · +10.6R |
| saat 08–15 | 16 · %38 · +0.8R | 22 · %73 · +13.6R |
| saat 16–23 | 10 · %40 · -0.3R | 18 · %72 · +16.1R |

Ortanca: araştırma: 30g -0%, oynaklık %0.20, stop %1.29, komisyon 0.09R, funding %0.0060, büyük hesap 1.86 · eski: 30g +2%, oynaklık %0.32, stop %1.33, komisyon 0.08R, funding %0.0062, büyük hesap 1.41

| sonuç | eski | araştırma |
|---|---|---|
| tam stop (R ≤ −0,9) | %53 (17) | %28 (13) |
| küçük kayıp (−0,9 … −0,1) | %9 (3) | %0 (0) |
| başa baş (±0,1) | %0 (0) | %0 (0) |
| küçük kâr (0,1 … 1,5) | %16 (5) | %36 (17) |
| büyük kâr (> 1,5) | %22 (7) | %36 (17) |

### H

| koşul | eski | araştırma |
|---|---|---|
| hepsi | 39 · %46 · +1.2R | 66 · %60 · +32.6R |
| 1d düşüşte | 22 · %64 · +4.0R | 31 · %53 · +15.7R |
| 1d yükselişte (short trende karşı) | 17 · %24 · -2.7R | 35 · %66 · +16.9R |
| son 30 gün getiri ≤ -4% | 13 · %92 · +9.0R | 22 · %68 · +18.2R |
| son 30 gün getiri -4% – +8% | 12 · %25 · -5.2R | 23 · %45 · +4.2R |
| son 30 gün getiri > +8% | 14 · %21 · -2.5R | 21 · %67 · +10.2R |
| 24 saat oynaklık (15m) ≤ 0.20% | 11 · %18 · -5.7R | 24 · %57 · +10.7R |
| 24 saat oynaklık (15m) 0.20% – 0.30% | 9 · %44 · +0.7R | 26 · %62 · +16.2R |
| 24 saat oynaklık (15m) > 0.30% | 19 · %63 · +6.3R | 16 · %62 · +5.7R |
| stop genişliği % ≤ 2.11 | 12 · %17 · -8.3R | 23 · %65 · +16.8R |
| stop genişliği % 2.11 – 2.35 | 11 · %73 · +9.3R | 24 · %54 · +9.0R |
| stop genişliği % > 2.35 | 16 · %50 · +0.2R | 19 · %61 · +6.9R |
| komisyonun R'deki payı ≤ 0.05 | 16 · %50 · +0.2R | 19 · %61 · +6.9R |
| komisyonun R'deki payı 0.05 – 0.05 | 11 · %73 · +9.3R | 24 · %54 · +9.0R |
| komisyonun R'deki payı > 0.05 | 12 · %17 · -8.3R | 23 · %65 · +16.8R |
| funding ≤ 0.0042% | 12 · %58 · +5.6R | 23 · %48 · +2.3R |
| funding 0.0042% – 0.0100% | 27 · %41 · -4.4R | 43 · %67 · +30.3R |
| funding > 0.0100% | — | — |
| büyük hesap oranı ≤ 1.59 | 8 · %0 · -8.4R | 17 · %69 · +16.4R |
| büyük hesap oranı 1.59 – 1.91 | — | 24 · %50 · +1.2R |
| büyük hesap oranı > 1.91 | — | 25 · %64 · +15.0R |
| saat 00–07 UTC | 12 · %33 · -6.7R | 24 · %46 · +6.2R |
| saat 08–15 | 17 · %53 · +6.7R | 28 · %81 · +24.3R |
| saat 16–23 | 10 · %50 · +1.3R | 14 · %43 · +2.1R |

Ortanca: araştırma: 30g +2%, oynaklık %0.23, stop %2.17, komisyon 0.05R, funding %0.0068, büyük hesap 1.78 · eski: 30g +3%, oynaklık %0.28, stop %2.26, komisyon 0.05R, funding %0.0089, büyük hesap 1.43

| sonuç | eski | araştırma |
|---|---|---|
| tam stop (R ≤ −0,9) | %54 (21) | %39 (26) |
| küçük kayıp (−0,9 … −0,1) | %0 (0) | %0 (0) |
| başa baş (±0,1) | %0 (0) | %2 (1) |
| küçük kâr (0,1 … 1,5) | %26 (10) | %29 (19) |
| büyük kâr (> 1,5) | %21 (8) | %30 (20) |

