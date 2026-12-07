# Fiyat tepelerinde ve diplerinde haberlerin tonu: BTC ve S&P 500, son 3 yıl

*Üretildi: 07.12.2026 · kod: `signals/news/zones_study.py` · veri: 27.11.2023 – 06.12.2026*

> **Bu bir alım-satım sinyali değildir.** Çalışma, fiyat haftalık birikim (dip) ve dağıtım (tepe) bölgelerindeyken yayımlanan haberlerin olumlu ya da olumsuz tonunu ve piyasadaki korku düzeyini sıradan haftalarla karşılaştırır. Amaç uygulamayı kullananlara ve değerlendirenlere ön bilgi vermektir. Bulgular ilişkidir; nedensellik ya da bilinçli yönlendirme bu veriyle kanıtlanamaz.

## Sonuç

- **Haber tonu:** 8 karşılaştırmadan 2 tanesi p < 0,05: Bitcoin, sıradan haftalara göre dipte (p = 0,019); Bitcoin, kendi çevresine göre dipte (p = < 0,001). 8 test yapıldığı için bu tek başına zayıf bir kanıt (hepsi için ortak sınır 0,05 / 8 = 0,006). Kalan karşılaştırmalarda fark yok.
- **Piyasa korkusu, Bitcoin** (Korku-Açgözlülük endeksi, 0 = aşırı korku): dip haftalarında ortalama 34,4, tepe haftalarında 58,0, sıradan haftalarda 48,1. Dipte daha çok korku: p = 0,044 (anlamlı); tepede daha az korku: p = 0,127 (anlamlı değil).
- **Piyasa korkusu, S&P 500** (VIX, yüksek = korku): dip haftalarında ortalama 24,8, tepe haftalarında 15,6, sıradan haftalarda 17,4. Dipte daha çok korku: p = 0,006 (anlamlı); tepede daha az korku: p = 0,089 (sınırda).

**Bölge = sürecin tamamı.** Bir tepe ya da dip tek bir mum değil: fiyat haftalık kapanışla uç seviyeye yakın kaldığı sürece o haftaların hepsi aynı dağıtım (tepe) ya da birikim (dip) bölgesidir ve haberler bu sürecin tamamında sayıldı. Tepe ve dip haftalarının **bütün** mesajları okundu (2. ve 3. tur); sıradan haftalar örneklendi.

**Her bölge kendi çevresiyle (haber tonu, fiyat raporları hariç).** Her bölgenin olumsuz (dip) ya da olumlu (tepe) haber payı, önceki ve/veya sonraki 8 sıradan haftanınkiyle karşılaştırıldı (bölgede en az 5, çevresinde en az 10 yönlü haber). Beklenen yön: dipte daha olumsuz, tepede daha olumlu. p (işaret): bu kadar bölgenin beklenen yönde çıkmasının yazı-tura ile olasılığı; p (fark): ortalama farkın, işaretler rastgele çevrilince bu kadar büyük çıkma olasılığı. **Öncesi** o gün bilinen haftalardır.

