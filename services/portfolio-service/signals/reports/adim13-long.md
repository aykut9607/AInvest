# Adım 13: long tarafı, H'nin aynası 1h'de

HL (1h long)  1h new low; at the 5m moment of the low: 1h RSI, 30m RSI and CVD, 15m RSI and CVD divergence (positive: a lower low with a higher indicator; rule 2 confirmed on the next lower frame); no active 4h leg (re-long); stop = low - 1.547 % (the 1h P.U SFP room of backtest 2), at most 5 % Funding, two variants: (a) as H: 0 <= funding <= 0.01 % (neutral, not overheated); (b) mirrored: funding <= 0 (shorts paying). Every lower candle must have closed by the signal's close. Far plan, entry at the close, one trade at a time, its own slot. Criterion (Aykut), on the whole algorithm (v1 + H + HL): BOTH the total R AND the win rate rise over the last three years AND over the last year.

Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).

| | sinyal | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |
|---|---|---|---|---|---|---|---|
| v1 + H (bugün) | | 245 işlem · %54 kazanan · +90.4R | 78 işlem · %53 kazanan · +37.9R | 88 işlem · %52 kazanan · +22.7R | 79 işlem · %58 kazanan · +29.8R | – | – |
| HL (a) funding 0 – %0,01 (H gibi), tek başına | 501 | 140 işlem · %43 kazanan · +16.1R | 42 işlem · %38 kazanan · -6.4R | 47 işlem · %51 kazanan · +22.4R | 51 işlem · %39 kazanan · +0.1R | | |
| v1 + H + HL (a) funding 0 – %0,01 (H gibi) | | 385 işlem · %50 kazanan · +106.4R | 120 işlem · %48 kazanan · +31.5R | 135 işlem · %52 kazanan · +45.0R | 130 işlem · %51 kazanan · +29.9R | – | – |
|  3y: kesin | | 245 → 385 işlem | kazanma %54.3 → %50.1 | R +90.37 → +106.43 | | | |
|  1y: kesin | | 78 → 120 işlem | kazanma %52.6 → %47.5 | R +37.86 → +31.46 | | | |
| HL (b) funding ≤ 0 (aynası), tek başına | 79 | 38 işlem · %50 kazanan · +9.0R | 15 işlem · %47 kazanan · +1.9R | 10 işlem · %70 kazanan · +7.6R | 13 işlem · %38 kazanan · -0.5R | | |
| v1 + H + HL (b) funding ≤ 0 (aynası) | | 283 işlem · %54 kazanan · +99.4R | 93 işlem · %52 kazanan · +39.7R | 98 işlem · %54 kazanan · +30.3R | 92 işlem · %55 kazanan · +29.4R | – | – |
|  3y: kesin | | 245 → 283 işlem | kazanma %54.3 → %53.7 | R +90.37 → +99.38 | | | |
|  1y: kesin | | 78 → 93 işlem | kazanma %52.6 → %51.6 | R +37.86 → +39.73 | | | |
