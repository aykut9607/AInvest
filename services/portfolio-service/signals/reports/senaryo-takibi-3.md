# Senaryo takibi 3: Elliott'a son bakış (alternatif yol, puan, saf vekil, ince iç yapı, 1h derecesi)

A. Alternative path: when the main path dies, the next alive scenario becomes the main one. Does the promoted one reach its zone more often than a promoted control twin? Main path by recency (new) and by fit (old). Reach = touch before death / expiry. B. Scoring: is the fit score calibrated? Reach and the zone reaction by fit tertile, real vs twin; and with the inner tag. C. Is "trades against the 4h main path win 69 %" Elliott, or just "against the last 4h swing"? A naive proxy: the direction of the last confirmed 4h zigzag swing (ATR x 3; a confirmed low = up expected). Same split of the algorithm's trades. D. The inner structure with a finer lower degree (ATR x 1.5 instead of 3): how many scenarios become "ok", reach and reaction of the ok ones, and the main path taken only among scenarios whose inner structure is not broken. E. The algorithm's own degree: 1h scenarios (inner by 15m), the same "against the main path" split. Win rate of the algorithm's trades on decisive ones (|r| > 0.1R); periods: last 3 years, discovery (first 2), last year.

## A. Alternatif yol: ana yol ölünce yerine geçen bölgesine ulaşıyor mu (son 3 yıl)

| derece | ana yol kuralı | gerçek: ulaşma | kontrol ikizi: ulaşma | z |
|---|---|---|---|---|
| 4h | (bütün senaryolar) | %53 (n 356) | %29 (n 356) | z +6.5 |
| 4h | en yeni | %37 (n 38) | %29 (n 41) | z +0.7 |
| 4h | en yeni, iç yapı ok | %29 (n 14) | %15 (n 13) | z +0.8 |
| 4h | uyum puanı | %33 (n 30) | %19 (n 32) | z +1.3 |
| 4h | uyum puanı, iç yapı ok | %29 (n 14) | %8 (n 12) | z +1.3 |
| 1d | (bütün senaryolar) | %55 (n 69) | %42 (n 69) | z +1.5 |
| 1d | en yeni | %14 (n 7) | %12 (n 8) | z +0.1 |
| 1d | en yeni, iç yapı ok | %20 (n 5) | %17 (n 6) | z +0.1 |
| 1d | uyum puanı | %0 (n 6) | %22 (n 9) | z -1.2 |
| 1d | uyum puanı, iç yapı ok | — (n 3) | %20 (n 5) | — |

## B. Puan (fit) kalibrasyonu (son 3 yıl): ulaşma ve bölgede dönüş, gerçek / kontrol

| grup | ulaşma: gerçek | kontrol | dönüş: gerçek / kontrol |
|---|---|---|---|
| düşük puan | %47 (n 126) | %25 (n 126) | %46 / %41 (n 59, z +0.5) |
| orta puan | %53 (n 157) | %38 (n 157) | %35 / %53 (n 83, z -2.1) |
| yüksek puan | %60 (n 142) | %30 (n 142) | %47 / %26 (n 85, z +2.3) |
| yüksek puan + iç yapı ok | %63 (n 43) | %37 (n 43) | %48 / %25 (n 27, z +1.5) |
| iç yapı bozuk (her puan) | %48 (n 134) | %29 (n 134) | %34 / %36 (n 64, z -0.2) |

Puan sınırları (gerçek senaryoların üçte birlikleri): 50.0 / 94.3.

## C. '4h ana yoluna ters' Elliott mı, yoksa son 4h salınımına ters olmak mı?

