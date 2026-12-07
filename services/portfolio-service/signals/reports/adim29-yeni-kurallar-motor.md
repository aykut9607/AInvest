# Adım 29: araştırma kuralları algoritmaya eklenince (aynı en büyük düşüşte)

N-05 trapped positions bad -> skipped N-07 high volatility good -> x 1.5 N-08 stretch bad -> skipped N-09 US open good -> x 1.5 N-12 top-trader crowd bad -> skipped N-13 previous day level bad -> skipped all the six together The tags are computed from each live plan (step 28's `features`, thresholds from the discovery part of the plans). The live code's replay, every variant scaled (plan.ALGO_RISK) to today's largest drawdown; kept only with more money in the last 3 years AND the last year (a skip also needs a higher win rate). Luck control for "all": the same numbers of plans dropped / weighted at random (8 draws, 3 years).

| çeşit | plan (atılan / büyütülen) | son 3 yıl: risk · kasa · kazanma | son 1 yıl: risk · kasa · kazanma | ölçüt |
|---|---|---|---|---|
| bugün | 0 / 0 | %1.52 · **7,690 $** (düşüş %11.2) · %59.1 | %1.52 · **2,162 $** (düşüş %10.8) · %60.5 | — |
| N05 Sıkışan pozisyon (atla) | 122 / 0 | %1.82 · **9,751 $** (düşüş %11.2) · %58.1 | %3.49 · **2,782 $** (düşüş %10.0) · %59.4 | geçmedi |
| N07 Oynaklık rejimi (yüksek) (× 1,5) | 0 / 86 | %1.28 · **6,252 $** (düşüş %11.2) · %59.1 | %1.52 · **2,176 $** (düşüş %10.8) · %60.5 | geçmedi |
| N08 Gerilme (atla) | 182 / 0 | %1.50 · **6,479 $** (düşüş %11.3) · %60.0 | %1.44 · **1,991 $** (düşüş %10.8) · %58.5 | geçmedi |
| N09 ABD açılışı (× 1,5) | 0 / 111 | %1.42 · **8,527 $** (düşüş %11.2) · %59.1 | %1.39 · **2,226 $** (düşüş %10.8) · %60.5 | geçti |
| N12 Büyük oyuncu kalabalığı (atla) | 144 / 0 | %1.60 · **6,432 $** (düşüş %11.2) · %60.4 | %1.74 · **1,911 $** (düşüş %10.8) · %62.5 | geçmedi |
| N13 Önceki gün seviyesi (atla) | 275 / 0 | %0.91 · **3,075 $** (düşüş %11.3) · %60.9 | %0.88 · **1,453 $** (düşüş %10.9) · %57.7 | geçmedi |
| altısı birlikte | 402 / 46 | %1.17 · **3,698 $** (düşüş %11.2) · %64.1 | %1.12 · **1,470 $** (düşüş %10.8) · %56.7 | geçmedi |

Şans kontrolü ('altısı birlikte', son 3 yıl): rastgele 402 plan atılıp 46 plan × 1,5 yapıldığında kasa en az bu kadar: **0 / 8**.

Hedef düşüş: son 3 yıl %11.2, son yıl %10.8 (ALGO_RISK %1.52).
