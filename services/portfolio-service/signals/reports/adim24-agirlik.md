# Adım 24: kaybettiren kurulum var mı; kurulum başına risk

A. Is a setup losing? Research trades (combine4.algorithm_trades), each of the last 3 years separately and by direction. Losing = negative R over the 3 years, or negative in at least 2 of the 3 years. B. Risk by setup. Weights fixed from the DISCOVERY years only (the first 2 of the 3), so the last year is a clean test: W1 v1 x 1.5 (the setup with the highest win rate and the largest edge over a coin flip in the audit), the rest x 1 W2 weight = the setup's mean R per trade in the discovery years / the mean of all trades, clipped to [0.5, 1.5] Fair comparison: the live code's replay (algo.build + replay.play), every variant scaled (plan.ALGO_RISK) to the SAME largest drawdown as today's 1.85 % uniform risk; a weighting is worth it only if it ends with more money at that drawdown, in the last 3 years AND the last year. (A weighting that only raises the risk is the same as raising the risk of everything.)

## A. Yıl yıl (araştırma: işlem · kazanma (sonuçlanan) · R)

| kurulum | yön | 1. yıl | 2. yıl | 3. yıl (son) | 3 yıl | kaybettiren mi |
|---|---|---|---|---|---|---|
| v1 | hepsi | 19 · %63 · +8.2R | 28 · %57 · +13.3R | 22 · %68 · +21.4R | 69 · %62 · +42.9R | hayır |
| H | hepsi | 18 · %56 · +10.8R | 32 · %62 · +13.6R | 21 · %60 · +13.7R | 71 · %60 · +38.1R | hayır |
| HL | hepsi | 4 · %75 · +1.7R | 4 · %50 · +2.2R | 10 · %50 · +2.2R | 18 · %56 · +6.0R | hayır |
| M1 Pazartesi | hepsi | 32 · %38 · +0.9R | 23 · %50 · +1.7R | 19 · %75 · +2.2R | 74 · %52 · +4.7R | hayır |
| M1 Pazartesi | long | 14 · %40 · -2.7R | 12 · %33 · -0.4R | 12 · %71 · +0.2R | 38 · %50 · -2.9R | **evet** |
| M1 Pazartesi | short | 18 · %38 · +3.6R | 11 · %67 · +2.1R | 7 · %100 · +1.9R | 36 · %53 · +7.6R | hayır |
| M2 golden | hepsi | 31 · %61 · +5.5R | 32 · %62 · +10.1R | 19 · %53 · -2.5R | 83 · %60 · +14.3R | hayır |
| M2 golden | long | 16 · %69 · +5.2R | 14 · %64 · +5.5R | 8 · %50 · -0.1R | 38 · %63 · +10.5R | hayır |
| M2 golden | short | 15 · %53 · +0.3R | 18 · %61 · +4.7R | 11 · %55 · -2.4R | 45 · %58 · +3.8R | hayır |

## B. Kurulum başına risk, aynı en büyük düşüşte

W2 ağırlıkları (ilk 2 yılın işlem başı R'si / hepsinin ortalaması, 0,5–1,5): v1 × 1.50, H × 1.50, HL × 1.50, M1 Pazartesi × 0.50, M2 golden × 0.81.

| çeşit | son 3 yıl: eşit %1,85'in düşüşünde risk · kasa | son 1 yıl: aynı | ölçüt |
|---|---|---|---|
| eşit (bugün) | %1.85 · **6,124 $** (düşüş %11.2) | %1.89 · **1,963 $** (düşüş %10.4) | — |
| W1: v1 × 1,5 | %1.63 · **6,865 $** (düşüş %11.3) | %1.45 · **1,914 $** (düşüş %10.4) | geçmedi |
| W2: keşif beklentisine göre | %1.52 · **7,682 $** (düşüş %11.2) | %1.45 · **2,092 $** (düşüş %10.4) | geçti |

Hedef düşüş: son 3 yıl %11.2, son yıl %10.3 (bugünkü eşit %1,85). Risk her çeşitte o düşüşe ulaşacak kadar ölçeklendi (ikiye bölme, 9 adım); W'li kurulumun riski = gösterilen risk × ağırlığı (en çok %3).
