# Olay bazında kapılar (motor gibi: her olaydan ilk sinyal)

The same top often fires on 15m, 30m, 45m and 1h, one after the other; the engine takes one trade at a time. So a filter is judged on EVENTS: after the filter, signals of one side less than GAP apart form one event, and only its first signal is traded. Rules are chosen on keşif (27.11.2023 - 27.11.2025) only, and only if their effect on the event R has the same sign in both of its years; kontrol (the last year) is only reported. Goal: the total net R of keşif events (at least MIN_EVENTS events in keşif). TRADE_SPEC v1 (plan C). Tables: data/work/tablo.pkl (RSI + CVD) and tablo-rsi.pkl (RSI only).

## N.U · RSI + CVD aynı mumda

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -0.208R · 4 olay · toplam -0.8R | -0.563R · 5 olay · toplam -2.8R |
| 1 | ŞART: seviye|S/R flip · SFP fitil → 15m pivot | +0.186R · 113 olay · toplam +21.0R | +0.147R · 59 olay · toplam +8.7R |
| 2 | VETO: bağlam kural|seviye Hacim profili|önceki hafta POC | +0.271R · 104 olay · toplam +28.2R | +0.087R · 55 olay · toplam +4.8R |
| 3 | VETO: fib|1h 1–1,13 (uç SFP bölgesi) | +0.326R · 100 olay · toplam +32.6R | +0.084R · 54 olay · toplam +4.6R |
| 4 | VETO: bağlam kural|seviye Hacim profili|önceki ay VAL | +0.391R · 93 olay · toplam +36.3R | +0.084R · 54 olay · toplam +4.6R |

## P.U · RSI + CVD aynı mumda

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +0.552R · 5 olay · toplam +2.8R | +1.242R · 4 olay · toplam +5.0R |
| 1 | ŞART: uyumsuzluk|alt dilim 30m RSI+CVD | +0.156R · 523 olay · toplam +81.8R | -0.065R · 249 olay · toplam -16.1R |
| 2 | VETO: uyumsuzluk|alt dilimde RSI+CVD 1 | +0.180R · 533 olay · toplam +95.8R | -0.067R · 247 olay · toplam -16.5R |
| 3 | VETO: piyasa|sinyale gelen hareket %3–6 | +0.274R · 406 olay · toplam +111.1R | -0.213R · 162 olay · toplam -34.6R |
| 4 | VETO: tetik dilimi kural|Hacim profili|önceki gün VWAP | +0.304R · 406 olay · toplam +123.5R | -0.205R · 162 olay · toplam -33.1R |

## N.U · Yalnız RSI

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | -1.109R · 1 olay · toplam -1.1R | -1.067R · 1 olay · toplam -1.1R |
| 1 | ŞART: fib|1d 0,618–0,786 | +0.263R · 60 olay · toplam +15.8R | +0.164R · 24 olay · toplam +3.9R |
| 2 | VETO: tetik dilimi kural|Price action|S/R flip | +0.455R · 61 olay · toplam +27.8R | +0.270R · 26 olay · toplam +7.0R |
| 3 | VETO: fib|1h 0,618–0,786 | +0.526R · 61 olay · toplam +32.1R | +0.234R · 32 olay · toplam +7.5R |
| 4 | VETO: tetik dilimi kural|Önceki dönem|önceki gün CLOSE | +0.575R · 64 olay · toplam +36.8R | +0.191R · 33 olay · toplam +6.3R |

## P.U · Yalnız RSI

| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |
|---|---|---|---|
| 0 | temel | +1.944R · 1 olay · toplam +1.9R | +1.530R · 1 olay · toplam +1.5R |
| 1 | ŞART: uyumsuzluk|alt dilim 30m RSI+CVD | +0.098R · 501 olay · toplam +49.3R | -0.081R · 246 olay · toplam -20.0R |
| 2 | ŞART: uyumsuzluk|CVD 1. kural | +0.156R · 525 olay · toplam +81.7R | -0.067R · 247 olay · toplam -16.4R |
| 3 | VETO: fib|1h 0,886–1 | +0.179R · 525 olay · toplam +93.9R | -0.028R · 245 olay · toplam -6.9R |
| 4 | VETO: fib|4h <0,34 | +0.208R · 507 olay · toplam +105.6R | -0.062R · 236 olay · toplam -14.7R |
