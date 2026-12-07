# Elliott: baştan sona analiz (5 Aralık 2026)

Bu belge Elliott kurallarımızın, testlerin ve "hangi yoldayız" (senaryo / alternatif yol) çalışmasının bütün sonuçlarını tek
yerde toplar. Bütün sayılar BTC, son 3 yıl ve son 1 yıl ayrı; her testte kontrol var. Kod ve ham raporların yeri her bölümün
sonunda.

## 1. Kısa sonuç

1. **Elliott'un kesin kuralları doğru ve kodda var**: bir sayımı **çürütmek** için güvenilir. Fiyatlar bir sayımı çürütebilir,
   tek başına kanıtlayamaz.
2. **Kılavuz oranlarının (Fibonacci hedefleri) hiçbiri, mekanik olarak, kontrolden anlamlı ayrılmadı.** 3. dalga hedefleri,
   2. dalga sonu, 4'ün bitiş tetiği, Y = W, Z = W, beşliden sonra 4'ün bölgesi, üçgen itmesi: hepsi şans düzeyinde.
3. **Senaryo takibi ("hangi yoldayız")**: senaryoların hedef bölgesine ulaşma oranı, aynı uzaklıktaki rastgele bölgelerinkiyle
   aynı (%53'e %54). Ana yol ölünce yerine geçen alternatif kontrolden **kötü** (%28'e %47).
4. **Daha önce söylediğim "algoritma senaryolara ters işlem açıyor" yanlıştı.** Ölçüm zaman sızıntısı içeriyordu ve iki dereceyi
   "veya" ile birleştirip şişiriyordu. Düzeltilince: işlemlerin yarısı 4h ana senaryoyla uyumlu, yarısı değil; iki grubun
   kazanma oranı aynı (%54 / %56). Bu bir zıtlık değil, **derece farkı** (aşağıda 5. bölüm).
5. **Sonuç olarak:** Elliott bugün motorda **istatistiksel bir onay** olarak çalışmıyor. Değeri, elle analizde **plan** (geçersizlik
   seviyesi, alternatif senaryo, teyit seviyesi) üretmesinde. Motora girmeden önce eksik parça (iç yapı tespiti) yazılmalı ve
   aynı testler tekrarlanmalı.

## 2. Kurallar: ne var, ne doğru, ne eksik

`signals/rules/ELLIOTT.md` (E-01 … E-102), kendi sözlerimizle; kaynaklar: Elliott eğitimi 1–10, ikinci kaynağın rehberi ve iki
videosu, Aykut'un kuralları.

| Grup | Kurallar | Kodda | Durum |
|---|---|---|---|
| İtki kesin kuralları | E-01 2 başlangıcı geçmez, E-02 3, 1'i geçer, E-03 3 en kısa olmaz, E-04 4, 1'in alanına girmez | ✅ denetleyici + dedektör | Doğru. E-04 dedektörde yalnız swing noktalarına bakıyor (aradaki fitil kaçabilir) |
| İç yapı | E-05 5-3-5-3-5, E-06 3 itkidir, E-08 fraktal | ❌ | **En büyük eksik.** İtkiyi düzeltmeden ayırmanın asıl yolu bu; fiyat uçlarından bilinemez |
| Diyagonal | E-20 … E-28 | ✅ denetleyici (gerçek zamanla yakınsama) | Konum (E-20) ve iç yapı yok |
| Zigzag / yassı | E-31 … E-44 | ✅ | 5 Ara: E-33 artık eleme değil, uyarı (23 Kas kararı uygulandı) |
| Üçgen | E-50 … E-56 | ✅ denetleyici, ❌ dedektör | |
| Birleşik (W-X-Y) | E-60 … E-63 | ❌ dedektör | Oran kılavuzu yok (G5b test edildi, şans) |
| Fibonacci kılavuzları | E-10 … E-17, E-70 … E-74 | ✅ uyum puanı | Test sonuçları 3. bölümde |
| Ölçek | E-G7 tek ölçek | ✅ 5 Ara'dan beri log da var | Büyük hareketlerde iki ölçek farklı sayım verebilir (gerçek örnek testte) |
| Derece | E-G3 tek derece | ⚠ tek ATR eşiği | Aynı sayımda farklı dereceler karışabiliyor (haftalık aramada sınır koymak gerekti) |
| Süreç | E-90 … E-102 ana + alternatif, geçersizlik, teyit | ⚠ senaryo takibi yazıldı (5 Ara) | 4. bölüm |

