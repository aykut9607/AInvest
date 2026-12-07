# M6: bütün kurallar, tek tek test

Yöntem ve karar kuralı M4 / M5 ile aynı (`signals/sources/m45_all.py`, kod `signals/sources/m6_rules.py`). TOTAL kuralları BTC ile ölçüldü. Destek testleri, kırılımlar ve ikili tepe M4 / M5 katalogundaki ölçümden alındı.

## Özet

ŞANS: 23 · ölçülmedi: 12 · TERS: 3 · UMUT: 3 · AZ ÖRNEK: 2

**Başarılı ve umut veren:** M6-04 (UMUT), M6-26 (UMUT), M6-42 (UMUT)

## Kural kural

| kural | ne | test | son 3 yıl | son 1 yıl | karar |
|---|---|---|---|---|---|
| M6-01 | Kırılım yalnız kapanışla | 1h seviyesinin yalnız fitille kırıldığı mumdan sonra ters dönüş (1 ATR) vs kapanışla kırıldığı mumdan sonra | 1533 · %-12 (kontrol %-11) · z -0.2 | 518 · %-9 (%-18) | **ŞANS** |
| M6-02 | Hafta sonu, Pazar gecesi ve ABD tatili kırılımları sahte | 1h kırılımı hafta içi (2R hedef / 0,5 ATR stop) vs hafta sonu kırılımı | 2239 · %36 (kontrol %34) · z +1.2 · R -0.11 | 735 · %33 (%32) · R -0.23 | **ŞANS** |
| M6-03 | Seviye zinciri | 4h kapanışla kırılan seviyeden sonra bir sonraki seviyeye, kırılan seviyeye dönmeden ulaşma | 691 · %37 (kontrol %41) · z -2.2 | 240 · %40 (%40) | **TERS** |
| M6-04 | 21 günlük ortalama | spot 1d: %10+ düşüşten sonra 21 günlük ortalamanın üstünde ilk günlük kapanış → 20 gün getirisi vs bütün günler | 115 · +1.24 % (kontrol +3.05 %) · z -1.1 | 10 · +2.04 % (-1.06 %) | **ŞANS** |
| ″ |  | 21 günlük ortalamanın üstüne çıkıp 5 günde geri inerse 20 günde yeni dip vs aynı uzaklığa herhangi bir günden inme | 63 · %54 (kontrol %42) · z +2.2 | 6 · %17 (%43) | **UMUT** |
| M6-05 | PU'nun onayı 4h 21'lik ortalama | PU'dan sonra 4h 21'lik ortalamanın üstünde kapanışla giriş vs PU kapanışında giriş | 47 · %34 (kontrol %35) · z -0.1 | 19 · %42 (%30) | **ŞANS** |
| M6-06 | 100 ve 200 saatlik ortalamalar | 1h kapanış 100 ve 200 saatlik ortalamanın üstünde → 24 saat getirisi vs ikisinin altında | 11317 · +0.07 % (kontrol +0.02 %) · z +0.3 | 3312 · -0.15 % (-0.02 %) | **ŞANS** |
| M6-07 | 8 günlük ortalama | spot 1d: 8 günlük ortalamanın üstünde kapanış → 5 gün getirisi vs altında | 1760 · +1.01 % (kontrol +0.35 %) · z +1.1 | 161 · -0.43 % (-0.41 %) | **ŞANS** |
| M6-08 | 200 günlük ortalama | spot 1d: 200 günlük ortalamanın %3 altında 5 gün, üstünde kapanış yok → 20 gün getirisi vs bütün günler | 3 · +12.55 % (kontrol +3.05 %) · z +nan | — | **AZ ÖRNEK** |
| M6-09 | TOTAL 21 haftalık ortalama | BTC haftalık (TOTAL yerine): 8+ hafta sonra 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta getirisi | 10 · +0.78 % (kontrol +9.80 %) · z -0.7 | 2 · -6.94 % (-1.07 %) | **AZ ÖRNEK** |
| M6-10 | Düşüş dönemlerinde 30 dakikalıkta 33 barlık ortalama izlenir (19 Ara 24) | 30m: 24 saatte %3+ düşüşte 33 barlık ortalamanın üstüne çıkış → 12 saat getirisi vs düşüşteki bütün mumlar | 115 · +0.26 % (kontrol +0.22 %) · z +0.0 | 25 · -0.36 % (-0.21 %) | **ŞANS** |
| M6-11 | PU tanımı ve onayı | 4h PU kapanışında long (stop PU dibinin altı, 2R) | 170 · %35 (kontrol %33) · z +0.4 · R -0.06 | 64 · %30 (%33) · R -0.23 | **ŞANS** |
| ″ |  | PU mumu yeşil kapandıysa giriş vs bütün PU'lar | 114 · %31 (kontrol %35) · z -0.7 | 36 · %28 (%30) | **ŞANS** |
| ″ |  | güçlü PU (yeni dip önceki dibin %0,3+ altı) vs zayıf PU (neredeyse aynı dip) | 107 · %33 (kontrol %38) · z -0.7 | 41 · %24 (%39) | **ŞANS** |
| M6-12 | Günlük RSI 30 altı + günlük PU = büyük dönüş | spot 1d: RSI 30 altından sonra günlük PU → 20 gün getirisi vs bütün günler | 21 · +4.52 % (kontrol +3.05 %) · z +0.5 | 2 · -3.80 % (-1.06 %) | **ŞANS** |
| M6-13 | Negatif uyumsuzluk | 12h NU (yeni tepe, RSI daha alçak) → sonraki 6 mum getirisi vs bütün mumlar | 74 · +0.05 % (kontrol +0.22 %) · z -0.1 | 18 · +0.08 % (-0.26 %) | **ŞANS** |
| ″ |  | 4h NU (yeni tepe, RSI daha alçak) → sonraki 6 mum getirisi vs bütün mumlar | 198 · -0.01 % (kontrol +0.07 %) · z -0.2 | 48 · -0.28 % (-0.09 %) | **ŞANS** |
| M6-14 | PU verilmezse bir dip daha | PU bozulunca (PU mumunun dibinin altında 4h kapanış) 1 ATR daha aşağı dip vs sıradan 6 mumluk dip kırılımı | 66 · %88 (kontrol %83) · z +0.9 | 26 · %81 (%79) | **ŞANS** |
| M6-15 | Kilit fib / trend çizgisi ilk testte kırılmaz | 3+ testte tutma vs 1. testte | 559 · %-7 (kontrol %-5) · z -1.4 | 207 · %-5 (%-6) | **ŞANS** |
| M6-16 | Düzeltmede fib 0,5 sonra 0,618 | geri çekilmede 0,5 ve 0,618 seviyelerine ilk temasta 1 ATR tepki vs rastgele 0,25–0,75 geri çekilme | 3821 · %61 (kontrol %61) · z -0.3 | 1331 · %60 (%61) | **ŞANS** |
| M6-17 | Fib merdiveni | 0,5'e değip 6 mum içinde 0,618'in ötesinde kapanış → 0,786'ya, 0,5'e dönmeden ulaşma | 590 · %58 (kontrol %62) · z -2.2 | 190 · %54 (%61) | **TERS** |
| M6-18 | Son düşüş bacağının 0,618'i | karşı hareket bacağın 0,618 geri çekilmesinin ötesinde kapandı → 0,786'ya, 0,5'e dönmeden ulaşma | 1053 · %61 (kontrol %63) · z -1.9 | 344 · %62 (%64) | **ŞANS** |
| M6-19 | Kırılan fib 0,786'nın retesti = alım bölgesi | 0,786 geri çekilme seviyesine ilk temasta 1 ATR tepki vs rastgele geri çekilme seviyeleri | 1889 · %61 (kontrol %61) · z -0.2 | 670 · %61 (%61) | **ŞANS** |
| M6-20 | Endekste fib kesişimi | S&P vadelisi: aşağıdan 21 günlüğe temas, 21 ve 100 günlük %1 içinde → %2 düşüş önce vs 21 günlük tek başına | 73 · %56 (kontrol %49) · z +1.2 | 1 · %100 (%62) | **ŞANS** |
| M6-21 | Altın, toparlanmanın sonu | altın 1d: yükseliş bacağının 0,382 geri çekilmesine ilk temasta 1 ATR tepki vs rastgele geri çekilme | 112 · %56 (kontrol %52) · z +0.7 | 5 · %60 (%50) | **ŞANS** |
| M6-22 | Güçlü destek her testte zayıflar | 1h pivot seviyesinin 2. testinde tutma vs 1. testte | 876 · %-7 (kontrol %-5) · z -1.4 | 309 · %-7 (%-6) | **ŞANS** |
| M6-23 | Üçüncü test kırılır | 3. testte tutma vs 1. testte | 344 · %-8 (kontrol %-5) · z -1.4 | 119 · %0 (%-6) | **ŞANS** |
| M6-24 | Destekte short, dirençte long açılmaz | önceki haftanın dibine %0,3 yakınken 24 saat getirisi (tepesine yakınken işaret çevrildi) vs sıfır | 761 · +0.13 % (kontrol +0.00 %) · z +0.3 | 315 · +0.07 % (+0.00 %) | **ŞANS** |
| M6-25 | Çok yıllık dirence ikinci deneme | az örnek (çok yıllık direnç denemesi) | — | — | ölçülmedi |
| M6-26 | Son dip bir kez daha test edilir | spot 1d: %10+ düşüş dibinden %5 tepkiden sonra 30 günde dibin %1 yakınına dönüş vs aynı uzaklığa herhangi bir gün | 265 · %64 (kontrol %58) · z +2.2 | 8 · %50 (%63) | **UMUT** |
| M6-27 | TP üstünde kapanış olmadan sonraki hedef yok | TP seviyelerinin nereden geldiği yazılmamış (grafik); ölçülmedi | — | — | ölçülmedi |
| M6-28 | Üçgen | önceki ölçümümüz var: daralan üçgen kırılımı LTF %47 başarılı / %48 sahte, HTF %56 / %39 (`reports/trend-ucgen.md`) | — | — | ölçülmedi |
| M6-29 | TOBO / ikili dip onayı | 1h ikili tepe / dip, boyun kırılımında giriş, ölçülü hedef | 226 · %63 (kontrol %65) · z -0.7 · R -0.09 | 86 · %55 (%66) · R -0.25 | **ŞANS** |
| M6-30 | Kutuya tam girmeden işlem yok | tanım (kutu çizimi yargı) | — | — | ölçülmedi |
| M6-31 | Fed günü | Fed açıklamasından sonraki ilk 1h mumun yönü sonraki 24 saatte tersine döndü vs diğer günlerin aynı saati | 23 · %43 (kontrol %49) · z -0.5 | 8 · %50 (%52) | **ŞANS** |
| M6-32 | Kripto Nasdaq'ı izler | S&P'nin gün getirisi ile BTC'nin ertesi gün getirisi arasındaki ilişki (önden gitme); aynı gün ilişki ek bilgi | 2239 · %-7 (kontrol %0) · z -3.4 | — | **TERS** |
| M6-33 | Petrol → dolar → riskli varlıklar | bağlam (petrol verisi yok) | — | — | ölçülmedi |
| M6-34 | Veri trende göre etki eder | bağlam (makro takvim yok) | — | — | ölçülmedi |
| M6-35 | Kasa üçe bölünür | R sistemi (kasa bölme) | — | — | ölçülmedi |
| M6-36 | Düşüşte küçük küçük alım | R sistemi (kademeli alım) | — | — | ölçülmedi |
| M6-37 | Kapatmak yerine hedge | R sistemi (hedge) | — | — | ölçülmedi |
| M6-38 | Sığ piyasada çift yönlü strateji | bağlam | — | — | ölçülmedi |
| M6-39 | Dirence kademeli satış limitleri | R sistemi (kademeli satış; M4-R19 kademeli giriş testi: M4 planından farksız) | — | — | ölçülmedi |
| M6-40 | TOTAL kuralları | 1h pivot kırılımı, giriş: 1h kapanış; 2R hedef / 0,5 ATR stop | 2972 · %35 (kontrol %33) · z +2.3 · R -0.14 | 977 · %32 (%33) · R -0.24 | **ŞANS** |
| M6-41 | Altın seviyeleri | spot altın 4h: Supertrend (10, 3) yukarı döndü → ~5 gün getirisi vs bütün mumlar | 352 · +0.19 % (kontrol +0.19 %) · z +0.0 | 15 · +0.42 % (+0.03 %) | **ŞANS** |
| M6-42 | Kilit seviye ve haftalık kapanış | BTC haftalık: önceki 8 haftanın dibinin altında haftalık kapanış → sonraki hafta getirisi | 26 · -3.70 % (kontrol +0.98 %) · z -2.4 | 6 · -3.64 % (-0.49 %) | **UMUT** |
| M6-43 | 4h kapanışla stop | R sistemi (kapanışla stop) | — | — | ölçülmedi |

