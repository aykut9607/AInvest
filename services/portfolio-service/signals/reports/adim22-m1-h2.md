# Adım 22: M1 ve ikinci H yuvası

M1 (the audit: M1 does not beat a coin flip with its own geometry, +2.5 points, p 0.33): a) M1 out; b) M1 only with our 15m RSI / CVD divergence at the wick (the step-18 flag already in the rule, no new search): first: does that subgroup beat the coin flip (same side, stop and TP1 distance, 20 random 15m closes each)? H second slot (298 H signals in 3 years, 71 traded: the slot was busy): first: how many signals belong to the same top (within 12 h of the previous H signal); then: two H trades may be open at once (`replay.play(capacity={"H": 2})`). Acceptance (since step 4): the win rate AND the total R must rise in the last 3 years AND in the last year. Win rate on trades that ended decisively (|R| > 0.1, the audit's measure); M2's two halves count as one trade.

## 1. M1: uyumsuzluklu alt grup yazı turadan iyi mi?

| M1 grubu (son 3 yıl, plan) | plan | TP1'e stoptan önce | yazı tura | fark | p |
|---|---|---|---|---|---|
| hepsi | 74 | %59.5 | %57.9 | +1.6 puan | 0.390 |
| uyumsuzluklu (2 kat) | 19 | %63.2 | %59.5 | +3.7 puan | 0.372 |
| uyumsuzluksuz | 55 | %58.2 | %57.2 | +0.9 puan | 0.444 |

## 2. H sinyalleri: kaç ayrı tepe?

Son 3 yılda 300 H sinyali; bir öncekinden 12 saat içinde olan 121, yani **179 ayrı tepe** (aradaki süre medyanı 19 saat).

## 3. Kasa provası (canlı kod, 1.000 $, %1,25 risk)

| çeşit | son 3 yıl: işlem · sonuçlanan · kazanma · R · kasa · düşüş | son 1 yıl | ölçüt |
|---|---|---|---|---|
| bugün | 316 · 274 · %59.5 · +108.2R · **3,641 $** · %7.9 (H 71 · +38.5R) | 93 · 81 · %60.5 · +37.6R · **1,564 $** · %7.9 (H 21 · +13.8R) | — |
| a) M1 yok | 242 · 241 · %60.6 · +102.9R · **3,425 $** · %8.2 (H 71 · +38.5R) | 74 · 73 · %58.9 · +35.2R · **1,521 $** · %8.2 (H 21 · +13.8R) | geçmedi |
| b) M1 yalnız uyumsuzluklu | 261 · 246 · %59.8 · +108.9R · **3,677 $** · %8.2 (H 71 · +38.5R) | 77 · 74 · %58.1 · +35.0R · **1,516 $** · %8.2 (H 21 · +13.8R) | geçmedi |
| c) H iki yuva | 370 · 328 · %59.1 · +131.9R · **4,723 $** · %11.7 (H 125 · +62.1R) | 110 · 98 · %59.2 · +45.8R · **1,712 $** · %11.7 (H 38 · +22.0R) | geçmedi |
| a + c | 296 · 295 · %60.0 · +126.6R · **4,437 $** · %12.8 (H 125 · +62.1R) | 91 · 90 · %57.8 · +43.5R · **1,663 $** · %12.8 (H 38 · +22.0R) | geçmedi |
| b + c | 315 · 300 · %59.3 · +132.6R · **4,765 $** · %12.8 (H 125 · +62.1R) | 94 · 91 · %57.1 · +43.3R · **1,658 $** · %12.8 (H 38 · +22.0R) | geçmedi |
| bugün, risk %1,85 (c ile aynı düşüş) | 316 · 274 · %59.5 · +107.1R · **6,380 $** · %11.6 (H 71 · +38.5R) | 93 · 81 · %60.5 · +37.6R · **1,912 $** · %11.6 (H 21 · +13.8R) | geçmedi |

R = her çeşidin kendi işlem başı riski birim: risk çeşidinin işlemleri ve R'si bugünküyle aynı, farkı yalnız kasa ve düşüş gösterir (ölçüt sütunu orada anlamsız).