5 Aralık'ta düzeltilenler: E-33 (eleme → uyarı), E-14 (uzayan dalga sırası), log ölçek. 741 test geçiyor.

## 3. Test edilen kılavuzlar (hepsi kontrollü)

| Ne | Nasıl ölçüldü | Son 3 yıl | Son 1 yıl | Sonuç |
|---|---|---|---|---|
| v0 mekanik kurulumlar (23 Kas) | 802 kurulum, rastgele girişe karşı | rastgeleden iyi değil | — | şans |
| Kural ağacında Elliott (29 Kas) | tetik sinyallerinde var / yok | sinyallerin %80'inde var, ayırt etmiyor | — | şans |
| 2. dalga sonu girişi, 3 hedefi 1,0 / 1,382 / 1,618 | hedef stoptan önce, rastgele yürüyüş beklentisi | %58 / %44 / %37 (beklenen %59 / %47 / %42) | benzer | şans |
| 4'ün bitiş tetiği (iç b kırılımı) | aynı | %58 (beklenen %55), n 48 | n 12 | şans / az örnek |
| G5a Y = W | Aykut'un teyit kuralı, rastgele oran kontrolü | %46 / %42 | %53 / %44 | umut, kanıt değil |
| G5b Z = W | aynı | %42 / %43 | %46 / %36 | şans |
| G6 beşliden sonra 4'ün bölgesi | aynı | %41 / %53 | %47 / %46 | şans / ters |
| G7 üçgen itmesi | hedef stoptan önce | %38 (beklenen %43) | %45 (%45) | şans |

Aykut'un teyit kuralı: seviyeye ilk dokunuşta, %3 aşılmadan, %3 uzakta bir 4h kapanış. Kod: `sources/ev_elliott.py`,
`sources/elliott_guides.py`; raporlar `reports/ev-elliott.md`, `reports/elliott-kilavuz-testi.md`.

## 4. Senaryo takibi ve alternatif yollar

**Ne yapıyor** (`rules/scenario_track.py`): 4h ve 1d swing'lerinde her yeni tepe/dip teyit edildiğinde, o an bilinenle senaryolar
kurulur: süren itki → 5. dalga bölgesi, S-A-B → C bölgesi, biten beşli → 0,382–0,618 düzeltme, W-X-Y-X → Z = W. Her
senaryonun yönü, bölgesi, geçersizlik seviyesi ve uyum puanı var. Uyumu en yüksek olan ana yol, diğerleri alternatif. Ana yol
ölünce sıradaki ana olur.

**Bölgesine ulaşıyor mu?** Kontrol: aynı yüzde uzaklıklar (bölge ve geçersizlik), aynı yön ve ömür, ±180 gün içinde 5 rastgele
başka an (`sources/scenario_diag.py`, C2).

| Grup | Son 3 yıl: gerçek / kontrol | Son 1 yıl |
|---|---|---|
| Hepsi (n 423) | %53 / %54 | %49 / %54 |
| Doğarken ana yol | %52 / %52 | %47 / %55 |
| Doğarken alternatif | %54 / %56 | %51 / %52 |
| **Ana yol ölünce yerine geçen** | **%28 / %47 (z −2,2)** | %35 / %51 |
| abc / impulse / after5 / wxyxz | %54/%54 · %38/%44 · %38/%49 · %62/%62 | benzer |

İlk ölçümümde bu oran "%53'e %32, z +8" çıkmıştı: kontrol bölgesi fiyatın öbür tarafına geçemesin diye yeniden çekiliyordu ve
çoğunlukla **daha uzağa** kayıyordu. Adil kontrolle fark kayboldu.

