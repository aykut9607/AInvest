# Senaryo takibi: teşhis

A. Timing fixed: a scenario is usable only after the CLOSE of the candle that made it known; a touch counts at its exact 15m time. B. The algorithm's trades against the main scenario of each degree, broken down: side, degree, kind, distance to the zone, what the scenario did afterwards (reached its zone / died), and the trade's own result. C. Paths: does a scenario reach its zone more often than its shifted twin (paired: real reached & twin not vs the reverse)? Split by kind, degree, main / alternative at birth, and for the alternative that became the main path when the main one died.

## B. Algoritmanın işlemleri ve ana senaryo (düzeltilmiş zamanlama)

İşlem: 414 (short 326, long 88). Ana senaryo yoksa o derece boş.

| derece | ana senaryo olan işlem | ana senaryoya karşı | karşı olanlar | uyumlu olanlar |
|---|---|---|---|---|
| 4h | 334 | 175 (%52) | 175 · %56 · +56.5R | 159 · %54 · +38.2R |
| 1d | 346 | 222 (%64) | 222 · %55 · +66.4R | 124 · %56 · +49.2R |

| derece · yön | karşı / hepsi | karşı olanların senaryosu sonra | bölgeye uzaklık (medyan) | senaryo yaşı (medyan) |
|---|---|---|---|---|
| 4h · short | 146 / 266 | bölgeye ulaştı 41, öldü 49, süre doldu 56, sürüyor 0 | %8.3 | 8 gün |
| 4h · long | 29 / 68 | bölgeye ulaştı 10, öldü 8, süre doldu 11, sürüyor 0 | %10.3 | 8 gün |
| 1d · short | 208 / 275 | bölgeye ulaştı 33, öldü 58, süre doldu 117, sürüyor 0 | %28.1 | 46 gün |
| 1d · long | 14 / 71 | bölgeye ulaştı 6, öldü 6, süre doldu 2, sürüyor 0 | %26.8 | 12 gün |

| karşı olanlarda ana senaryonun türü (4h) | işlem |
|---|---|
| abc | 163 · 163 · %56 · +52.1R |
| wxyxz | 8 · 8 · %62 · +3.6R |
| impulse | 3 · 3 · %67 · +1.8R |
| after5 | 1 · 1 · %0 · -1.0R |

Bölgesi %3'ten yakın olan 'karşı' işlemler (4h): 23 · %39 · +10.6R; uzak olanlar: 152 · %59 · +45.8R.

## C. Senaryolar bölgesine ikizinden daha sık ulaşıyor mu? (eşleştirilmiş)

