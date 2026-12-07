# Another source: M1, M2, M3 kuralları, dizin ve backtest özeti

Kaynak: Aykut'un üyesi olduğu kaynak grup grubu, 5 konu (BTC analiz konusu, işlem/plan konusu, altcoin konusu, hisse vadeli konusu, rehber konusu).
Okuma: web arayüzü, Aykut'un oturumu, yalnız okuma (30 Kas 2026). Mesaj metinleri ve grafikler repoya kopyalanmaz; her aday kendi ifademizle,
kaynak konu ve tarihle yazılır. Grafikler bizim Binance verimizle yeniden çizilir. PDF'ler ve şifreli dış siteler açılmadı.
Ham mesajlar (yerel, git dışı): `data/another_source/src-<konu>.json`; tema sayımı ve kural kalıplı mesajlar: `signals/rules/source_mine.py`.

**Düzen (Aykut, 30 Kas): her kaynak ayrı dosyada** (o kaynağın bakış açısıyla ayrı backtest, başarılıysa ayrı bot); **ortak kurallar ayrı**
(başarılıysa bizim motora).

| dosya | kaynak | kaynak adı | aday |
|---|---|---|---|
| [another_source/M1.md](another_source/M1.md) | **M1** | M1 ("Kaynak") | 41 |
| [another_source/M3.md](another_source/M3.md) | **M3** | M3 ("Almancı Kaynak") | 10 |
| [another_source/M2.md](another_source/M2.md) | **M2** | M2 (@kaynak grupM2) | 9 (3 yıllık çıkarım sürüyor) |
| [another_source/M4.md](another_source/M4.md) | **M4** | ikinci grup (3 konu) + YouTube kanalı | ~157 (M4-01…143, M4-R1…R19, konuk M4-K1/K2); okuma bitti (48 yayının hepsi baştan okundu) |
| [another_source/M5.md](another_source/M5.md) | **M5** | M4'ün videolarındaki ikinci hoca | 99 |
| [another_source/M6.md](another_source/M6.md) | **M6** | üçüncü kanal (yalnız BTC, teknik total, ABD borsası, altın; kanalın tamamı Ara 2022 – Ara 2026) | 49; test: başarılı 0, umut 3 (M6-04, M6-26, M6-42) |
| [another_source/ORTAK.md](another_source/ORTAK.md) | ortak | — | 8 aile |
| [another_source/SOZLUK.md](another_source/SOZLUK.md) | sözlük (M1, Rehber) | — | 14 terim + ilkeler |

Eşleşme: grupta 25.11.2026'da üç kaynak adıyla geçen mesaj (M1, M2, M3) ve konu sahipliğiyle doğrulandı.

## Toplanan veri (3 yıl hedefi; konular sohbet bölümüne gelince durur)

