# 4.4 algoritmasının denetimi (5 Ara 2026 gece)

A. Look-ahead (repaint) test. The live code and the research share the signal code, so "live = research" does not prove that a signal
   uses only the past. Here the data are cut at several dates; `algo.build` runs on the cut data; every plan decided by the cut must be
   identical (setup, side, time, entry, stop, first target) to the plan built from the full data. A plan that exists only in the full data
   (or differs) used candles after its decision.
B. Coin-flip baseline with the same geometry. For every plan: does price reach its first target (v1 / H / HL 1.5R, M1 TP1, M2 the 0.382
   target) before the stop, on 15m candles (a candle that holds both counts as the stop)? The same geometry (side, stop %, target %) is
   entered at 20 random 15m closes of the same 3 years. The difference is what the rule adds over a coin flip.

## B. Yazı tura karşılaştırması (aynı yön, aynı stop ve ilk hedef mesafesi)

Gerçek: kuralın girdiği an. Rastgele: aynı geometri, aynı 3 yılda 20 rastgele 15m kapanışı. Ölçü: ilk hedefe stoptan önce ulaşma (15m mumlar, aynı mumda ikisi = stop). M2 iki yarısı ayrı sayılır.

| kurulum | işlem | ilk hedef / stop (medyan) | gerçek: hedefe ulaşma | rastgele (yazı tura) | fark | p (tek yönlü) |
|---|---|---|---|---|---|---|
| H | 298 | 1.50 | %53.4 | %40.8 | +12.6 puan | 0.000 |
| HL | 25 | 1.50 | %56.0 | %39.3 | +16.7 puan | 0.044 |
| M1 Pazartesi | 74 | 0.77 | %59.5 | %56.9 | +2.5 puan | 0.329 |
| M2 golden | 134 | 1.04 | %52.2 | %44.1 | +8.1 puan | 0.030 |
| v1 | 84 | 1.50 | %61.9 | %37.3 | +24.6 puan | 0.000 |
| hepsi | 615 | 1.50 | %55.1 | %42.9 | +12.2 puan | 0.000 |
| hepsi, son 1 yıl | 194 | 1.50 | %52.6 | %42.8 | +9.8 puan | |

## C. Funding ve sonuç hesabı

- İşlem sonuçlarını iki ayrı kod hesaplıyor (araştırma simülasyonları ve canlı `manage.Position`); işlem işlem aynı (`canli-prova-karsilastirma.md`).
- Aynı 15m mumda stop ve hedef varsa ikisi de stopu önce sayıyor (temkinli). Stopun ötesinde açılan mum açılıştan doluyor.
- Funding provada yok. Ölçüldü (canlı kod, son 3 yıl, pozisyonun kalan payıyla): **+3,5R gelir** (H +1,7, v1 +0,9, M2 +0,8; HL 0).
  Shortlar pozitif funding alıyor. Hiçbir işlemin işareti değişmiyor; prova bu açıdan temkinli.

## D. Kazanma ölçüsü

Başa baş işlemler (|r| ≤ 0,1R; çoğu M1'in giriş + %0,15 kilidi) ne kazanç ne kayıp sayılırsa, sonuçlanan işlemlerde:

| kurulum | son 3 yıl: sonuçlanan · kazanma · ort. kazanan · ort. kaybeden | son 1 yıl |
|---|---|---|
| v1 | 69 · %62,3 · +1,65R · −1,09R | 22 · %68,2 · +1,93R · −1,08R |
| H | 70 · %60,0 · +1,61R · −1,05R | 20 · %60,0 · +1,84R · −1,05R |
| M2 golden | 83 · %60,2 · +0,93R · −1,04R | 20 · %55,0 · +0,88R · −1,04R |
| HL | 18 · %55,6 · +1,44R · −1,06R | 10 · %50,0 · +1,49R · −1,06R |
| M1 Pazartesi | 33 · %51,5 · +0,84R · −0,80R (41 başa baş) | 8 · %75,0 (11 başa baş) |
| **hepsi** | **273 · %59,3 · +1,32R · −1,02R** | **80 · %61,3 · +1,46R · −1,03R** |

Yazı turayla karşılaştırma B bölümünde: 1,5R hedef / 1R stopta rastgele giriş %37–41.

## A. Gelecekten bilgi testi (veri kesilerek)

Veri her tarihte kesildi; kesilmiş veriyle üretilen planlar, tam veriyle üretilenlerle karşılaştırıldı (kurulum, yön, karar zamanı, giriş, stop, ilk hedef). Karşılaştırma: kesimden önceki son 120 gün (her kesimde).

| kesim | plan (tam veri) | plan (kesik veri) | aynı | yalnız tam veride | yalnız kesik veride |
|---|---|---|---|---|---|
| 2024-03-02 | 22 | 22 | 22 | 0 | 0 |
| 2024-07-30 | 74 | 74 | 74 | 0 | 0 |
| 2024-12-27 | 64 | 64 | 64 | 0 | 0 |
| 2025-05-16 | 79 | 79 | 79 | 0 | 0 |
| 2025-10-03 | 89 | 89 | 89 | 0 | 0 |
| 2026-01-31 | 78 | 78 | 78 | 0 | 0 |
| 2026-05-31 | 44 | 44 | 44 | 0 | 0 |
| 2026-09-28 | 49 | 49 | 49 | 0 | 0 |
