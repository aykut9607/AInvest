# Uyumsuzluk + yer, 4h biriminde (olay bazında, motor gibi)

Three starts: no divergence required; the steadiest divergence (RSI on 1h); the best with the CVD (RSI on 1h + 30m + 15m and CVD on 15m). From each, gates are added by event_search.run: counted per event (the first signal of signals less than 12 h apart), chosen on keşif only and only if they help in both of its years; kontrol (the last year) is only reported. TRADE_SPEC v1 on 1h (stop = the extreme + 1.75 % / 1.55 %, plan C).

## N.U · başlangıç: şartsız (bütün yeni tepe 4h mumları)

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.130R · 331 olay · toplam -43.2R | -0.197R · 136 olay · toplam -26.8R |
| 1 | ŞART: fib|1d 0,618–0,786 | +0.255R · 78 olay · toplam +19.9R | -0.978R · 35 olay · toplam -34.2R |
| 2 | VETO: piyasa|4h trend aşağı | +0.451R · 64 olay · toplam +28.9R | -0.956R · 23 olay · toplam -22.0R |
| 3 | VETO: bağlam kural|seviye Hacim profili|önceki ay VWAP | +0.620R · 60 olay · toplam +37.2R | -0.959R · 24 olay · toplam -23.0R |
| 4 | VETO: bağlam kural|seviye Hacim profili|önceki ay POC | +0.821R · 52 olay · toplam +42.7R | -0.950R · 21 olay · toplam -20.0R |

## N.U · başlangıç: RSI 4h + 1h + 30m + 15m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.231R · 184 olay · toplam -42.4R | -0.143R · 60 olay · toplam -8.6R |
| 1 | ŞART: piyasa|OI 24s ±%2 | -0.156R · 97 olay · toplam -15.2R | -0.230R · 37 olay · toplam -8.5R |
| 2 | ŞART: tetik dilimi|Hacim profili | -0.009R · 49 olay · toplam -0.5R | -0.408R · 21 olay · toplam -8.6R |

## N.U · başlangıç: RSI 4h + 1h + 30m + 15m ve CVD 15m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.290R · 139 olay · toplam -40.3R | -0.041R · 29 olay · toplam -1.2R |

## N.U · başlangıç: RSI 4h

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.175R · 456 olay · toplam -79.8R | -0.087R · 174 olay · toplam -15.2R |
| 1 | ŞART: piyasa|OI 24s artış > %2 | +0.072R · 127 olay · toplam +9.2R | +0.102R · 45 olay · toplam +4.6R |
| 2 | VETO: eş zamanlı|RSI 4 dilimde | +0.257R · 87 olay · toplam +22.4R | +0.196R · 37 olay · toplam +7.2R |
| 3 | ŞART: piyasa|hacim normal | +0.424R · 65 olay · toplam +27.5R | +0.256R · 28 olay · toplam +7.2R |
| 4 | VETO: seviye|15m S/R flip SFP fitil (saat içinde) | +0.499R · 62 olay · toplam +31.0R | +0.350R · 25 olay · toplam +8.8R |

## P.U · başlangıç: şartsız (bütün yeni tepe 4h mumları)

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.053R · 358 olay · toplam +18.8R | +0.028R · 146 olay · toplam +4.1R |
| 1 | VETO: piyasa|seans Asya (00–08 UTC) | +0.132R · 543 olay · toplam +71.9R | +0.162R · 237 olay · toplam +38.4R |
| 2 | ŞART: piyasa|delta normal | +0.178R · 485 olay · toplam +86.4R | +0.164R · 219 olay · toplam +36.0R |
| 3 | VETO: bağlam kural|4h Smart money|FVG | +0.208R · 465 olay · toplam +96.5R | +0.166R · 203 olay · toplam +33.6R |
| 4 | VETO: fib|1h 0,5–0,618 | +0.221R · 447 olay · toplam +99.0R | +0.163R · 196 olay · toplam +32.0R |

## P.U · başlangıç: RSI 4h + 1h + 30m + 15m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.153R · 171 olay · toplam +26.2R | +0.162R · 63 olay · toplam +10.2R |

## P.U · başlangıç: RSI 4h + 1h + 30m + 15m ve CVD 15m

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.020R · 112 olay · toplam +2.2R | +0.236R · 36 olay · toplam +8.5R |

## P.U · başlangıç: RSI 4h

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.027R · 434 olay · toplam +11.7R | +0.191R · 191 olay · toplam +36.5R |
| 1 | ŞART: piyasa|4h trend aşağı | +0.410R · 156 olay · toplam +64.0R | +0.573R · 60 olay · toplam +34.4R |