| grup | senaryo | gerçek ulaştı | ikiz ulaştı | eşleştirilmiş fark |
|---|---|---|---|---|
| son 3 yıl · hepsi | 423 | %53 | %32 | yalnız gerçek 108 · yalnız ikiz 18 · z +8.0 |
| son 3 yıl · doğarken ana yol | 203 | %52 | %30 | yalnız gerçek 56 · yalnız ikiz 11 · z +5.5 |
| son 3 yıl · doğarken alternatif | 220 | %54 | %33 | yalnız gerçek 52 · yalnız ikiz 7 · z +5.9 |
| son 3 yıl · tür impulse | 34 | %38 | %24 | yalnız gerçek 5 · yalnız ikiz 0 · z +2.2 |
| son 3 yıl · tür abc | 304 | %54 | %31 | yalnız gerçek 85 · yalnız ikiz 15 · z +7.0 |
| son 3 yıl · tür after5 | 24 | %38 | %12 | yalnız gerçek 7 · yalnız ikiz 1 · z +2.1 |
| son 3 yıl · tür wxyxz | 61 | %62 | %48 | yalnız gerçek 11 · yalnız ikiz 2 · z +2.5 |
| son 3 yıl · 4h | 354 | %53 | %30 | yalnız gerçek 97 · yalnız ikiz 15 · z +7.7 |
| son 3 yıl · 1d | 69 | %54 | %42 | yalnız gerçek 11 · yalnız ikiz 3 · z +2.1 |
| son 1 yıl · hepsi | 151 | %49 | %28 | yalnız gerçek 36 · yalnız ikiz 5 · z +4.8 |
| son 1 yıl · doğarken ana yol | 75 | %47 | %25 | yalnız gerçek 19 · yalnız ikiz 3 · z +3.4 |
| son 1 yıl · doğarken alternatif | 76 | %51 | %32 | yalnız gerçek 17 · yalnız ikiz 2 · z +3.4 |
| son 1 yıl · tür impulse | 12 | %33 | %25 | yalnız gerçek 1 · yalnız ikiz 0 · z +1.0 |
| son 1 yıl · tür abc | 110 | %50 | %27 | yalnız gerçek 29 · yalnız ikiz 4 · z +4.4 |
| son 1 yıl · tür after5 | 9 | %33 | %11 | yalnız gerçek 2 · yalnız ikiz 0 · z +1.4 |
| son 1 yıl · tür wxyxz | 20 | %60 | %45 | yalnız gerçek 4 · yalnız ikiz 1 · z +1.3 |
| son 1 yıl · 4h | 129 | %50 | %26 | yalnız gerçek 34 · yalnız ikiz 3 · z +5.1 |
| son 1 yıl · 1d | 22 | %41 | %41 | yalnız gerçek 2 · yalnız ikiz 2 · z +0.0 |
| 3 yıl+ · ana yol ölünce yerine geçen alternatif | 81 | %38 | %38 | yalnız gerçek 12 · yalnız ikiz 12 · z +0.0 |

## C2. Adil kontrol: aynı yüzde uzaklıklar ve yön, ±180 gün içinde rastgele 5 başka an

| grup | senaryo | gerçek ulaştı | kontrol ulaştı | fark · z |
|---|---|---|---|---|
| son 3 yıl · hepsi | 423 | %53 | %54 | -1 puan · z -0.5 |
| son 3 yıl · doğarken ana yol | 203 | %52 | %52 | +0 puan · z +0.1 |
| son 3 yıl · doğarken alternatif | 220 | %54 | %56 | -3 puan · z -0.8 |
| son 3 yıl · ana yol ölünce yerine geçen | 39 | %28 | %47 | -18 puan · z -2.2 |
| son 3 yıl · tür impulse | 34 | %38 | %44 | -5 puan · z -0.7 |
| son 3 yıl · tür abc | 304 | %54 | %54 | -0 puan · z -0.1 |
| son 3 yıl · tür after5 | 24 | %38 | %49 | -12 puan · z -1.1 |
| son 3 yıl · tür wxyxz | 61 | %62 | %62 | +1 puan · z +0.1 |
| son 3 yıl · 4h | 354 | %53 | %54 | -1 puan · z -0.4 |
| son 3 yıl · 1d | 69 | %54 | %56 | -2 puan · z -0.4 |
| son 1 yıl · hepsi | 151 | %49 | %54 | -5 puan · z -1.3 |
| son 1 yıl · doğarken ana yol | 75 | %47 | %55 | -9 puan · z -1.6 |
| son 1 yıl · doğarken alternatif | 76 | %51 | %52 | -1 puan · z -0.2 |
| son 1 yıl · ana yol ölünce yerine geçen | 17 | %35 | %51 | -15 puan · z -1.0 |
| son 1 yıl · tür impulse | 12 | %33 | %40 | -7 puan · z -0.5 |
| son 1 yıl · tür abc | 110 | %50 | %56 | -6 puan · z -1.3 |
| son 1 yıl · tür after5 | 9 | %33 | %42 | -9 puan · z -0.7 |
| son 1 yıl · tür wxyxz | 20 | %60 | %56 | +4 puan · z +0.4 |
| son 1 yıl · 4h | 129 | %50 | %55 | -5 puan · z -1.2 |
| son 1 yıl · 1d | 22 | %41 | %45 | -4 puan · z -0.4 |
