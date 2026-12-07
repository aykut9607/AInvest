# Adım 35: göreli büyük hesap süzgeci ve kurulum ağırlıkları

1. the big accounts' filter made RELATIVE: no v1 / H trade when the ratio is at or under the lower tercile of its own last 30 days (`filters.ls_top_low`, variant D of `combine4.algorithm_trades`), instead of the fixed level 1.351 that removed 65-69 % of the old years' signals. Not tuned: the same "lower tercile" as the fixed cut, only measured against the recent past. 2. the setup weights of the live engine (algo.WEIGHT: v1 / H / HL 1.5, M2 golden 0.81, M1 Monday 0.5) against two simple alternatives: all equal (1.0), and v1 / H lowered to 1.0 (the two setups that do not hold on the old years) with the others as now. Both on the old data (2020-09 .. 2023-11, never used to choose anything before step 34) and on the research years (last 3 / last 1). Account rehearsal of `prova_final` (1,000 $ at each period's start); every row at the drawdown of today's algorithm (C, today's weights, risk 1.52 %) in that period, by bisection on the risk, so the money is comparable.

## Kurulum kurulum (süzgeç değişince)

| kurulum | dönem | C (sabit eşik) | D (göreli eşik) |
|---|---|---|---|
| v1 | eski veri (09.2020 – 11.2023) | 32 · %37.5 · -0.7R | 43 · %37.2 · -2.0R |
| v1 | araştırma son 3 yıl | 47 · %72.3 · +40.3R | 39 · %79.5 · +40.2R |
| v1 | araştırma son 1 yıl | 16 · %68.8 · +17.5R | 11 · %81.8 · +13.6R |
| H | eski veri (09.2020 – 11.2023) | 39 · %46.2 · +1.2R | 57 · %31.6 · -11.5R |
| H | araştırma son 3 yıl | 66 · %60.0 · +32.6R | 68 · %62.7 · +33.7R |
| H | araştırma son 1 yıl | 20 · %57.9 · +13.3R | 18 · %64.7 · +15.1R |
| HL | eski veri (09.2020 – 11.2023) | 16 · %43.8 · +7.8R | 16 · %43.8 · +7.8R |
| HL | araştırma son 3 yıl | 14 · %64.3 · +8.7R | 14 · %64.3 · +8.7R |
| HL | araştırma son 1 yıl | 8 · %62.5 · +4.3R | 8 · %62.5 · +4.3R |
| M2 golden | eski veri (09.2020 – 11.2023) | 118 · %54.2 · +4.2R | 118 · %54.2 · +4.2R |
| M2 golden | araştırma son 3 yıl | 72 · %59.7 · +13.4R | 72 · %59.7 · +13.4R |
| M2 golden | araştırma son 1 yıl | 16 · %56.2 · +1.2R | 16 · %56.2 · +1.2R |
| M1 Pazartesi | eski veri (09.2020 – 11.2023) | 68 · %56.4 · +12.0R | 68 · %56.4 · +12.0R |
| M1 Pazartesi | araştırma son 3 yıl | 54 · %61.5 · +7.8R | 54 · %61.5 · +7.8R |
| M1 Pazartesi | araştırma son 1 yıl | 14 · %85.7 · +2.5R | 14 · %85.7 · +2.5R |

## Toplam ve kasa (her dönemde bugünkü algoritmanın en büyük düşüşünde)

| süzgeç · ağırlık | eski veri (09.2020 – 11.2023): işlem · kazanma · R | risk · kasa | araştırma son 3 yıl: işlem · kazanma · R | risk · kasa | araştırma son 1 yıl: işlem · kazanma · R | risk · kasa |
|---|---|---|---|---|---|---|
| C (sabit eşik) · bugünkü ağırlık | 273 · %50.4 · +24.6R | %1.52 · **1,292 $** | 253 · %62.9 · +102.9R | %1.52 · **7,072 $** | 74 · %63.6 · +38.8R | %1.52 · **2,172 $** |
| C (sabit eşik) · hepsi eşit (1,0) | 273 · %50.4 · +24.6R | %1.87 · **1,387 $** | 253 · %62.9 · +102.9R | %2.02 · **6,711 $** | 74 · %63.6 · +38.8R | %2.02 · **2,085 $** |
| C (sabit eşik) · v1 / H 1,0, diğerleri bugünkü | 273 · %50.4 · +24.6R | %1.94 · **1,387 $** | 253 · %62.9 · +102.9R | %2.03 · **6,762 $** | 74 · %63.6 · +38.8R | %2.03 · **2,106 $** |
| D (göreli eşik) · bugünkü ağırlık | 302 · %46.5 · +10.5R | %1.06 · **965 $** | 247 · %64.7 · +103.9R | %1.72 · **9,346 $** | 67 · %67.8 · +36.6R | %1.72 · **2,296 $** |
| D (göreli eşik) · hepsi eşit (1,0) | 302 · %46.5 · +10.5R | %1.37 · **1,091 $** | 247 · %64.7 · +103.9R | %2.20 · **7,973 $** | 67 · %67.8 · +36.6R | %2.52 · **2,377 $** |
| D (göreli eşik) · v1 / H 1,0, diğerleri bugünkü | 302 · %46.5 · +10.5R | %1.49 · **1,055 $** | 247 · %64.7 · +103.9R | %2.44 · **9,490 $** | 67 · %67.8 · +36.6R | %2.44 · **2,285 $** |

Hedef düşüş: eski veri (09.2020 – 11.2023) %22.2 · araştırma son 3 yıl %10.9 · araştırma son 1 yıl %10.9 (C, bugünkü ağırlık, risk %1,52).
R sütunu ağırlıksız işlemlerin toplamı (ağırlık yalnız kasayı değiştirir).
