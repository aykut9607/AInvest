# Naked POC testi: BTC aylık / haftalık / günlük ve kesişimleri

Levels: the POC of every calendar month, Monday week and UTC day (Binance BTCUSDT spot 15m from 2020; volume spread over each candle's range in 0.1 % log bins). Event: the FIRST touch of the POC after its period ended (naked until then). Side: price arriving from above = support (long), from below = resistance (short). Worked: a 4h close at least 3 % away from the nPOC in the reaction direction (resistance at 90k: a 4h close <= 87,300) BEFORE price trades 3 % beyond the nPOC (a wick to 92,700). Distances are measured from the nPOC, not from the extreme. Same candle: fail first. Unresolved after 90 days: left out (counted separately). Control: random levels inside the same periods' ranges (>= 0.5 % from the POC), first touch after the period, same rule. Confluence: at the touch, a naked POC of another timeframe within 3 % of the touched one. Periods: touches in the last 3 years and in the last year.

Veri: Binance BTCUSDT spot 15m, 2020-01-01 – 2026-12-04. 90 günde sonuçlanmayan dokunuş: 0 (dışarıda).

## Son 3 yıl

| seviye | n | çalıştı | rastgele seviye (kontrol) · z | yön |
|---|---|---|---|---|
| aylık nPOC | 33 | **%45** | %41 (n 101) · z +0.5 | destek %64 (11) · direnç %36 (22) |
| haftalık nPOC | 151 | **%42** | %41 (n 459) · z +0.1 | destek %39 (79) · direnç %44 (72) |
| günlük nPOC | 1082 | **%44** | %40 (n 3185) · z +2.3 | destek %45 (573) · direnç %43 (509) |
| aylık nPOC + %3 içinde haftalık nPOC | 12 | **%50** | %28 (n 18) · z +1.2 | destek %50 (2) · direnç %50 (10) |
| aylık nPOC + %3 içinde günlük nPOC | 23 | **%35** | %43 (n 54) · z -0.6 | destek %50 (8) · direnç %27 (15) |
| haftalık nPOC + %3 içinde aylık nPOC | 15 | **%53** | %39 (n 31) · z +0.9 | destek %60 (5) · direnç %50 (10) |
| haftalık nPOC + %3 içinde günlük nPOC | 112 | **%41** | %39 (n 295) · z +0.4 | destek %41 (56) · direnç %41 (56) |
| günlük nPOC + %3 içinde aylık nPOC | 62 | **%44** | %44 (n 197) · z -0.1 | destek %67 (33) · direnç %17 (29) |
| günlük nPOC + %3 içinde haftalık nPOC | 237 | **%42** | %37 (n 647) · z +1.3 | destek %38 (124) · direnç %47 (113) |
| üç zaman dilimi birlikte (dokunulan + diğer ikisi) | 53 | **%47** | %38 (n 112) · z +1.1 | destek %64 (22) · direnç %35 (31) |
| kesişimi olmayan nPOC'lar (hepsi) | 858 | **%45** | %41 (n 2615) · z +2.0 | destek %46 (457) · direnç %43 (401) |

## Son 1 yıl

| seviye | n | çalıştı | rastgele seviye (kontrol) · z | yön |
|---|---|---|---|---|
| aylık nPOC | 10 | **%60** | %44 (n 36) · z +0.9 | destek %100 (4) · direnç %33 (6) |
| haftalık nPOC | 49 | **%37** | %46 (n 158) · z -1.2 | destek %28 (25) · direnç %46 (24) |
| günlük nPOC | 359 | **%46** | %42 (n 1068) · z +1.5 | destek %44 (193) · direnç %49 (166) |
| aylık nPOC + %3 içinde haftalık nPOC | 3 | — | — | — |
| aylık nPOC + %3 içinde günlük nPOC | 4 | — | — | — |
| haftalık nPOC + %3 içinde aylık nPOC | 4 | — | — | — |
| haftalık nPOC + %3 içinde günlük nPOC | 34 | **%41** | %44 (n 103) · z -0.3 | destek %31 (16) · direnç %50 (18) |
| günlük nPOC + %3 içinde aylık nPOC | 19 | **%37** | %60 (n 63) · z -1.8 | destek %64 (11) · direnç %0 (8) |
| günlük nPOC + %3 içinde haftalık nPOC | 82 | **%44** | %38 (n 222) · z +0.9 | destek %36 (42) · direnç %52 (40) |
| üç zaman dilimi birlikte (dokunulan + diğer ikisi) | 11 | **%27** | %60 (n 30) · z -1.9 | destek %50 (6) · direnç %0 (5) |
| kesişimi olmayan nPOC'lar (hepsi) | 283 | **%46** | %42 (n 872) · z +1.2 | destek %44 (156) · direnç %49 (127) |

Kontrol sütunu: aynı dönemlerin içinden rastgele seçilen ve POC olmayan seviyeler, aynı ilk dokunuş ve aynı kural; kesişim satırlarında kontrol de aynı kesişim şartını taşıyor. z = iki oran farkı.