| Piyasa | Bölge | Karşılaştırma | Sayı | Beklenen yönde | Ortalama fark | Medyan fark | p (işaret) | p (fark) |
|---|---|---|---|---|---|---|---|---|
| Bitcoin (kripto + makro) | Dip | önce + sonra | 9 | 7 / 9 (%78) | +13,3 puan | +16,1 puan | 0,090 | 0,014 |
| Bitcoin (kripto + makro) | Dip | yalnız önce | 9 | 8 / 9 (%89) | +14,7 puan | +14,5 puan | 0,020 | 0,014 |
| Bitcoin (kripto + makro) | Dip | yalnız sonra | 9 | 6 / 9 (%67) | +13,4 puan | +16,9 puan | 0,254 | 0,020 |
| Bitcoin (kripto + makro) | Tepe | önce + sonra | 10 | 5 / 10 (%50) | +1,8 puan | +1,7 puan | 0,623 | 0,267 |
| Bitcoin (kripto + makro) | Tepe | yalnız önce | 10 | 5 / 10 (%50) | -0,0 puan | +1,3 puan | 0,623 | 0,504 |
| Bitcoin (kripto + makro) | Tepe | yalnız sonra | 10 | 7 / 10 (%70) | +2,9 puan | +3,3 puan | 0,172 | 0,103 |
| S&P 500 (makro) | Dip | önce + sonra | 8 | 4 / 8 (%50) | +1,5 puan | +0,5 puan | 0,637 | 0,352 |
| S&P 500 (makro) | Dip | yalnız önce | 7 | 3 / 7 (%43) | -6,7 puan | -10,1 puan | 0,773 | 0,875 |
| S&P 500 (makro) | Dip | yalnız sonra | 7 | 5 / 7 (%71) | +8,0 puan | +3,0 puan | 0,227 | 0,118 |
| S&P 500 (makro) | Tepe | önce + sonra | 9 | 7 / 9 (%78) | +9,3 puan | +3,4 puan | 0,090 | 0,024 |
| S&P 500 (makro) | Tepe | yalnız önce | 7 | 5 / 7 (%71) | +6,1 puan | +6,9 puan | 0,227 | 0,180 |
| S&P 500 (makro) | Tepe | yalnız sonra | 8 | 4 / 8 (%50) | +9,6 puan | +3,2 puan | 0,637 | 0,094 |

Fark = bölgedeki pay − çevresindeki pay (dipte olumsuz, tepede olumlu pay). Bölge bölge değerler JSON'da (`zone_local.rows`).

Kullanıcı için anlamı: dip bölgelerinde piyasa belirgin biçimde korkulu; tepe bölgelerinde korku çevresindeki haftalardan biraz düşük, ama fark küçük. Haber akışının tonu daha zayıf ayırt ediyor: BTC diplerinde haberler hem bütün dönemden hem kendi çevresinden belirgin biçimde daha olumsuz; BTC tepelerinde olumlu haber payı sıradan haftalardan farklı değil. S&P 500'de tepe bölgelerinin çoğunda makro haberler çevresindeki haftalardan daha olumlu, ama bütün dönemle karşılaştırınca fark yok ve sayı az. Yani "haberler çok kötü, dip burası" ya da "haberler çok iyi, tepe burası" diye **işlem yapılacak** bir dayanak yok; ama "dipte haber ve korku kötü, fiyat yine de dönüyor" gözlemi BTC'de ve korkuda net. Daha uzun dönemli korku çalışması (VIX 1990'dan, BTC 2018'den): `signals/reports/korku-tepe-dip.md`.

## Rakamlar (fiyat raporları hariç)

**Bitcoin** (kripto + makro haberler):
- Dip bölgelerinde olumsuz payı **%53** (%95 aralık %48–%57); sıradan haftalarda %40. Olumsuz/olumlu oranı 1,11, sıradan haftalarda 0,66. Fark +12,8 puan, p = 0,019 (anlamlı).
- Tepe bölgelerinde olumlu payı **%58**; sıradan haftalarda %60. Fark -2,2 puan, p = 0,677 (anlamlı değil).
- Kendi çevresiyle (önceki ve sonraki 8 sıradan hafta): dipte olumsuz %53, çevresinde %40 (p = < 0,001); tepede olumlu %58, çevresinde %61 (p = 0,947).

**S&P 500** (makro haberler):
- Dip bölgelerinde olumsuz payı **%56** (%95 aralık %50–%62); sıradan haftalarda %54. Olumsuz/olumlu oranı 1,27, sıradan haftalarda 1,19. Fark +1,5 puan, p = 0,392 (anlamlı değil).
- Tepe bölgelerinde olumlu payı **%46**; sıradan haftalarda %46. Fark +0,6 puan, p = 0,443 (anlamlı değil).
- Kendi çevresiyle (önceki ve sonraki 8 sıradan hafta): dipte olumsuz %56, çevresinde %55 (p = 0,459); tepede olumlu %46, çevresinde %45 (p = 0,307).