**Bölgede dönüyor mu?** (Aykut'un teyit kuralı, `sources/scenario_test.py`): son 3 yıl %42 / kontrol %42 (n 224); son 1 yıl
%51 / %35, ana yol %61 / %26. Son yıldaki fark yalnız tek dönemde.

**Alternatif yollar hakkında ne öğrendik:**
- Mekanik olarak "ana yol ölünce bir sonraki en uyumlu sayım" kuralı **işe yaramıyor**; o alternatifin bölgesine ulaşma oranı
  kontrolden düşük. Sebep büyük olasılıkla: ana yolun ölmesi trendin güçlü olduğunu gösterir; sıradaki sayım da çoğunlukla aynı
  eski yapının bir varyasyonu.
- BTC 5 Aralık örneğinde elle yapılan geçiş (52,9–57,8k kırıldı → W-X-Y-X-Z, Z = W 41.796 → dip 41.690) tuttu. Ama bu tek örnek;
  aynı kural genel testte (G5b) şans.

## 5. "Algoritma senaryolara ters işlem açıyor" iddiası: düzeltme

İlk ölçümde iki hata vardı:
1. **Zaman sızıntısı:** senaryonun doğuşu ve dokunuşu 4h/1d mumun açılış zamanıyla işaretlenmişti; mumun içinde sonradan olan
   olay girişten önceymiş gibi sayılıyordu. Şimdi: senaryo, doğduğu mumun kapanışından sonra; dokunuş tam 15m zamanıyla.
2. **Şişirme:** 4h **veya** 1d ana senaryosu karşıysa "ters" sayılmıştı.

Düzeltilmiş hâli (`reports/senaryo-teshis.md`):

| Derece | Ana senaryo olan işlem | Ana senaryoya karşı | Karşı olanlar | Uyumlu olanlar |
|---|---|---|---|---|
| 4h | 334 | 175 (%52) | 175 · %56 · +56,5R | 159 · %54 · +38,2R |
| 1d | 346 | 222 (%64) | 222 · %55 · +66,4R | 124 · %56 · +49,2R |

- "Karşı" görünen işlemlerde ana senaryonun bölgesi medyan **%8 (4h) ve %28 (1d) uzakta**; 1d senaryoları medyan **46 günlük**
  ve çoğu sonradan süresi dolup bitiyor.
- Algoritma 15m / 1h'te küçük hedefli işlem açıyor; senaryo 4h / 1d'de büyük hareketi bekliyor. Yükselen bir dalganın içinde
  kısa bir short, o dalgaya "ters" değildir. Kazanma oranları aynı olduğu için bu ayrım işlemleri ayırt etmiyor.
- Bölgesi %3'ten yakın olan "karşı" işlemler (4h, n 23) %39 kazanıyor, uzak olanlar %59. Örnek az, ama mantıklı olan bu: senaryo
  ancak bölgesine yakınken işlemle aynı ölçekte konuşuyor.

## 6. Algoritmaya eklenseydi (zaman sızıntısı düzeltilmiş)

| Varyant | Son 3 yıl (işlem · kazanma · R) | Son 1 yıl |
|---|---|---|
| Bugün (Adım 18) | 414 · %55,6 · +126,7R | 124 · %55,6 · +45,1R |
| Onaylılar 2 kat | 414 · %55,6 · +145,5R | 124 · %55,6 · +48,6R |
| Yalnız onaylılar | 14 · %64,3 · +18,8R | 5 · %60,0 · +3,5R |
| Kontrol: kaydırılmış bölgeyle "onaylı" | 7 · %57,1 · +0,6R | 1 işlem |
| Ana senaryoya karşı olanlar çıkarılırsa | 119 · %53,8 · +27,0R | 47 · %46,8 · +8,0R |

Onaylı = girişten önceki 12 saatte bir senaryo kendi bölgesine dokunmuş ve işlem dönüş yönünde. 14 işlem çok az; R'nin çoğu
birkaç büyük kazançtan. Kabul ölçütünden (kazanma + R iki dönemde) geçmiyor. ADIMLAR.md'de Adım 20 adayı.

## 7. BTC vakası (5 Aralık)

- **Haftalık sayım 15.476 → 126.200:** aranarak bulundu. 2 = 0,393 ✓, 4 = 0,414, 5 = 0,610 × [3] (hedef 126.845, sapma %0,5).
  Haftalık RSI'da 3 → 5 arası negatif uyumsuzluk vardı (videodaki uyarı). Sonrasında −%67 düşüş: "5 bitti" okuması doğrulandı.
- **Düşüşün dibi:** ilk tahmin 52,9–57,8k tutmadı. Aynı hedef tablosundaki "Z = W aritmetik 41.796" tuttu (dip 41.690). Elle
  yapılan iş iyi sonuç verdi, ama testler bu tür isabetlerin genelde şans düzeyinde olduğunu söylüyor: tek örnek bir şey
  kanıtlamaz (E-99).
- Dört senaryo ve seviyeleri: `Downloads/btc-dip-senaryolari.html`.

## 8. Neden mekanik Elliott tutmuyor (zayıf yerlerimiz)

1. **İç yapı yok:** dedektör bir hareketin beşli mi üçlü mü olduğunu bilmiyor; bu Elliott'un temeli. Yerine uç fiyatların
   oranları kullanılıyor ve oranlar tek başına ayırt etmiyor.
2. **Gecikme:** swing'ler ATR × 3 hareketle teyit ediliyor; senaryo doğduğunda hareketin önemli bir kısmı zaten olmuş.
3. **Tek derece:** her dilimde tek eşik; dereceler arası tutarlılık (büyük 3'ün içinde küçük 5) yok.
4. **Ana yol seçimi:** uyum puanına göre; eski (46 günlük) senaryolar canlı kalıp ana yol olabiliyor.
5. **Ölçek:** büyük hareketlerde aritmetik ve log farklı sayım veriyor; hangisinin seçileceği kuralı yok.

## 9. Öneri

1. **Motora şimdi Elliott onayı eklenmesin.** Bütün mekanik testler şans düzeyinde; tek umutlu sonuçlar (son yılda ana yol, 14
   onaylı işlem) tek dönemde ve küçük örnekte.
2. **Elliott elle analizde ve raporda kalsın**: senaryolar, geçersizlik ve teyit seviyeleri, risk planı. Bu kısım işe yarıyor.
3. **Sıradaki iş (motora girmenin ön şartı):** iç yapı tespiti (alt dilimde beşli / üçlü sayma, E-05 / E-06 / E-08), dereceler arası
   tutarlılık, ana yol seçiminde yaş ve uzaklık. Yazıldıktan sonra bu belgedeki testler aynen tekrarlanır.

## 10. Dosyalar

| Ne | Yer |
|---|---|
| Kural listesi ve kayıt | `signals/rules/ELLIOTT.md` |
| Denetleyici / dedektör | `signals/rules/elliott_check.py`, `signals/patterns/elliott.py` |
| Senaryo takibi | `signals/rules/scenario_track.py` |
| Testler | `signals/sources/ev_elliott.py`, `elliott_guides.py`, `scenario_test.py`, `scenario_diag.py` |
| Raporlar | `signals/reports/ev-elliott.md`, `elliott-kilavuz-testi.md`, `senaryo-takibi.md`, `senaryo-teshis.md` |
| BTC sayımı ve senaryolar | `signals/rules/btc-weekly-elliott.html`, `btc-dip-senaryolari.html` (İndirilenler'de de) |

## 11. Motor işlemi açtıktan sonra Elliott'a sorulsa (5 Ara, `sources/elliott_trade_check.py` → `elliott-islem-uyumu.md`)

Her işlemin girişinde, işlemin kendi tepe/dibi (henüz teyitsiz uç) ve o ana kadar teyitli swing'lerle: bu uç, kesin kuralları
geçen bir okumada işlem yönüne uygun mu (5'in sonu, C'nin sonu, 2 / B, 3'ün tepesi)? 1h ve 4h ayrı.

| Grup (1h) | Son 3 yıl | Son 1 yıl |
|---|---|---|
| Bugün (hepsi) | 414 · %55,6 · +126,7R | 124 · %55,6 · +45,1R |
| En az bir uyumlu okuma | 234 · %58,1 · +71,8R (z +1,2) | 71 · %59,2 · +32,5R |
| Hiç okuma yok | 45 · %48,9 · +8,0R | 14 · %42,9 · −0,2R |
| Uç girişte zaten teyitli | 135 · %53,3 · +46,9R | 39 · %53,8 · +12,8R |
| 3'ün tepesi (4 gelir) | 66 · %63,6 · +30,9R (z +1,4) | 16 · %75,0 · +12,6R (z +1,7) |
| C'nin sonu | 179 · %57,5 · +59,6R | 49 · %53,1 · +23,2R |
| 5'in sonu | 25 · %56,0 · +14,2R | 3 işlem |
| **Hiç okuma olmayanlar çıkarılırsa** | **369 · %56,4 · +118,7R** | **110 · %57,3 · +45,2R** |

4h'te uyumlu okuma daha **kötü** (163 · %49,1, z −2,1); 4h'te uç zaten teyitliyse %61. Yani yüksek derecede "henüz
dönmemiş bir uçta Elliott okuması var" işlem için olumsuz.

Değerlendirme: Elliott okumaları çok esnek; 1h'te teyitsiz uçların %84'ünde en az bir uyumlu okuma çıkıyor. "Okuma yok"
işlemleri çıkarmak kazanmayı iki dönemde de az artırıyor (%55,6 → %56,4 ve %57,3), ama 3 yılda R düşüyor (−8R) → kabul
ölçütünden geçmiyor. "3'ün tepesi" grubu umutlu (iki dönemde z +1,4 / +1,7) ama anlamlı değil. 5 / C işlemlerini 2 kat almak
R'yi artırır, ama rastgele seçilen aynı büyüklükte kârlı bir grubu 2 kat almak da aynı şeyi yapar (5 / C grubunun işlem başı R'si
+0,33, ortalama +0,31); ayırt edici değil.

## 12. İç yapı kodu ile aynı test (5 Ara, `signals/patterns/inner.py`)

İç yapı: bir dalga, bir alt derecenin (1h için 15m, 4h için 1h) o ana kadar teyitli tepe/dipleriyle parçalanır. 3 parça = düzeltici;
5 ya da daha fazla parça = içinde kesin kuralları geçen bir 1-2-3-4-5 gruplaması varsa itki (diyagonal ayrı); tek parça = bilinmez.
Okumalar ancak iç yapı izin verirse sayılır: 5'in sonu = 3 ve 5 beşli, 2 ve 4 beşli değil; C'nin sonu = C beşli, B beşli değil;
2 / B = son bacak üçlü; 3'ün tepesi = 1 ve 3 beşli, 2 üçlü. Alt derecenin eşiği iki türlü denendi (ATR × 3 ve × 1,5).

| 1h, iç yapılı | Alt eşik × 3: son 3 yıl | son 1 yıl | Alt eşik × 1,5: son 3 yıl | son 1 yıl |
|---|---|---|---|---|
| Son bacağın iç yapısı (beşli / üçlü / bilinmez) | 28 / 121 / 120 | 12 / 39 / 29 | 119 / 114 / 36 | 40 / 30 / 11 |
| En az bir uyumlu okuma | 66 · %57,6 · +12,4R | 22 · %59,1 | 98 · %61,2 · +27,4R (z +1,3) | 27 · %59,3 |
| C'nin sonu (C beşli) | 12 · %75,0 · +6,7R | 3 işlem | 36 · %55,6 · +4,5R | 9 · %33,3 · −1,3R |
| **2 / B (son bacak üçlü)** | 54 · %53,7 · +5,7R | 19 · %52,6 | **62 · %64,5 · +22,9R (z +1,5)** | **18 · %72,2 · +14,7R (z +1,5)** |
| Okuma olmayanlar çıkarılırsa | 201 · %54,7 · +59,3R | 61 · %55,7 · +26,0R | 233 · %56,7 · +74,3R | 66 · %56,1 · +26,2R |

4h'te yine kötü: hiç okuma olmayanlar %47 (z −2,1 / −2,5), uyumlu okuma %51–53.

Değerlendirme:
- İç yapı okumaları çok seyreltiyor (C / 5 sonu 12–36 işlem). Sonuçlar alt derecenin eşiğine göre değişiyor (C'nin sonu × 3'te %75,
  × 1,5'te %56): kırılgan.
- Tek tutarlı aday: **1h'te "2 / B, son bacak üçlü"** (fiyat önceki bacağın 0,382–0,886'sını geri almış ve bu geri dönüş düzeltici):
  alt eşik × 1,5'te iki dönemde de iyi (%64,5 ve %72,2, z +1,5), × 3'te ise fark yok (%53,7). Anlamlı değil, eşiğe bağlı.
- Algoritmaya filtre olarak eklemek işlem sayısını yarıya indiriyor ve R'yi düşürüyor; kabul ölçütünden geçmiyor.
- Sonuç değişmedi: Elliott motorda istatistiksel onay değil. Not: "2 / B, düzeltici geri dönüş" ileride yeni veriyle yeniden ölçülecek
  aday olarak duruyor.

## 13. Eksikler tamamlandıktan sonra (5 Ara gece, `scenario_test2.py`, `step25_elliott_weight.py`)

Bölüm 8'deki zayıf yerlerden dördü kapatıldı: iç yapı (alt derecenin swing'leriyle beşli / üçlü), dereceler arası tutarlılık (4h ↔ 1d),
ana yol = en yeni senaryo, log ölçek (yapı > %25). Gecikme bilerek değişmedi (geleceği kullanmamanın bedeli). Ayrıntı ve tablolar:
`ADIMLAR.md` "Elliott eksikleri tamamlandı + Adım 25", `reports/senaryo-takibi-2.md`, `reports/adim25-elliott-agirlik.md`.

- Bölgeye dokunuşta dönüş yine kontrol düzeyinde (3 yıl %42 / %41). İç yapı bozuk senaryoları ayırıyor (%34 / ok %45), en iyi alt grup
  "abc, iç yapı ok" (%50 / kontrol %32, z +1,6; keşif ve son yılda aynı yön) ama anlamlı değil.
- Algoritma işlemlerinde: **4h ana yoluna (en yeni senaryo) ters işlemler %69 kazanıyor** (keşif %69,7, son yıl %66,7; geri kalanlar
  %53,5, z +2,5). Eski uyum puanlı ana yolla görülmüyordu; "en yeni senaryo" düzeltmesinin bulduğu tek tutarlı ayrım. Ama bu işlemler
  zamanda kümeleniyor: büyütmek aynı düşüşte kasayı azaltıyor; yalnız bunlarla işlem yapmak R'yi yarıya indiriyor.
- 1h "2 / B, son bacak üçlü": %75,6 (keşif %69,7, son yıl %91,7); × 1,5 risk aynı düşüşte kasayı %8 artırıyor ama rastgele büyütme
  8'de 3 kez aynısını yapıyor.
- Sonuç: tamamlanmış Elliott da motora istatistiksel onay olarak girmiyor; iki aday (4h ana yoluna ters, 1h 2 / B) yeni veriyle izlenecek.

## 14. Son bakış ve ilk gerçek bulgu (6 Ara, Adım 26)

- Alternatif yol, puan kalibrasyonu, sağlam sayım (eşikler arası), bölge + 15m uyumsuzluk tetiği, bölgeyi risk olarak kullanmak: hepsi
  kontrol düzeyinde. Mekanik Elliott **bölge tahmini** olarak hâlâ şans.
- **Bağlam olarak işe yarıyor:** algoritmanın işlemi, 4h'in ana yoluna (iç yapısı bozuk olmayan en yeni senaryo, alt derece 1h × 1,5)
  ters olduğunda %80 kazanıyor, geri kalanlar %52. Her yılda (%83 / %74 / %85), her kurulumda ve iki yönde; saf "son salınıma ters"
  vekili bunu açıklamıyor; zaman denetimi 30 / 30. Yorum: 4h'te Elliott'ın beklediği hareketin içindeki kısa vadeli aşırılığı
  (tepe/dip) karşılayan işlemler daha sık dönüyor; bizim kurulumların küçük hedefleri bu dönüşe yetiyor.
- Para: bu işlemlere × 1,5 risk aynı düşüşte 3 yılda 7.711 → 9.640 $, son yıl 2.164 → 2.361 $, şans 0 / 8. Ayrıntı ADIMLAR.md Adım 26.
