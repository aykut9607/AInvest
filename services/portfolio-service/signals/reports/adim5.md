# Adım 5: Adım 2'nin araması, güncel tabanda ve yeni ölçütle

Base: v1 with the volume-profile veto (step 1) and the stop room x1.25 = 0.911 % (step 4); H unchanged; far plan, entry at the close, one trade at a time, the real exit. Changes per setup, for every tag of the tables (known at the signal's close): ŞART / VETO, or another take-profit plan when the tag is present (far plan otherwise). Criterion (Aykut: "son 3 yılı ayrı, son yılı ayrı check et, 2-1 değil"): taken only if BOTH the total R AND the win rate rise over the last three years AND over the last year, keeping at least MIN_KEEP trades in three years. Ranked by the total R gain (3 years + 1 year).

Two checks, because thousands of changes are tried on the whole data: (1) "her yıl": the change also raises both metrics in each of the three years on its own; (2) chance control: every real tag gets a random twin (the same number of random signals of that setup, fixed seed), and the same changes are tried; how many of those pass is what chance alone gives.

Hücre: işlem · kazanan · toplam R. Yıllar: keşif 1. yıl (27.11.2023–), keşif 2. yıl, son yıl.

## v1 (15m, vetolu, stop %0,911)

Bugün: **son 3 yıl 138 işlem · %54 kazanan · +51.4R** · **son 1 yıl 47 işlem · %53 kazanan · +23.9R**

Yıl yıl: keşif 1. yıl 48 işlem · %52 kazanan · +8.5R · keşif 2. yıl 43 işlem · %58 kazanan · +19.0R · son yıl 47 işlem · %53 kazanan · +23.9R

| | denenen | ölçütü geçen | üç yılın her birinde de geçen |
|---|---|---|---|
| gerçek etiketler | 1090 | 23 (%2.1) | 0 |
| rastgele ikizleri (şans) | 1090 | 37 (%3.4) | 3 |

Üç yılın her birinde de geçenler:

| değişiklik | koşul | sinyal | **son 3 yıl** | keşif 1. yıl | keşif 2. yıl | **son yıl** |
|---|---|---|---|---|---|---|

Ölçütü geçen ilk 20 (3 yıl + son yıl R kazancına göre; ✓ = her yıl):

| değişiklik | koşul | sinyal | **son 3 yıl** | **son 1 yıl** | her yıl |
|---|---|---|---|---|---|
| plan: C (şimdiki) | tetik dilimi kural|Price action|mum | 75 | 140 işlem · %55 kazanan · +59.9R | 48 işlem · %54 kazanan · +26.0R | – |
| plan: C (şimdiki) | piyasa|4h trend yukarı | 60 | 139 işlem · %55 kazanan · +56.6R | 48 işlem · %54 kazanan · +28.1R | – |
| plan: C (şimdiki) | piyasa|4h trend sinyale karşı | 60 | 139 işlem · %55 kazanan · +56.6R | 48 işlem · %54 kazanan · +28.1R | – |
| plan: C (şimdiki) | uyumsuzluk|alt dilimde RSI+CVD 0 | 100 | 140 işlem · %55 kazanan · +55.9R | 48 işlem · %54 kazanan · +26.2R | – |
| plan: yakın | piyasa|1d trend aşağı | 43 | 140 işlem · %56 kazanan · +54.5R | 47 işlem · %57 kazanan · +26.8R | – |
| plan: yakın | piyasa|1d trend sinyal yönünde | 43 | 140 işlem · %56 kazanan · +54.5R | 47 işlem · %57 kazanan · +26.8R | – |
| plan: yakın | piyasa|4h trend yukarı | 60 | 141 işlem · %57 kazanan · +54.1R | 49 işlem · %57 kazanan · +26.7R | – |
| plan: yakın | piyasa|4h trend sinyale karşı | 60 | 141 işlem · %57 kazanan · +54.1R | 49 işlem · %57 kazanan · +26.7R | – |
| plan: B | piyasa|delta satış (−2…−1) | 17 | 139 işlem · %57 kazanan · +55.2R | 47 işlem · %55 kazanan · +25.4R | – |
| plan: yakın | fib|1d >1,13 | 39 | 140 işlem · %56 kazanan · +52.8R | 48 işlem · %56 kazanan · +27.0R | – |
| plan: koşucu 2 | piyasa|1d trend aşağı | 43 | 139 işlem · %56 kazanan · +53.4R | 47 işlem · %57 kazanan · +26.4R | – |
| plan: koşucu 2 | piyasa|1d trend sinyal yönünde | 43 | 139 işlem · %56 kazanan · +53.4R | 47 işlem · %57 kazanan · +26.4R | – |
| plan: koşucu 2 | seviye|S/R flip · test (değmeden) → 15m pivot | 30 | 138 işlem · %55 kazanan · +52.0R | 47 işlem · %55 kazanan · +27.3R | – |
| plan: koşucu 2 | piyasa|delta satış (−2…−1) | 17 | 139 işlem · %57 kazanan · +53.7R | 47 işlem · %55 kazanan · +25.6R | – |
| ŞART | seviye|S/R flip · SFP fitil → hemen döndü (≤3 mum) | 139 | 118 işlem · %56 kazanan · +54.7R | 43 işlem · %53 kazanan · +23.9R | – |
| plan: yakın | piyasa|delta satış (−2…−1) | 17 | 139 işlem · %57 kazanan · +53.4R | 47 işlem · %55 kazanan · +25.2R | – |
| plan: koşucu 2 | piyasa|4h trend yukarı | 60 | 138 işlem · %57 kazanan · +52.4R | 47 işlem · %55 kazanan · +26.0R | – |
| plan: koşucu 2 | piyasa|4h trend sinyale karşı | 60 | 138 işlem · %57 kazanan · +52.4R | 47 işlem · %55 kazanan · +26.0R | – |
| ŞART | seviye|S/R flip · SFP fitil → 1. test | 148 | 123 işlem · %55 kazanan · +52.6R | 44 işlem · %55 kazanan · +24.3R | – |
| VETO | bağlam kural|seviye Hacim profili|önceki hafta VWAP | 14 | 128 işlem · %55 kazanan · +51.5R | 46 işlem · %54 kazanan · +24.9R | – |

Rastgele ikizlerin en iyi 5'i (şansla ne kadar iyi görünebildiği):

| değişiklik | sinyal | **son 3 yıl** | **son 1 yıl** | her yıl |
|---|---|---|---|---|
| VETO | 30 | 114 işlem · %61 kazanan · +65.0R | 36 işlem · %58 kazanan · +26.3R | ✓ |
| VETO | 12 | 130 işlem · %57 kazanan · +58.7R | 44 işlem · %57 kazanan · +27.1R | ✓ |
| plan: C (şimdiki) | 71 | 139 işlem · %55 kazanan · +60.5R | 48 işlem · %54 kazanan · +24.2R | – |
| VETO | 36 | 117 işlem · %57 kazanan · +56.7R | 41 işlem · %59 kazanan · +27.5R | – |
| VETO | 17 | 127 işlem · %57 kazanan · +56.5R | 45 işlem · %56 kazanan · +26.0R | – |

## H (1h)

Bugün: **son 3 yıl 108 işlem · %54 kazanan · +35.9R** · **son 1 yıl 31 işlem · %52 kazanan · +11.5R**

Yıl yıl: keşif 1. yıl 40 işlem · %52 kazanan · +14.2R · keşif 2. yıl 37 işlem · %57 kazanan · +10.3R · son yıl 31 işlem · %52 kazanan · +11.5R

| | denenen | ölçütü geçen | üç yılın her birinde de geçen |
|---|---|---|---|
| gerçek etiketler | 1740 | 188 (%10.8) | 8 |
| rastgele ikizleri (şans) | 1740 | 162 (%9.3) | 2 |

Üç yılın her birinde de geçenler:

| değişiklik | koşul | sinyal | **son 3 yıl** | keşif 1. yıl | keşif 2. yıl | **son yıl** |
|---|---|---|---|---|---|---|
| plan: B | piyasa|seans Avrupa (08–13) | 100 | 112 işlem · %57 kazanan · +40.7R | 41 işlem · %54 kazanan · +14.5R | 40 işlem · %57 kazanan · +10.6R | 31 işlem · %61 kazanan · +15.6R |
| plan: koşucu | piyasa|oynaklık normal | 179 | 105 işlem · %55 kazanan · +40.9R | 39 işlem · %54 kazanan · +14.2R | 36 işlem · %58 kazanan · +11.9R | 30 işlem · %53 kazanan · +14.8R |
| VETO | bağlam kural|seviye Hacim profili|önceki hafta VWAP | 36 | 102 işlem · %56 kazanan · +40.1R | 38 işlem · %55 kazanan · +16.2R | 34 işlem · %59 kazanan · +11.3R | 30 işlem · %53 kazanan · +12.5R |
| VETO | piyasa|sinyale gelen hareket > %6 | 24 | 95 işlem · %57 kazanan · +40.0R | 34 işlem · %56 kazanan · +16.0R | 33 işlem · %61 kazanan · +12.3R | 28 işlem · %54 kazanan · +11.7R |
| VETO | seviye|S/R flip · SFP 2 mum → 1h pivot | 40 | 106 işlem · %57 kazanan · +39.4R | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | 31 işlem · %55 kazanan · +11.9R |
| VETO | seviye|S/R flip · SFP 2 mum | 41 | 106 işlem · %57 kazanan · +39.4R | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | 31 işlem · %55 kazanan · +11.9R |
| VETO | seviye|S/R flip · SFP 2 mum → sığ (<0,3 ATR) | 20 | 106 işlem · %56 kazanan · +38.4R | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %58 kazanan · +11.3R | 31 işlem · %55 kazanan · +11.9R |
| VETO | seviye|S/R flip · SFP 2 mum → 3.+ test | 17 | 107 işlem · %56 kazanan · +38.3R | 39 işlem · %54 kazanan · +15.2R | 37 işlem · %59 kazanan · +11.3R | 31 işlem · %55 kazanan · +11.9R |

Ölçütü geçen ilk 20 (3 yıl + son yıl R kazancına göre; ✓ = her yıl):

| değişiklik | koşul | sinyal | **son 3 yıl** | **son 1 yıl** | her yıl |
|---|---|---|---|---|---|
| plan: tamamı 3R | bağlam kural|seviye Hacim profili|önceki ay VAH | 18 | 107 işlem · %55 kazanan · +43.7R | 30 işlem · %57 kazanan · +19.3R | – |
| plan: tamamı 3R | tetik dilimi kural|Elliott|WXYXZ sonu | 10 | 107 işlem · %54 kazanan · +42.1R | 31 işlem · %55 kazanan · +15.5R | – |
| plan: tamamı 3R | bağlam kural|seviye Önceki dönem|önceki ay OPEN | 18 | 109 işlem · %54 kazanan · +42.0R | 31 işlem · %55 kazanan · +15.5R | – |
| plan: tamamı 3R | fib|1h 0,786–0,886 | 19 | 109 işlem · %55 kazanan · +41.9R | 31 işlem · %55 kazanan · +15.5R | – |
| plan: tamamı 3R | bağlam kural|4h Elliott|ABC sonu | 15 | 109 işlem · %55 kazanan · +41.9R | 31 işlem · %55 kazanan · +15.5R | – |
| plan: tamamı 3R | bağlam kural|1d Elliott|ABCDE üçgen sonu | 12 | 111 işlem · %55 kazanan · +40.7R | 34 işlem · %56 kazanan · +16.3R | – |
| plan: tamamı 2R | bağlam kural|seviye Hacim profili|önceki hafta POC | 40 | 111 işlem · %54 kazanan · +42.6R | 33 işlem · %55 kazanan · +14.0R | – |
| VETO | piyasa|4h trend yatay | 142 | 71 işlem · %59 kazanan · +38.8R | 20 işlem · %65 kazanan · +17.6R | – |
| plan: yakın | tetik dilimi kural|Smart money|FVG | 88 | 115 işlem · %57 kazanan · +39.4R | 34 işlem · %59 kazanan · +17.0R | – |
| plan: B | piyasa|seans Avrupa (08–13) | 100 | 112 işlem · %57 kazanan · +40.7R | 31 işlem · %61 kazanan · +15.6R | ✓ |
| plan: tamamı 3R | bağlam kural|seviye Hacim profili|önceki hafta VWAP | 36 | 107 işlem · %55 kazanan · +40.4R | 31 işlem · %55 kazanan · +15.5R | – |
| plan: koşucu | piyasa|oynaklık normal | 179 | 105 işlem · %55 kazanan · +40.9R | 30 işlem · %53 kazanan · +14.8R | ✓ |
| plan: C (şimdiki) | bağlam kural|4h Fibonacci|reshort / relong | 32 | 108 işlem · %55 kazanan · +40.6R | 31 işlem · %55 kazanan · +15.1R | – |
| plan: C (şimdiki) | bağlam|4h Fibonacci | 33 | 108 işlem · %55 kazanan · +40.6R | 31 işlem · %55 kazanan · +15.1R | – |
| VETO | tetik dilimi kural|Elliott|2. dalga sonu | 213 | 89 işlem · %55 kazanan · +37.5R | 25 işlem · %60 kazanan · +18.0R | – |
| plan: koşucu | tetik dilimi kural|Smart money|FVG | 88 | 106 işlem · %55 kazanan · +40.5R | 30 işlem · %53 kazanan · +14.5R | – |
| plan: C (şimdiki) | tetik dilimi kural|Elliott|WXYXZ sonu | 10 | 109 işlem · %54 kazanan · +39.7R | 31 işlem · %55 kazanan · +15.1R | – |
| plan: tamamı 2R | bağlam kural|seviye Hacim profili|önceki hafta VWAP | 36 | 108 işlem · %55 kazanan · +40.3R | 31 işlem · %55 kazanan · +14.5R | – |
| plan: koşucu 2 | piyasa|seans Avrupa (08–13) | 100 | 109 işlem · %58 kazanan · +38.7R | 31 işlem · %61 kazanan · +16.0R | – |
| plan: C (şimdiki) | bağlam kural|seviye Hacim profili|önceki hafta VWAP | 36 | 108 işlem · %55 kazanan · +39.6R | 31 işlem · %55 kazanan · +15.1R | – |

Rastgele ikizlerin en iyi 5'i (şansla ne kadar iyi görünebildiği):

| değişiklik | sinyal | **son 3 yıl** | **son 1 yıl** | her yıl |
|---|---|---|---|---|
| plan: tamamı 3R | 19 | 108 işlem · %55 kazanan · +43.6R | 31 işlem · %55 kazanan · +19.2R | – |
| plan: tamamı 2R | 21 | 106 işlem · %55 kazanan · +42.4R | 30 işlem · %53 kazanan · +15.6R | – |
| plan: tamamı 3R | 18 | 109 işlem · %55 kazanan · +41.7R | 30 işlem · %53 kazanan · +15.1R | – |
| plan: tamamı 3R | 19 | 108 işlem · %55 kazanan · +41.5R | 30 işlem · %53 kazanan · +15.1R | – |
| plan: yakın | 86 | 121 işlem · %59 kazanan · +42.4R | 35 işlem · %54 kazanan · +14.1R | – |
