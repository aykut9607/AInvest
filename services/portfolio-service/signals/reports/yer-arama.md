# Uyumsuzluk + yer, 1h biriminde (olay bazında, motor gibi)

Three starts: no divergence required; the steadiest divergence (RSI on 1h); the best with the CVD (RSI on 1h + 30m + 15m and CVD on 15m). From each, gates are added by event_search.run: counted per event (the first signal of signals less than 12 h apart), chosen on keşif only and only if they help in both of its years; kontrol (the last year) is only reported. TRADE_SPEC v1 on 1h (stop = the extreme + 1.75 % / 1.55 %, plan C).

## N.U · başlangıç: şartsız (bütün yeni tepe 1h mumları)

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.546R · 6 olay · toplam -3.3R | -1.059R · 1 olay · toplam -1.1R |
| 1 | ŞART: fib|1d 0,618–0,786 | +0.358R · 63 olay · toplam +22.6R | -0.061R · 25 olay · toplam -1.5R |
| 2 | VETO: eş zamanlı|CVD 15m | +0.454R · 65 olay · toplam +29.5R | -0.156R · 29 olay · toplam -4.5R |
| 3 | VETO: seviye|S/R flip · test (değmeden) → orta kırılım (0,3–1 ATR) | +0.512R · 66 olay · toplam +33.8R | -0.186R · 30 olay · toplam -5.6R |
| 4 | VETO: fib|4h 0,886–1 | +0.584R · 64 olay · toplam +37.4R | -0.235R · 30 olay · toplam -7.0R |

## N.U · başlangıç: RSI 1h

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.162R · 354 olay · toplam -57.5R | +0.026R · 172 olay · toplam +4.5R |
| 1 | ŞART: bağlam kural|seviye Önceki dönem|önceki hafta OPEN | +0.263R · 62 olay · toplam +16.3R | +0.028R · 38 olay · toplam +1.0R |
| 2 | VETO: bağlam kural|seviye Hacim profili|önceki hafta VAH | +0.559R · 50 olay · toplam +27.9R | +0.132R · 26 olay · toplam +3.4R |
| 3 | VETO: piyasa|seans gece (21–24) | +0.664R · 50 olay · toplam +33.2R | +0.178R · 25 olay · toplam +4.5R |
| 4 | VETO: fib|4h 0,886–1 | +0.735R · 48 olay · toplam +35.3R | +0.152R · 23 olay · toplam +3.5R |

## N.U · başlangıç: RSI 1h + 30m + 15m ve CVD 15m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.087R · 483 olay · toplam -41.8R | +0.079R · 206 olay · toplam +16.2R |
| 1 | ŞART: fib|4h bacak yok | +0.098R · 185 olay · toplam +18.1R | +0.141R · 107 olay · toplam +15.1R |
| 2 | ŞART: piyasa|funding ≤ %0,01 | +0.204R · 158 olay · toplam +32.3R | +0.221R · 94 olay · toplam +20.8R |
| 3 | ŞART: bağlam|seviye Hacim profili | +0.351R · 131 olay · toplam +45.9R | +0.144R · 80 olay · toplam +11.5R |
| 4 | ŞART: bağlam|seviye Önceki dönem | +0.401R · 124 olay · toplam +49.7R | +0.172R · 77 olay · toplam +13.2R |

## P.U · başlangıç: şartsız (bütün yeni tepe 1h mumları)

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.568R · 9 olay · toplam +5.1R | -1.063R · 3 olay · toplam -3.2R |
| 1 | ŞART: uyumsuzluk|alt dilim 45m RSI+CVD | +0.205R · 494 olay · toplam +101.1R | -0.054R · 239 olay · toplam -13.0R |
| 2 | VETO: bağlam kural|4h Elliott|2. dalga sonu | +0.259R · 496 olay · toplam +128.4R | -0.069R · 247 olay · toplam -17.1R |
| 3 | VETO: tetik dilimi kural|EXT bandı|Pazartesi | +0.266R · 491 olay · toplam +130.6R | -0.066R · 249 olay · toplam -16.6R |
| 4 | VETO: tetik dilimi kural|Hacim profili|önceki hafta POC | +0.272R · 493 olay · toplam +134.2R | -0.058R · 244 olay · toplam -14.3R |

## P.U · başlangıç: RSI 1h

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.104R · 349 olay · toplam +36.2R | -0.195R · 179 olay · toplam -34.8R |
| 1 | ŞART: uyumsuzluk|alt dilimde RSI+CVD 2+ | +0.158R · 510 olay · toplam +80.7R | -0.099R · 251 olay · toplam -24.7R |
| 2 | VETO: bağlam kural|seviye Hacim profili|önceki hafta POC | +0.210R · 484 olay · toplam +101.7R | -0.180R · 239 olay · toplam -43.0R |
| 3 | VETO: bağlam kural|4h Elliott|B sonu | +0.244R · 476 olay · toplam +116.3R | -0.127R · 235 olay · toplam -29.8R |
| 4 | VETO: bağlam|1d Fibonacci | +0.278R · 466 olay · toplam +129.7R | -0.091R · 227 olay · toplam -20.6R |

## P.U · başlangıç: RSI 1h + 30m + 15m ve CVD 15m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.150R · 474 olay · toplam +71.1R | -0.049R · 213 olay · toplam -10.5R |
| 1 | VETO: piyasa|1d trend sinyal yönünde | +0.288R · 336 olay · toplam +96.9R | -0.040R · 184 olay · toplam -7.3R |
| 2 | VETO: bağlam|4h Elliott | +0.367R · 288 olay · toplam +105.7R | +0.004R · 151 olay · toplam +0.7R |
| 3 | VETO: piyasa|hacim patlama (> 3x) | +0.411R · 271 olay · toplam +111.4R | +0.030R · 144 olay · toplam +4.3R |
