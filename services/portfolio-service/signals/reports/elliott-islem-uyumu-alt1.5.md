# Motor işlemi açtıktan sonra Elliott'a uyum: işlemlerin başarısı

At each trade of the step-18 algorithm, on 1h and on 4h (perp candles, ATR x 3 swings): the swing points confirmed by the entry plus the running extreme since the last one (the trade's own top / bottom, not confirmed yet). For a short the running extreme is a high (a long: a low); the hard rules of our detector / checker decide which readings are possible for it: end5 the end of wave 5 of an impulse (0-1-2-3-4 + the extreme), hard rules pass endC the end of C of a zigzag / flat (S-A-B + the extreme) w2B wave 2 or B: the extreme retraces 0.382-0.886 of the previous leg and does not pass its start (3 / C expected next) top3 the top of wave 3 of an impulse (0-1-2 + the extreme beyond 1): wave 4 against it expected next A trade is "consistent" if at least one reading exists; the readings are reported one by one (a trade can have several), plus the trades with none. Compared with the trades of the other group (two-proportion z) in the last 3 years and the last year.
.\venv\Scripts\python.exe -m signals.sources.elliott_trade_check -> signals/reports/elliott-islem-uyumu.md

'after' = işlemin tepesi/dibi girişte zaten teyit edilmiş (fiyat dönmüş); Elliott okuması o uç için yapılmadı.
**İç yapılı (katı) sürüm:** her okuma ancak alt derecenin (1h için 15m, 4h için 1h) tepe/dipleri izin veriyorsa sayılır: 5'in sonu = 3 ve 5 beşli, 2 ve 4 beşli değil; C'nin sonu = C beşli, B beşli değil; 2/B = son bacak üçlü; 3'ün tepesi = 1 ve 3 beşli, 2 üçlü (`signals/patterns/inner.py`).

## Son 3 yıl (bugünkü algoritma: 414 · %55.6 · +126.7R)

### 1h swing'leri

İşlemin son bacağının (1h) iç yapısı: beşli 119, diyagonal 9, üçlü 114, bilinmez 36.

| grup | işlem · kazanma · R | geri kalanlara göre |
|---|---|---|
| en az bir uyumlu okuma | 98 · %61.2 · +27.4R | z +1.3 |
| hiç okuma yok | 181 · %54.1 · +52.4R | z -0.5 |
| uç girişte zaten teyitli (after) | 135 · %53.3 · +46.9R | |
| 5. dalganın sonu | 4 · %75.0 · +2.5R | — |
| C'nin sonu | 36 · %55.6 · +4.5R | z +0.0 |
| 2. dalga / B | 62 · %64.5 · +22.9R | z +1.5 |
| 3. dalganın tepesi (4 gelir) | 12 · %66.7 · +6.3R | z +0.8 |
| yalnız '3'ün tepesi' (5 ya da C değil) | 0 | — |

### 4h swing'leri

İşlemin son bacağının (4h) iç yapısı: beşli 76, diyagonal 7, üçlü 71, bilinmez 27.

| grup | işlem · kazanma · R | geri kalanlara göre |
|---|---|---|
| en az bir uyumlu okuma | 78 · %51.3 · +33.4R | z -0.8 |
| hiç okuma yok | 109 · %46.8 · +7.8R | z -2.1 |
| uç girişte zaten teyitli (after) | 227 · %61.2 · +85.5R | |
| 5. dalganın sonu | 4 · %75.0 · +2.2R | — |
| C'nin sonu | 34 · %50.0 · +25.8R | z -0.7 |
| 2. dalga / B | 44 · %52.3 · +7.6R | z -0.5 |
| 3. dalganın tepesi (4 gelir) | 14 · %42.9 · +5.3R | z -1.0 |
| yalnız '3'ün tepesi' (5 ya da C değil) | 0 | — |

1h'te 5 / C sonu **ve** 4h'te 5 / C / 2-B: 12 · %50.0 · +3.4R (z -0.4).

| algoritmaya etkisi | işlem · kazanma · R |
|---|---|
| bugün | 414 · %55.6 · +126.7R |
| yalnız 1h'te 5 ya da C sonu olanlar | 36 · %55.6 · +4.5R |
| 1h'te hiç okuma olmayanlar çıkarılırsa | 233 · %56.7 · +74.3R |
| 1h'te 5 ya da C sonu olanlar 2 kat | 414 · %55.6 · +131.2R |

## Son 1 yıl (bugünkü algoritma: 124 · %55.6 · +45.1R)

### 1h swing'leri

İşlemin son bacağının (1h) iç yapısı: beşli 40, diyagonal 4, üçlü 30, bilinmez 11.

| grup | işlem · kazanma · R | geri kalanlara göre |
|---|---|---|
| en az bir uyumlu okuma | 27 · %59.3 · +13.4R | z +0.4 |
| hiç okuma yok | 58 · %55.2 · +18.9R | z -0.1 |
| uç girişte zaten teyitli (after) | 39 · %53.8 · +12.8R | |
| 5. dalganın sonu | 1 · %100.0 · +2.9R | — |
| C'nin sonu | 9 · %33.3 · -1.3R | z -1.4 |
| 2. dalga / B | 18 · %72.2 · +14.7R | z +1.5 |
| 3. dalganın tepesi (4 gelir) | 2 · %50.0 · -1.0R | — |
| yalnız '3'ün tepesi' (5 ya da C değil) | 0 | — |

### 4h swing'leri

İşlemin son bacağının (4h) iç yapısı: beşli 19, diyagonal 1, üçlü 27, bilinmez 6.

| grup | işlem · kazanma · R | geri kalanlara göre |
|---|---|---|
| en az bir uyumlu okuma | 25 · %44.0 · +8.5R | z -1.3 |
| hiç okuma yok | 28 · %57.1 · +9.6R | z +0.2 |
| uç girişte zaten teyitli (after) | 71 · %59.2 · +27.0R | |
| 5. dalganın sonu | 1 · %100.0 · +0.3R | — |
| C'nin sonu | 8 · %62.5 · +7.0R | z +0.4 |
| 2. dalga / B | 17 · %35.3 · +1.5R | z -1.8 |
| 3. dalganın tepesi (4 gelir) | 4 · %50.0 · +0.5R | — |
| yalnız '3'ün tepesi' (5 ya da C değil) | 0 | — |

1h'te 5 / C sonu **ve** 4h'te 5 / C / 2-B: 3 · %0.0 · -2.2R (—).

| algoritmaya etkisi | işlem · kazanma · R |
|---|---|
| bugün | 124 · %55.6 · +45.1R |
| yalnız 1h'te 5 ya da C sonu olanlar | 9 · %33.3 · -1.3R |
| 1h'te hiç okuma olmayanlar çıkarılırsa | 66 · %56.1 · +26.2R |
| 1h'te 5 ya da C sonu olanlar 2 kat | 124 · %55.6 · +43.8R |