p: gerçek bölge takvimi, aynı bölgeler zamanda kaydırılınca elde edilen farkların kaçta birinden daha uç; 0,05'in altı "şansla açıklanması zor" demektir.

## Yöntem

**Bölgeler.** Haftalık mumlarda yüzdelik zigzag ile dönüş noktaları bulundu (BTC %20, S&P 500 %5; ikisi de medyan haftalık aralığın yaklaşık 2,2 katı). Tepe tek bir mum değil: dönüş haftasının çevresinde, kapanışın tepeye bir medyan haftalık aralık (BTC %8,7, S&P %2,4) kadar yakın kaldığı ardışık haftalar **dağıtım bölgesi**; diplerde aynısı **birikim bölgesi**. Bölgeden sonra fiyat en az eşik kadar ters yöne gitmiş olmalı (son bölge hariç, onun hareketi tabloda). Bölgeler komşu dönüş noktalarını aşmaz.

**Haberler.** Ana kaynak: bir Türkçe kripto ve piyasa haber kanalı, 27.11.2023 – 06.12.2026, 19.009 benzersiz mesaj (listeleme duyuruları ve 20 karakterden kısa mesajlar çıkarıldı). Hepsini elle etiketlemek mümkün olmadığından üç turda **kör** okundu. 1. tur, katmanlı rastgele örnek: bölge haftalarından haftada 24, diğer haftalardan 12 mesaj. 2. tur: dip haftalarının kalan **bütün** mesajları, diğer haftalardan rastgele seçilmiş yem mesajlarla (her 10 mesajdan yaklaşık 3'ü) karıştırılarak. 3. tur: tepe haftalarının kalan **bütün** mesajları, aynı şekilde yemlerle (her 5 mesajdan yaklaşık 1'i). Toplam 10.826 mesaj okundu. Mesajlar karıştırılıp tarihsiz ve kimliksiz gösterildi; etiketleyen, mesajın bir bölgeye düşüp düşmediğini göremedi. Tahminlerde her mesaj kendi haftasında okunan payla ağırlıklandırıldı (haftadaki mesaj / okunan mesaj).

**Etiket tutarlılığı.** Diplerde olumsuz payı, tepelerde olumlu payı (fiyat raporları hariç; parantezde yönlü haber sayısı), tura göre. Hafta türü BTC ya da S&P bölgesine göre (ikisinden biri yeter):

| | 1. tur, dip | 1. tur, diğer | 2. tur, dip | 2. tur, yemler | 1. tur, tepe (olumlu) | 1. tur, diğer (olumlu) | 3. tur, tepe (olumlu) | 3. tur, yemler (olumlu) |
|---|---|---|---|---|---|---|---|---|
| Bitcoin (kripto + makro) | %47 (125) | %49 (246) | %54 (575) | %41 (181) | %58 (302) | %51 (246) | %63 (1897) | %63 (489) |
| S&P 500 (makro) | %46 (65) | %65 (131) | %60 (295) | %52 (114) | %46 (160) | %35 (131) | %40 (772) | %52 (253) |

Aynı turda, aynı oturumda okunan bölge mesajları ile yemler arasındaki fark, etiketleyicinin günden güne değişen ölçüsünden etkilenmez; bu yüzden 2. ve 3. turun bölge/yem sütunları en temiz karşılaştırmadır. Hafta içi mesajlar birbirine bağlı olduğundan bu farkların p değeri ayrıca hesaplanmadı.

İkinci kaynak (kısa kontrol): başka bir haber kanalının Ağustos–Aralık 2026 arası bütün mesajları (1.359 etiket). Yalnız son birkaç bölgeyi kapsıyor.

**Etiketler.** Her mesaj ya `+` (piyasa için olumlu), `−` (olumsuz) ya da belirsiz (etiketsiz). Belirsizler hesaba girmez (örnekte 4.978 / 10.826 mesaj yönlü). Konu etiketi: c kripto, m ABD hisse / makro, p fiyat raporu. Kurallar:

