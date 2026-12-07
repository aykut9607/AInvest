# Uyumsuzluk + yer, 30m biriminde (olay bazında, motor gibi)

Three starts: no divergence required; the steadiest divergence (RSI on 1h); the best with the CVD (RSI on 1h + 30m + 15m and CVD on 15m). From each, gates are added by event_search.run: counted per event (the first signal of signals less than 12 h apart), chosen on keşif only and only if they help in both of its years; kontrol (the last year) is only reported. TRADE_SPEC v1 on 1h (stop = the extreme + 1.75 % / 1.55 %, plan C).

## N.U · başlangıç: şartsız (bütün yeni tepe 30m mumları)

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -1.093R · 1 olay · toplam -1.1R | -1.092R · 1 olay · toplam -1.1R |
| 1 | VETO: piyasa|delta normal | +0.045R · 399 olay · toplam +17.9R | +0.001R · 225 olay · toplam +0.2R |
| 2 | VETO: uyumsuzluk|alt dilimde RSI+CVD 2+ | +0.079R · 425 olay · toplam +33.8R | -0.038R · 227 olay · toplam -8.6R |
| 3 | VETO: seviye|S/R flip · test (değmeden) → hemen döndü (≤3 mum) | +0.102R · 421 olay · toplam +42.8R | -0.059R · 229 olay · toplam -13.4R |
| 4 | VETO: bağlam kural|4h Price action|symmetric triangle | +0.121R · 423 olay · toplam +51.2R | -0.031R · 228 olay · toplam -7.0R |

## N.U · başlangıç: RSI 30m + 15m + 5m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.123R · 452 olay · toplam -55.6R | +0.030R · 255 olay · toplam +7.7R |
| 1 | ŞART: bağlam kural|1d Elliott|X sonu | +0.379R · 51 olay · toplam +19.3R | -0.108R · 24 olay · toplam -2.6R |

## N.U · başlangıç: RSI 30m + 15m + 5m ve CVD 5m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.108R · 512 olay · toplam -55.5R | +0.102R · 268 olay · toplam +27.2R |
| 1 | ŞART: tetik dilimi kural|Smart money|FVG | +0.046R · 198 olay · toplam +9.1R | -0.109R · 100 olay · toplam -10.9R |
| 2 | ŞART: piyasa|funding ≤ %0,01 | +0.131R · 160 olay · toplam +21.0R | -0.079R · 82 olay · toplam -6.5R |
| 3 | VETO: bağlam|4h Smart money | +0.182R · 143 olay · toplam +26.1R | -0.029R · 75 olay · toplam -2.1R |
| 4 | VETO: fib|1h >1,13 | +0.222R · 125 olay · toplam +27.8R | -0.014R · 69 olay · toplam -0.9R |

## N.U · başlangıç: RSI 30m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.262R · 108 olay · toplam -28.3R | -0.063R · 60 olay · toplam -3.8R |
| 1 | ŞART: tetik dilimi kural|Hacim profili|önceki gün VWAP | +0.124R · 134 olay · toplam +16.6R | -0.334R · 55 olay · toplam -18.4R |
| 2 | VETO: tetik dilimi kural|Elliott|2. dalga sonu | +0.453R · 64 olay · toplam +29.0R | -0.537R · 30 olay · toplam -16.1R |
| 3 | VETO: piyasa|OI 24s düşüş > %2 | +0.672R · 50 olay · toplam +33.6R | -0.498R · 28 olay · toplam -14.0R |
| 4 | VETO: tetik dilimi kural|Önceki dönem|önceki hafta CLOSE | +0.746R · 48 olay · toplam +35.8R | -0.531R · 27 olay · toplam -14.3R |

## P.U · başlangıç: şartsız (bütün yeni tepe 30m mumları)

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +1.552R · 1 olay · toplam +1.6R | +1.560R · 1 olay · toplam +1.6R |
| 1 | ŞART: tetik dilimi|Hacim profili | +0.095R · 379 olay · toplam +36.1R | -0.187R · 195 olay · toplam -36.5R |
| 2 | VETO: tetik dilimi kural|Hacim profili|önceki gün VWAP | +0.144R · 410 olay · toplam +58.9R | -0.137R · 206 olay · toplam -28.3R |
| 3 | VETO: bağlam kural|seviye Hacim profili|önceki hafta POC | +0.187R · 403 olay · toplam +75.2R | -0.115R · 198 olay · toplam -22.7R |
| 4 | VETO: tetik dilimi kural|Elliott|4. dalga sonu | +0.224R · 392 olay · toplam +87.9R | -0.108R · 192 olay · toplam -20.7R |

## P.U · başlangıç: RSI 30m + 15m + 5m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.026R · 430 olay · toplam +11.0R | -0.044R · 233 olay · toplam -10.2R |
| 1 | ŞART: uyumsuzluk|alt dilim 5m RSI+CVD | +0.090R · 521 olay · toplam +46.8R | -0.103R · 248 olay · toplam -25.5R |
| 2 | VETO: piyasa|seans Avrupa (08–13) | +0.149R · 536 olay · toplam +79.9R | -0.100R · 247 olay · toplam -24.7R |
| 3 | VETO: fib|1h 0,34–0,5 | +0.183R · 525 olay · toplam +96.3R | -0.097R · 233 olay · toplam -22.5R |
| 4 | VETO: tetik dilimi kural|Hacim profili|önceki gün VAL | +0.212R · 518 olay · toplam +109.8R | -0.128R · 226 olay · toplam -28.8R |

## P.U · başlangıç: RSI 30m + 15m + 5m ve CVD 5m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.039R · 524 olay · toplam +20.6R | -0.152R · 249 olay · toplam -37.9R |
| 1 | VETO: piyasa|seans Avrupa (08–13) | +0.086R · 514 olay · toplam +44.0R | -0.078R · 235 olay · toplam -18.4R |
| 2 | VETO: bağlam kural|seviye Hacim profili|önceki hafta VAL | +0.111R · 480 olay · toplam +53.2R | -0.033R · 212 olay · toplam -7.1R |

## P.U · başlangıç: RSI 30m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.202R · 82 olay · toplam +16.6R | -0.062R · 36 olay · toplam -2.2R |
| 1 | ŞART: tetik dilimi kural|Smart money|FVG | +0.129R · 429 olay · toplam +55.3R | -0.090R · 221 olay · toplam -19.8R |
| 2 | VETO: bağlam kural|seviye Hacim profili|önceki ay VWAP | +0.161R · 416 olay · toplam +66.8R | -0.078R · 217 olay · toplam -16.9R |
| 3 | VETO: piyasa|seans gece (21–24) | +0.191R · 405 olay · toplam +77.5R | -0.117R · 207 olay · toplam -24.2R |
| 4 | VETO: piyasa|delta alış (1…2) | +0.226R · 399 olay · toplam +90.2R | -0.093R · 202 olay · toplam -18.8R |
