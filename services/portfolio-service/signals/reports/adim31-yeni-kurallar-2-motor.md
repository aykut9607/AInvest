# Adım 31: ikinci tur araştırma kuralları algoritmaya eklenince (aynı en büyük düşüşte)

N-25 rejection wick bad -> skipped N-28 against the daily trend good -> x 1.5 N-16 retail crowd good -> x 1.5 N-18 7-day extreme bad -> skipped N-25 + N-28 together Tags from each live plan (step 30's `features2`, thresholds from the discovery part of the plans). The live code's replay, every variant scaled (plan.ALGO_RISK) to today's largest drawdown; kept only with more money in the last 3 years AND the last year (a skip also needs a higher win rate). Luck control for every variant that passes on money: the same number of plans dropped / weighted at random (12 draws per period).

| çeşit | plan (atılan / büyütülen) | son 3 yıl: risk · kasa · kazanma | son 1 yıl: risk · kasa · kazanma | ölçüt |
|---|---|---|---|---|
| bugün | 0 / 0 | %1.52 · **7,690 $** (düşüş %11.2) · %59.1 | %1.52 · **2,162 $** (düşüş %10.8) · %60.5 | — |
| N25 Ret fitili (atla) | 149 / 0 | %1.79 · **9,478 $** (düşüş %11.2) · %61.5 | %1.73 · **2,431 $** (düşüş %10.9) · %63.1 | geçti |
| N28 Günlük trende karşı (× 1,5) | 0 / 275 | %1.04 · **5,749 $** (düşüş %11.2) · %59.1 | %1.56 · **2,355 $** (düşüş %10.8) · %60.5 | geçmedi |
| N16 Küçük hesaplar kalabalık, büyükler değil (× 1,5) | 0 / 49 | %1.45 · **8,160 $** (düşüş %11.2) · %59.1 | %1.52 · **2,269 $** (düşüş %10.8) · %60.5 | geçti |
| N18 7 günün ucu (atla) | 77 / 0 | %1.46 · **7,453 $** (düşüş %11.3) · %61.1 | %1.67 · **2,455 $** (düşüş %10.9) · %63.9 | geçmedi |
| N25 atla + N28 × 1,5 | 149 / 216 | %1.60 · **9,630 $** (düşüş %11.2) · %61.5 | %1.46 · **2,251 $** (düşüş %10.8) · %63.1 | geçti |

Şans kontrolü (rastgele aynı sayıda plan atılıp / büyütülünce kasa en az bu kadar):

| çeşit | son 3 yıl | son 1 yıl |
|---|---|---|
| N25 Ret fitili (atla) | **1 / 12** | **1 / 12** |
| N16 Küçük hesaplar kalabalık, büyükler değil (× 1,5) | **3 / 12** | **1 / 12** |
| N25 atla + N28 × 1,5 | **0 / 12** | **1 / 12** |

Hedef düşüş: son 3 yıl %11.2, son yıl %10.8 (ALGO_RISK %1.52).
