# Adım 49: denetim, kesik veri testinin göremediği iki zamanlama

1. M2 golden's x2 size (step 18: our 15m RSI / CVD divergence at the fill) is read on the FILL candle, known only at its close; the limit order filled during that candle, so its size had to be set before. Honest: the last candle closed before the fill, or no x2. 2. Binance's 5m OI value stamped t follows the trading of the bar that STARTS at t (|dOI| vs volume: corr 0.57 with that bar, 0.49 with the bar ending at t), so it is known only ~5 min after its stamp. HL's "OI fell with the price" reads it at the decision: 5 min early. Honest: OI used 5 min after its stamp. (The big accounts' ratio is read at the signal candle's OPEN, 15 min / 1 h before the decision: no issue.)

| durum | dönem | işlem | kazanma | R | kasa %1,52 (düşüş) | kasa, G'nin düşüşünde | HL | M2 golden |
|---|---|---|---|---|---|---|---|---|
| G (bugün) | son 3 yıl | 253 | %62.9 | +121.7R | 8,843 $ (%11.4) | 8,843 $ | 14 · %64.3 · +10.3R | 72 · %59.7 · +15.0R |
| G (bugün) | son 1 yıl | 74 | %63.6 | +45.5R | 2,379 $ (%11.4) | 2,379 $ | 8 · %62.5 · +5.6R | 16 · %56.2 · +0.2R |
| 1. M2 ×2: dolumdan önceki mum | son 3 yıl | 253 | %62.9 | +129.1R | 9,517 $ (%10.3) | 11,029 $ | 14 · %64.3 · +10.3R | 72 · %59.7 · +22.4R |
| 1. M2 ×2: dolumdan önceki mum | son 1 yıl | 74 | %63.6 | +48.5R | 2,457 $ (%10.3) | 2,575 $ | 8 · %62.5 · +5.6R | 16 · %56.2 · +3.2R |
| 1. M2 ×2 yok | son 3 yıl | 253 | %62.9 | +119.9R | 8,641 $ (%10.3) | 9,962 $ | 14 · %64.3 · +10.3R | 72 · %59.7 · +13.2R |
| 1. M2 ×2 yok | son 1 yıl | 74 | %63.6 | +45.9R | 2,385 $ (%10.3) | 2,491 $ | 8 · %62.5 · +5.6R | 16 · %56.2 · +0.6R |
| 2. HL: OI 5 dk sonra | son 3 yıl | 253 | %62.5 | +120.2R | 8,553 $ (%11.5) | 8,262 $ | 14 · %57.1 · +8.8R | 72 · %59.7 · +15.0R |
| 2. HL: OI 5 dk sonra | son 1 yıl | 74 | %63.6 | +45.5R | 2,379 $ (%11.4) | 2,379 $ | 8 · %62.5 · +5.6R | 16 · %56.2 · +0.2R |
| 1 + 2 (M2 ×2 yok, OI 5 dk) | son 3 yıl | 253 | %62.5 | +118.4R | 8,357 $ (%11.5) | 8,081 $ | 14 · %57.1 · +8.8R | 72 · %59.7 · +13.2R |
| 1 + 2 (M2 ×2 yok, OI 5 dk) | son 1 yıl | 74 | %63.6 | +45.9R | 2,385 $ (%10.3) | 2,491 $ | 8 · %62.5 · +5.6R | 16 · %56.2 · +0.6R |