| konu | mesaj | dönem | not |
|---|---|---|---|
| BTC analiz konusu | 5.466 | 15.01.2024 – 30.11.2026 | konunun tamamı |
| işlem/plan konusu | 8.586 (kullanılan 7.774: 17.02.2024 sonrası) | 15.02.2024 – 30.11.2026 | 17.02.2024 öncesi üyelerin genel sohbeti (günde 60+ farklı yazar). M2 3.846, M1 1.862, silinmiş hesap 1.762, M3 270 |
| altcoin konusu | 2.900 | 15.01.2024 – 30.11.2026 | konunun tamamı; M3 1.023, M2 935, M1 828 |
| hisse vadeli konusu | 667 | 13.02.2026 – 30.11.2026 | konunun tamamı (Şubat 2026'da açılmış); M1 574, M3 87 |
| rehber konusu | 123 | 12.12.2023 – 11.09.2026 | konunun tamamı (grubun açılışı, sözlük mesajı dahil) |

Toplam ~16.900 mesaj (kullanılan). Kaynak başına: M1 ~8.160, M2 ~4.870, M3 ~1.870.

## Test sırası (adım adım; ölçüt: son 3 yıl VE son 1 yıl, hem R hem kazanma oranı)

Ortak (bizim motor için): O-1 ilk test, O-2 hafta sonu / gün seçimi, O-3 kapanış onaylı stop, O-7 ABD endeksleri bağlamı.
Kaynaka özgü (ayrı bot adayı): M1 → Pazartesi aralığı sapması (M1-32), OI uyumsuzluğu (M1-35), PDEQ / günlük açılış (M1-03, M1-36), 200 günlük / haftalık
ortalama ilk test (M1-27, M1-28); M3 → bullish devam fraktalı (M3-01), aşırı satımda short vetosu (M3-04); M2 → (3 yıllık çıkarımdan sonra).

## Üç kaynağın backtest özeti (30 Kas 2026; başarı oranı ve R ayrı)

Başarı = kurulumun kendi hedefi (TP1 ya da +%1) stopa / −%1'e değmeden; "zararsız" = net R > −0,25 (stop girişe çekilip kapananlar dahil).

| kaynak · kural | işlem / olay (3 yıl) | başarı / net kazanan | zararsız | R (toplam, R/işlem) | son 1 yıl | durum |
|---|---|---|---|---|---|---|
| M1 Pazartesi aralığı, stop ≥ %1,5 (ilk hesap) | 119 | TP1 %37 · net %29 | %82 | −0,5R (0,00) | +2,0R | yeniden kontrol edildi ↓ |
| **M1 Pazartesi, aralık ≥ %3 (yeniden kontrol)** | 74 | net %35 | **%85** | **+9,5R (+0,13)** | 19 · %95 · +3,3R | **destekliyor** |
| M1 seans likiditesi (Asya H/L Londra–NY'de) | 1.096 gün | %59–62 (kontrol %43–49) | – | (işlem değil) | | **destekliyor** |
| M1 S&P risk-off sonrası BTC destek tepkisi | 533 | %45,0 (diğer %49,1) | – | – | | M1 yönünde |
| M1 OI eşlik etmeyen yükselişte short | 1.338 | %50,1 (OI artan %47,6) | – | – | %54,3 | M1 yönünde, küçük |
| M1 ilk test / gün seçimi / günlük açılış | 8.772 | %46–50 | – | – | | desteklemiyor (mekanik) |
| M2 golden + 0,786, 4h, bacak ≥ %8,7 | 83 | **net %76** | **%88** | **+5,9R (+0,07)** | 20 · %75 · −0,8R | **destekliyor** (yeniden kontrolden sonra) |
| M2 aynı, 1h, bacak ≥ %8,7 | 37 | net %76 | %84 | +1,7R (+0,05) | 10 · %80 · −0,9R | destekliyor, az örnek |
| M2 VWAP'ı 30 dk kapanışla geri alma (long) | 850 | %52,7 (kontrol %49,8) | – | – | %53,2 | M2 yönünde, küçük |
| M2 negatif funding → yükseliş | 461 | 72 sa yükselen %56 (genel %52) | – | – | | M2 yönünde |
| M2 çok yüksek funding → short | 65 | 72 sa yükselen %58 | – | – | | desteklemiyor |
| M3 hacim bandına girdi → karşı kenar (ilk hesap) | 962 | %28,6 | – | – | %27,6 | yeniden kontrol edildi ↓ |
| **M3 hacim bandına girdi → POC (yeniden kontrol)** | 1.010 | %56,7 | – | – | %57,1 | M3 yönünde (taban oranı ölçülecek) |
| M3 aşırı satımda short yok | 209 | short %58,9 (tersi) | – | – | %58,7 | desteklemiyor |

Ortak desen: kademeli kâr + stop girişe çekilince **zararsız kapanma %70–89** (M1–M3'ün "%70–80+ kazanma" sözüyle uyumlu); net R'yi
asıl belirleyen ölçek (bacak / aralık büyüklüğü) ve kalan pozisyonun taşınması.

## Gözden geçirme ve ikinci tur (30 Kas 2026 gecesi)

**Kural–backtest kontrolünde bulunan hata (düzeltildi):** seviye testinde (`m1_levels.py`) günlük / haftalık açılış gibi seviyeler gün
başında fiyatın tam üstünde olduğu için ilk 15m mumu "1. temas" sayılıyordu. Artık bir seviye fiyat ondan en az %0,3 uzaklaşmadan
test sayılmıyor. Yeniden çalıştırıldı: genel "ilk temas" yine üstün değil; **haftalık açılış (WO) 1. temas %53,7 (son yıl %54,1) vs 2.+
temas %47,7** ve PDEQ 1. temas %53,4 vs %50,7 → M1 / O-1 yönünde (WO 95 olay); günlük açılışta 1. temas daha kötü (%46,7).
Diğer testler tanımla tek tek karşılaştırıldı, tutarlı.

**İkinci tur** (`signals/sources/m_extra.py` → `reports/m-ek.md`):

| kural | sonuç (3 yıl) | son 1 yıl | yorum |
|---|---|---|---|
| M3-11 hacim bandı → POC, kontrol | kontrol %53,8 vs dışarıdan giren %56,7 | | M3 yönünde, küçük (+3) |
| M2-13 / M3-14 / M1-30 SFP sonrası giriş (önceki gün / hafta tepe–dip) | çoğu %35–50; önceki gün tepe SFP'si %0,3–1 iğne short **%53,8** (106) | %56,7 (30) | yalnız orta derinlikte tepe SFP'si hafif artı |
| M2-16 hafta sonu seans profili (önceki gün VAH/VAL/POC tepkisi) | hafta sonu %49,9 (749) vs hafta içi %47,3 (3.007) | | M2 yönünde, küçük |
| M3-01 devam fraktalı (4h) | bullish 12 olay %17, bearish 20 olay %0 | | **tanım zayıf**: stop 4h iğnesinin hemen altı, hedef çok uzak (ödül/risk 7–14); M3'ün deseni (sahte dip → range tepesi → dip süpürme → yeni destek) daha çok adımlı → **yeniden kurulacak**, sonuç kural hakkında hüküm değil |

## Son tur: kalan kurallar (1 Ara 2026; `signals/sources/m_extra2.py` → `reports/m-ek2.md`)

| kural | sonuç (3 yıl) | yorum |
|---|---|---|
| M1-20 hafta sonuna girerken VWAP'ta kâr | Cuma kapanış VWAP'ına hafta sonu dönüş **%69,9** (156 hafta); hafta sonu hareketi ortanca %1,31 | VWAP hedefi çoğu hafta ulaşılabilir → **M1'i destekliyor** |
| M1-07b ikinci tepki zayıfsa destek kırılır | 3. temasta tutunma: zayıf %71,3 vs güçlü %72,8; 3. temas başarısı zayıf %50,4 vs güçlü %38,9 | **desteklemiyor** (zayıf ikinci tepkiden sonra kırılma artmıyor) |
| M1-09 iki kademeli destek (4h yükselen yapı) | 1. kademe (son yükselen dip) 13 olay **%69,2**; 2. kademe 4 olay %50 | M1 yönünde, **çok az örnek** |
| M2-16 hafta sonu seans VWAP scalp'leri | VWAP reddi hafta sonu **%52,7** (905) vs hafta içi %49,4 (2.419) | **M2'yi destekliyor**, küçük (+3) |
| M3-01 devam fraktalı, 2. tanım (1h, 4h yükselen yapıda yapıyı bozmayan dibin SFP'si → range tepesi) | 40 olay, hedefe %17,5, ödül/risk 3,4, −12,2R | iki tanımda da tutmadı; M3'ün deseni grafikte takdirle seçiliyor, mekanik tanım yakalayamıyor |
| M3-13 kutu konfirmeleri (M2 golden kurulumlarında girişte çakışan seviye sayısı) | 0: net %69 · zararsız %81 · −1,1R (32) · 1: %79 · %89 · +3,0R (28) · **2+: %83 · %96 · +3,9R (23)** | **destekliyor**: konfirme arttıkça başarı ve R düzenli artıyor (az örnek) |

**Durum:** M1, M2, M3'ün backtest edilebilir bütün kuralları ölçüldü. Ölçülemeyenler: risk / hedge / kasa dağılımı kuralları (işlem değil,
pozisyon büyüklüğü), USDT dominans, VIX, likidasyon haritası (veri yok).
Rapor: signals/reports/another-source-rapor.md

Bizim algoritmaya katkı (onay / ayrı kurulum): reports/kaynak-birlesim.md, ADIMLAR.md 'Aday (Adım 17)'.

## M4 ve M5 backtestleri (2 Ara 2026; `signals/sources/m4_rules.py` → `reports/m4.md`, `m5_rules.py` → `reports/m5.md`)

Binance BTCUSDT perp, 3 yıl ve son 1 yıl; her kural kendi kontrolüyle (rastgele yürüyüş beklentisi, rastgele seviye ya da açılış fiyatı).
Ayrıntı M4.md ve M5.md sonunda.

| aile | sonuç | yorum |
|---|---|---|
| M4 scalp fib oyunu (relong, relong + SFP, onay girişi, golden; iki R sistemi, iki kâr planı) | TP1'e stoptan önce ulaşma = rastgele beklenti (relong %43–47'ye %47); R 3 yılda −0,01 … −0,17 | son yıl short artı, long eksi: piyasanın yönü |
| M4 TP seviyeleri S/R (M4-26 / M4-97), EQ → golden (M4-54) | tepki %59–62, rastgele seviyede de %59–62; golden'a ulaşma %90–94, beklenen %91–93 | şans kadar |
| nPOC (M5-96, M4-72, M5-76), front run (M4-139) | ilk temasta %61, kontrol %60; yaş fark etmiyor; haftalık front run %28'e %23 | şans sınırında |
| fitil doldurma (M4-63), test sayısı (M4-84 / 109, M5-08), kırılım onayı (M4-121 / M4-66 / M5-91) | fitil %89–91'e kontrol %86–88; her test biraz zayıf (3. direnç testi %50); kırılım girişleri %33–37, beklenen %33 | şans kadar |
| M5 takvim: seanslar, hafta sonu, Pazar | Asya baskısı yok; **hafta sonu Pzt–Çar'da %59 tersine (kontrol %53)**; M5-29 tersi (%40); M5-69 Pazara özgü değil | hafta sonu umut veren |
| M5 mum / VWAP: M5-86, M5-66, M5-84, M5-48, M5-57, M5-52, M5-64 | **M5-86 onaylı SFP 9 örnekte 8 yükseliş (+4,4 %)**; VWAP %75'e SMA %69; diğerleri kontrolden ayrılmıyor ya da tersi | M5-86 daha çok örnekle bakılmalı |

**Durum:** M4 ve M5'in mekanik olarak ölçülebilen kuralları ölçüldü. Ölçülemeyenler: kesişim yargısı (M4-28 / M4-62, birlikte test edilmeli),
ücretli göstergeler, korku endeksi (indirme izni), ETH/BTC, USDT.D, makro takvim, CME boşlukları, büyük pozisyon tuzakları (işlem verisiyle
yapılabilir).

### M4 + M5 bütün kurallar (2 Ara 2026; `signals/sources/m45_all.py` → `reports/m45-katalog.md`)

274 satırın hepsi teste ya da gerekçeye bağlandı. **BAŞARILI 0 · UMUT 11 · İSABET VAR, R EKSİ 1 · ŞANS 153 · TERS 32 · AZ ÖRNEK 6 · ölçülmedi 71**
(ölçülmeyenler: risk / disiplin ilkeleri, veri olmayanlar, çizim yargısı). Umut verenler: M4-65 / M4-131, M4-66, M4-89 / M4-125 / M5-61,
M5-38, M5-48, M5-76, M5-81, M5-86; ayrıntı M4.md sonunda.
