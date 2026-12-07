# Senaryo takibi ('hangi yoldayız'): test ve algoritmaya etkisi

1. Touches: when price reaches an alive scenario's zone (4h and 1d degrees, `signals/rules/scenario_track.py`), Aykut's confirmation rule at the zone edge: a 4h close 3 % away in the turn's direction before price trades 3 % beyond the edge. Control: the twin zone moved 5-15 %. Split: main path vs alternative at the touch, kind, degree. 2. As a setup of its own: enter at the zone edge in the turn's direction, stop 3 % beyond, out at the first 4h close 3 % away (R = that close's distance / 3 %), fee 0.11 % round trip; 90 days at most. 3. On the step-18 algorithm (combine4.algorithm_trades): confirmed a real scenario touched its zone in the 12 hours before the entry and the trade is in the turn's direction contradicted at the entry, the main alive scenario of a degree expects price to move against the trade Variants: without the contradicted trades; only the confirmed ones; confirmed at 2x size. Periods: the last 3 years and the last year (to the end of the perp data for 3).

Senaryo sayısı (gerçek): 988; sonuç: dokunuş 531, geçersiz 391, süre doldu 64.

## Son 3 yıl: hedef bölgesine dokunuşta dönüş (işlem olarak da)

| grup | n | çalıştı | kontrol (kaydırılmış bölge) · z | işlem olarak R (ort.) |
|---|---|---|---|---|
| hepsi | 224 | **%42** | %42 (n 134) · z +0.1 | -23.8R (-0.11) |
| ana yol | 112 | **%44** | %38 (n 58) · z +0.7 | -8.6R (-0.08) |
| alternatif yol | 112 | **%41** | %45 (n 76) · z -0.5 | -15.2R (-0.14) |
| tür: impulse | 13 | **%38** | %50 (n 8) · z -0.5 | -2.8R (-0.21) |
| tür: abc | 164 | **%44** | %37 (n 94) · z +1.0 | -10.5R (-0.06) |
| tür: after5 | 9 | **%67** | %67 (n 3) · z +nan | +3.3R (+0.37) |
| tür: wxyxz | 38 | **%32** | %52 (n 29) · z -1.7 | -13.8R (-0.36) |
| derece: 4h | 187 | **%43** | %46 (n 105) · z -0.4 | -16.2R (-0.09) |
| derece: 1d | 37 | **%38** | %28 (n 29) · z +0.9 | -7.7R (-0.21) |

Tek başına kurulum olarak: yılda ≈ 75 işlem, kazanma %42, toplam -23.8R.

## Son 1 yıl: hedef bölgesine dokunuşta dönüş (işlem olarak da)

| grup | n | çalıştı | kontrol (kaydırılmış bölge) · z | işlem olarak R (ort.) |
|---|---|---|---|---|
| hepsi | 74 | **%51** | %35 (n 43) · z +1.7 | +7.8R (+0.11) |
| ana yol | 33 | **%61** | %26 (n 19) · z +2.4 | +9.6R (+0.29) |
| alternatif yol | 41 | **%44** | %42 (n 24) · z +0.2 | -1.9R (-0.05) |
| tür: impulse | 4 | — | — | — |
| tür: abc | 55 | **%51** | %30 (n 30) · z +1.9 | +5.7R (+0.10) |
| tür: after5 | 3 | — | — | — |
| tür: wxyxz | 12 | **%33** | %56 (n 9) · z -1.0 | -3.5R (-0.29) |
| derece: 4h | 65 | **%51** | %38 (n 34) · z +1.2 | +6.1R (+0.09) |
| derece: 1d | 9 | **%56** | %22 (n 9) · z +1.5 | +1.6R (+0.18) |

Tek başına kurulum olarak: yılda ≈ 74 işlem, kazanma %51, toplam +7.8R.

## Algoritmaya eklenseydi (Adım 18 algoritması, perp verisi sonuna kadar)

| varyant | son 3 yıl (işlem · kazanma · R) | son 1 yıl |
|---|---|---|
| bugün (Adım 18) | 414 · %55.6 · +126.7R | 124 · %55.6 · +45.1R |
| çelişenler çıkarılırsa | 119 · %53.8 · +27.0R | 47 · %46.8 · +8.0R |
| yalnız onaylılar | 14 · %64.3 · +18.8R | 5 · %60.0 · +3.5R |
| onaylılar 2 kat | 414 · %55.6 · +145.5R | 124 · %55.6 · +48.6R |

| grup | son 3 yıl | son 1 yıl |
|---|---|---|
| onaylı işlemler | 14 · %64.3 · +18.8R | 5 · %60.0 · +3.5R |
| kontrol: kaydırılmış bölgeyle onaylı | 7 · %57.1 · +0.6R | 1 · %100.0 · +0.1R |
| çelişen işlemler | 295 · %56.3 · +99.7R | 77 · %61.0 · +37.1R |
| ne onaylı ne çelişen | 113 · %54.0 · +23.0R | 45 · %46.7 · +5.2R |