| grup | son 3 yıl | keşif | son 1 yıl | geri kalanlara göre (3 yıl) |
|---|---|---|---|---|
| 4h ana yoluna (en yeni senaryo) ters | 121 · %68.9 · +58.0R | 89 · %69.7 · +49.2R | 32 · %66.7 · +8.7R | z +2.5 |
| geri kalanlar | 194 · %53.5 · +48.0R | 134 · %51.3 · +18.7R | 60 · %58.5 · +29.3R | |
| saf vekil: son teyitli 4h salınımına ters | 128 · %56.3 · +21.9R | 94 · %53.2 · +9.2R | 34 · %65.4 · +12.7R | z -0.8 |
| geri kalanlar | 187 · %61.2 · +84.1R | 129 · %62.1 · +58.7R | 58 · %59.3 · +25.3R | |
| Elliott ters ama saf vekil ters değil | 52 · %76.1 · +40.4R | 40 · %77.1 · +36.1R | 12 · %72.7 · +4.3R | z +2.5 |
| geri kalanlar | 263 · %55.9 · +65.6R | 183 · %54.4 · +31.9R | 80 · %59.4 · +33.8R | |
| saf vekil ters ama Elliott ters değil | 59 · %47.8 · +4.3R | 45 · %41.7 · -3.9R | 14 · %70.0 · +8.3R | z -1.7 |
| geri kalanlar | 256 · %61.7 · +101.7R | 178 · %62.4 · +71.9R | 78 · %60.0 · +29.8R | |

İki işaretin örtüşmesi: Elliott-ters 121, vekil-ters 128, ikisi 69.

## D. İç yapı alt eşiği ATR × 1,5 (× 3 yerine), son 3 yıl

Gerçek senaryo: iç yapı ok 130, bozuk 248, bilinmez 47 (× 3'te: ok 116, bozuk 134, bilinmez 175).

| grup | ulaşma: gerçek | kontrol | dönüş: gerçek / kontrol |
|---|---|---|---|
| hepsi | %53 (n 425) | %31 (n 425) | %42 / %41 (n 227, z +0.2) |
| iç yapı ok | %57 (n 130) | %35 (n 130) | %45 / %41 (n 74, z +0.4) |
| iç yapı bozuk | %51 (n 248) | %31 (n 248) | %42 / %41 (n 126, z +0.2) |
| impulse, iç yapı ok | %60 (n 5) | %60 (n 5) | — (n 3) |
| after5, iç yapı ok | — (n 1) | — (n 1) | — (n 0) |
| abc, iç yapı ok | %57 (n 122) | %34 (n 122) | %47 / %40 (n 70, z +0.7) |

| grup | son 3 yıl | keşif | son 1 yıl | geri kalanlara göre (3 yıl) |
|---|---|---|---|---|
| 4h ana yoluna ters (× 1,5 iç yapı; yalnız iç yapısı bozuk olmayanlar ana yol olabilir) | 92 · %79.7 · +58.6R | 68 · %77.8 · +46.9R | 24 · %85.0 · +11.7R | z +4.2 |
| geri kalanlar | 223 · %51.8 · +47.4R | 155 · %51.1 · +21.0R | 68 · %53.3 · +26.4R | |
| 4h ana yoluna ters (aynı, × 3 iç yapı) | 118 · %70.7 · +60.8R | 86 · %70.8 · +50.1R | 32 · %70.4 · +10.7R | z +2.9 |
| geri kalanlar | 197 · %52.9 · +45.2R | 137 · %51.2 · +17.8R | 60 · %56.6 · +27.4R | |

## E. Algoritmanın derecesi: 1h senaryoları (iç yapı 15m)

Ulaşma son 3 yıl: gerçek %53 (n 1449), kontrol %10 (n 1449) (z +25.2); iç yapı ok gerçek %54 (n 335), kontrol %11 (n 335).

| grup | son 3 yıl | keşif | son 1 yıl | geri kalanlara göre (3 yıl) |
|---|---|---|---|---|
| 1h ana yoluna (en yeni senaryo) ters | 125 · %62.3 · +48.2R | 93 · %59.5 · +29.0R | 32 · %70.4 · +19.2R | z +0.8 |
| geri kalanlar | 190 · %57.5 · +57.8R | 130 · %57.9 · +39.0R | 60 · %56.6 · +18.9R | |
| 1h ve 4h ana yoluna ters | 51 · %71.4 · +24.9R | 39 · %71.9 · +20.3R | 12 · %70.0 · +4.6R | z +1.7 |
| geri kalanlar | 264 · %57.1 · +81.1R | 184 · %55.9 · +47.6R | 80 · %60.0 · +33.5R | |

