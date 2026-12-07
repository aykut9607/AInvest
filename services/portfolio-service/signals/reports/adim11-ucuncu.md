# Adım 11: üçüncü kurulum (H'nin tarifi üst dilimlerde)

H (today)  1h new high; at the 5m moment of the high: 1h RSI, 30m RSI and CVD, 15m RSI and CVD divergence; no active 4h leg; 0 <= funding <= 0.01 %; stop = high + 1.747 % (1h SFP room) H2 (2h)    2h RSI, 1h RSI and CVD, 30m RSI and CVD; no active 8h leg; same funding; stop = high + 3.03 % (between the 1h 1.747 % and the 4h 5.263 % SFP rooms, geometric mean: backtest 2 had no 2h); at most 10 % H4 (4h)    4h RSI, 2h RSI and CVD, 1h RSI and CVD; no active 1d leg; same funding; stop = high + 5.263 % (4h SFP room); at most 10 % Every lower candle must have closed by the signal's close (no look ahead); rule 2 confirmed on the next lower frame. Far plan, entry at the close, one trade at a time per setup (each setup its own slot, as in the engine's design). Criterion (Aykut), on the whole algorithm (v1 + H + the new setup together): BOTH the total R AND the win rate rise over the last three years AND over the last year.

Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).

## Kurulumlar tek tek

| kurulum | sinyal | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl |
|---|---|---|---|---|---|
| v1 (bugün) | 174 | 138 işlem · %54 kazanan · +51.4R | 47 işlem · %53 kazanan · +23.9R | 48 işlem · %52 kazanan · +8.5R | 43 işlem · %58 kazanan · +19.0R |
| H (bugün) | 413 | 107 işlem · %54 kazanan · +39.0R | 31 işlem · %52 kazanan · +14.0R | 40 işlem · %52 kazanan · +14.2R | 36 işlem · %58 kazanan · +10.8R |
| H2 (2h), stop %3.032 | 192 | 45 işlem · %33 kazanan · -7.0R | 12 işlem · %42 kazanan · +2.7R | 18 işlem · %22 kazanan · -8.5R | 15 işlem · %40 kazanan · -1.2R |
| H4 (4h), stop %5.263 | 81 | 20 işlem · %45 kazanan · +2.4R | 4 işlem · %50 kazanan · +3.4R | 9 işlem · %44 kazanan · -1.8R | 7 işlem · %43 kazanan · +0.8R |

## Algoritmanın toplamı (ölçüt buna uygulanır)

| algoritma | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |
|---|---|---|---|---|---|---|
| v1 + H (bugün) | 245 işlem · %54 kazanan · +90.4R | 78 işlem · %53 kazanan · +37.9R | 88 işlem · %52 kazanan · +22.7R | 79 işlem · %58 kazanan · +29.8R | – | – |
| v1 + H + H2 (2h) | 290 işlem · %51 kazanan · +83.4R | 90 işlem · %51 kazanan · +40.5R | 106 işlem · %47 kazanan · +14.2R | 94 işlem · %55 kazanan · +28.7R | – | – |
|  3y: kesin | 245 → 290 işlem | kazanma %54.3 → %51.0 | R +90.37 → +83.40 | | | |
|  1y: kesin | 78 → 90 işlem | kazanma %52.6 → %51.1 | R +37.86 → +40.55 | | | |
| v1 + H + H4 (4h) | 265 işlem · %54 kazanan · +92.8R | 82 işlem · %52 kazanan · +41.3R | 97 işlem · %52 kazanan · +20.8R | 86 işlem · %57 kazanan · +30.7R | – | – |
|  3y: kesin | 245 → 265 işlem | kazanma %54.3 → %53.6 | R +90.37 → +92.80 | | | |
|  1y: kesin | 78 → 82 işlem | kazanma %52.6 → %52.4 | R +37.86 → +41.29 | | | |