- Olumlu: beklenti altı enflasyon (TÜFE, ÜFE, PCE), Fed indirimi ya da güvercin sinyali, güçlü büyüme ve istihdam verisi, ateşkes ve anlaşmalar, tarife indirimi, ETF girişleri, şirketlerin BTC alımı, kripto lehine düzenleme.
- Olumsuz: savaşın tırmanması, tarife artışı, şahin Fed, beklenti üstü enflasyon, zayıf veri, ETF çıkışları, büyük cüzdanlardan borsaya transfer (ör. devlet satışları), büyük borsa hack'leri, kriptoya karşı düzenleme.
- Fiyat raporları ("BTC 60 bin doların altına indi", "ABD borsaları yükselişle açıldı") ayrı işaretlendi (p). Bunlar fiyatın kendisi olduğu için ana sonuçlar **fiyat raporları hariç** verildi; dahil hali ayrıca.
- Kapsam: BTC için kripto ve makro haberler, S&P 500 için yalnız makro haberler.

**Ölçü.** Bölgedeki yönlü haberlerin olumsuz payı (dip) ve olumlu payı (tepe), bölge dışındaki haftalarla karşılaştırıldı. %95 aralık Wilson (etkin örnek büyüklüğüyle). Anlamlılık: bölge takvimi haftalarca kaydırılarak (dairesel, bütün kaydırmalar) aynı fark yeniden hesaplandı; p = gerçek farka eşit ya da büyük çıkan kaydırma payı.

## Bitcoin

Haftalık zigzag eşiği %20; dönemde 13 dip ve 30 tepe haftası, toplam 158 hafta.

### Haberlerin tonu, fiyat hariç

| Bölge | Yönlü haber (örnek) | Olumsuz payı | %95 aralık | Olumlu payı | Olumsuz / olumlu |
|---|---|---|---|---|---|
| Dip (birikim) | 436 | %52,5 | %47,8–%57,2 | %47,5 | 1,11 |
| Tepe (dağıtım) | 1408 | %41,9 | %39,4–%44,5 | %58,1 | 0,72 |
| Bölge dışı | 2084 | %39,7 | %37,2–%42,3 | %60,3 | 0,66 |
| Hepsi | 3928 | %41,0 | %39,0–%43,0 | %59,0 | 0,69 |

- Dip − bölge dışı, olumsuz payı: +12,8 puan (p = 0,019).
- Tepe − bölge dışı, olumlu payı: -2,2 puan (p = 0,677).
- Haftalık bakış (en az 3 yönlü haberi olan haftalar): olumsuz haberin baskın olduğu hafta payı dipte %54 (13 hafta), bölge dışında %28 (109); olumlu haberin baskın olduğu hafta payı tepede %67 (30), bölge dışında %67.

- Yerel karşılaştırma (bölgenin önceki ve sonraki 8 sıradan haftası; haber tonu yıllar içinde değiştiği için): dip çevresinde olumsuz payı %39,7 (1488 haber), fark p = < 0,001; tepe çevresinde olumlu payı %61,2 (1804 haber), fark p = 0,947.

İkinci kaynak (Ağu–Ara 2026): dip 0 haber, olumsuz —; tepe 396 haber, olumlu %58; bölge dışı 731 haber, olumsuz %51 / olumlu %49.

### Haberlerin tonu, fiyat dahil

| Bölge | Yönlü haber (örnek) | Olumsuz payı | %95 aralık | Olumlu payı | Olumsuz / olumlu |
|---|---|---|---|---|---|
| Dip (birikim) | 623 | %56,5 | %52,6–%60,3 | %43,5 | 1,30 |
| Tepe (dağıtım) | 1744 | %42,6 | %40,3–%44,9 | %57,4 | 0,74 |
| Bölge dışı | 2609 | %40,2 | %37,9–%42,5 | %59,8 | 0,67 |
| Hepsi | 4976 | %41,9 | %40,1–%43,6 | %58,1 | 0,72 |

