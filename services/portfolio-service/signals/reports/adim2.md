# Adım 2: hem toplam R hem kazanma oranı artmalı

Starting point: the engine's setups (signals/live/v1.py): v1 with the volume-profile veto (step 1), H; each alone, one trade at a time with the real exit, the far plan. Two kinds of change, per setup, for every tag of the tables (known at the signal's close): filter   ŞART (only with the tag) or VETO (not with the tag), applied before the one-trade-at-a-time selection plan     with the tag, another take-profit plan (signals/divergence/plan_per_setup.PLANS); without it, the far plan A candidate must raise the total R AND the win rate (net R > 0) in BOTH years of keşif and keep at least MIN_KEEP trades; the best is the one with the largest keşif R gain. Shown: the last year and the last three years.

## v1 (15m, hacim profili vetosuyla)

Bugün: keşif 93 işlem · %51 kazanan · +19.6R · **son 1 yıl 50 işlem · %48 kazanan · +22.2R** · son 3 yıl 143 işlem · %50 kazanan · +41.7R

Ölçütü geçen değişiklik: 12

| değişiklik | koşul | sinyal | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl |
|---|---|---|---|---|---|---|
| ŞART | piyasa|funding ≤ %0,01 | 142 | 39 işlem · %51 kazanan · +7.0R | 33 işlem · %58 kazanan · +20.5R | **44 işlem · %45 kazanan · +19.8R** | 116 işlem · %51 kazanan · +47.3R |
| VETO | seviye|S/R flip · SFP fitil → 4–20 mumda döndü | 16 | 47 işlem · %47 kazanan · +1.3R | 39 işlem · %59 kazanan · +22.6R | **49 işlem · %47 kazanan · +20.8R** | 135 işlem · %50 kazanan · +44.7R |
| VETO | bağlam kural|seviye Hacim profili|önceki hafta POC | 12 | 47 işlem · %49 kazanan · +2.7R | 40 işlem · %57 kazanan · +20.3R | **45 işlem · %44 kazanan · +11.0R** | 132 işlem · %50 kazanan · +33.9R |
| plan: B | piyasa|funding > %0,01 | 12 | 50 işlem · %50 kazanan · +2.0R | 43 işlem · %58 kazanan · +20.6R | **50 işlem · %48 kazanan · +22.2R** | 143 işlem · %52 kazanan · +44.8R |
| plan: yakın | piyasa|4h trend sinyale karşı | 60 | 51 işlem · %51 kazanan · +1.9R | 43 işlem · %58 kazanan · +20.7R | **51 işlem · %51 kazanan · +23.9R** | 145 işlem · %53 kazanan · +46.5R |
| plan: yakın | piyasa|4h trend yukarı | 60 | 51 işlem · %51 kazanan · +1.9R | 43 işlem · %58 kazanan · +20.7R | **51 işlem · %51 kazanan · +23.9R** | 145 işlem · %53 kazanan · +46.5R |
| VETO | tetik dilimi kural|Önceki dönem|önceki gün CLOSE | 14 | 48 işlem · %48 kazanan · +1.6R | 41 işlem · %56 kazanan · +21.0R | **45 işlem · %47 kazanan · +12.3R** | 134 işlem · %50 kazanan · +34.8R |
| plan: yakın | seviye|S/R flip · SFP fitil → 4–20 mumda döndü | 16 | 51 işlem · %49 kazanan · +1.9R | 44 işlem · %57 kazanan · +20.6R | **50 işlem · %48 kazanan · +20.4R** | 145 işlem · %51 kazanan · +42.8R |
| plan: yakın | piyasa|seans ABD (13–21) | 78 | 52 işlem · %48 kazanan · +1.7R | 45 işlem · %60 kazanan · +20.7R | **50 işlem · %52 kazanan · +14.4R** | 147 işlem · %53 kazanan · +36.8R |
| VETO | bağlam kural|seviye Önceki dönem|önceki hafta HIGH | 16 | 47 işlem · %47 kazanan · +1.2R | 40 işlem · %57 kazanan · +20.7R | **42 işlem · %48 kazanan · +20.4R** | 129 işlem · %50 kazanan · +42.3R |
| plan: B | seviye|S/R flip · test (değmeden) → 15m pivot | 30 | 50 işlem · %48 kazanan · +0.6R | 43 işlem · %58 kazanan · +21.1R | **50 işlem · %50 kazanan · +20.8R** | 143 işlem · %52 kazanan · +42.5R |
| plan: B | fib|1d >1,13 | 39 | 50 işlem · %50 kazanan · +1.3R | 43 işlem · %58 kazanan · +20.2R | **50 işlem · %50 kazanan · +22.3R** | 143 işlem · %52 kazanan · +43.8R |

