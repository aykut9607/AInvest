# Kural denetimi (5 Aralık 2026'dan itibaren)

Aykut'un isteği: M1–M6 dahil bütün kurallar için **kural doğru anlaşılmış mı, grafik doğru mu, test doğru yapılmış mı**; sonra
diğer kurallar, sonra Elliott; en son algoritmayı nasıl artırırız. Her bulgu: ne kontrol edildi, ne bulundu, düzeltildi mi, sonuç
değişti mi. Aranan hata türleri (Elliott'ta bulunanlar): **zaman sızıntısı** (bir bilginin bilinmeden kullanılması), **yanlı kontrol**
(kontrolün gerçek olaydan sistematik farklı olması), **aynı mumda sıra** (stop / kâr / dolum hangisi önce), **kural yanlış anlama**.

## Algoritmanın içindeki kurallar (öncelik)

| kural | kontrol | sonuç |
|---|---|---|
| v1, H (`step11_third.trades`) | giriş sinyal mumunun kapanışında, stop tepe + pay, yönetim sonraki mumlardan | ✅ temiz |
| H / HL funding şartı | funding kayıt zamanı = kesinleşme anı; sinyalde kapanışa kadar kesinleşen son değer | ✅ temiz |
| HL OI onayı (`combine.tags`) | kapanışa kadar bilinen OI, 4 saat öncesiyle | ✅ temiz |
| M1 Pazartesi (`m1_monday.trades`) | aralık Salı 00:00'da biliniyor; giriş kapanışta; aynı mumda stop önce; TP1 o anki VWAP; ham mesajlarla tanım aynı (Salı plan, 1,114–1,214 ilk sapma, EQ, TP1 normal VWAP, anchored VWAP, Salı–Perşembe) | ✅ temiz |
| **M2 golden (`m2_rules.fib_setups`)** | **zaman sızıntısı:** bacağın kullanım penceresinin ilk 15m mumu, bacağı teyit eden mumun kapanışında bitiyor; o mumun fiyatı bacak bilinmeden oluşmuş, ama ilk kademe orada dolmuş sayılıyordu (83 işlemin 7'si). Ayrıca dolum mumunda kâr alınabiliyordu (sıra belirsiz, iyimser) | ❌ → **düzeltildi** (`strict=True`, varsayılan): 3 yıl %75,9 +5,9R → **%71,1 +2,5R**; son yıl %75,0 −0,8R → **%70,0 −2,0R** |
| Adım 18 uyumsuzluk 2x | uyumsuzluk dolum / iğne anında, 15m kapanışla | ✅ temiz |

`leg_arrays` (bacak penceresi) başka yerlerde de kullanılıyor (v1 vetosu, HL, tablo): orada karar mum **kapanışında** veriliyor ve
bacak aynı kapanışta biliniyor, o kullanımlar meşru. Sorun yalnız mumun içindeki fiyatla dolum yapan M2 golden'daydı.

## M1

| kural | kontrol | sonuç |
|---|---|---|
| M1-32 Pazartesi aralığı | yukarıda | ✅ |
| M1 seviye testleri (`m1_levels`) | seviye dönem başında biliniyor, giriş kapanışta, ±%1 sonucu aynı mumda olumsuz önce | ✅ temiz |
| **M1-02 seans likiditesi** | **yanlı kontrol:** kontrol "önceki gün 16–24 aralığı" (ABD seansı, geniş) idi; Asya aralığı dar olduğu için dibi/tepesi fiyata yakın ve doğal olarak daha sık alınıyor. Aynı seansta **aynı uzaklıktaki seviyeyle** karşılaştırıldı | ❌ → **sonuç değişti:** Asya dibi %59,1 vs aynı uzaklık %58,3; tepesi %62,1 vs %61,9 (son yıl %59,0 / %58,7, %62,0 / %59,7). **"Destek buluyor" yanlıştı → şans** |

## M2

| kural | kontrol | sonuç |
|---|---|---|
| M2-10 golden + 0,786 | yukarıda (zaman sızıntısı düzeltildi) | ❌ → düzeltildi |
| M2-12 funding ters okunur | funding kesinleşme anı doğru; ancak 72 saatlik pencereler 8 saatte bir başlıyor, birbiriyle örtüşüyor → bağımsız değil, anlamlılık olduğundan güçlü görünür | ⚠ yön aynı kalır, güven aralığı daha geniş |
| M2-15 VWAP 30 dk geri alma | kontrol aynı sonuç kuralıyla her 7. 15m kapanış (adil); %52,7 vs %49,8, n 850 | ✅ küçük etki (z ≈ +1,7) |

## M3

| kural | kontrol | sonuç |
|---|---|---|
| M3-04 aşırı satımda short | günlük RSI dünkü kapanıştan (sızıntı yok); karşılaştırma bütün shortlarla | ✅ |
| **M3-11 hacim bandı → POC** | **ölçüm asimetrik:** hedef fitille, başarısızlık kapanışla, aynı mumda hedef önce; taban oranı ölçülmemişti. Rastgele anlarda **aynı yüzde uzaklıklar ve aynı kural** ile karşılaştırıldı | ❌ → **sonuç değişti:** 3 yıl %55,4 vs %55,3 (z 0,0), son yıl %55,2 vs %59,5. **"M3'ün yönünde" yanlıştı → şans** |

## M4, M5, M6 ("umut" çıkan satırlar)

Bu kaynakların katalog testleri (`m45_all.py`, `m6_rules.py`) bu oturumda yazıldı ve o sırada bulunan yanlı kontroller düzeltildi
(fitil kontrolü kapanıştan aynalı, nPOC kontrolü gün ortası, OI aynı büyüklükteki mumlarla, seviye testlerinde dokunuşla sayım,
M6-04 uzaklık eşleştirmeli). Bugün "umut" satırlarına yeniden bakıldı:

| kural | kontrol | sonuç |
|---|---|---|
| M4-89 / M4-125 / M5-61 kalabalık long en üst %10 | 1h seri, 24 saatlik örtüşme için z √24'e bölünüyor; ama şart günlerce sürdüğü için gerçek örtüşme daha büyük, eşik bütün örneklemin %90'ı (hafif ileri bilgi) | ⚠ umut olduğundan güçlü görünüyor; tek başına kullanılmamalı |
| M5-38, M6-04, M6-26 | uzaklık eşleştirmeli kontrol var | ✅ |
| M6-42 haftalık kapanış 8 haftalık dibin altında | 26 olay, betimsel | ✅ (az örnek) |
| M4-65 / M4-131 büyük dipler SFP mi | büyük dip sonradan tanımlı (betimsel, işlem kuralı değil) | ✅ betimsel |

Kuralın kaynağına göre doğru anlaşılması: M4–M6 bu oturumda okunurken kendi ifademizle yazıldı; videolar / mesajlar baştan izlenmedi.
M1'de ham mesajlarla karşılaştırma yapıldı (Pazartesi yöntemi birebir tutuyor).

## Algoritma: düzeltilmiş taban

| | son 3 yıl | son 1 yıl |
|---|---|---|
| önce (Adım 18) | 414 · %55,6 · +126,7R | 124 · %55,6 · +45,1R |
| **M2 golden düzeltildikten sonra** | **414 · %54,6 · +120,6R** | **124 · %54,8 · +42,0R** |
| — v1 | 138 · %54,3 · +51,4R | 47 · %53,2 · +23,9R |
| — H | 107 · %54,2 · +39,0R | 31 · %51,6 · +14,0R |
| — HL | 12 · %66,7 · +9,4R | 7 · %57,1 · +3,9R |
| — M1 Pazartesi | 74 · %35,1 · +17,7R | 19 · %47,4 · +3,5R |
| — M2 golden | 83 · %71,1 · +3,1R | 20 · %70,0 · −3,3R |

M2 golden'ın kazanma oranı yüksek (%71) ama R katkısı neredeyse sıfır; son yılda eksi.

## Diğer kurallar (kural kataloğu) ve Elliott

- Kural kataloğu (469 kural, PA / SMC / profesyonel / kitap / fib / harmonik / portal): 25 Kas "Onaylar" ölçümünde bulunan sızıntı
  (gösterge etiketi tepeden 5 mum sonra çıkıyordu) o gün düzeltilmişti; kural ağacının tetik tablosundaki etiketleri (`table.py`,
  `rules_bridge`) kapanışta bilinen veriyle. Kural kural yeniden kontrolü yapılmadı (bir sonraki adım; yalnız motora aday olanlar için).
- Elliott: bugün baştan sona yeniden yapıldı (`ELLIOTT-ANALIZ.md`): senaryo testinde zaman sızıntısı ve yanlı kontrol bulundu, düzeltildi.

## Kural kataloğu (469 kural): üç ölçüm altyapısı

Kural kural kod okumak yerine kuralların geçtiği ortak altyapılar denetlendi (bir altyapıdaki hata ondan geçen bütün kuralları etkiler);
sonra her altyapıda geleceği görmeye yol açan kalıplar tarandı.

| altyapı | ne için | kontrol | sonuç |
|---|---|---|---|
| `divergence/table.py` + `rules_bridge.py` + `levels.py` (tetik etiketleri) | bugünkü algoritmanın kuralları buradan seçildi (v1'in S/R flip SFP'si, H'nin şartları) | pivot sonraki 5. mumun kapanışında biliniyor; üst dilim etiketleri yalnız kapanmış mumlardan, oluşan mumun yalnız sinyal fiyatı | ✅ temiz |
| `scoring/confirm.py` `Frame.structure` (kural ağacının etiketleri) | 73 kural × 12 dilim; tablo ve "Onaylar" | SFP teyidi `conf`'tan sonra sayılmıyor; mum formasyonu yalnız kapanmış mum; Elliott / harmonik noktaları teyitli swing'ler + koşan uç (oluşan mum hariç); S/R flip kırılım kapanışından sonra; SMC bölgeleri ve range'ler kendi teyitlerinden sonra; nPOC ertesi dönem dokunulmadan geçince; funding açılıştan önceki kayıt | ✅ |
| **`confirm.Frame.inner` (Elliott "iç yapı tutuyor" etiketi)** | kural ağacında Elliott iç yapı | **zaman sızıntısı:** alt dilim swing'leri oluştukları zamana göre sayılıyordu, teyit zamanına göre değil (üst dilim etiketinde `rules_bridge` zaten atıyordu, kendi dilim etiketinde tutuluyordu) | ❌ → **düzeltildi** (yalnız sinyal anına kadar teyit edilen alt swing'ler). Bugünkü algoritmada bu etiket kullanılmıyor; eski "Onaylar" puanlamasında Elliott iç yapı satırları iyimserdi |
| `scoring/rule_events.py` (25 Kas kural backtesti, 153 kural) | gerçekleşme / saygı, karıştırılmış fiyat kontrolü | olaylar teyit anlarında (`confirmed_at`); sonuç ±ATR simetrik | ✅ temiz |
| `scoring/confirm.py` "Onaylar" başarı ölçüsü | aday tepe/dip 5 sol + 2 sağ mumla | başarı tepenin kendisinden ölçülüyor; aday 2 sağ mumla kesinleştiği için o iki mumun hareketi başarıya dahil → **mutlak oranlar şişkin** (BTC 4h %84 gibi); kurallar arası karşılaştırma aynı tabanla yapıldığı için göreli sonuç etkilenmez | ⚠ yalnız mutlak oranlar; bu altyapı artık motorda kullanılmıyor |

Grafikler: kural görselleri (`*-visuals.html`, galeri) kendi verimizle ve aynı tespit koduyla çiziliyor; tespit düzelince grafik de düzelir.
Tarayıcı eklentisi yerel dosya açamadığı için bu turda gözle yeniden bakılmadı.

## Özet: denetimde bulunan ve düzeltilen hatalar

| # | yer | hata türü | etkisi |
|---|---|---|---|
| 1 | M2 golden (`fib_setups`) | zaman sızıntısı + aynı mumda sıra | algoritma 3 yıl +126,7R → +120,6R |
| 2 | M1-02 seans likiditesi | yanlı kontrol | "destek buluyor" → şans |
| 3 | M3-11 hacim bandı → POC | taban oranı yok, asimetrik ölçü | "yönünde" → şans |
| 4 | Elliott iç yapı etiketi (`confirm.inner`) | zaman sızıntısı | algoritmayı etkilemiyor |
| 5 | Elliott senaryo testi (bugün, `ELLIOTT-ANALIZ.md`) | zaman sızıntısı + yanlı kontrol | "algoritma senaryolara ters" ve "z +8" yanlıştı |