- Dip − bölge dışı, olumsuz payı: +16,3 puan (p = 0,013).
- Tepe − bölge dışı, olumlu payı: -2,4 puan (p = 0,715).
- Haftalık bakış (en az 3 yönlü haberi olan haftalar): olumsuz haberin baskın olduğu hafta payı dipte %77 (13 hafta), bölge dışında %24 (114); olumlu haberin baskın olduğu hafta payı tepede %67 (30), bölge dışında %70.

- Yerel karşılaştırma (bölgenin önceki ve sonraki 8 sıradan haftası; haber tonu yıllar içinde değiştiği için): dip çevresinde olumsuz payı %41,3 (1855 haber), fark p = < 0,001; tepe çevresinde olumlu payı %60,1 (2273 haber), fark p = 0,942.

İkinci kaynak (Ağu–Ara 2026): dip 0 haber, olumsuz —; tepe 441 haber, olumlu %57; bölge dışı 918 haber, olumsuz %55 / olumlu %45.

### Bölge bölge (fiyat raporları hariç; korku ölçüsü: Korku-Açgözlülük endeksi, 0 = aşırı korku, bölge dışı ortalama 48,1)

| Bölge | Tarih | Hafta | Uç fiyat | Sonraki hareket | Yönlü haber | Olumsuz payı | Korku ort. |
|---|---|---|---|---|---|---|---|
| Tepe | 2024-01-08 – 2024-01-14 | 1 | 49.028 | %-21,4 | 52 | %19 | 70,1 |
| Dip | 2024-01-15 – 2024-01-28 | 2 | 38.545 | %91,7 | 20 | %75 | 54,4 |
| Tepe | 2024-03-04 – 2024-03-17 | 2 | 73.881 | %-23,5 | 16 | %50 | 82,0 |
| Dip | 2024-04-29 – 2024-05-12 | 2 | 56.538 | %27,6 | 25 | %32 | 60,6 |
| Tepe | 2024-05-13 – 2024-06-16 | 5 | 72.144 | %-26,1 | 149 | %27 | 72,5 |
| Dip | 2024-07-01 – 2024-07-07 | 1 | 53.330 | %31,4 | 20 | %50 | 40,3 |
| Tepe | 2024-07-15 – 2024-08-04 | 3 | 70.081 | %-30,2 | 133 | %30 | 63,1 |
| Dip | 2024-08-05 – 2024-08-11 | 1 | 48.888 | %125,0 | 32 | %62 | 31,3 |
| Tepe | 2025-01-13 – 2025-01-26 | 2 | 110.000 | %-28,9 | 111 | %23 | 73,7 |
| Dip | 2025-02-24 – 2025-03-02 | 1 | 78.200 | %20,7 | 55 | %45 | 23,9 |
| Tepe | 2025-03-03 – 2025-03-09 | 1 | 94.373 | %-21,1 | 84 | %35 | 26,0 |
| Dip | 2025-03-31 – 2025-04-13 | 2 | 74.457 | %69,5 | 137 | %55 | 31,9 |
| Tepe | 2025-09-29 – 2025-10-12 | 2 | 126.208 | %-36,1 | 151 | %38 | 57,6 |
| Dip | 2025-11-17 – 2025-11-23 | 1 | 80.600 | %21,5 | 70 | %49 | 12,7 |
| Tepe | 2025-12-29 – 2026-01-18 | 3 | 97.932 | %-38,9 | 127 | %52 | 33,4 |
| Dip | 2026-02-02 – 2026-02-08 | 1 | 59.800 | %38,5 | 30 | %50 | 11,3 |
| Tepe | 2026-04-20 – 2026-05-24 | 5 | 82.829 | %-30,3 | 365 | %53 | 36,0 |
| Dip | 2026-06-22 – 2026-07-05 | 2 | 57.759 | %51,3 | 47 | %55 | 17,2 |
| Tepe | 2026-09-14 – 2026-10-25 | 6 | 87.385 | %-53,3 | 220 | %54 | 64,3 |

## S&P 500

Haftalık zigzag eşiği %5; dönemde 11 dip ve 32 tepe haftası, toplam 158 hafta.

### Haberlerin tonu, fiyat hariç

