# İyileştirme 2: M1 Pazartesi'nin kazanma oranı

Diagnosis of today's plan (range >= 3 %, first deviation 1.114-1.214, stop >= 1.5 %, entries Tuesday-Thursday): how every trade ended (stop, break-even before TP1, stop after TP1, TP3, week end). Then a few variants, alone and inside the algorithm (step-18 algorithm with improvement 1 = M2 golden plan B; the M1 Monday trades swapped, everything else unchanged). Accepted only if win rate AND total R rise in the last 3 years AND in the last year.

## Teşhis: bugünkü plan nasıl bitiyor

| çıkış | son 3 yıl: işlem · ort. R | son 1 yıl |
|---|---|---|
| TP3 | 9 · +1.85R | 2 · +1.58R |
| break-even before TP1 | 34 · -0.09R | 9 · -0.08R |
| stop | 11 · -1.07R | 1 · -1.07R |
| stop after TP1 | 19 · +0.33R | 7 · +0.27R |
| week end | 1 · +0.69R | 0 · +0.00R |

Kazanan ortalama +0.92R, kaybeden ortalama -0.31R; −0,25R ile 0 arası (başa baş, kayıp sayılan) 35 işlem.

## Çeşitler

| çeşit | M1 3 yıl | M1 1 yıl | algoritma 3 yıl | kasa | algoritma 1 yıl | kasa |
|---|---|---|---|---|---|---|
| V0 bugün | 74 · %35.1 · +16.5R | 19 · %47.4 · +3.4R | 309 · %54.7 · +121.3R | 3,241 $ | 89 · %57.3 · +41.0R | 1,490 $ |
| V1 aralığa dönünce stop girişe çekilmez (yalnız TP1'de) | 74 · %55.4 · +3.3R | 19 · %68.4 · -0.8R | 309 · %59.5 · +108.1R | 2,832 $ | 89 · %61.8 · +36.8R | 1,428 $ |
| V2 stop girişe çekilince %0,15 kârda | 74 · %62.2 · +4.7R | 19 · %73.7 · +2.2R | 309 · %61.2 · +109.5R | 2,889 $ | 89 · %62.9 · +39.8R | 1,472 $ |
| V3 V1 + V2 | 74 · %55.4 · -0.3R | 19 · %68.4 · -0.2R | 309 · %59.5 · +104.5R | 2,734 $ | 89 · %61.8 · +37.4R | 1,436 $ |
| V4 yalnız uyumsuzluklu işlemler | 19 · %26.3 · +15.6R | 3 · %33.3 · +0.3R | 254 · %58.3 · +120.3R | 3,216 $ | 73 · %58.9 · +38.0R | 1,446 $ |
| V5 Pazartesi aralığı ≥ %4 | 45 · %33.3 · +11.4R | 8 · %50.0 · -0.2R | 280 · %56.4 · +116.2R | 3,084 $ | 78 · %59.0 · +37.4R | 1,438 $ |