Keşifte en iyi: **ŞART · piyasa|funding ≤ %0,01**. Son 1 yıl: 50 işlem · %48 kazanan · +22.2R → **44 işlem · %45 kazanan · +19.8R** (son yılda TUTMUYOR); son 3 yıl: 143 işlem · %50 kazanan · +41.7R → 116 işlem · %51 kazanan · +47.3R.

## H (1h)

Bugün: keşif 77 işlem · %55 kazanan · +24.5R · **son 1 yıl 31 işlem · %52 kazanan · +11.5R** · son 3 yıl 108 işlem · %54 kazanan · +35.9R

Ölçütü geçen değişiklik: 14

| değişiklik | koşul | sinyal | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl |
|---|---|---|---|---|---|---|
| VETO | bağlam kural|4h Elliott|2. dalga sonu | 101 | 35 işlem · %54 kazanan · +16.5R | 30 işlem · %67 kazanan · +14.9R | **29 işlem · %48 kazanan · +9.2R** | 94 işlem · %56 kazanan · +40.5R |
| VETO | piyasa|sinyale gelen hareket > %6 | 24 | 34 işlem · %56 kazanan · +16.0R | 33 işlem · %61 kazanan · +12.3R | **28 işlem · %54 kazanan · +11.7R** | 95 işlem · %57 kazanan · +40.0R |
| VETO | seviye|S/R flip · SFP 2 mum → 4–20 mumda döndü | 14 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | **31 işlem · %52 kazanan · +11.5R** | 106 işlem · %56 kazanan · +39.0R |
| VETO | seviye|S/R flip · SFP 2 mum → 1h pivot | 40 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | **31 işlem · %55 kazanan · +11.9R** | 106 işlem · %57 kazanan · +39.4R |
| VETO | seviye|S/R flip · SFP 2 mum | 41 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %61 kazanan · +12.3R | **31 işlem · %55 kazanan · +11.9R** | 106 işlem · %57 kazanan · +39.4R |
| VETO | bağlam kural|seviye Hacim profili|önceki hafta VWAP | 36 | 38 işlem · %55 kazanan · +16.2R | 34 işlem · %59 kazanan · +11.3R | **30 işlem · %53 kazanan · +12.5R** | 102 işlem · %56 kazanan · +40.1R |
| VETO | fib|1d <0,34 | 48 | 36 işlem · %56 kazanan · +15.4R | 33 işlem · %61 kazanan · +11.5R | **27 işlem · %44 kazanan · +5.4R** | 96 işlem · %54 kazanan · +32.3R |
| VETO | seviye|S/R flip · SFP 2 mum → sığ (<0,3 ATR) | 20 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %58 kazanan · +11.3R | **31 işlem · %55 kazanan · +11.9R** | 106 işlem · %56 kazanan · +38.4R |
| VETO | seviye|S/R flip · SFP 2 mum → 2. test | 25 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %58 kazanan · +11.3R | **31 işlem · %52 kazanan · +11.5R** | 106 işlem · %55 kazanan · +38.0R |
| VETO | seviye|S/R flip · SFP 2 mum → 3.+ test | 17 | 39 işlem · %54 kazanan · +15.2R | 37 işlem · %59 kazanan · +11.3R | **31 işlem · %55 kazanan · +11.9R** | 107 işlem · %56 kazanan · +38.3R |
| VETO | seviye|S/R flip · SFP 2 mum → orta (0,3–1 ATR) | 22 | 39 işlem · %54 kazanan · +15.2R | 37 işlem · %59 kazanan · +11.3R | **31 işlem · %52 kazanan · +11.5R** | 107 işlem · %55 kazanan · +37.9R |
| plan: koşucu | piyasa|oynaklık normal | 179 | 39 işlem · %54 kazanan · +14.2R | 36 işlem · %58 kazanan · +11.9R | **30 işlem · %53 kazanan · +14.8R** | 105 işlem · %55 kazanan · +40.9R |
| VETO | tetik dilimi kural|Önceki dönem|önceki gün OPEN | 22 | 39 işlem · %54 kazanan · +15.2R | 36 işlem · %58 kazanan · +10.3R | **31 işlem · %52 kazanan · +11.5R** | 106 işlem · %55 kazanan · +37.0R |
| plan: B | piyasa|seans Avrupa (08–13) | 100 | 41 işlem · %54 kazanan · +14.5R | 40 işlem · %57 kazanan · +10.6R | **31 işlem · %61 kazanan · +15.6R** | 112 işlem · %57 kazanan · +40.7R |

Keşifte en iyi: **VETO · bağlam kural|4h Elliott|2. dalga sonu**. Son 1 yıl: 31 işlem · %52 kazanan · +11.5R → **29 işlem · %48 kazanan · +9.2R** (son yılda TUTMUYOR); son 3 yıl: 108 işlem · %54 kazanan · +35.9R → 94 işlem · %56 kazanan · +40.5R.