| Bölge | Yönlü haber (örnek) | Olumsuz payı | %95 aralık | Olumlu payı | Olumsuz / olumlu |
|---|---|---|---|---|---|
| Dip (birikim) | 263 | %55,9 | %49,9–%61,8 | %44,1 | 1,27 |
| Tepe (dağıtım) | 554 | %53,8 | %49,6–%57,9 | %46,2 | 1,16 |
| Bölge dışı | 1014 | %54,4 | %50,7–%58,1 | %45,6 | 1,19 |
| Hepsi | 1831 | %54,4 | %51,5–%57,3 | %45,6 | 1,19 |

- Dip − bölge dışı, olumsuz payı: +1,5 puan (p = 0,392).
- Tepe − bölge dışı, olumlu payı: +0,6 puan (p = 0,443).
- Haftalık bakış (en az 3 yönlü haberi olan haftalar): olumsuz haberin baskın olduğu hafta payı dipte %73 (11 hafta), bölge dışında %54 (78); olumlu haberin baskın olduğu hafta payı tepede %46 (28), bölge dışında %35.

- Yerel karşılaştırma (bölgenin önceki ve sonraki 8 sıradan haftası; haber tonu yıllar içinde değiştiği için): dip çevresinde olumsuz payı %55,5 (749 haber), fark p = 0,459; tepe çevresinde olumlu payı %44,7 (851 haber), fark p = 0,307.

İkinci kaynak (Ağu–Ara 2026): dip 52 haber, olumsuz %73; tepe 65 haber, olumlu %38; bölge dışı 329 haber, olumsuz %77 / olumlu %23.

### Haberlerin tonu, fiyat dahil

| Bölge | Yönlü haber (örnek) | Olumsuz payı | %95 aralık | Olumlu payı | Olumsuz / olumlu |
|---|---|---|---|---|---|
| Dip (birikim) | 338 | %54,1 | %48,8–%59,4 | %45,9 | 1,18 |
| Tepe (dağıtım) | 682 | %52,3 | %48,6–%56,1 | %47,7 | 1,10 |
| Bölge dışı | 1222 | %52,4 | %49,1–%55,8 | %47,6 | 1,10 |
| Hepsi | 2242 | %52,6 | %49,9–%55,2 | %47,4 | 1,11 |

- Dip − bölge dışı, olumsuz payı: +1,7 puan (p = 0,386).
- Tepe − bölge dışı, olumlu payı: +0,1 puan (p = 0,468).
- Haftalık bakış (en az 3 yönlü haberi olan haftalar): olumsuz haberin baskın olduğu hafta payı dipte %64 (11 hafta), bölge dışında %47 (89); olumlu haberin baskın olduğu hafta payı tepede %53 (32), bölge dışında %37.

- Yerel karşılaştırma (bölgenin önceki ve sonraki 8 sıradan haftası; haber tonu yıllar içinde değiştiği için): dip çevresinde olumsuz payı %53,3 (910 haber), fark p = 0,404; tepe çevresinde olumlu payı %46,8 (1032 haber), fark p = 0,372.

İkinci kaynak (Ağu–Ara 2026): dip 74 haber, olumsuz %73; tepe 69 haber, olumlu %42; bölge dışı 386 haber, olumsuz %76 / olumlu %24.

### Bölge bölge (fiyat raporları hariç; korku ölçüsü: VIX, yüksek = korku, bölge dışı ortalama 17,4)

