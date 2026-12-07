# İki N.U kurulumu: ayrı ayrı ve birlikte (aynı anda tek işlem, gerçek çıkış zamanıyla)

A  RSI + CVD on the same candle, at the previous week's high (the trigger frame's rule tree: "Önceki dönem|önceki hafta HIGH") B  RSI + CVD on the same candle, at a wick SFP of a broken 15m support (levels.py: "S/R flip · SFP fitil", level from a 15m pivot) Trade: TRADE_SPEC v1 (entry at the close; stop = the extreme + the frame's SFP room; plan C), the exit = the candle where the last part closed (a stop, the last take-profit or the 300th candle). One trade at a time: a signal is taken only if the previous trade has closed by its close. keşif = 27.11.2023 - 27.11.2025, kontrol = the last year. Data: data/work/tablo.pkl (Binance BTCUSDT perp).

- A: tetik dilimi kural|Önceki dönem|önceki hafta HIGH
- B: seviye|S/R flip · SFP fitil → 15m pivot

## A (önceki hafta tepesi)

- keşif 1. yıl: 34 işlem · -0.229R/işlem · toplam **-7.8R** · kazanan %35 · en büyük düşüş 8.3R · en uzun kayıp serisi 4
- keşif 2. yıl: 27 işlem · +0.262R/işlem · toplam **+7.1R** · kazanan %52 · en büyük düşüş 3.5R · en uzun kayıp serisi 3
- **keşif (2 yıl): 61 işlem · -0.012R/işlem · toplam **-0.7R** · kazanan %43 · en büyük düşüş 10.5R · en uzun kayıp serisi 4**
- **kontrol (son yıl): 32 işlem · +0.087R/işlem · toplam **+2.8R** · kazanan %50 · en büyük düşüş 5.0R · en uzun kayıp serisi 4**
- dilimler: {'15m': 47, '30m': 19, '45m': 15, '1h': 12}

## B (kırılmış 15m desteğine fitilli dönüş)

- keşif 1. yıl: 57 işlem · -0.024R/işlem · toplam **-1.4R** · kazanan %46 · en büyük düşüş 11.5R · en uzun kayıp serisi 9
- keşif 2. yıl: 48 işlem · +0.331R/işlem · toplam **+15.9R** · kazanan %56 · en büyük düşüş 4.0R · en uzun kayıp serisi 3
- **keşif (2 yıl): 105 işlem · +0.138R/işlem · toplam **+14.5R** · kazanan %50 · en büyük düşüş 11.5R · en uzun kayıp serisi 9**
- **kontrol (son yıl): 55 işlem · +0.232R/işlem · toplam **+12.8R** · kazanan %47 · en büyük düşüş 6.3R · en uzun kayıp serisi 4**
- dilimler: {'15m': 160}

## A veya B (birlikte)

- keşif 1. yıl: 85 işlem · -0.093R/işlem · toplam **-7.9R** · kazanan %42 · en büyük düşüş 11.5R · en uzun kayıp serisi 8
- keşif 2. yıl: 73 işlem · +0.325R/işlem · toplam **+23.7R** · kazanan %55 · en büyük düşüş 5.1R · en uzun kayıp serisi 3
- **keşif (2 yıl): 158 işlem · +0.100R/işlem · toplam **+15.8R** · kazanan %48 · en büyük düşüş 12.3R · en uzun kayıp serisi 8**
- **kontrol (son yıl): 81 işlem · +0.176R/işlem · toplam **+14.3R** · kazanan %48 · en büyük düşüş 11.2R · en uzun kayıp serisi 6**
- dilimler: {'15m': 194, '30m': 20, '1h': 13, '45m': 12}

- Birlikte alınan işlemlerin 1 tanesinde iki kurulum aynı sinyalde: 1 işlem · -1.060R/işlem · toplam **-1.1R** · kazanan %0 · en büyük düşüş 1.1R · en uzun kayıp serisi 1
- Yalnız A: 91 işlem · +0.047R/işlem · toplam **+4.3R** · kazanan %46 · en büyük düşüş 9.4R · en uzun kayıp serisi 5
- Yalnız B: 147 işlem · +0.183R/işlem · toplam **+26.9R** · kazanan %50 · en büyük düşüş 10.4R · en uzun kayıp serisi 8
