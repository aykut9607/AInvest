# Adım 1: kaybedenlerin ortak koşulları (veto)

Trades as the engine makes them: each setup alone, one trade at a time with the real exit, the far plan (signals/live/v1.py). The tags of a signal come from the tables (v1: data/work/tablo.pkl, 15m rows; H: tablo-1h.pkl), all known at its close. A veto removes the signals with the tag BEFORE the one-trade-at-a-time selection, so a signal it frees may be taken. A veto is a candidate only if it raises the total R in BOTH years of keşif (27.11.2023 - 27.11.2024 and - 27.11.2025) and keeps at least MIN_KEEP trades; the best one is chosen on keşif. Shown: the last year and the last three years.

## v1 (15m)

Bugün: keşif 100 işlem · %50 kazanan · +13.9R · **son 1 yıl 54 işlem · %46 kazanan · +20.7R** · son 3 yıl 154 işlem · %49 kazanan · +34.7R

| veto (varsa girme) | sinyal | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl |
|---|---|---|---|---|---|
| tetik dilimi|Hacim profili | 18 | 50 işlem · %46 kazanan · -0.6R | 43 işlem · %56 kazanan · +20.2R | **50 işlem · %48 kazanan · +22.2R** | 143 işlem · %50 kazanan · +41.7R |
| bağlam kural|seviye Hacim profili|önceki hafta POC | 16 | 50 işlem · %48 kazanan · -1.5R | 42 işlem · %60 kazanan · +20.9R | **48 işlem · %46 kazanan · +12.1R** | 140 işlem · %51 kazanan · +31.5R |
| piyasa|funding negatif | 19 | 50 işlem · %48 kazanan · -1.5R | 40 işlem · %55 kazanan · +20.6R | **48 işlem · %44 kazanan · +18.4R** | 138 işlem · %49 kazanan · +37.5R |
| seviye|S/R flip · SFP fitil → 4–20 mumda döndü | 17 | 50 işlem · %46 kazanan · -2.9R | 43 işlem · %58 kazanan · +21.1R | **52 işlem · %46 kazanan · +20.5R** | 145 işlem · %50 kazanan · +38.7R |
| bağlam kural|seviye Önceki dönem|önceki hafta CLOSE | 61 | 38 işlem · %47 kazanan · -1.9R | 31 işlem · %65 kazanan · +19.7R | **39 işlem · %51 kazanan · +23.6R** | 108 işlem · %54 kazanan · +41.4R |
| tetik dilimi|Fibonacci | 41 | 43 işlem · %44 kazanan · -4.5R | 39 işlem · %59 kazanan · +21.6R | **45 işlem · %47 kazanan · +18.8R** | 127 işlem · %50 kazanan · +36.0R |
| tetik dilimi kural|Önceki dönem|önceki gün CLOSE | 17 | 51 işlem · %47 kazanan · -2.6R | 44 işlem · %55 kazanan · +19.1R | **48 işlem · %44 kazanan · +10.5R** | 143 işlem · %48 kazanan · +27.1R |
| bağlam kural|seviye Önceki dönem|önceki hafta HIGH | 20 | 50 işlem · %46 kazanan · -2.9R | 43 işlem · %56 kazanan · +18.9R | **45 işlem · %47 kazanan · +20.1R** | 138 işlem · %49 kazanan · +36.0R |
| piyasa|4h trend sinyale karşı | 67 | 30 işlem · %40 kazanan · -3.4R | 36 işlem · %56 kazanan · +19.3R | **33 işlem · %48 kazanan · +22.9R** | 99 işlem · %48 kazanan · +38.7R |
| piyasa|4h trend yukarı | 67 | 30 işlem · %40 kazanan · -3.4R | 36 işlem · %56 kazanan · +19.3R | **33 işlem · %48 kazanan · +22.9R** | 99 işlem · %48 kazanan · +38.7R |
| seviye|S/R flip · SFP fitil → 3.+ test | 10 | 52 işlem · %46 kazanan · -3.7R | 41 işlem · %56 kazanan · +19.3R | **53 işlem · %47 kazanan · +21.8R** | 146 işlem · %49 kazanan · +37.5R |
| fib|4h 0,786–0,886 | 12 | 50 işlem · %44 kazanan · -4.4R | 44 işlem · %57 kazanan · +18.7R | **52 işlem · %44 kazanan · +16.0R** | 146 işlem · %48 kazanan · +30.4R |

