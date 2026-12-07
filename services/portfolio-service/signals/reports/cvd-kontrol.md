# CVD kontrolü (BTC, 27.11.2023 – 27.11.2026)

1. The side: the 5m delta (aggressor buys - sells) must rise with the 5m price change; a flipped side would give a negative correlation. 2. Bybit BTCUSD (inverse perp, USD) against Binance BTCUSDT (USD-M perp, USDT; data.binance.vision 5m klines, taker-buy volume): correlation of the delta per candle and how often it has the same sign, per frame. 3. The divergence definition, at the real tops / bottoms (zigzag 1h ... 1w, the 5m moment of the extreme; div_frames), rule 1 only: close   CVD at the candle's close below the previous candle's (= the candle's own delta is negative): what we used so far tepe    the CVD candle's high below the previous CVD candle's high, as CVD candles are drawn (ExoCharts): high = the highest of the previous close and every 5m close inside the candle (on 5m: the previous close and its own close) for both exchanges; prices and tops are Bybit's. Mirrored for bottoms (CVD lows).

## 1–2. Taraf ve iki borsa

Ortak 5m mum: 315,936. Binance'te olmayan Bybit mumu: 0.

| Dilim | Bybit: delta ~ fiyat değişimi (korelasyon) | Binance: delta ~ fiyat değişimi | Bybit ~ Binance delta (korelasyon) | aynı işaret |
|---|---|---|---|---|
| 5m | 0.43 | 0.70 | 0.50 | %69 |
| 15m | 0.47 | 0.73 | 0.52 | %69 |
| 30m | 0.49 | 0.74 | 0.53 | %68 |
| 1h | 0.50 | 0.74 | 0.53 | %68 |
| 4h | 0.51 | 0.74 | 0.54 | %67 |
| 1d | 0.54 | 0.77 | 0.59 | %71 |

## 3. N.U: bütün tepeler (1h … 1w, 1003), yalnız 1. kural

Hücre: tepelerde % (referans %) · kat = tepedeki / referanstaki.

| Dilim | RSI | Bybit close | Binance close | Bybit tepe | Binance tepe |
|---|---|---|---|---|---|
| 1h | %46 (%31) · 1.50 | %39 (%39) · 1.01 | %36 (%36) · 1.00 | %24 (%30) · 0.78 | %14 (%24) · 0.57 |
| 45m | %38 (%31) · 1.20 | %35 (%38) · 0.91 | %30 (%34) · 0.89 | %19 (%26) · 0.72 | %12 (%20) · 0.58 |
| 30m | %47 (%32) · 1.45 | %39 (%37) · 1.07 | %35 (%33) · 1.07 | %18 (%25) · 0.73 | %15 (%19) · 0.82 |
| 15m | %45 (%37) · 1.24 | %39 (%35) · 1.10 | %34 (%31) · 1.08 | %19 (%21) · 0.90 | %13 (%14) · 0.88 |
| 5m | %41 (%36) · 1.13 | %29 (%31) · 0.93 | %30 (%27) · 1.11 | %17 (%15) · 1.15 | %8 (%9) · 0.89 |
| herhangi biri | %77 (%69) · 1.12 | %64 (%64) · 1.00 | %64 (%62) · 1.02 | %39 (%45) · 0.86 | %22 (%35) · 0.63 |

### N.U: RSI ve CVD aynı dilimde

| Dilim | Bybit close | Binance close | Bybit tepe | Binance tepe |
|---|---|---|---|---|
| 1h | %26 (%19) · 1.32 | %27 (%23) · 1.21 | %13 (%12) · 1.16 | %10 (%10) · 1.01 |
| 45m | %22 (%19) · 1.16 | %25 (%22) · 1.14 | %8 (%10) · 0.84 | %8 (%9) · 0.92 |
| 30m | %29 (%19) · 1.51 | %29 (%22) · 1.30 | %12 (%10) · 1.27 | %10 (%8) · 1.22 |
| 15m | %29 (%20) · 1.41 | %29 (%24) · 1.25 | %10 (%9) · 1.11 | %7 (%7) · 1.09 |
| 5m | %20 (%19) · 1.06 | %24 (%21) · 1.13 | %9 (%7) · 1.32 | %4 (%4) · 1.07 |
| herhangi biri | %53 (%46) · 1.16 | %59 (%51) · 1.15 | %25 (%24) · 1.04 | %18 (%19) · 0.92 |

## 3. P.U: bütün dipler (1h … 1w, 1007), yalnız 1. kural

Hücre: tepelerde % (referans %) · kat = tepedeki / referanstaki.

| Dilim | RSI | Bybit close | Binance close | Bybit tepe | Binance tepe |
|---|---|---|---|---|---|
| 1h | %42 (%32) · 1.29 | %23 (%33) · 0.70 | %26 (%30) · 0.85 | %13 (%25) · 0.54 | %13 (%18) · 0.71 |
| 45m | %44 (%32) · 1.35 | %25 (%31) · 0.79 | %26 (%30) · 0.86 | %9 (%21) · 0.44 | %10 (%15) · 0.65 |
| 30m | %41 (%34) · 1.21 | %26 (%31) · 0.84 | %26 (%29) · 0.89 | %12 (%19) · 0.61 | %9 (%14) · 0.65 |
| 15m | %50 (%38) · 1.33 | %31 (%30) · 1.03 | %29 (%29) · 0.99 | %13 (%16) · 0.82 | %11 (%12) · 0.94 |
| 5m | %46 (%38) · 1.22 | %26 (%26) · 0.99 | %28 (%26) · 1.05 | %9 (%12) · 0.78 | %9 (%8) · 1.14 |
| herhangi biri | %78 (%70) · 1.11 | %52 (%57) · 0.91 | %55 (%58) · 0.95 | %23 (%38) · 0.62 | %20 (%28) · 0.72 |

### P.U: RSI ve CVD aynı dilimde

| Dilim | Bybit close | Binance close | Bybit tepe | Binance tepe |
|---|---|---|---|---|
| 1h | %19 (%18) · 1.05 | %23 (%21) · 1.09 | %9 (%10) · 0.87 | %9 (%8) · 1.09 |
| 45m | %18 (%17) · 1.05 | %22 (%20) · 1.10 | %5 (%9) · 0.63 | %7 (%7) · 1.00 |
| 30m | %21 (%18) · 1.20 | %23 (%21) · 1.09 | %8 (%8) · 0.98 | %7 (%7) · 1.01 |
| 15m | %25 (%19) · 1.33 | %27 (%22) · 1.23 | %9 (%7) · 1.21 | %8 (%6) · 1.33 |
| 5m | %19 (%17) · 1.11 | %24 (%21) · 1.16 | %4 (%5) · 0.69 | %6 (%4) · 1.44 |
| herhangi biri | %47 (%43) · 1.09 | %53 (%49) · 1.07 | %17 (%20) · 0.84 | %15 (%16) · 0.93 |
