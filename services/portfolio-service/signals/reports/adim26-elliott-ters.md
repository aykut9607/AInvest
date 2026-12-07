# Adım 26: 4h Elliott ana yoluna ters işlemler (iç yapı × 1,5) — sağlamlık ve para

group at the decision, the 4h main path is against the trade. Main path = the most recently born alive real scenario whose inner structure is not broken (inner by 1h swings at ATR x 1.5, `rules/scenario_track.py`); research: 92 trades, 79.7 % won (discovery 77.8 %, last year 85.0 %), the rest 51.8 %.

A. Robustness on the research trades (combine4.algorithm_trades): each of the 3 years, each setup, long / short. B. Money, the live code's replay (algo.build + replay.play), the tag computed from each live plan: x1.5 / x2 the group's plans weighted, every variant scaled to today's largest drawdown (as in steps 24-25); luck control = the same number of plans picked at random, weighted the same (8 draws, last 3 years) only only the group's plans (the win rate it would give, and its money at today's risk) Acceptance as always: more money at the same drawdown in the last 3 years AND the last year; for a filter, win rate AND R up in both.

## A. Araştırma işlemleri: grup / geri kalanlar (işlem · kazanma · R)

| bölme | grup | geri kalanlar |
|---|---|---|
| 1. yıl | 31 · %82.6 · +22.7R | 73 · %48.4 · +4.4R |
| 2. yıl | 37 · %74.2 · +24.2R | 82 · %53.2 · +16.6R |
| 3. yıl | 24 · %85.0 · +11.7R | 67 · %52.5 · +25.2R |
| v1 | 20 · %85.0 · +20.4R | 49 · %53.1 · +22.5R |
| H | 23 · %72.7 · +18.9R | 48 · %54.2 · +19.2R |
| HL | 3 · %100.0 · +4.7R | 15 · %46.7 · +1.3R |
| M1 Pazartesi | 29 · %66.7 · +3.2R | 45 · %42.9 · +1.5R |
| M2 golden | 17 · %88.2 · +11.4R | 66 · %53.0 · +2.9R |
| long | 25 · %80.0 · +8.7R | 69 · %52.5 · +4.9R |
| short | 67 · %79.7 · +49.8R | 154 · %51.4 · +42.6R |

## B. Para: canlı kodun provası, aynı en büyük düşüşte

Plan: 617, grupta 190.

| çeşit | son 3 yıl: risk · kasa | son 1 yıl: risk · kasa | ölçüt | şans: rastgele aynı sayıda plan en az bu kadar (3 yıl) |
|---|---|---|---|---|
| bugün | %1.52 · **7,711 $** (düşüş %11.2) | %1.52 · **2,164 $** (düşüş %10.8) | — | — |
| grup × 1.5 | %1.30 · **9,640 $** (düşüş %11.2) | %1.52 · **2,361 $** (düşüş %10.9) | geçti | 0 / 8 |
| grup × 2 | %1.16 · **9,695 $** (düşüş %11.3) | %1.52 · **2,451 $** (düşüş %10.9) | geçti | 1 / 8 |
| yalnız grup (bugünkü risk) | **3,297 $** (düşüş %5.0) | **1,270 $** (düşüş %2.6) | (filtre: A'daki kazanma / R'ye bak) | — |

Hedef düşüş: son 3 yıl %11.2, son yıl %10.8 (bugünkü ayar, ALGO_RISK %1.52).