Keşifte en iyi veto: **tetik dilimi|Hacim profili** (keşif +5.6R). Son 1 yıl: 54 işlem · %46 kazanan · +20.7R → **50 işlem · %48 kazanan · +22.2R**; son 3 yıl: 154 işlem · %49 kazanan · +34.7R → 143 işlem · %50 kazanan · +41.7R.

## H (1h)

Bugün: keşif 77 işlem · %55 kazanan · +24.5R · **son 1 yıl 31 işlem · %52 kazanan · +11.5R** · son 3 yıl 108 işlem · %54 kazanan · +35.9R

| veto (varsa girme) | sinyal | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl |
|---|---|---|---|---|---|
| bağlam kural|4h Elliott|2. dalga sonu | 101 | 35 işlem · %54 kazanan · +16.5R | 30 işlem · %67 kazanan · +14.9R | **29 işlem · %48 kazanan · +9.2R** | 94 işlem · %56 kazanan · +40.5R |
| piyasa|sinyale gelen hareket > %6 | 24 | 34 işlem · %56 kazanan · +16.0R | 33 işlem · %61 kazanan · +12.3R | **28 işlem · %54 kazanan · +11.7R** | 95 işlem · %57 kazanan · +40.0R |
| seviye|S/R flip · SFP 2 mum → 4–20 mumda döndü | 14 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | **31 işlem · %52 kazanan · +11.5R** | 106 işlem · %56 kazanan · +39.0R |
| seviye|S/R flip · SFP 2 mum → 1h pivot | 40 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | **31 işlem · %55 kazanan · +11.9R** | 106 işlem · %57 kazanan · +39.4R |
| seviye|S/R flip · SFP 2 mum | 41 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | **31 işlem · %55 kazanan · +11.9R** | 106 işlem · %57 kazanan · +39.4R |
| bağlam kural|seviye Hacim profili|önceki hafta VWAP | 36 | 38 işlem · %55 kazanan · +16.2R | 34 işlem · %59 kazanan · +11.3R | **30 işlem · %53 kazanan · +12.5R** | 102 işlem · %56 kazanan · +40.1R |
| fib|1d <0,34 | 48 | 36 işlem · %56 kazanan · +15.4R | 33 işlem · %61 kazanan · +11.5R | **27 işlem · %44 kazanan · +5.4R** | 96 işlem · %54 kazanan · +32.3R |
| seviye|S/R flip · SFP 2 mum → sığ (<0,3 ATR) | 20 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %58 kazanan · +11.3R | **31 işlem · %55 kazanan · +11.9R** | 106 işlem · %56 kazanan · +38.4R |
| seviye|S/R flip · SFP 2 mum → 2. test | 25 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %58 kazanan · +11.3R | **31 işlem · %52 kazanan · +11.5R** | 106 işlem · %55 kazanan · +38.0R |
| seviye|S/R flip · SFP 2 mum → 3.+ test | 17 | 39 işlem · %54 kazanan · +15.2R | 37 işlem · %59 kazanan · +11.3R | **31 işlem · %55 kazanan · +11.9R** | 107 işlem · %56 kazanan · +38.3R |
| seviye|S/R flip · SFP 2 mum → orta (0,3–1 ATR) | 22 | 39 işlem · %54 kazanan · +15.2R | 37 işlem · %59 kazanan · +11.3R | **31 işlem · %52 kazanan · +11.5R** | 107 işlem · %55 kazanan · +37.9R |
| tetik dilimi kural|Önceki dönem|önceki gün OPEN | 22 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %58 kazanan · +10.3R | **31 işlem · %52 kazanan · +11.5R** | 106 işlem · %55 kazanan · +37.0R |

Keşifte en iyi veto: **bağlam kural|4h Elliott|2. dalga sonu** (keşif +6.9R). Son 1 yıl: 31 işlem · %52 kazanan · +11.5R → **29 işlem · %48 kazanan · +9.2R**; son 3 yıl: 108 işlem · %54 kazanan · +35.9R → 94 işlem · %56 kazanan · +40.5R.
