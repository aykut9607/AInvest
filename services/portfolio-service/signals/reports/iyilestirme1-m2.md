# İyileştirme 1: M2 golden'ın çıkış planı

Diagnosis of today's plan (4h legs >= 8.7 %, fills 0.64 / 0.786, stop the average +/- 2.5 %, 25 % at the day's VWAP then stop to the average, the rest at 0.382): how every trade ended (stop, stop after a profit, target, the leg changed, the setup's life) and the average R of each. Then a small set of exit-plan variants (`m2_rules.fib_setups` options), alone and inside the algorithm (the M2 golden trades swapped, everything else unchanged). Accepted only if win rate AND total R rise in the last 3 years AND in the last year.

## Teşhis: bugünkü plan nasıl bitiyor

| çıkış | son 3 yıl: işlem · ort. R | son 1 yıl |
|---|---|---|
| leg changed | 1 · +1.91R | 0 · +0.00R |
| stop | 13 · -1.04R | 4 · -1.04R |
| stop after profit | 43 · +0.04R | 11 · +0.04R |
| target | 26 · +0.48R | 5 · +0.34R |

Kazanan ortalama +0.28R, kaybeden ortalama -0.57R (son 3 yıl, büyüklük hariç).

## Çeşitler

| çeşit | M2 golden 3 yıl | M2 golden 1 yıl | algoritma 3 yıl | kasa | algoritma 1 yıl | kasa |
|---|---|---|---|---|---|---|
| bugün | 83 · %71.1 · +3.1R | 20 · %70.0 · -3.3R | 414 · %54.6 · +120.6R | 3,201 $ | 124 · %54.8 · +42.0R | 1,501 $ |
| A: bacak değişince kapatma (taşı) | 83 · %71.1 · +3.2R | 20 · %70.0 · -3.3R | 414 · %54.6 · +120.7R | 3,205 $ | 124 · %54.8 · +42.0R | 1,501 $ |
| B: A + VWAP'ta erken kâr / stop ortalamaya yok | 83 · %60.2 · +14.3R | 20 · %55.0 · -1.3R | 414 · %52.4 · +131.8R | 3,560 $ | 124 · %52.4 · +44.0R | 1,528 $ |
| C: A + ikinci hedef bacak ucu (0) | 83 · %71.1 · +3.3R | 20 · %70.0 · -2.9R | 414 · %54.6 · +120.8R | 3,206 $ | 124 · %54.8 · +42.4R | 1,507 $ |
| D: A + B + C | 83 · %60.2 · +11.6R | 20 · %55.0 · +0.1R | 414 · %52.4 · +129.1R | 3,462 $ | 124 · %52.4 · +45.4R | 1,550 $ |
| E: A + stop %2 | 83 · %66.3 · -5.3R | 20 · %65.0 · -3.7R | 414 · %53.6 · +112.2R | 2,939 $ | 124 · %54.0 · +41.6R | 1,494 $ |
| F: A + VWAP kârı var, stop ortalamaya çekilmez | 83 · %60.2 · +7.8R | 20 · %55.0 · -2.2R | 414 · %52.4 · +125.3R | 3,349 $ | 124 · %52.4 · +43.1R | 1,517 $ |
| G: A + stop ortalamaya yolun yarısında | 83 · %62.7 · +5.5R | 20 · %60.0 · -2.0R | 414 · %52.9 · +123.0R | 3,275 $ | 124 · %53.2 · +43.3R | 1,520 $ |
