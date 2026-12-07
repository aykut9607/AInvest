# Adım 47: provada olmayan maliyetler (funding, kayma)

Araştırma algoritması (F), 1.000 $, risk %1,52 × kurulum ağırlıkları. Komisyon zaten içinde (%0,10–0,11). Eklenenler: **funding** (sinyal mumu ile çıkış arasındaki her 8 saatlik Binance funding'i, bütün pozisyon üzerinden; long artıyı öder, short alır; kısmi kâr almalar pozisyonu küçülttüğü için gerçek tutar daha küçük) ve **kayma** (fiyatın %'si: kapanışta piyasa emriyle giriş v1 / H / HL / M1'de; M2 limit emirle girer; stopla çıkış r ≤ −0,9R). Normal: giriş %0,02, stop %0,05; kötü: giriş %0,05, stop %0,15. Maliyet işlemin kendi stop mesafesiyle R'ye çevrilir (maliyet % / stop %). Ölçülmeyen: dokunulup dolmayan limit emirler (kâr hedefleri, M2 girişleri).

## Stop mesafesi (maliyetin R'ye çevrildiği ölçü, son 3 yıl, girişin %'si)

| kurulum | işlem | medyan | en dar %10 |
|---|---|---|---|
| H | 66 | %2.17 | %1.95 |
| HL | 14 | %1.83 | %1.71 |
| M1 Pazartesi | 54 | %1.50 | %1.50 |
| M2 golden | 72 | %2.50 | %2.50 |
| v1 | 47 | %1.29 | %1.08 |

## Sonuç

| durum | dönem | kazanma | R | kasa %1,52 (düşüş) |
|---|---|---|---|---|
| prova (bugünkü hesap) | son 3 yıl | %62.9 | +141.2R | 10,117 $ (%11.2) |
| prova (bugünkü hesap) | son 1 yıl | %63.6 | +50.6R | 2,443 $ (%11.2) |
| + funding | son 3 yıl | %62.9 | +145.4R | 10,919 $ (%10.9) |
| + funding | son 1 yıl | %63.6 | +51.6R | 2,497 $ (%10.9) |
| + kayma normal | son 3 yıl | %62.9 | +136.2R | 9,297 $ (%12.0) |
| + kayma normal | son 1 yıl | %63.6 | +49.0R | 2,376 $ (%12.0) |
| + kayma kötü | son 3 yıl | %62.4 | +127.3R | 8,019 $ (%13.3) |
| + kayma kötü | son 1 yıl | %62.7 | +46.3R | 2,263 $ (%13.3) |
| + funding + kayma normal | son 3 yıl | %62.9 | +140.3R | 10,034 $ (%11.3) |
| + funding + kayma normal | son 1 yıl | %63.6 | +50.1R | 2,429 $ (%11.3) |
| + funding + kayma kötü | son 3 yıl | %62.4 | +131.4R | 8,656 $ (%12.6) |
| + funding + kayma kötü | son 1 yıl | %62.7 | +47.4R | 2,314 $ (%12.6) |

Funding, son 3 yıl: işlem başına ortalama -0.013R (artı = maliyet); short -0.022R, long +0.007R. Stopla kapanan işlem: 82 / 253.
