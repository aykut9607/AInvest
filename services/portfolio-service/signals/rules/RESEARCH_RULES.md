# Araştırma kuralları (N-01 … N-14), 6 Aralık 2026

Aykut: "bizdeki kurallara bakıp benzer şeyler bul / türet ya da kendince araştır; kuralları bir yere yaz, teker teker test et, sonra
bizdeki teste dahil edince ne oluyor bak."

Her kural, algoritmanın işleminin **karar anında** (sinyal mumunun kapanışı) bilinen veriyle ölçülen bir koşul. Kural işlemleri iki gruba
ayırır: koşul var / yok. Kaynak: araştırma (akademik çalışma) ya da bizim / M kaynaklarının kurallarından türetme.

## Test yöntemi (kurallar yazıldıktan sonra, sonuçlara bakmadan sabitlendi)

1. **Eşikler** yalnız keşif yıllarından (son 3 yılın ilk 2'si): yüzdelikler orada hesaplanır.
2. **Yön** de keşiften: koşulun olduğu işlemler mi daha iyi, olmadığı mı? Keşifte seçilen yön **son yılda** sınanır (son yıl hiç
   kullanılmadan).
3. **Elemeden geçme:** keşifte kazanma farkı z ≥ 1,5 **ve** son yılda aynı yönde en az 5 puan fark.
4. Geçenler algoritmaya iki türlü eklenir: kötü grup **atlanır** ya da iyi grup **× 1,5**. Canlı kodun provasıyla, bugünkü en büyük
   düşüşte (Adım 24–27 gibi); kabul: son 3 yıl VE son yıl daha çok kasa (atlamada ayrıca kazanma artmalı). Şans kontrolü: aynı sayıda
   rastgele işlem.
5. 14 kural sınandığı için birkaçının şansla geçmesi beklenir (z ≥ 1,5 tek başına ~%7); son yıl şartı ve şans kontrolü bunun için.

Kazanma = sonuçlanan işlemler (|R| > 0,1). Veri: Binance BTCUSDT perp (5m mum, alıcı / satıcı hacmi), funding, 5m OI, top trader
long/short, Binance spot.

## Kurallar

| no | ad | koşul (karar anında) | dayanak |
|---|---|---|---|
| N-01 | Akış tükenmesi | Son 1 saatte agresör akışı işlemin tersine (short'ta alıcı ağırlıklı, long'da satıcı) ve dengesizlik \|(alış − satış) / hacim\| keşfin üst %30'unda | Kitron & Wengrowicz 2026 (arXiv 2608.21888): akışla gelen hareket daha çok geri döner, akış gücüyle artar |
| N-02 | Emilim | Sinyal mumunun hacmi son 24 saatin ortalamasının ≥ 2 katı ama aralığı son 24 saatin medyan aralığından küçük (çok işlem, az hareket) | bizim CVD uyumsuzluğunun kuzeni; PA / hacim kuralları |
| N-03 | Çeyrek saat açılış akışı | Son 4 saatteki 16 çeyrek saat açılışının (:00 :15 :30 :45, ilk 5m mumu) hacim ağırlıklı dengesizliği işlemin yönünde | Kim & Hansen 2026 (arXiv 2607.09426): açılış dengesizliği 4–12 saatlik getiriyi aynı yönde tahmin ediyor |
| N-04 | Funding kalabalığı | Son funding keşfin üst %10'unda (short) ya da alt %10'unda (long): işlem kalabalığın tersine | funding aşırılığında ortalamaya dönüş (K33, Brave New Coin; zayıf kanıt) |
| N-05 | Sıkışan pozisyon | Son 4 saatte fiyat işlemin tersine giderken (short'ta yükselirken) OI'nin değişimi keşfin üst %30'unda: yeni pozisyonlar tepeye / dibe yığılmış | M1'in "OI eşlik etmeyen yükseliş" kuralından türetme (tersi: OI'yle gelen hareketin sıkışanları) |
| N-06 | Tasfiye izi | Son 1 saatte OI düşüşü keşfin en büyük %10'unda (zorla kapanan pozisyonlar) | likidasyon dalgası sonrası dönüş (analist yorumları; sistematik test yok) |
| N-07 | Oynaklık rejimi | Son 24 saatin 15m getirilerinin oynaklığı keşfin üst %10'unda (trend / panik günü) | dönüş kurulumları yatay piyasada çalışır, trend gününde bozulur |
| N-08 | Gerilme | Giriş fiyatının son 24 saatin VWAP'ından uzaklığı, 1h ATR biriminde, keşfin üst %30'unda ve hareketin yönünde (short'ta yukarıda) | aşırı tepkiden dönüş (Caporale ve diğ. 2018; Corbet & Katsiampa 2018) |
| N-09 | ABD açılışı | Karar 13:00–16:00 UTC arasında | gün içi oynaklık ABD borsa açılışında en yüksek (Eross ve diğ. 2019; arXiv 2109.12142) |
| N-10 | Hafta sonu | Karar Cumartesi ya da Pazar (UTC) | hafta sonu düşük likidite (Kinateder & Papavassiliou 2021) |
| N-11 | Perp primi | Perp / spot − 1 keşfin üst %10'unda (short) ya da alt %10'unda (long): işlem primin tersine | kaldıraçlı kalabalık spotun önünde (perp temelleri: He ve diğ. 2022) |
| N-12 | Büyük oyuncu kalabalığı | Top trader long/short oranı keşfin üst %10'unda (short) ya da alt %10'unda (long) | M4-89 / M5-61'in (bütün hesaplar) büyük hesap sürümü |
| N-13 | Önceki gün seviyesi | Sinyal mumunun ucu önceki UTC gününün tepesine (short) / dibine (long) %0,3'ten yakın ya da onu fitille geçmiş | bizim seviye / SFP kurallarımızdan türetme (önceki hafta HIGH'ın günlük hâli) |
| N-14 | Funding saati | Karar, funding ödemesinin (00 / 08 / 16 UTC) 1 saat öncesi ya da sonrasında | funding anında pozisyon kapatma / açma akışı |

## Sonuçlar

**Adım 28, tek tek tarama** (`sources/step28_new_rules.py` → `reports/adim28-yeni-kurallar.md`): **14 kuralın hiçbiri elemeden geçmedi.**

| kural | keşif: var / yok (z) | son yıl: var / yok | not |
|---|---|---|---|
| N-01 akış tükenmesi | %43 / %61 (−1,5) | %88 / %58 | iki dönemde ters yön: tutarsız |
| N-02 emilim | — | — | tanım hiç tetiklenmiyor (yüksek hacimli sinyal mumunun aralığı hep geniş) |
| N-03 çeyrek saat akışı | %60 / %57 (+0,5) | %62 / %61 | fark yok |
| N-04 funding kalabalığı | %68 / %57 (+1,0) | %47 / %65 | tutarsız |
| N-05 sıkışan pozisyon | %50 / %61 (−1,2) | %50 / %62 | iki dönemde kötü, keşifte anlamlı değil |
| N-06 tasfiye izi | %54 / %60 (−0,6) | %70 / %60 | tutarsız |
| N-07 yüksek oynaklık | %64 / %57 (+0,8) | %67 / %61 | iki dönemde iyi, zayıf |
| N-08 gerilme | %41 / %64 (**−2,7**) | %60 / %62 | keşifte güçlü kötü, son yılda fark yok |
| N-09 ABD açılışı | %67 / %57 (+0,9) | %71 / %59 | iki dönemde iyi, zayıf |
| N-10 hafta sonu | %63 / %58 (+0,6) | %63 / %61 | fark yok |
| N-11 perp primi | %61 / %58 (+0,2) | 2 işlem | az örnek |
| N-12 büyük oyuncu kalabalığı | %53 / %60 (−0,7) | %52 / %67 | iki dönemde kötü, zayıf |
| N-13 önceki gün seviyesi | %49 / %65 (**−2,2**) | %59 / %63 | keşifte güçlü kötü, son yılda küçük |
| N-14 funding saati | %62 / %56 (+0,8) | %53 / %66 | tutarsız |

Algoritmaya eklenince (Adım 29): `reports/adim29-yeni-kurallar-motor.md`.

**Adım 29, algoritmaya eklenince** (canlı kodun provası, bugünkü en büyük düşüşte; kazanma = canlı işlemler):

| çeşit | son 3 yıl: kasa · kazanma | son 1 yıl: kasa · kazanma | ölçüt | şans (rastgele aynı sayıda plan) 3 yıl / son yıl |
|---|---|---|---|---|
| bugün | 7.690 $ · %59,1 | 2.162 $ · %60,5 | — | — |
| N-05 sıkışan pozisyon: atla | **9.751 $** · %58,1 | **2.782 $** · %59,4 | para geçti, kazanma 1 puan düştü | **0 / 12 · 0 / 12** |
| N-07 yüksek oynaklık × 1,5 | 6.252 $ | 2.176 $ | geçmedi | — |
| N-08 gerilme: atla | 6.479 $ · %60,0 | 1.991 $ | geçmedi | — |
| N-09 ABD açılışı × 1,5 | 8.527 $ | 2.226 $ | geçti | 0 / 12 · **9 / 12** (son yıl şans) |
| N-12 büyük oyuncu: atla | 6.432 $ · %60,4 | 1.911 $ · %62,5 | geçmedi | — |
| N-13 önceki gün seviyesi: atla | 3.075 $ · %60,9 | 1.453 $ | geçmedi | — |
| altısı birlikte | 3.698 $ · %64,1 | 1.470 $ · %56,7 | geçmedi | 0 / 8 |

- **N-05 (fiyat işlemin tersine giderken son 4 saatte OI güçlü artmışsa işlemi atla)** tek güçlü sonuç: aynı düşüşte kasa 3 yılda
  +%27, son yılda +%29; rastgele aynı sayıda işlemi atmak 24 denemenin hiçbirinde bunu yapmadı. Ama kazanma oranı ~1 puan düşüyor
  (atılan işlemler yer açıyor, onların yerine gelenler daha az kazanıyor) ve keşifteki tarama farkı anlamlı değildi (z −1,2). Kod:
  `sources/step29_new_rules_engine.py`, `step29_luck.py` → `reports/adim29-sans.md`.
- N-09 son yılda şanstan ayrılmıyor. Diğerleri kasayı düşürüyor. Altısı birlikte kazanmayı %64'e çıkarıyor ama kasa yarıya iniyor.

**Karar (Aykut, 6 Ara):** N-05 **aday** olarak kalır (motora alınmadı; Adım 26 gibi). Başka kurallara bakıldı → ikinci tur.

## İkinci tur kurallar (N-15 … N-28)

Aynı yöntem (eşik ve iyi taraf yalnız keşiften, son yıl temiz sınav). Kurallar sonuçlara bakılmadan yazıldı.

| no | ad | koşul (karar anında) | dayanak |
|---|---|---|---|
| N-15 | Spot onayı yok | Son 4 saatte perp'in agresör deltası hareketin yönünde (işlemin tersine), spot'unki değil | spot önderliğindeki hareket kalıcı, perp önderliğindeki söner (analist yorumu; fiyat keşfi spot/vadeli çalışmaları) |
| N-16 | Küçük hesaplar kalabalık, büyükler değil | Bütün hesapların long/short oranı hareket yönünde kalabalık (keşfin üst / alt %30'u), büyük hesaplarınki medyanın öbür tarafında | M4-89 / M5-61 ve N-12'nin birleşimi |
| N-17 | İki borsanın akışı işlemin yönünde | Son 1 saatte hem Binance perp hem Bybit inverse deltası işlemin yönünde | bizim CVD kaynağı kontrolümüzden (borsalar arası uyum) |
| N-18 | 7 günün ucu | Sinyal mumunun ucu son 7 günün tepesi (short) / dibi (long) | seviye / likidite kurallarımızdan türetme |
| N-19 | Haftalık açılışa doğru | Fiyat haftalık açılışın üstünde (short) / altında (long) | M1 Pazartesi / haftalık açılış kurallarından türetme |
| N-20 | Sıkışma sonrası | Son 24 saatin aralığı, önceki 30 günün medyan günlük aralığına göre keşfin alt %30'unda | düşük oynaklıktan sonra kırılım gelir, dönüş kurulumu bozulur |
| N-21 | Uzun seri | Karardan önceki 4 kapanmış 1h mumun hepsi hareket yönünde | tükenme / momentum (kısa vadeli seri etkisi) |
| N-22 | Büyük ortalama işlem | Sinyal mumunda işlem başına USD hacim keşfin üst %30'unda | büyük oyuncunun akışı |
| N-23 | OI 30 günün tepesinde | OI, 30 günlük en yükseğinin %2 yakınında | kaldıraç doygunluğu |
| N-24 | Funding yükseliyor | Son 3 funding hareketin yönünde art arda artıyor (short'ta yükseliyor) | funding ivmesi (N-04'ün eğim hâli) |
| N-25 | Ret fitili | Sinyal mumunun işlem tarafındaki fitili (short'ta üst) mum aralığının ≥ %50'si | PA ret mumu / SFP fitili |
| N-26 | Önceki işlem kayıp | Algoritmanın karardan önce kapanan son işlemi kayıp | rejim / seri etkisi |
| N-27 | Asya seansı | Karar 00:00–07:59 UTC | seans kurallarımız (düşük hacimli seans) |
| N-28 | Günlük trende karşı | Son kapanmış günün kapanışı 50 günlük EMA'nın üstünde (short) / altında (long) | "N.U'da 1d yükseliş trendinde short daha iyi" bulgumuz |

**Adım 30, tek tek tarama** (`sources/step30_new_rules2.py` → `reports/adim30-yeni-kurallar-2.md`): **yalnız N-25 geçti.**

| kural | keşif: var / yok (z) | son yıl: var / yok | not |
|---|---|---|---|
| N-15 spot onayı yok | %67 / %58 (+0,8) | %56 / %62 | tutarsız |
| N-16 küçük hesaplar kalabalık | %64 / %58 (+0,5) | %78 / %59 | iki dönemde iyi, zayıf (n 36) |
| N-17 iki borsa akışı | %59 / %58 (+0,1) | %58 / %64 | fark yok |
| N-18 7 günün ucu | %50 / %59 (−0,7) | %40 / %63 | iki dönemde kötü, az örnek (36) |
| N-19 haftalık açılış | %57 / %61 (−0,6) | %62 / %61 | fark yok |
| N-20 sıkışma | %55 / %60 (−0,6) | %67 / %59 | tutarsız |
| N-21 uzun seri | %36 / %60 (−1,5) | %100 / %59 (6 işlem) | tutarsız, az örnek |
| N-22 büyük ortalama işlem | %52 / %61 (−1,1) | 2 işlem | son yılda yok |
| N-23 OI tepede | 11 işlem | — | az örnek |
| N-24 funding ivmesi | %58 / %59 (0,0) | %58 / %62 | fark yok |
| **N-25 ret fitili** | %45 / %62 (**−2,0**) | %50 / %65 | **geçti: fitilli sinyal mumu kötü** |
| N-26 önceki işlem kayıp | %59 / %59 (0,0) | %69 / %55 | keşifte fark yok |
| N-27 Asya seansı | %53 / %61 (−1,1) | %61 / %61 | son yılda fark yok |
| N-28 günlük trende karşı | %63 / %54 (+1,4) | %69 / %56 | iki dönemde iyi, kıl payı kaldı (z 1,4) |

**Adım 31, algoritmaya eklenince** (canlı kodun provası, bugünkü en büyük düşüşte):

| çeşit | son 3 yıl: kasa · kazanma | son 1 yıl: kasa · kazanma | ölçüt | şans 3 yıl / son yıl |
|---|---|---|---|---|
| bugün | 7.690 $ · %59,1 | 2.162 $ · %60,5 | — | — |
| **N-25 ret fitili: atla** | **9.478 $ · %61,5** | **2.431 $ · %63,1** | **geçti (para ve kazanma)** | **1 / 12 · 1 / 12** |
| N-28 günlük trende karşı × 1,5 | 5.749 $ | 2.355 $ | geçmedi | — |
| N-16 küçük hesaplar × 1,5 | 8.160 $ | 2.269 $ | para geçti | 3 / 12 · 1 / 12 |
| N-18 7 gün ucu: atla | 7.453 $ · %61,1 | 2.455 $ · %63,9 | geçmedi (3 yılda kasa düştü) | — |
| N-25 atla + N-28 × 1,5 | 9.630 $ · %61,5 | 2.251 $ · %63,1 | geçti | 0 / 12 · 1 / 12 |

Kod: `sources/step31_new_rules2_engine.py` → `reports/adim31-yeni-kurallar-2-motor.md`. Atılan plan: 149 / 617.

N-25 dağılımı (araştırma işlemleri, 3 yıl, kazanma fitilli / fitilsiz): her yılda kötü (2024 %50 / %62, 2025 %36 / %65, 2026 %56 / %61),
iki yönde kötü (short %52 / %62, long %25 / %65). Kurulum kurulum aynı değil: etki **v1** (%44 / %73), **M1 Pazartesi** (%14 / %62, 20
işlem) ve HL'de (4 işlem); H (%64 / %59) ve M2 golden'da (%64 / %60) fitilli olanlar biraz daha iyi. Yani kural asıl olarak v1 ve M1'de
işe yarıyor; yalnız bu ikisine uygulamak ayrıca denenebilir (sonuca bakılarak seçildiği için ayrı bir sınav gerektirir).

## Üçüncü tur kurallar (N-29 … N-40), 6 Aralık 2026

Aykut: "trap şimdilik bırak, başka kurallara bak." Piyasa durumu kuralları (kalabalık, funding, OI, seans) tutmadı; tutan tek kural sinyal
mumunun şekli (N-25). Bu tur ağırlık mumda, öncesindeki bacakta, kurulumların birbirine etkisinde ve büyük rejimde. Kurallar sonuçlara
bakılmadan yazıldı. Sınanan işlemler: bugünkü araştırma algoritması (C, N-25 dahil), 2020'den bugüne bütün veride.

**Sınav (önceden sabit):** eşikler ve iyi taraf yalnız keşiften (son 3 yılın ilk 2'si). Geçmek için üçü birden: keşifte |z| ≥ 1,5; **son
yılda** aynı tarafta en az 5 puan; **eski veride** (01.09.2020 – 26.11.2023, hiç görülmemiş) aynı tarafta en az 3 puan. Geçen olursa
Adım 29/31 gibi motor provasına alınır.

| no | ad | koşul (karar anında) | dayanak |
|---|---|---|---|
| N-29 | Kapanış yeri | Sinyal mumu aralığının işlem yönündeki üçte birinde kapandı (short'ta alt üçte bir) | PA: güçlü ret mumu |
| N-30 | Büyük sinyal mumu | Sinyal mumunun aralığı / kendi diliminin ATR'si (14) keşfin üst %30'unda | hareket hâlâ güçlü olabilir |
| N-31 | Küçük sinyal mumu | Aynı oran keşfin alt %30'unda | kararsız mum |
| N-32 | Geç uç | Sinyal mumunun ucu (short'ta tepe) mumun son 5m mumunda yapıldı | ret henüz oluşmadı |
| N-33 | Uzun bacak | Son 24 saatte fiyatın işlemin tersine hareketi, 1h ATR biriminde, keşfin üst %30'unda | tükenme ya da güçlü trend |
| N-34 | Hızlı bacak | Aynı ölçü son 4 saatte | dik hareket |
| N-35 | Aynı yönde önceki sinyal | Algoritmanın başka bir işlemi son 24 saat içinde aynı yönde karar verdi | kurulumların teyidi |
| N-36 | Ters yönde yakın sinyal | Algoritmanın başka bir işlemi son 24 saat içinde ters yönde karar verdi | çelişki |
| N-37 | Haftalık trend lehte | Son kapanmış haftanın kapanışı 20 haftalık ortalamanın altında (short) / üstünde (long) | büyük trend yönünde işlem |
| N-38 | Yüksek 30 günlük oynaklık | Son 30 kapanmış günün günlük getiri oynaklığı keşfin üst %30'unda | rejim |
| N-39 | Düşük 30 günlük oynaklık | Aynı ölçü keşfin alt %30'unda | rejim |
| N-40 | Hacim patlaması | Sinyal mumunun hacmi / kendi diliminin önceki 20 mumunun ortalaması keşfin üst %30'unda | tepe / dipte klimaks |

Ayrıca (kural değil, kabul edilmiş N-25'in daraltılması): N-25 yalnız v1 ve M1 Pazartesi'de mi işe yarıyor? Araştırma yıllarında H, HL ve
M2 golden'da fitilli işlemler biraz daha iyiydi (sonuca bakılarak görüldü), bu yüzden tek sınav eski veri: N-25 olmadan (B) H, HL ve M2
golden'ın eski veride fitilli / fitilsiz kazanma oranı.

**Adım 39, tek tek tarama, üç sınav** (`sources/step39_new_rules3.py` → `reports/adim39-yeni-kurallar-3.md`): **yalnız N-36 geçti.**

| kural | keşif: var / yok (z) | son yıl: var / yok | eski veri: var / yok | not |
|---|---|---|---|---|
| N-29 kapanış yeri | %63 / %63 (0,0) | %67 / %61 | %43 / %55 | eski veride ters |
| N-30 büyük mum | %54 / %66 (−1,4) | %78 / %56 | %55 / %49 | iki sınavda ters |
| N-31 küçük mum | %69 / %60 (+1,1) | %58 / %66 | %56 / %48 | tutarsız |
| N-32 geç uç | %58 / %64 (−0,7) | %57 / %64 | %52 / %50 | zayıf |
| N-33 uzun bacak | %50 / %67 (−1,9) | %63 / %64 | %54 / %49 | son yıl ve eski veride yok |
| N-34 hızlı bacak | %44 / %69 (**−2,9**) | %68 / %61 | %51 / %50 | keşifte güçlü, sonra yok |
| N-35 aynı yönde sinyal | %60 / %63 (−0,3) | %67 / %63 | %51 / %50 | fark yok |
| **N-36 ters yönde sinyal** | %82 / %59 (**+2,2**) | %86 / %61 | %64 / %48 | **üç sınavı geçti** (n 29 / 8 / 34) |
| N-37 haftalık trend lehte | %63 / %62 (+0,1) | %61 / %67 | %52 / %48 | fark yok |
| N-38 yüksek oynaklık | %69 / %60 (+1,0) | %63 / %64 | %51 / %49 | fark yok |
| N-39 düşük oynaklık | %62 / %63 (−0,1) | %67 / %62 | %47 / %51 | fark yok |
| N-40 hacim patlaması | %46 / %68 (**−2,5**) | %80 / %57 | %55 / %49 | keşifte güçlü, iki sınavda ters |

N-25 daraltması reddedildi: eski veride fitilli işlemler H'de (%11 / %52), M1 Pazartesi'de (%41 / %56) ve M2 golden'da (%46 / %54) de
kötü; N-25 bütün kurulumlarda kalır.

**Adım 40, N-36 × 1,5 kasa provası** (`sources/step40_opposite_signal.py` → `reports/adim40-ters-sinyal.md`; aynı en büyük düşüşte):

| dönem | bugün | N-36 × 1,5 | şans (12 denemede geçen) |
|---|---|---|---|
| son 3 yıl | 7.072 $ (düşüş %10,9) | **8.715 $** (+%23) | 1 |
| son 1 yıl | 2.172 $ | **2.305 $** (+%6) | 2 |
| eski veri | 1.292 $ (düşüş %22,2) | **1.446 $** (+%12) | 0 |

N-36 işlemleri 2020'den bugüne her kurulumda artı: H 23 · %74, M2 golden 26 · %69, v1 8 · %88, M1 9 · %60, HL 5 · %80. Kazanma oranı
değişmez (yalnız büyüklük). **Kabul (Aykut, 6 Ara): araştırma toplamında, `combine4` varsayılanı E (Adım 41).** **Adım 48: bu sonuç gelecekten bilgiyle şişmişti (M2 golden dolmadan "karar" sayılıyordu); dürüst tanımla katkısı yok, motora taşınmadı.**

## Dördüncü tur kurallar (N-41 … N-52), 6 Aralık 2026

Aykut: "dördüncü tur kurallara bak." Bu tur: büyük dilimlerde aşırılık (RSI), seviye ve takvim, hareketin kalitesi (OI ve hacim eşlik
ediyor mu), sinyal mumunun akışı, kurulumun kendi yakın geçmişi ve uzun vadeli rejim. Kurallar sonuçlara bakılmadan yazıldı. Sınanan
işlemler: bugünkü araştırma algoritması (E; işlemler C ile aynı, N-36 yalnız büyüklüğü değiştiriyor), 2020'den bugüne. Sınav üçüncü turla
aynı (keşifte |z| ≥ 1,5; son yılda aynı tarafta ≥ 5 puan; eski veride aynı tarafta ≥ 3 puan; eşik ve iyi taraf yalnız keşiften).

| no | ad | koşul (karar anında) | dayanak |
|---|---|---|---|
| N-41 | 4h RSI uçta | Son kapanmış 4h mumunun RSI'ı (14, Wilder) işlem yönüne göre keşfin uç %30'unda (short'ta yüksek, long'da düşük) | büyük dilimde aşırı alım / satım |
| N-42 | 1d RSI uçta | Aynısı son kapanmış günlük mumda | günlük aşırılık |
| N-43 | Yuvarlak sayı | Sinyal mumunun ucu bir yuvarlak sayıya %0,3'ten yakın (fiyat ≥ 20.000'de 1.000'in katları, altında 500'ün katları) | psikolojik seviye, emir yığılması |
| N-44 | Ay dönümü | Karar ayın son 2 ya da ilk 2 günü (UTC) | ay sonu fon akışı / opsiyon vadesi |
| N-45 | OI'siz ters hareket | Son 4 saatte fiyat işlemin tersine gitti ve OI düştü (short'ta yükseliş pozisyon kapatmayla) | M1: OI eşlik etmeyen hareket zayıf (N-05'in tersi) |
| N-46 | Sönen hacim | Son 4 saatte fiyat işlemin tersine gitti ve son 4 saatin hacmi önceki 4 saatinkinden az | hareket güç kaybediyor |
| N-47 | Sinyal mumunda akış lehte | Sinyal mumunun agresör deltası işlem yönünde (short'ta satıcı ağırlıklı) | ret mumunu agresif taraf yapıyor |
| N-48 | İkinci test | Son 72 saatte (son 3 saat hariç) yapılan en yüksek (short) / en düşük (long) fiyat sinyal mumunun ucuna %0,3'ten yakın | kaynaklar: seviyenin ilk testi en güvenli, ikincisi zayıf |
| N-49 | Gün kapanışı | Karar 21:00–23:59 UTC | günlük mum kapanışı öncesi pozisyon ayarı |
| N-50 | Kurulum sıcak | Aynı kurulumun karardan önce kapanmış son 5 işleminden en az 3'ü kazandı | kurulumun kendi rejimi |
| N-51 | OI birikimi | Son 24 saatte OI değişimi (%) keşfin üst %30'unda (yönden bağımsız) | kaldıraç birikiyor, sert hareket riski |
| N-52 | Ortalamadan uzak | Son kapanmış günün kapanışının 200 günlük ortalamaya uzaklığı (mutlak %) keşfin üst %30'unda | aşırı ısınmış / çökmüş piyasa rejimi |

**Adım 42, tek tek tarama, üç sınav** (`sources/step42_new_rules4.py` → `reports/adim42-yeni-kurallar-4.md`): **hiçbiri geçmedi.**

| kural | keşif: var / yok (z) | son yıl: var / yok | eski veri: var / yok | not |
|---|---|---|---|---|
| N-41 4h RSI uçta | %65 / %62 (+0,4) | %65 / %63 | %52 / %49 | fark yok |
| N-42 1d RSI uçta | %70 / %60 (+1,2) | %63 / %64 | %45 / %54 | eski veride ters |
| N-43 yuvarlak sayı | %64 / %62 (+0,3) | %61 / %66 | %57 / %48 | tutarsız |
| N-44 ay dönümü | %62 / %63 (−0,1) | %60 / %64 | %52 / %50 | fark yok |
| N-45 OI'siz ters hareket | %53 / %68 (**−1,8**) | %74 / %58 | %52 / %49 | keşifte kötü, sonra ters |
| N-46 sönen hacim | %61 / %63 (−0,2) | %50 / %66 (n 10) | %54 / %49 | fark yok |
| N-47 sinyal mumunda akış lehte | %66 / %56 (+1,2) | %66 / %56 | %47 / %58 | eski veride ters |
| N-48 ikinci test | %59 / %63 (−0,3) | 6 işlem | 6 işlem | az örnek |
| N-49 gün kapanışı | 13 işlem | 5 işlem | 12 işlem | az örnek |
| N-50 kurulum sıcak | %61 / %69 (−1,0) | %62 / %68 | %49 / %52 | zayıf |
| N-51 OI birikimi | %63 / %63 (0,0) | %77 / %59 | %59 / %46 | keşifte yok, sonraki iki dönemde iyi |
| N-52 200 günlükten uzak | %69 / %60 (+1,0) | 3 işlem | %52 / %50 | fark yok |

N-51 keşifte fark göstermiyor ama son yıl (+17) ve eski veride (+13) "var" tarafı belirgin iyi. Sonuca bakılarak görüldüğü için kabul
edilemez; ancak başka bir dönemde (ör. ileride biriken yeni veri) ayrı bir sınavla denenebilir. N-45 keşifte güçlü kötü, son yılda güçlü
iyi: OI kuralları dönemden döneme yön değiştiriyor (N-05, N-06 ile aynı).

## Beşinci tur kurallar (N-53 … N-64), 6 Aralık 2026

Aykut: "beşinci tur kurallara bak." Dört turda tutan iki kural mumun şekli (N-25) ve kurulumların birbirine etkisi (N-36); bu tur yalnız bu
iki alanda. Kurallar sonuçlara bakılmadan yazıldı. İşlemler: bugünkü araştırma algoritması (E), 2020'den bugüne. Sınav aynı (keşifte
|z| ≥ 1,5; son yılda aynı tarafta ≥ 5 puan; eski veride aynı tarafta ≥ 3 puan; eşik ve iyi taraf yalnız keşiften). "Mum" = sinyal mumu
(v1 / M1 / M2'de 15m, H / HL'de 1h); "işlem tarafı fitil" = short'ta üst, long'da alt fitil.

| no | ad | koşul (karar anında) | dayanak |
|---|---|---|---|
| N-53 | Çift ret | Sinyal mumundan önceki mumun da işlem tarafı fitili aralığının ≥ %50'si | PA: art arda ret |
| N-54 | Küçük gövde | Sinyal mumunun gövdesi aralığının ≤ %25'i | kararsızlık / iğne mum |
| N-55 | Renk lehte | Sinyal mumu işlem yönünde kapandı (short'ta kapanış < açılış) | ret mumunun rengi |
| N-56 | Yutan mum | Sinyal mumunun gövdesi önceki mumun gövdesini kapsıyor ve rengi lehte | PA: yutan formasyon |
| N-57 | Son 5m lehte | Sinyal mumunun son 5m mumu işlem yönünde kapandı | ret kapanışa kadar sürüyor |
| N-58 | Uzun fitil (ATR) | İşlem tarafı fitilin uzunluğu / dilimin ATR'si (14) keşfin üst %30'unda | N-25'in mutlak hâli |
| N-59 | Fitil kümesi | Sinyal mumu dahil son 5 mumun en az 3'ünde işlem tarafı fitil ≥ %40 | seviyede tekrar eden ret |
| N-60 | Önceki mumun SFP'si | Sinyal mumunun ucu önceki mumun ucunu geçti, kapanışı önceki mumun ucunun içinde | küçük SFP |
| N-61 | Aynı yönde açık işlem | Karar anında algoritmanın aynı yönde açık başka bir işlemi var | teyit / yoğunlaşma |
| N-62 | Ters yönde açık işlem | Karar anında algoritmanın ters yönde açık başka bir işlemi var | N-36'nın "hâlâ açık" hâli |
| N-63 | Yakın teyit | Başka bir kurulum son 4 saatte aynı yönde karar verdi | N-35'in dar hâli |
| N-64 | Ters sinyal kaybetti | Son 24 saatte ters yönde karar veren bir işlem karardan önce kayıpla kapandı | ters sinyalin başarısızlığı yönü doğruluyor |

**Adım 43, tek tek tarama, üç sınav** (`sources/step43_new_rules5.py` → `reports/adim43-yeni-kurallar-5.md`): **yalnız N-54 geçti.**

| kural | keşif: var / yok (z) | son yıl: var / yok | eski veri: var / yok | not |
|---|---|---|---|---|
| N-53 çift ret | %46 / %64 (−1,3) | %89 / %60 (n 9) | %52 / %50 | tutarsız |
| **N-54 küçük gövde** | %78 / %59 (**+2,0**) | %71 / %62 | %57 / %49 | **üç sınavı geçti** (n 33 / 14 / 51) |
| N-55 renk lehte | %66 / %56 (+1,1) | %64 / %64 | %47 / %56 | eski veride ters |
| N-56 yutan mum | %62 / %63 (−0,1) | %53 / %67 | %45 / %52 | keşifte fark yok |
| N-57 son 5m lehte | %64 / %61 (+0,4) | %66 / %61 | %49 / %52 | zayıf |
| N-58 uzun fitil (ATR) | %50 / %67 (**−1,9**) | %89 / %54 | %48 / %51 | keşifte kötü, son yılda ters |
| N-59 fitil kümesi | 7 işlem | 9 işlem | %36 / %52 | az örnek |
| N-60 önceki mumun SFP'si | %65 / %60 (+0,6) | %60 / %72 | %49 / %52 | ters |
| N-61 aynı yönde açık işlem | %56 / %65 (−0,9) | %69 / %62 | %57 / %50 | ters |
| N-62 ters yönde açık işlem | %72 / %61 (+1,2) | %89 / %60 | %65 / %49 | keşifte kıl payı kaldı; N-36 ile büyük ölçüde aynı işlemler |
| N-63 yakın teyit | 4 işlem | 1 işlem | 10 işlem | az örnek |
| N-64 ters sinyal kaybetti | 7 işlem | 1 işlem | 9 işlem | az örnek |

**Adım 44, N-54 × 1,5 kasa provası** (`sources/step44_small_body.py` → `reports/adim44-kucuk-govde.md`; E'nin üstüne, E'nin en büyük düşüşünde):

| dönem | E | E + N-54 × 1,5 | şans (12 denemede geçen) |
|---|---|---|---|
| son 3 yıl | 8.576 $ (düşüş %10,7) | **9.482 $** (+%11) | 2 |
| son 1 yıl | 2.288 $ | 2.388 $ (+%4) | 4 |
| eski veri | 1.436 $ (düşüş %23,1) | 1.396 $ (−%3) | 6 |

**Geçmedi:** eski veride kasa düştü ve son yıl ile eski veride şans denemelerinin üçte biri–yarısı N-54'ü geçiyor. N-54 işlemleri her
kurulumda artı (v1 15 · %87, HL 8 · %88, M1 4 · %100, M2 golden 46 · %59, H 25 · %56) ama eski verideki fark (+8 puan) büyüklük
artışını taşımaya yetmiyor. Algoritma değişmedi (E).

**Düzeltme (Aykut, 6 Ara): eski veri (2020–2023) sağlıklı değil, sınav değildir.** Ölçüt yine son 3 yıl + son 1 yıl (keşifte seçim, son
yılda aynı tarafta). Bu ölçütle 3.–5. turlarda sonuç değişen tek kural N-54: kasa son 3 yılda 8.576 → 9.482 $, son yılda 2.288 → 2.388 $
(aynı düşüşte), kazanma oranı değişmez (yalnız büyüklük) → **geçti. Kabul (Aykut, 7 Ara): araştırma toplamında, `combine4` varsayılanı F (Adım 46).** Eski veri artık yalnız bilgi olarak yazılır (o dönemde piyasada hacim bugünkü gibi değildi).