## Testler (ham)

| test | ne | son 3 yıl | son 1 yıl | karar | not |
|---|---|---|---|---|---|
| test2 | 1h pivot seviyesinin 2. testinde tutma vs 1. testte | 876 · %-7 (kontrol %-5) · z -1.4 | 309 · %-7 (%-6) | ŞANS | b n 2105; değerler sonuç − rastgele beklenti (puan) |
| test3 | 3. testte tutma vs 1. testte | 344 · %-8 (kontrol %-5) · z -1.4 | 119 · %0 (%-6) | ŞANS | b n 2105; değerler sonuç − rastgele beklenti (puan) |
| test3p | 3+ testte tutma vs 1. testte | 559 · %-7 (kontrol %-5) · z -1.4 | 207 · %-5 (%-6) | ŞANS | b n 2105; değerler sonuç − rastgele beklenti (puan) |
| double_top | 1h ikili tepe / dip, boyun kırılımında giriş, ölçülü hedef | 226 · %63 (kontrol %65) · z -0.7 · R -0.09 | 86 · %55 (%66) · R -0.25 | ŞANS |  |
| brk_1h | 1h pivot kırılımı, giriş: 1h kapanış; 2R hedef / 0,5 ATR stop | 2972 · %35 (kontrol %33) · z +2.3 · R -0.14 | 977 · %32 (%33) · R -0.24 | ŞANS |  |
| wick | 1h seviyesinin yalnız fitille kırıldığı mumdan sonra ters dönüş (1 ATR) vs kapanışla kırıldığı mumdan sonra | 1533 · %-12 (kontrol %-11) · z -0.2 | 518 · %-9 (%-18) | ŞANS | b n 1527; değerler sonuç − rastgele beklenti (puan) |
| weekend | 1h kırılımı hafta içi (2R hedef / 0,5 ATR stop) vs hafta sonu kırılımı | 2239 · %36 (kontrol %34) · z +1.2 · R -0.11 | 735 · %33 (%32) · R -0.23 | ŞANS | kontrol n 733 |
| chain | 4h kapanışla kırılan seviyeden sonra bir sonraki seviyeye, kırılan seviyeye dönmeden ulaşma | 691 · %37 (kontrol %41) · z -2.2 | 240 · %40 (%40) | TERS |  |
| ma21 | spot 1d: %10+ düşüşten sonra 21 günlük ortalamanın üstünde ilk günlük kapanış → 20 gün getirisi vs bütün günler | 115 · +1.24 % (kontrol +3.05 %) · z -1.1 | 10 · +2.04 % (-1.06 %) | ŞANS | kontrol n 3367 |
| ma21_fake | 21 günlük ortalamanın üstüne çıkıp 5 günde geri inerse 20 günde yeni dip vs aynı uzaklığa herhangi bir günden inme | 63 · %54 (kontrol %42) · z +2.2 | 6 · %17 (%43) | UMUT |  |
| ma100_200 | 1h kapanış 100 ve 200 saatlik ortalamanın üstünde → 24 saat getirisi vs ikisinin altında | 11317 · +0.07 % (kontrol +0.02 %) · z +0.3 | 3312 · -0.15 % (-0.02 %) | ŞANS | kontrol n 10921 |
| ma8 | spot 1d: 8 günlük ortalamanın üstünde kapanış → 5 gün getirisi vs altında | 1760 · +1.01 % (kontrol +0.35 %) · z +1.1 | 161 · -0.43 % (-0.41 %) | ŞANS | kontrol n 1615 |
| ma33 | 30m: 24 saatte %3+ düşüşte 33 barlık ortalamanın üstüne çıkış → 12 saat getirisi vs düşüşteki bütün mumlar | 115 · +0.26 % (kontrol +0.22 %) · z +0.0 | 25 · -0.36 % (-0.21 %) | ŞANS | kontrol n 4159 |
| ma200 | spot 1d: 200 günlük ortalamanın %3 altında 5 gün, üstünde kapanış yok → 20 gün getirisi vs bütün günler | 3 · +12.55 % (kontrol +3.05 %) · z +nan | — | AZ ÖRNEK | kontrol n 3367 |
| w21 | BTC haftalık (TOTAL yerine): 8+ hafta sonra 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta getirisi | 10 · +0.78 % (kontrol +9.80 %) · z -0.7 | 2 · -6.94 % (-1.07 %) | AZ ÖRNEK | kontrol n 475 |
| w_break | BTC haftalık: önceki 8 haftanın dibinin altında haftalık kapanış → sonraki hafta getirisi | 26 · -3.70 % (kontrol +0.98 %) · z -2.4 | 6 · -3.64 % (-0.49 %) | UMUT | kontrol n 482 |
| pu | 4h PU kapanışında long (stop PU dibinin altı, 2R) | 170 · %35 (kontrol %33) · z +0.4 · R -0.06 | 64 · %30 (%33) · R -0.23 | ŞANS |  |
| pu_ma21 | PU'dan sonra 4h 21'lik ortalamanın üstünde kapanışla giriş vs PU kapanışında giriş | 47 · %34 (kontrol %35) · z -0.1 | 19 · %42 (%30) | ŞANS | kontrol n 170 |
| pu_green | PU mumu yeşil kapandıysa giriş vs bütün PU'lar | 114 · %31 (kontrol %35) · z -0.7 | 36 · %28 (%30) | ŞANS | kontrol n 170 |
| pu_strong | güçlü PU (yeni dip önceki dibin %0,3+ altı) vs zayıf PU (neredeyse aynı dip) | 107 · %33 (kontrol %38) · z -0.7 | 41 · %24 (%39) | ŞANS | kontrol n 63 |
| pu_fail | PU bozulunca (PU mumunun dibinin altında 4h kapanış) 1 ATR daha aşağı dip vs sıradan 6 mumluk dip kırılımı | 66 · %88 (kontrol %83) · z +0.9 | 26 · %81 (%79) | ŞANS | kontrol n 190 |
| rsi30_pu | spot 1d: RSI 30 altından sonra günlük PU → 20 gün getirisi vs bütün günler | 21 · +4.52 % (kontrol +3.05 %) · z +0.5 | 2 · -3.80 % (-1.06 %) | ŞANS | kontrol n 3367 |
| nu12h | 12h NU (yeni tepe, RSI daha alçak) → sonraki 6 mum getirisi vs bütün mumlar | 74 · +0.05 % (kontrol +0.22 %) · z -0.1 | 18 · +0.08 % (-0.26 %) | ŞANS | kontrol n 2188 |
| nu4h | 4h NU (yeni tepe, RSI daha alçak) → sonraki 6 mum getirisi vs bütün mumlar | 198 · -0.01 % (kontrol +0.07 %) · z -0.2 | 48 · -0.28 % (-0.09 %) | ŞANS | kontrol n 6576 |
| fib_05 | geri çekilmede 0,5 ve 0,618 seviyelerine ilk temasta 1 ATR tepki vs rastgele 0,25–0,75 geri çekilme | 3821 · %61 (kontrol %61) · z -0.3 | 1331 · %60 (%61) | ŞANS | kontrol n 3818 |
| fib_ladder | 0,5'e değip 6 mum içinde 0,618'in ötesinde kapanış → 0,786'ya, 0,5'e dönmeden ulaşma | 590 · %58 (kontrol %62) · z -2.2 | 190 · %54 (%61) | TERS |  |
| fib_618 | karşı hareket bacağın 0,618 geri çekilmesinin ötesinde kapandı → 0,786'ya, 0,5'e dönmeden ulaşma | 1053 · %61 (kontrol %63) · z -1.9 | 344 · %62 (%64) | ŞANS |  |
| fib_786 | 0,786 geri çekilme seviyesine ilk temasta 1 ATR tepki vs rastgele geri çekilme seviyeleri | 1889 · %61 (kontrol %61) · z -0.2 | 670 · %61 (%61) | ŞANS | kontrol n 3818 |
| sp_ma | S&P vadelisi: aşağıdan 21 günlüğe temas, 21 ve 100 günlük %1 içinde → %2 düşüş önce vs 21 günlük tek başına | 73 · %56 (kontrol %49) · z +1.2 | 1 · %100 (%62) | ŞANS | kontrol n 538 |
| gold_382 | altın 1d: yükseliş bacağının 0,382 geri çekilmesine ilk temasta 1 ATR tepki vs rastgele geri çekilme | 112 · %56 (kontrol %52) · z +0.7 | 5 · %60 (%50) | ŞANS | kontrol n 108 |
| gold_st | spot altın 4h: Supertrend (10, 3) yukarı döndü → ~5 gün getirisi vs bütün mumlar | 352 · +0.19 % (kontrol +0.19 %) · z +0.0 | 15 · +0.42 % (+0.03 %) | ŞANS | kontrol n 27202 |
| sp_btc | S&P'nin gün getirisi ile BTC'nin ertesi gün getirisi arasındaki ilişki (önden gitme); aynı gün ilişki ek bilgi | 2239 · %-7 (kontrol %0) · z -3.4 | — | TERS | değer = korelasyon × 100; aynı gün korelasyon 0.31 |
| fomc | Fed açıklamasından sonraki ilk 1h mumun yönü sonraki 24 saatte tersine döndü vs diğer günlerin aynı saati | 23 · %43 (kontrol %49) · z -0.5 | 8 · %50 (%52) | ŞANS | kontrol n 1073 |
| week_lvl | önceki haftanın dibine %0,3 yakınken 24 saat getirisi (tepesine yakınken işaret çevrildi) vs sıfır | 761 · +0.13 % (kontrol +0.00 %) · z +0.3 | 315 · +0.07 % (+0.00 %) | ŞANS | kontrol n 52608 |
| low_retest | spot 1d: %10+ düşüş dibinden %5 tepkiden sonra 30 günde dibin %1 yakınına dönüş vs aynı uzaklığa herhangi bir gün | 265 · %64 (kontrol %58) · z +2.2 | 8 · %50 (%63) | UMUT |  |