| Bölge | Tarih | Hafta | Uç fiyat | Sonraki hareket | Yönlü haber | Olumsuz payı | Korku ort. |
|---|---|---|---|---|---|---|---|
| Tepe | 2024-03-18 – 2024-04-07 | 3 | 5.265 | %-5,9 | 7 | %29 | 13,9 |
| Dip | 2024-04-15 – 2024-04-21 | 1 | 4.954 | %14,5 | 3 | %33 | 18,5 |
| Tepe | 2024-07-01 – 2024-07-21 | 3 | 5.670 | %-9,7 | 11 | %45 | 13,2 |
| Dip | 2024-08-05 – 2024-08-11 | 1 | 5.119 | %19,2 | 5 | %80 | 27,7 |
| Tepe | 2024-11-18 – 2024-12-15 | 4 | 6.100 | %-5,4 | 14 | %50 | 14,4 |
| Dip | 2025-01-06 – 2025-01-19 | 2 | 5.773 | %6,5 | 9 | %56 | 17,5 |
| Tepe | 2025-01-20 – 2025-02-23 | 5 | 6.147 | %-10,5 | 104 | %67 | 16,0 |
| Dip | 2025-03-10 – 2025-03-16 | 1 | 5.505 | %5,1 | 24 | %54 | 25,1 |
| Tepe | 2025-03-17 – 2025-03-30 | 2 | 5.787 | %-16,4 | 36 | %50 | 19,4 |
| Dip | 2025-04-07 – 2025-04-13 | 1 | 4.835 | %43,1 | 53 | %55 | 42,2 |
| Tepe | 2025-10-20 – 2025-11-02 | 2 | 6.920 | %-5,8 | 83 | %41 | 17,2 |
| Dip | 2025-11-17 – 2025-11-23 | 1 | 6.522 | %7,4 | 40 | %57 | 24,1 |
| Tepe | 2025-12-22 – 2026-02-08 | 7 | 7.002 | %-9,8 | 124 | %57 | 16,1 |
| Dip | 2026-03-23 – 2026-04-05 | 2 | 6.317 | %20,6 | 79 | %57 | 26,8 |
| Tepe | 2026-05-18 – 2026-06-07 | 3 | 7.621 | %-5,0 | 101 | %56 | 16,8 |
| Dip | 2026-06-08 – 2026-06-14 | 1 | 7.238 | %8,4 | 34 | %50 | 19,6 |
| Tepe | 2026-09-21 – 2026-10-11 | 3 | 7.845 | %-12,3 | 74 | %46 | 15,4 |
| Dip | 2026-11-16 – 2026-11-22 | 1 | 6.883 | %7,9 | 16 | %62 | 27,5 |

## Sınırlar

- **Tek etiketleyici.** Etiketler tek kişi (yapay zekâ) tarafından, yazılı kurallarla ve kör olarak verildi. İkinci bir kişinin aynı örneği etiketleyip uyuşma oranının ölçülmesi sonucu güçlendirir.
- **Örnek.** 19.009 mesajdan 10.826'ı okundu; dip ve tepe haftalarının hepsi, diğer haftaların bir örneği. BTC dip payının %95 aralığı %48–%57, S&P %50–%62; tepe ve bölge dışı aralıklar daha geniş. 5–10 puandan küçük farklar bu örnekle görülemez; "fark yok" sonucu "büyük fark yok" diye okunmalı.
- **2. ve 3. tur.** Etiketleyen, 2. turdaki mesajların çoğunun dip, 3. turdakilerin çoğunun tepe haftalarından geldiğini biliyordu (hangisinin olduğunu bilmiyordu). Yemler bölge mesajlarıyla aynı oturumda okundu: BTC'de 3. turun tepe ve yem mesajlarının olumlu payı aynı; S&P'de tepe mesajları yemlerden daha az olumlu. Yani etiketleyicide "tepe = olumlu" yönünde bir kayma görülmüyor; yine de bu tamamen kör bir tasarım değil.
- **Bölge sayısı.** Bu dönemde BTC'de 19, S&P 500'de 18 bölge var; sonuç bu dönemin piyasasına bağlı.
- **Kaynak.** Haber seçimi kanalın editörüne bağlı (hangi haberin paylaşıldığı). Bu da çalışmanın konusu: kullanıcının gördüğü haber akışı.
- **Nedensellik.** Bir fark bulunsaydı bile haberin fiyatı mı, fiyatın haberi mi etkilediği ya da bilinçli bir yönlendirme olup olmadığı bu veriyle ayrılamazdı.
- **Fiyat raporları.** Dahil edilince fark mekanik olarak büyür (dipte "fiyat düştü" haberi doğal olarak çoktur); bu yüzden ana sonuç fiyat raporları hariçtir.
