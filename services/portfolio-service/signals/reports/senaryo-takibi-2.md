# Senaryo takibi 2: eksikler tamamlandı (iç yapı, yeni ana yol, dereceler, log), testler yeniden

What was added to the scenario tracker (`signals/rules/scenario_track.py`, ELLIOTT-ANALIZ.md 8): inner every scenario's waves typed with the degree below (4h by 1h swings, 1d by 4h swings, ATR x 3, only swings known at its birth): motive waves must be fives, corrective ones must not ("ok"); a known type that breaks it = "bad"; else "?" recency main path = the most recently born alive scenario (before: the best fit, so old structures could lead for weeks) degree a 4h touch agrees when the 1d main path (by recency) alive at that moment expects the same direction as the 4h turn log lengths and ratios in log prices when the scenario's swings span more than 25 % Lag (swings confirmed by an ATR x 3 move) is unchanged: it is the price of not using the future.

1. Touches: Aykut's confirmation rule at the zone edge (a 4h close 3 % away in the turn's direction before price trades 3 % beyond the edge), real scenario vs its control twin (the same zone moved 5-15 %; the twin carries its real scenario's inner tag and is judged against the same 1d main path at its own touch). Groups fixed before looking: all, inner ok / bad / ?, main path by fit / by recency, inner ok AND main by recency, 4h agreeing with 1d, the three together. 2. The algorithm's trades (combine4.algorithm_trades): confirmed = a real scenario of a group touched its zone in the 12 hours before the entry and the trade is in the turn's direction; contradicted = the 4h / 1d main path by recency expects the opposite direction. 3. The candidate declared before this test: 1h "2 / B, last leg a three" (elliott_trade_check, lower degree ATR x 1.5): discovery years (the first 2 of 3) vs the last year. Win rate of the trades on decisive ones (|r| > 0.1R). Acceptance as always: win rate AND R up in the last 3 years AND the last year.

Senaryo (gerçek): 996; iç yapı ok 253, bozuk 294, bilinmez 449. Sonuç: dokunuş 534, geçersiz 393, süre doldu 68.

## 1. Son 3 yıl: hedef bölgesine dokunuşta dönüş

| grup | n | çalıştı | kontrol (kaydırılmış bölge) · z | işlem olarak R (ort.) |
|---|---|---|---|---|
| hepsi | 227 | **%42** | %41 (n 133) · z +0.2 | -24.2R (-0.11) |
| iç yapı ok | 62 | **%45** | %36 (n 39) · z +0.9 | -0.3R (-0.01) |
| iç yapı bozuk | 64 | **%34** | %36 (n 39) · z -0.2 | -19.5R (-0.31) |
| iç yapı bilinmez | 101 | **%46** | %49 (n 55) · z -0.4 | -4.3R (-0.04) |
| ana yol (uyum puanı, eski) | 117 | **%42** | %34 (n 56) · z +1.0 | -12.9R (-0.11) |
| ana yol (en yeni) | 176 | **%43** | %38 (n 48) · z +0.7 | -14.1R (-0.08) |
| iç yapı ok + ana yol (en yeni) | 51 | **%47** | %29 (n 14) · z +1.2 | +1.9R (+0.04) |
| 4h, 1d ana yoluyla aynı yön | 85 | **%38** | %41 (n 39) · z -0.4 | -17.9R (-0.21) |
| 4h, 1d ana yoluna ters | 104 | **%48** | %46 (n 65) · z +0.2 | +1.9R (+0.02) |
| üçü birden (ok + en yeni + 1d ile aynı) | 16 | **%31** | %33 (n 3) · z +nan | -4.6R (-0.29) |
| tür: impulse, iç yapı ok | 2 | — | — | — |
| tür: abc, iç yapı ok | 56 | **%50** | %32 (n 34) · z +1.6 | +5.9R (+0.11) |
| tür: after5, iç yapı ok | 0 | — | — | — |
| tür: wxyxz, iç yapı ok | 4 | — | — | — |

## 1. Keşif (ilk 2 yıl): hedef bölgesine dokunuşta dönüş

| grup | n | çalıştı | kontrol (kaydırılmış bölge) · z | işlem olarak R (ort.) |
|---|---|---|---|---|
| hepsi | 152 | **%38** | %43 (n 92) · z -0.8 | -30.7R (-0.20) |
| iç yapı ok | 41 | **%39** | %34 (n 29) · z +0.4 | -7.2R (-0.18) |
| iç yapı bozuk | 44 | **%27** | %38 (n 24) · z -0.9 | -20.3R (-0.46) |
| iç yapı bilinmez | 67 | **%45** | %54 (n 39) · z -0.9 | -3.2R (-0.05) |
| ana yol (uyum puanı, eski) | 84 | **%35** | %39 (n 41) · z -0.5 | -22.5R (-0.27) |
| ana yol (en yeni) | 115 | **%39** | %42 (n 33) · z -0.3 | -19.8R (-0.17) |
| iç yapı ok + ana yol (en yeni) | 33 | **%42** | %22 (n 9) · z +1.1 | -3.1R (-0.10) |
| 4h, 1d ana yoluyla aynı yön | 56 | **%36** | %56 (n 27) · z -1.7 | -14.7R (-0.26) |
| 4h, 1d ana yoluna ters | 67 | **%43** | %43 (n 44) · z +0.0 | -6.5R (-0.10) |
| üçü birden (ok + en yeni + 1d ile aynı) | 12 | **%33** | %0 (n 1) · z +nan | -3.3R (-0.28) |
| tür: impulse, iç yapı ok | 2 | — | — | — |
| tür: abc, iç yapı ok | 37 | **%43** | %32 (n 25) · z +0.9 | -3.0R (-0.08) |
| tür: after5, iç yapı ok | 0 | — | — | — |
| tür: wxyxz, iç yapı ok | 2 | — | — | — |

## 1. Son 1 yıl: hedef bölgesine dokunuşta dönüş

| grup | n | çalıştı | kontrol (kaydırılmış bölge) · z | işlem olarak R (ort.) |
|---|---|---|---|---|
| hepsi | 75 | **%51** | %37 (n 41) · z +1.5 | +6.5R (+0.09) |
| iç yapı ok | 21 | **%57** | %40 (n 10) · z +0.9 | +6.9R (+0.33) |
| iç yapı bozuk | 20 | **%50** | %33 (n 15) · z +1.0 | +0.8R (+0.04) |
| iç yapı bilinmez | 34 | **%47** | %38 (n 16) · z +0.6 | -1.1R (-0.03) |
| ana yol (uyum puanı, eski) | 33 | **%61** | %20 (n 15) · z +2.6 | +9.5R (+0.29) |
| ana yol (en yeni) | 61 | **%51** | %27 (n 15) · z +1.7 | +5.7R (+0.09) |
| iç yapı ok + ana yol (en yeni) | 18 | **%56** | %40 (n 5) · z +0.6 | +5.1R (+0.28) |
| 4h, 1d ana yoluyla aynı yön | 29 | **%41** | %8 (n 12) · z +2.1 | -3.2R (-0.11) |
| 4h, 1d ana yoluna ters | 37 | **%57** | %52 (n 21) · z +0.3 | +8.3R (+0.23) |
| üçü birden (ok + en yeni + 1d ile aynı) | 4 | — | — | — |
| tür: impulse, iç yapı ok | 0 | — | — | — |
| tür: abc, iç yapı ok | 19 | **%63** | %33 (n 9) · z +1.5 | +8.9R (+0.47) |
| tür: after5, iç yapı ok | 0 | — | — | — |
| tür: wxyxz, iç yapı ok | 2 | — | — | — |

## 2. Algoritmanın işlemleri (Adım 24'teki algoritma, araştırma işlemleri)

| grup | son 3 yıl (işlem · kazanma · R) | keşif | son 1 yıl | geri kalanlara göre (3 yıl) |
|---|---|---|---|---|
| hepsi | 315 · %59.3 · +106.0R | 223 · %58.5 · +67.9R | 92 · %61.3 · +38.1R | |
| onaylı: hepsi | 10 · %66.7 · +8.8R | 6 · %80.0 · +6.7R | 4 · %50.0 · +2.1R | z +0.5 |
| kontrol (kaydırılmış bölge): hepsi | 3 · %100.0 · +0.6R | 2 · %100.0 · +0.4R | 1 · %100.0 · +0.2R | — |
| onaylı: iç yapı ok | 2 · %50.0 · +3.6R | 0 | 2 · %50.0 · +3.6R | — |
| kontrol (kaydırılmış bölge): iç yapı ok | 0 | 0 | 0 | — |
| onaylı: ana yol (en yeni) | 8 · %57.1 · +5.3R | 5 · %75.0 · +3.8R | 3 · %33.3 · +1.5R | z -0.1 |
| kontrol (kaydırılmış bölge): ana yol (en yeni) | 2 · %100.0 · +0.4R | 2 · %100.0 · +0.4R | 0 | — |
| onaylı: iç yapı ok + ana yol (en yeni) | 2 · %50.0 · +3.6R | 0 | 2 · %50.0 · +3.6R | — |
| kontrol (kaydırılmış bölge): iç yapı ok + ana yol (en yeni) | 0 | 0 | 0 | — |
| 4h ya da 1d ana yolu (en yeni) ters | 196 · %64.5 · +92.8R | 149 · %61.8 · +60.6R | 47 · %73.2 · +32.2R | z +2.3 |
| 4h ana yolu (en yeni) ters | 121 · %68.9 · +58.0R | 89 · %69.7 · +49.2R | 32 · %66.7 · +8.7R | z +2.5 |

| algoritmaya etkisi | son 3 yıl | son 1 yıl | ölçüt (kazanma ve R iki dönemde de artmalı) |
|---|---|---|---|
| ana yol tersleri çıkarılırsa (4h ya da 1d) | 119 · %50.5 · +13.3R | 45 · %48.7 · +5.9R | geçmedi |
| 4h ana yol tersleri çıkarılırsa | 194 · %53.5 · +48.0R | 60 · %58.5 · +29.3R | geçmedi |
| onaylı (iç yapı ok) 2 kat | 315 · %59.3 · +109.6R | 92 · %61.3 · +41.7R | geçmedi |
| onaylı (iç yapı ok + en yeni) 2 kat | 315 · %59.3 · +109.6R | 92 · %61.3 · +41.7R | geçmedi |

## 3. Önceden ilan edilen aday: 1h '2 / B, son bacak üçlü' (alt eşik ATR × 1,5)

| grup | son 3 yıl | keşif (ilk 2 yıl) | son 1 yıl | geri kalanlara göre: keşif · son yıl |
|---|---|---|---|---|
| 2 / B, son bacak üçlü | 47 · %75.6 · +31.9R | 34 · %69.7 · +16.8R | 13 · %91.7 · +15.1R | z +1.4 · z +2.3 |
| geri kalanlar | 268 · %56.1 · +74.1R | 189 · %56.2 · +51.1R | 79 · %55.9 · +23.0R | |

