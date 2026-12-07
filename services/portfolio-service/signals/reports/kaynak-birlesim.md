# Kaynak kuralları bizim algoritmada

A. As confirmations on our divergence setups (v1 15m short, H 1h short + 30m CVD, HL 1h long; research trades, far plan, one at a time). Tags at the signal candle: kesişim     1+ other level within 1 ATR(15m) of the signal's extreme (M3-13, shared levels) seans       the signal sweeps the day's Asia (00–08 UTC) high (short) / low (long) during London–NY (08–20 UTC) (M1-02) pazartesi   the extreme sits in the Monday range's 1.114–1.3 extension, range >= 3 %, Tuesday–Sunday (M1-32) golden      the signal is in the 0.618–0.886 pullback of an active 4h leg >= 8.7 % in the trade's direction (M2-10) oi          short: price up over the last 4 h with OI not up; long: price down with OI down (M1-35) Each: trades with / without the tag, and the setup's total if the tag were REQUIRED (Aykut's criterion: total R AND win rate up in the last 3 years AND the last year). B. As separate setups next to v1 + H + HL: M2 golden + 0.786 (4h, legs >= 8.7 %) and M1 Monday range (range >= 3 %, stop >= 1.5 %); R-unit trade lists added together (each its own slot).

Hücre: işlem · net kazanan · toplam R. Ölçüt: şart koşulunca son 3 yıl VE son 1 yıl, hem R hem kazanma artmalı.

## v1 (15m short)

Bugün: son 3 yıl 138 · %54 · +51.4R · son 1 yıl 47 · %53 · +23.9R

| onay | etiketli (3 yıl) | etiketsiz (3 yıl) | etiketli (son 1 yıl) | şart koşulursa ölçüt |
|---|---|---|---|---|
| kesişim | 69 · %57 · +28.3R | 69 · %52 · +23.0R | 28 · %54 · +17.5R | – |
| seans | 6 · %33 · -3.5R | 132 · %55 · +54.9R | 1 · %0 · -1.0R | – |
| pazartesi | 4 · %100 · +3.9R | 134 · %53 · +47.4R | 1 · %100 · +1.7R | – |
| golden | 10 · %40 · -1.1R | 128 · %55 · +52.4R | 3 · %100 · +5.1R | – |
| oi | 6 · %50 · +1.4R | 132 · %55 · +50.0R | 1 · %0 · -1.1R | – |
| en az 1 onay | 79 · %58 · +31.6R | 59 · %49 · +19.8R | 30 · %57 · +21.1R | – |
| en az 2 onay | 14 · %36 · -1.8R | 124 · %56 · +53.2R | 4 · %50 · +1.1R | – |

## H (1h short)

Bugün: son 3 yıl 107 · %54 · +39.0R · son 1 yıl 31 · %52 · +14.0R

| onay | etiketli (3 yıl) | etiketsiz (3 yıl) | etiketli (son 1 yıl) | şart koşulursa ölçüt |
|---|---|---|---|---|
| kesişim | 64 · %48 · +14.8R | 43 · %63 · +24.2R | 18 · %50 · +8.5R | – |
| seans | 26 · %62 · +14.7R | 81 · %52 · +24.3R | 7 · %43 · +1.6R | – |
| pazartesi | 2 · %100 · +2.3R | 105 · %53 · +36.7R | 1 · %100 · +1.9R | – |
| golden | 0 | 107 · %54 · +39.0R | 0 | – |
| oi | 29 · %55 · +13.1R | 78 · %54 · +25.9R | 7 · %86 · +8.7R | – |
| en az 1 onay | 83 · %51 · +26.3R | 24 · %67 · +12.7R | 23 · %52 · +10.1R | – |
| en az 2 onay | 31 · %52 · +9.2R | 76 · %55 · +29.8R | 8 · %62 · +6.2R | – |

## HL (1h long)

Bugün: son 3 yıl 38 · %50 · +9.0R · son 1 yıl 15 · %47 · +1.9R

| onay | etiketli (3 yıl) | etiketsiz (3 yıl) | etiketli (son 1 yıl) | şart koşulursa ölçüt |
|---|---|---|---|---|
| kesişim | 22 · %45 · +5.8R | 16 · %56 · +3.2R | 10 · %40 · -1.2R | – |
| seans | 4 · %25 · -0.3R | 34 · %53 · +9.3R | 3 · %33 · +0.8R | – |
| pazartesi | 1 · %0 · -1.1R | 37 · %51 · +10.1R | 0 | – |
| golden | 0 | 38 · %50 · +9.0R | 0 | – |
| oi | 12 · %67 · +9.4R | 26 · %42 · -0.4R | 7 · %57 · +3.9R | ✓ |
| en az 1 onay | 24 · %50 · +9.1R | 14 · %50 · -0.1R | 11 · %45 · +1.7R | – |
| en az 2 onay | 13 · %54 · +6.9R | 25 · %48 · +2.1R | 8 · %50 · +2.9R | – |

## B. Ayrı kurulum olarak (kendi yuvaları, R toplamı)

| algoritma | son 3 yıl | son 1 yıl |
|---|---|---|
| bugün: v1 + H + HL | 283 · %54 · +99.4R | 93 · %52 · +39.7R |
| + M2 golden | 366 · %59 · +105.3R | 113 · %56 · +39.0R |
| + M1 Pazartesi | 357 · %50 · +108.9R | 112 · %51 · +43.0R |
| + ikisi | 440 · %55 · +114.8R | 132 · %55 · +42.3R |

Kendi başlarına: M2 golden 83 · %76 · +5.9R (son yıl 20 · %75 · -0.8R); M1 Pazartesi 74 · %35 · +9.5R (son yıl 19 · %47 · +3.3R).
