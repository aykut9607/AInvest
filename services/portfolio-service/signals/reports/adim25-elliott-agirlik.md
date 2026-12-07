# Adım 25: Elliott gruplarına daha fazla risk (aynı en büyük düşüşte)

against4h at the decision, the 4h main path (the most recently born alive real scenario, `rules/scenario_track.py`) expects the opposite direction to the trade (the trade fades the 4h move into its zone) w2B 1h "2 / B, last leg a three" (sources/elliott_trade_check.tag, lower degree 15m ATR x 1.5): the candidate declared earlier

Weight 1.5 for a trade in the group (fixed beforehand: the largest weight of step 24; not searched). The tag is computed from the live plan itself (its decision time and side), as the engine would. Fair comparison as in step 24: the live code's replay, every variant scaled (plan.ALGO_RISK) to today's largest drawdown; a weighting passes only with more money at that drawdown in the last 3 years AND the last year. Luck control: the same number of plans picked at random and weighted the same (last 3 years).

Plan sayısı (bütün veri): 617; grupta: 4h ana yoluna ters 245, 1h 2 / B son bacak üçlü 86, ikisinden biri 307.

| çeşit | son 3 yıl: risk · kasa | son 1 yıl: risk · kasa | ölçüt | şans: rastgele aynı sayıda plan × 1,5 (3 yıl) en az bu kadar |
|---|---|---|---|---|
| bugün | %1.52 · **7,711 $** (düşüş %11.2) | %1.52 · **2,164 $** (düşüş %10.8) | — | — |
| 4h ana yoluna ters | %1.13 · **7,237 $** (düşüş %11.2) | %1.09 · **1,900 $** (düşüş %10.8) | geçmedi | 2 / 8 |
| 1h 2 / B son bacak üçlü | %1.45 · **8,337 $** (düşüş %11.3) | %1.52 · **2,339 $** (düşüş %10.8) | geçti | 3 / 8 |
| ikisinden biri | %1.12 · **7,606 $** (düşüş %11.3) | %1.09 · **1,970 $** (düşüş %10.8) | geçmedi | 5 / 8 |

Hedef düşüş: son 3 yıl %11.2, son yıl %10.8 (bugünkü ayar, ALGO_RISK %1.52).
