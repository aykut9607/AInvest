# v1 ve yeni 1h kurulumu: ayrı ayrı ve birlikte (aynı anda tek işlem, gerçek çıkış)

v1   15m: RSI + CVD on the same candle + a wick SFP of a broken 15m support (data/work/tablo.pkl, signals/live/v1.py) H    1h unit (data/work/tablo-1h.pkl): RSI divergence on 1h, 30m and 15m at the moment of the hour's extreme, CVD divergence on 15m, no active 4h leg (fib|4h bacak yok), funding <= 0.01 % (not crowded longs); short at the hour's close, stop = its high + 1.75 % Both: TRADE_SPEC v1 (plan C), one trade at a time across both, keşif = the first two years, kontrol = the last year.

## v1 (15m)

- keşif 1. yıl: 57 işlem · -0.024R/işlem · toplam **-1.4R** · kazanan %46 · en büyük düşüş 11.5R · en uzun kayıp serisi 9
- keşif 2. yıl: 48 işlem · +0.331R/işlem · toplam **+15.9R** · kazanan %56 · en büyük düşüş 4.0R · en uzun kayıp serisi 3
- **keşif: 105 işlem · +0.138R/işlem · toplam **+14.5R** · kazanan %50 · en büyük düşüş 11.5R · en uzun kayıp serisi 9**
- **kontrol: 55 işlem · +0.232R/işlem · toplam **+12.8R** · kazanan %47 · en büyük düşüş 6.3R · en uzun kayıp serisi 4**
- kurulumlar: {'v1': 160}

## H (1h)

- keşif 1. yıl: 50 işlem · +0.171R/işlem · toplam **+8.5R** · kazanan %48 · en büyük düşüş 5.2R · en uzun kayıp serisi 5
- keşif 2. yıl: 39 işlem · +0.272R/işlem · toplam **+10.6R** · kazanan %54 · en büyük düşüş 4.8R · en uzun kayıp serisi 4
- **keşif: 89 işlem · +0.215R/işlem · toplam **+19.1R** · kazanan %51 · en büyük düşüş 5.2R · en uzun kayıp serisi 5**
- **kontrol: 43 işlem · +0.175R/işlem · toplam **+7.5R** · kazanan %47 · en büyük düşüş 4.6R · en uzun kayıp serisi 4**
- kurulumlar: {'H': 132}

## v1 + H birlikte

- keşif 1. yıl: 89 işlem · +0.010R/işlem · toplam **+0.9R** · kazanan %44 · en büyük düşüş 7.4R · en uzun kayıp serisi 6
- keşif 2. yıl: 66 işlem · +0.230R/işlem · toplam **+15.2R** · kazanan %52 · en büyük düşüş 3.5R · en uzun kayıp serisi 3
- **keşif: 155 işlem · +0.104R/işlem · toplam **+16.1R** · kazanan %47 · en büyük düşüş 7.8R · en uzun kayıp serisi 6**
- **kontrol: 71 işlem · +0.162R/işlem · toplam **+11.5R** · kazanan %45 · en büyük düşüş 10.1R · en uzun kayıp serisi 5**
- kurulumlar: {'H': 124, 'v1': 102}
