# 4.4: adım adım ilerleme kaydı

Amaç (Aykut, 30 Kas 2026): kazanma oranını ve sonucu **adım adım** ileri taşımak. Her adımda tek bir değişiklik ölçülür, gösterilir, Aykut onaylamadan bir sonrakine geçilmez.
Kurallar: seçim yalnız keşif döneminde (27.11.2023 – 27.11.2025, iki yılın ikisinde de doğru yönde); sonuçlar **son 1 yıl** ve **son 3 yıl** olarak verilir.
İşlemler motordaki gibi: kurulum başına tek işlem, gerçek çıkış, uzak plan; veri Binance BTCUSDT perp.
**Kabul ölçütü (Aykut, 30 Kas, Adım 2'den itibaren):** bir değişiklik ancak **hem toplam R'yi (kasa) hem kazanma oranını** artırıyorsa alınır; ikisi de keşifin iki yılında ayrı ayrı artmalı, son yılda da tutmalı.
**Ölçüt değişti (Aykut, 30 Kas, Adım 4'ten itibaren): "son 3 yılı ayrı, son yılı ayrı check et, 2-1 değil".** Bir değişiklik **son 3 yılda VE son 1 yılda** hem toplam R'yi hem kazanma oranını artırıyorsa alınır. Not: seçim artık bütün veriye bakılarak yapılıyor; sonuçlar daha iyimser, asıl hakem canlı ileri test.

## Başlangıç noktası (Adım 0, 30 Kas 2026)

- Motor: v1 (15m) + H (1h), iki yuva, uzak plan (`signals/live/v1.py`, `ACTIVE = ("v1", "H")`).
- Prova (`reports/v1-h-prova.md`): son 1 yıl 82 işlem, %46 kazanan, +28,2R, 1.000 → 1.205 $ (+%20,5); son 3 yıl 255 işlem, %51, +67,3R, 1.675 $.
- Canlı: 30.11 05:00 TSİ'de H short açıldı (giriş 59.903,4, C planıyla; motor o sırada eski kodu yüklemişti). Kaçırılan: H 28.11 (açık), v1 29.11 (stop, −1,09R).

## Adım 1: kaybedenlerin ortak koşulu (veto), 30 Kas 2026

- Kod: `signals/divergence/step1_veto.py` → `reports/adim1-veto.md`.
- Yöntem: her etiket için "varsa girme"; elenen sinyal yerine arkasındaki açılabilir (tek işlem kuralı yeniden işletilir). Aday = keşifin iki yılında da toplam R'yi artıran, en az 60 işlem bırakan.
- **v1:** en iyi veto "tetik dilimi|Hacim profili" (15m sinyali önceki gün/hafta/ay POC-VAH-VAL-VWAP ya da nPOC seviyesinde):
  - son 1 yıl 54 işlem %46 +20,7R → **50 işlem %48 +22,2R**;
  - son 3 yıl 154 işlem %49 +34,7R → 143 işlem %50 +41,7R.
- **H:** keşifteki en iyi veto ("4h Elliott 2. dalga sonu") son yılda kötüleştirdi (+11,5R → +9,2R) → **H'ye veto yok**.
- **Karar (Aykut, 30 Kas): v1'e hacim profili vetosu eklendi.**
- Uygulama:
  - `v1.volume_profile_hits` kural ağacının ortak seviyelerini (`scoring/confirm.shared_levels`) perp verisinden kuruyor; yalnız v1 sinyali olduğunda çalışıyor (~2 sn).
  - `v1.V1_VETO = True`; prova (`rehearse`) ve canlı döngü (`run_v1.look`) aynı fonksiyonu kullanıyor.
- Doğrulama: tablodaki veto etiketli v1 sinyalleri ile modülün elediği aynı (18/18); 727 test geçti; kuru geçiş çalışıyor.
- **Motorun provasıyla sonuç** (`reports/v1-h-prova.md`, 15m takip, 1.000 $):
  - v1 son 1 yıl: 52 işlem %44 +19,8R → **48 işlem %46 +21,2R**.
  - **v1 + H son 1 yıl: 82 işlem %46 +28,2R 1.205 $ → 78 işlem %47 +29,6R 1.221 $ (+%22,1)**; en büyük düşüş %7,3 (aynı).
  - v1 + H son 3 yıl: 255 işlem +67,3R 1.675 $ → 245 işlem +70,9R 1.719 $ (+%71,9).
- Motor henüz başlatılmadı (Aykut: "her şey tamamlandıktan sonra").

## Adım 2: hem R hem kazanma oranı (süzgeç ya da koşullu kâr planı), 30 Kas 2026

- Kod: `signals/divergence/step2.py` → `reports/adim2.md`. Başlangıç: v1 (vetolu) ve H, uzak plan.
- Değişiklik türleri: bir koşul ŞART / VETO; ya da koşul varken başka kâr planı (yakın, B, koşucu…), yokken uzak plan.
- Ölçüte uyan: v1'de 12, H'de 14 aday.
- **Keşifte en iyiler son yılda tutmadı:**
  - v1, "funding ≤ %0,01 şart": son yıl %48 +22,2R → %45 +19,8R.
  - H, "4h Elliott 2. dalga sonu veto": %52 +11,5R → %48 +9,2R.
- **Üç dönemde de (iki keşif yılı + son yıl) hem R hem kazanmayı artıranlar** (keşifte en iyi değiller; son yıla bakarak seçilmiş olur):
  - v1: 4h trendi yukarıyken yakın plan. Son yıl %48 +22,2R → %51 +23,9R; 3 yıl %50 +41,7R → %53 +46,5R.
  - H: Avrupa seansında (08–13 UTC) B planı. Son yıl %52 +11,5R → %61 +15,6R; 3 yıl %54 +35,9R → %57 +40,7R.
  - H: oynaklık normalken koşucu plan. Son yıl %53 +14,8R.
- **Karar (Aykut: "doğru olanı yap") → seçenek 1: Adım 2'de değişiklik YOK.**
  - Gerekçe: adaylar son yıla bakarak seçilirse son yıl bağımsız kontrol olmaktan çıkar; sonraki adımlarda "son yılda tuttu" anlamını yitirir.
  - İki aday not olarak duruyor: v1 "4h trendi yukarıyken yakın plan", H "Avrupa seansında B planı". Canlı ileri test biriktikçe yeniden bakılabilir.

## Adım 3: daha iyi giriş (limit emir), 30 Kas 2026

- Kod: `signals/divergence/step3_entry.py` → `reports/adim3-giris.md`.
- Yöntem: short için kapanış yerine limit satış = kapanış + %25 / %50 × (stop − kapanış); 1 / 3 / 5 mum içinde dolmazsa işlem yok. Dolum mumunda yalnız stop sayılır (temkinli).
- **Sonuç: bütün türevler kötü**, hiçbiri ölçütü geçmedi.
  - v1, %25 / 3 mum: 3 yıl +41,7R → −0,6R.
  - H, %25 / 5 mum: 3 yıl +35,9R → +16,9R.
- Neden: fiyatın emre geri çıktığı işlemler çoğu zaman tepenin bitmediği, devam ettiği işlemler (ters seçim). İyi işlemlerde fiyat geri gelmiyor, emir dolmuyor.
- **Karar: değişiklik yok; giriş kapanışta kalır.**

## Adım 4: stopun yeri (SFP payı), 30 Kas 2026 (yeni ölçüt: son 3 yıl VE son 1 yıl)

- Kod: `signals/divergence/step4_stop.py` → `reports/adim4-stop.md`. Pay 0,5 / 0,75 / 1,25 / 1,5 / 2 katı.
- **v1:** 1,25 kat (tepe + %0,911) iki ölçütü de iki dönemde geçti:
  - son 3 yıl 143 işlem %50 +41,7R → **138 işlem %54 +51,4R**;
  - son 1 yıl 50 işlem %48 +22,2R → **47 işlem %53 +23,9R**.
  - Not: tek tepe noktası (1 kat ve 1,5 kat daha düşük); canlıda biraz geri çekilebilir.
- **H:** hiçbir pay iki ölçütü birden geçmedi → değişiklik yok.
- Yeni ölçüte göre Adım 2'nin iki adayı da geçiyor (v1: 4h yukarıyken yakın plan; H: Avrupa'da B planı); sonraki adımda değerlendirilecek.
- **Karar (Aykut, 30 Kas): kabul.** Algoritmanın tanımında v1 stop payı %0,729 → **%0,911**; H aynı.
- Yalnız araştırmada kayıtlı. Motor koduna (`signals/live/v1.py`) dokunulmadı; Aykut: algoritma tamamlanınca bütün kabul edilen adımlar tek seferde bağlanacak.

## Algoritmanın güncel tanımı (kabul edilen adımlar)

- v1 (15m short): RSI + CVD uyumsuzluğu + S/R flip SFP fitil; hacim profili vetosu (Adım 1); stop = tepe + %0,911 (Adım 4), en çok %5; uzak plan; giriş kapanışta.
- H (1h short): 1h + 30m + 15m RSI ve 15m CVD uyumsuzluğu, **+ 30m CVD uyumsuzluğu (Adım 9)**, tepe anında; 4h aktif bacak yok; 0 ≤ funding ≤ %0,01; stop tepe + %1,747; uzak plan; giriş kapanışta.
- Yuva (Adım 14): stopu girişte ya da kârda olan işlem yuvayı tutmaz; aynı kurulumun yeni sinyali yanında açılır.
- HL (1h long, Adım 13 b, Aykut 30 Kas kabul): 1h yeni dip; dip anında 1h RSI, 30m RSI + CVD, 15m RSI + CVD pozitif uyumsuzluğu; 4h aktif bacak yok; funding ≤ 0; stop dip − %1,547, en çok %5; uzak plan; giriş kapanışta; kendi yuvası. **Adım 17: yalnız OI onaylı** (son 4 saatte fiyat düşerken OI de düşmüş).
- **M2 golden + 0,786 (Adım 17, kendi yuvası):** 4h yapı, bacak ≥ %8,7; yarı 0,64'ten, yarı 0,786'dan; stop ortalama ± %2,5; TP1 günlük VWAP %25, kalan 0,382; TP1 sonrası stop ortalamaya (`signals/sources/m2_rules.py`).
- **M1 Pazartesi aralığı (Adım 17, kendi yuvası):** aralık ≥ %3; 1,114–1,214 sapması + 30 dk içinde geri kapanış; Salı–Perşembe; stop iğne altı, en az %1,5; TP1 VWAP %50, karşı uç %25, karşı uç uzantısı %25; aralığa dönünce stop girişe (`signals/sources/m1_monday.py`).
- **Büyüklük (Adım 18):** M2 golden ve M1 Pazartesi girişinde 15m RSI / CVD uyumsuzluğu varsa 2R (kasada en çok %3 sınırı içinde), yoksa 1R.

## Adım 5: Adım 2'nin araması, güncel tabanda ve yeni ölçütle, 30 Kas 2026

- Kod: `signals/divergence/step5.py` → `reports/adim5.md`. Taban: v1 (veto + stop %0,911), H; uzak plan.
- Denenen: her etiket için ŞART / VETO / koşullu kâr planı (v1 1.090, H 1.740 değişiklik). Ölçüt: son 3 yıl VE son 1 yıl, hem R hem kazanma oranı.
- **Şans kontrolü eklendi:** her gerçek etiketin rastgele bir ikizi var (aynı sayıda rastgele sinyal); aynı değişiklikler onlara da uygulandı.

| | gerçek: ölçütü geçen | rastgele: ölçütü geçen | gerçek: 3 yılın her birinde | rastgele: her birinde |
|---|---|---|---|---|
| v1 | 23 (%2,1) | 37 (%3,4) | 0 | 3 |
| H | 188 (%10,8) | 162 (%9,3) | 8 | 2 |

- **v1:** gerçek etiketler rastgeleden iyi değil. Rastgele 30 sinyali veto etmek bile 3 yılda +65R, son yılda +26,3R veriyor (gerçek en iyisi +59,9R / +26,0R). Yani v1'de bulunanlar şans.
- **H:** her yıl tutan 8 (aynı işlemleri eleyen 4 "S/R flip SFP 2 mum" türevi dahil, ~5 farklı değişiklik), rastgelede 2. Biraz fazla ama zayıf.
  - En tutarlısı yine **Avrupa seansında (08–13 UTC) B planı**: üç yılın her birinde hem R hem kazanma artıyor (3 yıl %54 +35,9R → %57 +40,7R; son yıl %52 +11,5R → %61 +15,6R). Adım 2'de de üç dönemde tutmuştu.
- **Ders:** binlerce etiket denenince ölçütü geçen değişiklikler şansla aynı sayıda çıkıyor. Etiket aramasıyla ilerleme bitti; sonraki adımlar az sayıda, gerekçeli değişiklik olmalı (Adım 4 gibi: 5 seçenek).
- Önerim: v1'de değişiklik yok. H için Avrupa B planı tek zayıf aday.
- **Karar (Aykut, 30 Kas): değişiklik yok.** v1 ve H olduğu gibi kalır.

## Adım 6: stop ne zaman girişe çekilsin (başabaş), 30 Kas 2026

- Kod: `signals/divergence/step6_breakeven.py` → `reports/adim6-basabas.md`. Bugün: ilk kârda (1,5R). Denenen: fiyat 1 / 1,25 / 2 / 2,5 / 3R gidince (sonraki kâr alımlarından sonra stop yine bir önceki kâra). Simülatör bugünkü durumda eskisiyle birebir aynı (`step6_breakeven check`, 2.000 rastgele yol).
- **Sonuç: hiçbir seçenek ölçütü geçmedi; bugünkü (1,5R, ilk kârda) iki kurulumda da en iyi ya da ona yakın.**
  - Erken (1R, 1,25R): başabaşta kapanan işlem artıyor, kazanma oranı düşüyor (v1 3 yıl %54 → %41 / %50).
  - Geç (2R ve üstü): ilk kârdan sonra geri dönen işlemler −1R'lik kalanla zararda kapanıyor (v1 3 yıl %54 → %37–46).
  - H'de 1R son yılda R'yi artırıyor (+11,5R → +14,5R) ama kazanma oranı düşüyor (%52 → %47), 3 yılda da R düşüyor.
- Karar: **değişiklik yok** (ölçütü geçen yok); Aykut'a gösterildi.

## Adım 7: ilk kârdan sonra stop biraz kârın içine, 30 Kas 2026

- Kod: `signals/divergence/step7_lock.py` → `reports/adim7-kilit.md`. Bugün: ilk kârdan (1,5R) sonra stop girişte. Denenen: +0,1 / +0,25 / +0,5R. Simülatör kilit 0'da eskisiyle aynı (`step7_lock check`).
- **Sonuç: hiçbiri ölçütü geçmedi.**
  - v1: kazanma oranı hiç değişmedi (%54 / %53); 3 yılda R düştü (+51,4R → +48,1 / +49,7 / +44,0R).
  - H: kazanma oranı da R de düştü (+0,5R'de 3 yıl %54 +35,9R → %51 +32,9R).
- Neden (öngörüm yanlıştı): ilk kârda işlemin %30'u 1,5R'den kapanmış, yani +0,45R cebe girmiş oluyor. Sonra girişe dönen işlem zaten kazanan sayılıyordu; kilit zararı kazanca çevirmiyor, yalnız büyük hedeflere gidecek işlemleri erken kesiyor.
- Karar: **değişiklik yok.**

## Adım 8: dar stoplu işlemlere girmemek, 30 Kas 2026 (ölçülmeden düştü)

- Önce bugünkü stop mesafelerinin dağılımına bakıldı (`v1` stop payı %0,911, `H` %1,747; stop = tepe + pay, yani mesafe hiçbir zaman payın altına inmiyor):
  - v1 (174 sinyal): en dar %0,94, medyan %1,22, en geniş %2,65 → komisyon en çok 0,12R, medyanda 0,09R.
  - H (456 sinyal): en dar %1,77, medyan %2,15 → komisyon en çok 0,06R.
- Önerilen eşikler (%0,4 / %0,6 / %0,8) hiçbir işlemi elemiyor; "komisyon dar stopta 0,2–0,3R yiyor" öngörüsü bu iki kurulum için yanlıştı (o rakam eski, payı küçük LTF ölçümlerindendi).
- Eşiği dağılıma göre yükseltmek (ör. v1 ≥ %1,1) artık komisyon gerekçesine dayanmıyor; gerekçesiz süzgeç olur (Adım 5'teki şans sorunu).
- Karar: **değişiklik yok**; Aykut'a bildirildi, yeni Adım 8 önerildi.

## Adım 8 (yeni): ilk kâr hedefi daha yakın, 30 Kas 2026

- Kod: `signals/divergence/step8_tp1.py` → `reports/adim8-ilk-hedef.md`. Bugün ilk hedef 1,5R (%30); denenen 1R ve 1,25R, planın kalanı (3 / 5 / 8R) ve "ilk hedefte stop girişe" aynı.
- **Sonuç: kazanma oranı beklendiği gibi arttı, toplam R düştü; hiçbiri ölçütü geçmedi.**
  - v1, 1R: 3 yıl %54 +51,4R → %59 +24,7R; son yıl %53 +23,9R → %60 +19,9R.
  - v1, 1,25R: 3 yıl %56 +44,0R; son yıl %55 +22,9R.
  - H, 1R: 3 yıl %54 +35,9R → %62 +27,9R; son yıl %52 +11,5R → **%71 +14,2R** (son yılda ikisi de arttı, 3 yılda R düştü).
  - H, 1,25R: 3 yıl %58 +31,2R; son yıl %56 +11,6R.
- Neden: ilk hedef yaklaşınca stop da erken girişe çekiliyor; büyük hedeflere gidecek işlemlerin bir kısmı girişte kapanıyor.
- Karar: **değişiklik yok.**
- **Adım 6–8'in ortak dersi:** çıkış tarafında (başabaş, kilit, ilk hedef) kazanma oranı ile toplam R birbirine karşı çalışıyor; ikisini birlikte artıran çıkış ayarı bulunamadı. İkisini birlikte artırmanın yolu daha iyi giriş seçimi (hangi sinyale girildiği).

## Adım 9: uyumsuzluk onayı sıkılaştırılırsa, 30 Kas 2026

- Kod: `signals/divergence/step9_confirm.py` → `reports/adim9-onay.md`. Ek uyumsuzluk, sinyal mumunun tepesinin olduğu anda (o 5m barını içeren alt dilim mumunda; o mum sinyalin kapanışına kadar kapanmış olmalı), kural 1 ya da 2.
- **v1:**
  - + 5m RSI: 3 yıl %54 +51,4R → %58 +43,4R (77 işlem); son yıl %53 +23,9R → %50 +16,8R. Geçmedi.
  - + 5m RSI ve CVD: 3 yıl **%65**, işlem başına +0,80R (bugün +0,37R), ama 57 işlem, toplam +45,8R; son yıl %57 +18,1R. Kazanma oranı belirgin arttı, işlem sayısı yarıya indiği için toplam R düştü → geçmedi.
- **H:**
  - + 45m RSI: hem R hem kazanma düştü (3 yıl +26,8R).
  - **+ 30m CVD:** 3 yıl 108 işlem 58 kazanan %53,7 +35,9R → 107 işlem 58 kazanan %54,2 **+39,0R**; son yıl 31 işlem 16 kazanan %51,6 +11,5R → 31 işlem 16 kazanan %51,6 **+14,0R**. R iki dönemde de arttı; kazanma oranı 3 yılda biraz arttı, son yılda **aynı** (16/31). Keşif yıllarında da kötüleşmiyor (1. yıl aynı, 2. yıl %56,8 → %58,3).
  - Sıkı ölçüte göre geçmiyor (son yılda kazanma oranı artmadı, aynı kaldı).
- **Karar (Aykut, 30 Kas): kabul, H'ye 30m CVD eklendi** (seçenek 2: kazanma oranı düşmüyor, R iki dönemde de artıyor). Bu istisna yalnız bu adım için; sonraki adımlarda ölçüt yine "hem R hem kazanma oranı artmalı" (Aykut aksini söylemedikçe).
- Yalnız araştırmada kayıtlı; motor koduna dokunulmadı.

## Adım 10: bir CVD onayı daha, 30 Kas 2026

- Kod: `signals/divergence/step10_cvd.py` → `reports/adim10-cvd.md` (`current()` = kabul edilmiş algoritmanın sinyalleri: v1 vetolu, H + 30m CVD).
- **v1 + 5m CVD (RSI'sız):** 3 yıl 138 işlem %54,3 +51,4R → 72 işlem %56,9 +39,3R; son yıl 47 işlem %53,2 +23,9R → 26 işlem %53,8 +15,6R. Kazanma biraz arttı, işlem yarıya indi, toplam R düştü → geçmedi.
- **H + 1h CVD:** 3 yıl %54,2 +39,0R → %50,5 +32,4R; son yıl %51,6 +14,0R → %45,2 +10,3R. İkisi de kötüleşti → geçmedi.
- Karar: **değişiklik yok.**
- Gözlem: v1'e eklenen her süzgeç işlemlerin yarısını eliyor; işlem başına sonuç iyileşse de toplam R düşüyor. v1'i daraltarak iki ölçütü birden artırmak zor görünüyor.

## Adım 11: üçüncü kurulum, H'nin tarifi üst dilimlerde, 30 Kas 2026

- Kod: `signals/divergence/step11_third.py` → `reports/adim11-ucuncu.md`. Tarif ölçmeden önce sabitlendi (H'nin aynısı, dilim kaydırılmış); ölçüt v1 + H + yeni kurulumun toplamına uygulandı.
  - H2 (2h): 2h RSI, 1h RSI + CVD, 30m RSI + CVD; 8h aktif bacak yok; funding 0–%0,01; stop tepe + %3,03 (1h ve 4h SFP paylarının geometrik ortası; backtest 2'de 2h yoktu), en çok %10.
  - H4 (4h): 4h RSI, 2h RSI + CVD, 1h RSI + CVD; 1d aktif bacak yok; aynı funding; stop tepe + %5,263 (4h SFP payı), en çok %10.
- **Tek başına:** H2 3 yıl 45 işlem %33 −7,0R (son yıl 12 işlem +2,7R); H4 3 yıl 20 işlem %45 +2,4R (son yıl 4 işlem).
- **Toplamda** (bugün v1 + H: 3 yıl 245 işlem %54,3 +90,4R; son yıl 78 işlem %52,6 +37,9R):
  - + H2: 3 yıl %51,0 +83,4R; son yıl %51,1 +40,5R → geçmedi.
  - + H4: 3 yıl %53,6 +92,8R; son yıl %52,4 +41,3R → R arttı, kazanma oranı düştü → geçmedi (ayrıca 3 yılda yalnız 20 işlem).
- Karar: **değişiklik yok.** H'nin tarifi 1h'ye özgü görünüyor; üst dilimlerde kazanma oranı düşük.

## Adım 12: üçüncü kurulum, H'nin tarifi 30m'de, 30 Kas 2026

- Kod: `signals/divergence/step12_30m.py` → `reports/adim12-30m.md`. H30: 30m RSI, 15m RSI + CVD, 5m RSI + CVD (tepe anında); 2h aktif bacak yok; funding 0–%0,01; stop tepe + %1,078 (30m SFP payı); ölçmeden önce sabitlendi.
- **Tek başına:** 3 yıl 213 işlem %40 −7,5R; keşif 1. yıl %31 −24,6R, 2. yıl %47 +4,4R, son yıl %43 +12,6R. Yıldan yıla tutarsız.
- **Toplamda:** 3 yıl %54,3 +90,4R → %47,6 +82,8R; son yıl %52,6 +37,9R → %48,3 +50,5R. Kazanma oranı iki dönemde de düştü → geçmedi.
- Karar: **değişiklik yok.** Üçüncü kurulum araması (2h, 4h, 30m) bir şey bulmadı; Aykut'a aramayı bırakmak önerildi.

## Adım 13: long tarafı, H'nin aynası 1h'de, 30 Kas 2026

- Kod: `signals/divergence/step13_long.py` → `reports/adim13-long.md`. HL: 1h yeni dip; dip anında 1h RSI, 30m RSI + CVD, 15m RSI + CVD pozitif uyumsuzluğu; 4h aktif bacak yok; stop dip − %1,547 (1h P.U SFP payı), en çok %5; uzak plan. Funding iki seçenek, ölçmeden önce sabitlendi: (a) H gibi 0–%0,01, (b) aynası ≤ 0.
- **(a)** tek başına 3 yıl 140 işlem %43 +16,1R, son yıl 42 işlem %38 **−6,4R**; toplamda 3 yıl %54,3 +90,4R → %50,1 +106,4R, son yıl %52,6 +37,9R → %47,5 +31,5R → geçmedi.
- **(b)** tek başına 3 yıl 38 işlem %50 +9,0R, son yıl 15 işlem %47 +1,9R; toplamda 3 yıl %53,7 +99,4R, son yıl %51,6 +39,7R → R iki dönemde arttı ama kazanma oranı biraz düştü (ayrıca az örnek) → geçmedi.
- Karar: **değişiklik yok.** Long tarafı bu tarifle v1 + H'nin kazanma oranının altında kalıyor; P.U kapalı kalır.

## Ara özet: 1.000 $ kasa provasıyla nerede olduğumuz, 30 Kas 2026

- Kod: `signals/divergence/summary_now.py` → `reports/ozet-simdi.md`. Prova `v1-h-prova.md` ile aynı (`replay.play`, 15m takip, tek kasa, yuvalar); motor kodu değişmedi, yalnız fonksiyonları çağrıldı. Başlangıç satırları eski provayla birebir aynı çıktı (1.205 $ / 1.675 $, 1.221 $ / 1.719 $).

| algoritma | son 1 yıl | son 3 yıl |
|---|---|---|
| Başlangıç (Adım 0) | 82 işlem %46,3 +28,2R 1.205 $ | 255 işlem %50,6 +67,3R 1.675 $ |
| Adım 1 sonrası | 78 işlem %47,4 +29,6R 1.221 $ | 245 işlem %51,0 +70,9R 1.719 $ |
| **Şimdiki (Adım 1 + 4 + 9)** | **73 işlem %47,9 +28,3R 1.244 $, düşüş %6,6** | **237 işlem %52,7 +76,9R 1.847 $, düşüş %6,6** |
| En yüksek kazanma: v1 5m RSI + CVD sıkı onay | 49 işlem %51,0 +27,1R 1.204 $ | 159 işlem **%57,2** +78,3R 1.843 $ |
| En çok R: şimdiki + long HL (funding ≤ 0) | 86 işlem %48,8 +31,8R **1.288 $**, düşüş %6,3 | 273 işlem %52,7 +87,7R **2.049 $** |

- Not: provada (15m takip, boşlukta açılıştan dolum) kazanma oranları araştırma simülasyonundan birkaç puan düşük; sıralama çoğunlukla aynı.
- Provada long HL (Adım 13, b): son yılda hem kazanma hem R artıyor, son 3 yılda R artıyor ve kazanma oranı aynı (%52,7). Adım 13'teki araştırma ölçümünde kazanma biraz düşüyordu; az örnek (3 yılda 38 işlem). Karar Aykut'ta.
- **Karar (Aykut, 30 Kas): long HL (funding ≤ 0) algoritmaya eklendi** (seçenek 1). Kasa provasında son yıl 1.244 $ → 1.288 $, son 3 yıl 1.847 $ → 2.049 $. Yalnız araştırmada; motor koduna dokunulmadı.
- Aykut'un hedefi (30 Kas): eldeki kurallarla kazanma oranını %50'nin üstünde tutmak ve kârın da iyi olması; ileride çok daha fazla kural eklenecek.

## Kazanma oranı farkı: araştırma ve kasa provası, 30 Kas 2026

- Kod: `signals/divergence/win_gap.py [gün]` → `reports/kazanma-farki.md`. Şimdiki algoritma (v1 + H + HL).
- Son 3 yıl: araştırma 283 işlem %53,7, prova 273 işlem %52,7 (neredeyse aynı). Son yıl: araştırma 93 işlem %51,6, prova 86 işlem **%48,8**.
- Fark hesap hatası değil, **süre sınırı ve yuva**: araştırmada işlem en çok 300 mumda biter (v1 ~3 gün, H/HL ~12 gün), provada süre sınırı yok. Provada son %20'lik kısım 8R'ye giderken yuvayı günlerce dolu tutuyor ve o kurulumun sonraki sinyalleri açılmıyor.
  - Son yılda provada açılmayan 8 sinyalin 5'i araştırmada kazanan (+3,9R, +3,8R, +2,7R, +1,8R, +3,4R), 3'ü kaybeden.
  - Ortak işlemlerde sonucu ters olan yalnız 1 (v1 23.04.2026: araştırmada süre dolunca +0,21R, provada stop −1,06R).
- Kasa provası (şimdiki + HL): ortalama kazanan +1,56R (3 yıl) / +1,87R (son yıl), ortalama kaybeden −1,06R. Kazanma %50'nin altında olsa da kâr, kazananların kaybedenlerden ~1,5–1,8 kat büyük olmasından.

## Adım 14: risksiz işlem yuvayı tutmasın, 30 Kas 2026

- Kod: `signals/divergence/step14_slot.py` → `reports/adim14-yuva.md`. Kasa provası (`replay.play`'in kopyası, tek fark: stopu girişte ya da kârda olan işlem yuvayı tutmaz); motor kodu değişmedi. Algoritma: v1 + H + HL.

| dönem | yuva | işlem | kazanan | toplam R | kasa | en büyük düşüş | aynı anda en çok açık |
|---|---|---|---|---|---|---|---|
| son 1 yıl | bugün | 86 | %48,8 | +31,8 | 1.288 $ | %6,3 | 2 |
| son 1 yıl | risksizken boşalır | 119 | **%51,3** | **+54,8** | **1.526 $** | %9,2 | 5 |
| son 3 yıl | bugün | 273 | %52,7 | +87,7 | 2.049 $ | %6,3 | 3 |
| son 3 yıl | risksizken boşalır | 353 | %52,1 | **+108,3** | **2.358 $** | %9,2 | 5 |

- Son yılda iki ölçüt de arttı ve kazanma %50'nin üstüne çıktı. Son 3 yılda R arttı, kazanma 0,6 puan düştü → sıkı ölçütü geçmiyor.
- Bedeli: en büyük düşüş %6,3 → %9,2; aynı anda en çok 5 açık işlem (risksiz olanlar dahil).
- **Karar (Aykut, 30 Kas): kabul.** Kazanma iki dönemde de %50 üstünde, kâr belirgin arttı; 3 yılda kazanmadaki 0,6 puanlık düşüş kabul edildi. Yalnız araştırmada; motor koduna dokunulmadı.

### "En büyük düşüş %9,2" ne demek (Aykut'un sorusu, 30 Kas)

- Kod: `signals/divergence/drawdown_explain.py` → `reports/dusus-aciklama.md`.
- **Tek işlemde kayıp en çok kasanın %1,05'i** (stop = 1R; stopta kasanın %1'i + komisyon). v1'de pozisyon tavanı (IQ 50: kasanın en çok %55'i) yüzünden stopta ~%0,74; H ve HL'de ~%1,04.
- %9,2 tek işlem değil: kasanın zirvesinden (29.07.2026, 2.065 $) en derin noktasına (04.11.2026, 1.874 $) kadar **22 işlem, 7 kazanan, 15 kaybeden, toplam −11,8R**. En uzun kayıp serisi 6 işlem.
- IQ ile işlem başı risk %1–5 olursa (her işlemin R'si × risk; kaldıraç sınırı hesaba katılmadan), son 3 yıl:

| stopta kasanın %'si | kasa (1.000 $'dan) | en büyük düşüş |
|---|---|---|
| %1 | 2.820 $ | %11,2 |
| %2 | 7.270 $ | %21,3 |
| %3 | 17.191 $ | %30,4 |
| %4 | 37.410 $ | %38,6 |
| %5 | 75.136 $ | %45,9 |

- (Bu tablo her işlemde tam %1 riskle hesaplandığı için %1 satırı provadan büyük: provada v1 işlemleri tavan yüzünden ~%0,74 riskle açılıyor; provanın kendisi 2.358 $, düşüş %9,2.)
- **Karar (Aykut, 30 Kas): IQ'ya göre işlem başı risk (stopta kasanın %'si) en az %1, en çok %3** (önceki plan %5'ti; %5'te 3 yılın en kötü dönemi kasanın ~%46'sı). Portföy/4.4 tasarım kararı; algoritma bitince uygulanacak.

## Adım 15: ilk hedef daha yakın, yuva risksizken boşalırken, 30 Kas 2026

- Kod: `signals/divergence/step15_tp1_slot.py` → `reports/adim15-ilk-hedef-yuva.md`. Gerekçe: Adım 14'ten beri yuva ilk hedefte boşalıyor; ilk hedef yaklaşırsa yuva erken boşalır (Adım 8'deki R kaybı telafi olur mu?). Kasa provası, v1 + H + HL.

| dönem | ilk hedef | işlem | kazanan | toplam R | kasa | en büyük düşüş |
|---|---|---|---|---|---|---|
| son 1 yıl | 1,5R (bugün) | 119 | %51,3 | +54,8 | 1.526 $ | %9,2 |
| son 1 yıl | 1,25R | 132 | %53,8 | +55,7 | 1.542 $ | %7,2 |
| son 1 yıl | 1R | 139 | %59,0 | +45,2 | 1.440 $ | %10,4 |
| son 3 yıl | 1,5R (bugün) | 353 | %52,1 | +108,3 | 2.358 $ | %9,2 |
| son 3 yıl | 1,25R | 385 | %54,8 | +97,6 | 2.149 $ | %8,5 |
| son 3 yıl | 1R | 404 | %57,9 | +63,3 | 1.668 $ | %10,4 |

- 1,25R: son yılda iki ölçüt de arttı ve düşüş azaldı; son 3 yılda kazanma arttı (%54,8) ama R −10,7 (kasa 2.358 → 2.149 $) → geçmedi.
- 1R: kazanma %58–59'a çıkıyor, kâr belirgin düşüyor → geçmedi.
- Karar: **değişiklik yok** (ölçütü geçen yok; iki dönemde de kazanma zaten %50 üstünde). 1,25R, "daha yüksek kazanma oranı, biraz daha az kâr" isteniyorsa hazır seçenek olarak not edildi.

## Adım 16: v1'in long aynası (v1L), 30 Kas 2026

- Kod: `signals/divergence/step16_v1_long.py` → `reports/adim16-v1-long.md`. v1L: kırılmış 15m direncine flip geri testinde fitilli SFP (dibin altına iğne, üstünde kapanış) + aynı mumda pozitif RSI ve CVD uyumsuzluğu; hacim profili vetosu aynası; stop dip − %0,961 (15m P.U SFP payı × 1,25), en çok %5; uzak plan; kendi yuvası. Tarif ölçmeden önce sabitlendi. Kasa provası (Adım 14 yuvası).
- **Tek başına zararda:** son yıl 55 işlem %34,5 −17,2R; son 3 yıl 152 işlem %35,5 −30,6R.
- **Toplamda:** son yıl %51,3 +54,8R 1.526 $ → %46,0 +37,6R 1.351 $; son 3 yıl %52,1 +108,3R 2.358 $ → %47,1 +77,7R 1.830 $ → geçmedi.
- Karar: **değişiklik yok.** v1'in tarifi long tarafta çalışmıyor (olay aramasındaki sonuçla aynı).
- Sıradaki: Aykut'un yeni kuralları; her biri kendi adımı olarak aynı ölçütle ölçülecek.

## Adım 17: another source kurallarının bizim algoritmaya katkısı, 1 Ara 2026 — KABUL (Aykut)

- Kod: `signals/sources/combine.py` → `reports/kaynak-birlesim.md`. Araştırma işlemleri (uzak plan, kurulum başına tek işlem), R toplamı; motora dokunulmadı.
- **A. Onay olarak** (v1, H, HL sinyallerinde etiket; şart koşulunca son 3 yıl VE son 1 yıl, hem R hem kazanma):
  - Tek geçen: **HL + OI onayı** (fiyat düşerken OI de düşmüş = M1-35'in long yüzü): 3 yıl 38 → 12 işlem, %50 → **%67**, +9,0R → **+9,4R**; son yıl 15 → 7 işlem, %47 → %57, +1,9R → +3,9R.
  - v1 + kesişim (sinyal ucunda 1+ seviye, M3-13): etiketli %57 / +0,41R işlem başı vs etiketsiz %52 / +0,33R; son yıl 28 işlem +17,5R (+0,63/işlem). Kalite artıyor ama şart koşulunca işlem yarıya iniyor → toplam R düşüyor (ölçütü geçmiyor) → **puan / büyüklük için aday**.
  - H'de kesişim tersine (%48 vs %63); seans 3 yılda iyi (%62) ama son yıl %43; Pazartesi ve golden etiketleri çok az sinyale denk geliyor (0–4).
- **B. Ayrı kurulum olarak** (kendi yuvaları):

| algoritma | son 3 yıl | son 1 yıl |
|---|---|---|
| bugün v1 + H + HL | 283 · %54 · +99,4R | 93 · %52 · +39,7R |
| + M2 golden (4h, bacak ≥ %8,7) | 366 · %59 · +105,3R | 113 · %56 · +39,0R |
| + M1 Pazartesi (aralık ≥ %3) | 357 · %50 · +108,9R | 112 · %51 · +43,0R |
| **+ ikisi** | **440 · %55 · +114,8R** | **132 · %55 · +42,3R** |

  - İkisi birlikte eklenince **iki dönemde de hem kazanma hem R artıyor** (ölçütü geçiyor); tek tek eklenince birinde R, diğerinde kazanma düşüyor.
- Uyarılar: 15 etiket × kurulum denendi (şansla ~1 geçen beklenir); örnekler küçük; R toplamı kasa bileşiği değil.
- **Karar (Aykut, 1 Ara): M2 golden ve M1 Pazartesi birlikte ayrı kurulum olarak eklendi; HL'ye OI onayı eklendi.** Yalnız araştırmada; motor koduna dokunulmadı.
- Kod: `signals/sources/combine2.py` → `reports/kaynak-birlesim2.md`. **Kabul edilen algoritma** (araştırma, R toplamı):

| algoritma | son 3 yıl | son 1 yıl |
|---|---|---|
| önceki v1 + H + HL | 283 · %54 · +99,4R | 93 · %52 · +39,7R |
| **yeni v1 + H + HL (OI) + M2 golden + M1 Pazartesi** | **414 · %56 · zararsız %67 · +115,2R** | **124 · %56 · zararsız %65 · +44,3R** |

- **Ters yön (bizim uyumsuzluk kaynak kurulumlarına onay):** M2 golden'da girişte 15m RSI / CVD uyumsuzluğu varsa 15 işlem **%100 kazanan, +3,3R** (yoksa 68 · %71 · +2,6R; son yıl 4 / 4); M1 Pazartesi'de iğnede uyumsuzluk varsa 19 işlem **zararsız %100, +8,2R** (yoksa 55 · zararsız %80 · +1,3R). Şart koşulunca işlem sayısı düşüp toplam R azalıyor → **puan / büyüklük adayı (Adım 18 için)**.

## Adım 18: uyumsuzluk varsa büyük pozisyon, 1 Ara 2026 — KABUL (Aykut: "uyumsuzluk varsa büyük pozisyon")

- Kod: `signals/sources/combine3.py` → `reports/kaynak-adim18.md`. M2 golden ve M1 Pazartesi işlemlerinde girişte 15m RSI / CVD uyumsuzluğu (kural 1 / 2) varsa pozisyon büyür; diğer bütün işlemler 1R. 3 yılda 34 uyumsuzluklu kaynak işlemi (golden 15, Pazartesi 19).
- Büyüklük kazanan işlemleri değiştirmez: **kazanma oranı tanım gereği aynı (%56)**; ölçülen R, risk birimi başına R ve kümülatif R'nin en derin düşüşü.

| uyumsuzlukta büyüklük | son 3 yıl | son 1 yıl |
|---|---|---|
| 1x (Adım 17) | +115,2R · risk başına +0,278R · düşüş 7,1R | +44,3R · +0,357R · düşüş 5,7R |
| 1,5x | +120,9R · +0,281R · düşüş 7,0R | +44,7R · +0,350R · 5,7R |
| **2x** | **+126,7R · +0,283R · düşüş 6,9R** | **+45,1R** · +0,344R · 5,7R |

- **Karar: 2x** (uyumsuzluk onaylı kaynak işleminde 2R). R iki dönemde de artıyor, en derin düşüş artmıyor (3 yılda biraz azalıyor). Son yıl katkı küçük (yalnız 7 uyumsuzluklu işlem).
- Sınır: kasa tarafında işlem başı risk en çok %3 (30 Kas kararı); 2x büyüklük bu sınırı aşamaz (temel risk %1,5'ten büyükse 2x yerine %3'te kesilir).
- Yalnız araştırmada; motora dokunulmadı.

## Adım 19: M6-04 günlük bağlam süzgeci, 4 Ara 2026 — KARAR BEKLİYOR (Aykut)

- Kural (M6-04): BTC günlükte %10+ düşüşten sonra 21 günlük ortalama geri alınıp K gün içinde tekrar altına inilince, bir "sahte geri alma
  penceresi" açılır. Pencere şunların ilkiyle kapanır: düşüşün dibinin altına inilmesi, tekrar ortalamanın üstünde kapanış ya da 20 gün.
  Pencere içinde **long açılmaz** (short'lar aynı). Kod `signals/sources/combine4.py` → `reports/adim19-m6-04.md`.
- Algoritma Adım 18'deki gibi; 414 işlemin long olanları HL, M2 golden long ve M1 Pazartesi long.

| süzgeç | elenen long (3 yıl) | son 3 yıl | son 1 yıl |
|---|---|---|---|
| yok (Adım 18) | — | 414 · %55,6 · +126,7R | 124 · %55,6 · +45,1R |
| 3 / 5 günde geri iniş | 6 (2 kazanan, −0,8R) | 408 · %55,9 · +127,5R | 124 · %55,6 · +45,1R (değişmedi) |
| 8 günde geri iniş | 10 (4 kazanan, −0,5R) | 404 · %55,9 · +127,2R | 123 · %56,1 · +45,2R |

- 8 günlük çeşit ölçütü (iki dönemde hem kazanma hem R artıyor) kâğıt üstünde geçiyor, ama etkisi çok küçük: 3 yılda 10 işlem, son yılda
  1 işlem eleniyor, kazanç +0,5R / +0,1R. 3 ve 5 günlük çeşitler son yılı hiç değiştirmiyor.
- Öneri: anlamlı bir iyileşme değil. Kabul edilirse etkisi kâğıt üstünde kalır; reddetmek de bir şey kaybettirmez.

## Adım 20 adayı: Elliott senaryo takibi ("hangi yoldayız") onayı, 5 Ara 2026 — BİLGİ, KARAR BEKLİYOR

- Kod: `signals/rules/scenario_track.py` (senaryolar), `signals/sources/scenario_test.py` → `reports/senaryo-takibi.md`.
- Onaylı = girişten önceki 12 saatte bir senaryo hedef bölgesine dokunmuş ve işlem dönüş yönünde (3 yılda 17 işlem).

| varyant | son 3 yıl | son 1 yıl |
|---|---|---|
| bugün (Adım 18) | 414 · %55,6 · +126,7R | 124 · %55,6 · +45,1R |
| onaylılar 2 kat | 414 · %55,6 · +145,5R | 124 · %55,6 · +48,6R |
| yalnız onaylılar | 14 · %64,3 · +18,8R | 5 · %60,0 · +3,5R |
| ana senaryoya karşı olanlar çıkarılırsa | 119 · %53,8 · +27,0R | 47 · %46,8 · +8,0R |

- Kabul ölçütüne göre (kazanma + R iki dönemde) geçmiyor: büyüklük varyantı kazanmayı değiştirmiyor, onay seyrek (yılda ~6).
- Senaryo bölgesinde dönüş 3 yılda kontrolle aynı (%42 / %42); son yıl ana yolda %61 / %26.
- 5 Ara akşam düzeltme: tablodaki sayılar zaman sızıntısı giderildikten sonraki hâli (onay = tam 15m dokunuş zamanı). Kontrol
  (kaydırılmış bölgeyle "onaylı"): 7 · %57,1 · +0,6R. Senaryo bölgelerine ulaşma adil kontrolle rastgele (%53 / %54). Ayrıntı:
  `reports/ELLIOTT-ANALIZ.md`.

## Adım 21 adayı: işlem açıldıktan sonra Elliott uyumu, 5 Ara 2026 — BİLGİ, KARAR BEKLİYOR

- `sources/elliott_trade_check.py` → `reports/elliott-islem-uyumu.md`. 1h'te hiç uyumlu Elliott okuması olmayan işlemler
  çıkarılırsa: son 3 yıl 414 · %55,6 · +126,7R → 369 · %56,4 · +118,7R; son yıl 124 · %55,6 · +45,1R → 110 · %57,3 · +45,2R.
  Kazanma iki dönemde artıyor, R 3 yılda düşüyor → ölçütten geçmiyor. 4h'te uyumlu okuma daha kötü (%49,1).
- 5 Ara, iç yapı (`patterns/inner.py`) eklendi ve test tekrarlandı: okumalar seyreliyor, sonuç alt eşiğe bağlı; filtre olarak
  ölçütten geçmiyor. Tek aday: 1h "2 / B, son bacak üçlü" (alt eşik × 1,5: son 3 yıl 62 · %64,5 · +22,9R, son yıl 18 · %72,2 ·
  +14,7R; × 3'te fark yok). Ayrıntı: `reports/ELLIOTT-ANALIZ.md` 12. bölüm.

## Denetim düzeltmesi (5 Ara 2026): M2 golden zaman sızıntısı

- `m2_rules.fib_setups`: bacağın ilk 15m mumunda (bacak henüz bilinmezken) dolum yapılıyordu; dolum mumunda kâr da alınabiliyordu.
  Düzeltildi (`strict=True`). **Algoritmanın yeni tabanı: son 3 yıl 414 · %54,6 · +120,6R; son yıl 124 · %54,8 · +42,0R**
  (önce %55,6 · +126,7R / %55,6 · +45,1R). M2 golden tek başına: 3 yıl %71,1 · +3,1R, son yıl −3,3R. Ayrıntı: `reports/DENETIM.md`.

## İyileştirme 1: M2 golden'ın çıkış planı, 5 Ara 2026 — KARAR BEKLİYOR (Aykut)

- Kod: `signals/sources/step_m2_exit.py` → `reports/iyilestirme1-m2.md`; seçenekler `m2_rules.fib_setups` içinde (varsayılan davranış değişmedi).
- **Teşhis:** M2 golden'ın %71 kazanma oranının çoğu başa baş. 83 işlemin 43'ü VWAP'ta %25 kâr + stop ortalamaya, sonra **+0,04R**;
  26'sı hedefte (+0,48R); 13'ü stopta (−1,04R). Gerçek hedefe ulaşma %31. Bacak değişince kapanan yalnız 1 işlem.

| çeşit | M2 golden 3 yıl | M2 golden 1 yıl | algoritma 3 yıl | kasa | algoritma 1 yıl | kasa |
|---|---|---|---|---|---|---|
| bugün | 83 · %71,1 · +3,1R | 20 · %70,0 · −3,3R | 414 · %54,6 · +120,6R | 3.201 $ | 124 · %54,8 · +42,0R | 1.501 $ |
| **B: VWAP'ta erken kâr ve stopu ortalamaya çekme yok** | 83 · %60,2 · +14,3R | 20 · %55,0 · −1,3R | 414 · %52,4 · **+131,8R** | **3.560 $** | 124 · %52,4 · **+44,0R** | **1.528 $** |
| D: B + ikinci hedef bacak ucu | 83 · %60,2 · +11,6R | 20 · %55,0 · +0,1R | 414 · %52,4 · +129,1R | 3.462 $ | 124 · %52,4 · +45,4R | 1.550 $ |
| F: VWAP kârı var, stop ortalamaya çekilmez | 83 · %60,2 · +7,8R | 20 · %55,0 · −2,2R | 414 · %52,4 · +125,3R | 3.349 $ | 124 · %52,4 · +43,1R | 1.517 $ |
| G: stop ortalamaya hedefe giden yolun yarısında | 83 · %62,7 · +5,5R | 20 · %60,0 · −2,0R | 414 · %52,9 · +123,0R | 3.275 $ | 124 · %53,2 · +43,3R | 1.520 $ |
| (A taşı, C ikinci hedef, E stop %2: etkisiz ya da kötü) | | | | | | |

- Ölçüt (iki dönemde kazanma + R) hiçbir çeşitte geçmiyor: R'yi artıran her çeşit başa baş işlemleri kaldırdığı için kazanma oranını
  düşürüyor. 8 çeşit denendi (seçim riski var).
- Karar Aykut'ta: kazanma oranı mı (bugün), kâr mı (B: 3 yılda +11,2R, kasa +359 $; son yılda +2,0R, +27 $)?
- **Karar (Aykut, 5 Ara): B kabul.** `combine4.algorithm_trades` M2 golden'ı `hold=True, tp1=False` ile kuruyor. Yeni taban: son 3 yıl
  414 · %52,4 · +131,8R · ~3.560 $; son yıl 124 · %52,4 · +44,0R · ~1.528 $. Yalnız araştırmada; motora dokunulmadı.

## İyileştirme 2–5, 5 Ara 2026 — Aykut: "kalan her adım için önerdiğini seç ve 5 adımı da bitir; %65'e yakın başarı oranı istiyorum"

Yalnız araştırmada (`combine4.algorithm_trades`); canlı motora dokunulmadı.

- **2. M1 Pazartesi** (`sources/step_m1_win.py` → `reports/iyilestirme2-m1.md`). Teşhis: 74 işlemin 34'ü aralığa dönünce stop girişe,
  sonra −0,07R (komisyon yüzünden kayıp sayılıyor). **Seçilen V2:** stop girişe çekilince %0,15 kârda (`be_lock=0.15`).
  Algoritma: 3 yıl %52,4 +131,8R 3.560 $ → **%60,9 +121,7R 3.230 $**; son yıl %52,4 +44,0R → %59,7 +43,2R.
- **3. v1 ve H** (`sources/step_v1h_plan.py` → `reports/iyilestirme3-v1h.md`, plan kodu `sources/plans.py`). Uzak planın önüne küçük
  erken kâr. **Seçilen S2:** %20 1,0R'de (stop girişe), uzak merdiven kalan %80'e ölçekli. %65'e ulaşan çeşitler içinde en az kâr
  kaybettiren (S1 0,75R: %65,2 / 1.942 $; S3 0,5R: %66,5 / 1.807 $). Algoritma: 3 yıl **%64,3 +86,8R**; son yıl **%65,1 +35,2R**.
- **4. HL:** aynı planlar HL'de kâr katmadı (9,4R → 8,2R) → HL uzak planda kaldı.
- **5. Kasa provası** (`sources/prova_final.py` → `reports/prova-son.md`): risk girişteki gerçekleşmiş kasanın %1'i (uyumsuzlukta 2 kat,
  en çok %3), sonuç çıkışta kasaya; aynı anda açık işlemler birbirini beklemiyor.

| algoritma | son 3 yıl | son 1 yıl |
|---|---|---|
| bu sabah (Adım 18, denetim öncesi; R toplamı) | 414 · %55,6 · +126,7R | 124 · %55,6 · +45,1R |
| denetimden sonra (M2 sızıntısı düzeltildi; sıralı kasa) | 414 · %54,6 · +120,6R · ~3.201 $ | 124 · %54,8 · +42,0R · ~1.501 $ |
| + iyileştirme 1 (M2 B) | 414 · %52,4 · +131,8R · ~3.560 $ | 124 · %52,4 · +44,0R · ~1.528 $ |
| + iyileştirme 2 (M1 V2) | 414 · %60,9 · +121,7R · ~3.230 $ | 124 · %59,7 · +43,2R · ~1.516 $ |
| **+ iyileştirme 3 (v1/H S2), son hâl, gerçek prova** | **426 · %64,3 · +86,8R · 2.285 $ · düşüş %7,9** | **129 · %65,1 · +35,2R · 1.397 $ · düşüş %7,6** |

- Bedel: %65 kazanma oranı, 3 yılda kasanın ~%29'u (3.230 $ → 2.285 $) ve son yılda ~%8'i (1.516 $ → 1.397 $) pahasına. Kâr önceliği
  seçilirse iyileştirme 3 geri alınır (`plans.CHOSEN_FRONT = None`): %60,9 / ~3.230 $.
- Kazanma oranı tanımı: net R > 0. Başa baş çıkışların komisyonu karşılayacak kadar kârda kapanması (M1 V2, S2'nin ilk parçası) bu
  oranı doğrudan yükseltiyor.

## Kârı düşürmeden %65 (5 Ara 2026 akşam) — SON HÂL: B + risk %1,25

Aykut: "kârı düşürmeden %65'i nasıl tutarız; derinlemesine; ihtiyacın olan veri ne, neden". Kodlar: `sources/deep_trades.py`
(`reports/derin-islemler.md`), `step_v1h_soft.py` (`iyilestirme6-yumusak.md`), `step_filters.py` (`iyilestirme7-suzgec.md`),
`step_npoc_path.py` (`iyilestirme8-npoc-yol.md`), `filters.py`, `prova_final.py` (`prova-son.md`).

1. **Çıkışla olmaz (ölçüldü):** v1 + H kaybedenlerinin stoptan önceki en iyi noktası medyan 0,33R; %80'i 0,75R'ye ulaşmıyor. 1R'ye
   dokunanların %70'i girişe dönüyor, bunların %27'si yine 3R'ye gidiyor; kârın %42'si en iyi %20'lik kazananlardan. Erken kâr / yumuşak
   stop çeşitlerinin (11 çeşit) hiçbiri kârı korumadı → 3. adımdaki S2 geri alındı (`plans.CHOSEN_FRONT = None`).
2. **Girişteki bağlam (eski veri):** 12 özellik × 5 kurulum; bulunan süzgeç sayısı karıştırılmış sonuçlardakiyle aynı (şans).
3. **Yeni veri (konumlanma ve emir akışı):** büyük hesap / bütün hesap long-short oranı, perp-spot basis, Bybit–Binance CVD uyumu,
   dokunulmamış günlük POC'a uzaklık. Bütün işlemlerde bulunan süzgeç şanstan biraz fazla (12 vs ortalama 7,7, %95 sınırı 11).
   Tutarlı iki aday:
   - **nPOC:** v1 shortunun altında %1,86 içinde dokunulmamış günlük POC varsa 29 işlem %31, −4,7R (son yıl %27); üstteyse %61.
     Okuma: aradaki dokunulmamış POC destek gibi çalışıyor, fiyat 1,5R'den önce dönüyor (denetimdeki nPOC tepki etkisiyle tutarlı).
   - **Büyük hesaplar:** top-trader long/short oranı alt üçte birlikteyken v1 ve H daha kötü.
4. **Kasa provası (gerçek zamanlama):**

| algoritma | risk | son 3 yıl | son 1 yıl |
|---|---|---|---|
| süzgeçsiz (uzak plan, kâr öncelikli) | %1 | 414 · %60,9 · 3.191 $ · düşüş %7,8 | 124 · %59,7 · 1.507 $ · %7,8 |
| A: + nPOC (v1) | %1 | 367 · %63,2 · 3.125 $ · %6,3 | 106 · %63,2 · 1.472 $ · %6,3 |
| B: + nPOC (v1) + büyük hesap (v1, H) | %1 | 303 · %66,7 · 2.889 $ · %5,8 | 87 · %67,8 · 1.438 $ · %5,8 |
| **B, risk %1,25 (SON HÂL)** | **%1,25** | **303 · %66,7 · +109,7R · 3.726 $ · %7,3** | **87 · %67,8 · +37,6R · 1.569 $ · %7,2** |
| (S2, sabahki 3. adım) | %1 | 426 · %64,3 · 2.285 $ · %7,9 | 129 · %65,1 · 1.397 $ · %7,6 |

- Kazanma oranı yükselince kasa eğrisi düzleşiyor; B'de %1,25 risk, süzgeçsiz algoritmanın %1'deki düşüşünün altında kalıyor
  (%7,3 < %7,8) ve kârı artırıyor (3 yıl +%17, son yıl +%4). %1,25, 30 Kas risk kuralının (IQ'ya göre %1–3) içinde.
- Dikkat: süzgeçler 23 özellik arasından seçildi; şans koruması sınırda geçti. nPOC eşiği hassas (%2,25'te kâr −%13). Eşikler
  keşif yıllarından sabitlendi (`filters.NPOC_CUT = 0.0186`, `LSTOP_CUT = 1.351`). Yeni veriyle izlenmeli.
- Araştırma algoritması (`combine4.algorithm_trades`) varsayılanı B. **Canlı motor (`live/run_v1.py`) bu hâli içermiyor** (30 Kas:
  yalnız v1 + H, v1 stop payı %0,729); motor açılmadan önce taşınmalı.

## Motora taşıma, 5 Ara 2026 akşam (Aykut: "motora taşı, sonra provayla karşılaştır")

- `signals/live/algo.py`: beş kurulumun planları araştırmanın aynı sinyal koduyla (v1 stop payı %0,911, H + 30m CVD, HL + OI, M1 V2,
  M2 B, nPOC + büyük hesap süzgeci, %1,25 risk, kaynak uyumsuzluğunda 2 kat). `manage.Position`'a "kapanışta stop taşı" ve "zamanında
  kapat" adımları; `replay.play` ve canlı defter (`services/market.py`) aynı yuva / büyüklük / zaman kuralıyla; `live/run_v1.py`
  bu planları kullanıyor (funding, OI, büyük hesap oranı herkese açık uç noktalardan).
- **Taşıma sırasında bulunan iki araştırma hatası (düzeltildi):**
  1. Süzgeçler (nPOC, büyük hesap, HL'nin OI onayı) işlem seçiminden **sonra** uygulanıyordu: elenen bir işlem sonraki sinyali
     engelleyebiliyordu. Artık sinyallere, seçimden önce.
  2. **M1 Pazartesi'de olmayan fiyattan stop:** TP1 girişe çok yakınken stop "giriş + %0,15"e çekiliyor ve fiyat zaten onun ötesindeydi;
     araştırma stopu kendi fiyatından dolmuş sayıyordu (canlı motor açılışta doldurur). Düzeltilince M1 V2: 3 yıl %82,4 +7,7R →
     **%62,2 +4,7R**. Önceki "%66 kazanma" bu hatayla şişmişti.
- **Doğrulama (`live/algo_check.py` → `reports/canli-prova-karsilastirma.md`):** canlı kod ile araştırma işlem işlem aynı (v1 69/69,
  H 71/71, HL 18/18, M1 74/74; fark işlem başına ≤ 0,011R, komisyon farkı; canlı %0,10, araştırma %0,11). Bunun için canlıya araştırmanın
  300 mumluk süre sınırı eklendi (v1 75 sa, H / HL 300 sa). Kasa: son 3 yıl canlı 3.641 $ / araştırma 3.528 $; son yıl 1.564 $ / 1.570 $.
- **Düzeltilmiş son hâl (araştırma, %1,25 risk):** son 3 yıl 315 · %60,6 · +106,0R · 3.528 $ · düşüş %8,6; son yıl 92 · %62,0 · +38,1R ·
  1.570 $ · düşüş %8,6. Kazanma oranı %65 değil %61–62.

## Gözden geçirme ve %65 sorusu, 5 Ara 2026 gece (Aykut: "%65'e nasıl çıkarız tekrar bak, yaptıklarını gözden geçir")

> **Düzeltme (aynı gece, denetim):** aşağıdaki "gerçek kazanma %51" yanlış çerçeveydi: başa baş işlemleri kaybeden saydı. Doğru ölçü
> (başa baş ne kazanç ne kayıp): **son 3 yıl %59,3, son yıl %61,3**; ort. kazanan +1,32R, kaybeden −1,02R. Aynı geometride yazı tura
> %37–41. Ayrıntı ve tam denetim: `reports/denetim-algo.md` ve aşağıdaki "Denetim" bölümü.

**1. "Kazanma" ölçüsü şişik.** Kazanan = net R > 0. M1 Pazartesi'nin 74 işleminin 41'i başa baş (|r| ≤ 0,1R; çoğu tam +0,027R:
kilit %0,15 = 0,1R, eksi komisyon 0,073R). Kazanan = r > 0,1R sayılınca (YANLIŞ ÇERÇEVE, yukarıdaki düzeltmeye bakın):

| kurulum (son 3 yıl) | işlem | kazanma (r > 0) | r > 0,1R (başa baş kaybeden sayılmış) | R |
|---|---|---|---|---|
| v1 | 69 | %62,3 | %62,3 | +42,9 |
| H | 71 | %59,2 | %59,2 | +38,1 |
| M2 golden | 83 | %60,2 | %60,2 | +14,3 |
| HL | 18 | %55,6 | %55,6 | +6,0 |
| M1 Pazartesi | 74 | %62,2 | **%23,0** | +4,7 |
| **hepsi** | 315 | %60,6 | **%51,4** | +106,0 |

Son yıl: %62,0 → gerçek %53,3 (M1 %73,7 → %31,6). İyileştirme 2'deki M1 kilidi (`be_lock`) kazanma oranını gerçek bir değişiklik
olmadan, başa baş işlemleri artıya çevirerek yükseltti. M1 olmadan: 3 yıl 241 · %60,2 · 3.344 $; son yıl 73 · %58,9 · 1.530 $.

**2. Süzgeçlerin seçimi son yılı gördü.** nPOC ve büyük hesap süzgeçleri `deep_trades.scan` ile "keşifte VE son yılda artan" özellikler
arasından seçildi; eşikler keşif yıllarından ama özellik seçimi son yılı kullandı. Şans kontrolü sınırda geçmişti (12 / %95 sınırı 11).
Son yıldaki sonuç bağımsız sınav değil; gerçek sınav motorun bundan sonraki işlemleri.

**3. %65'e giden ölçülmüş yollar (M1 hatası düzeltilmiş taban, %1,25 risk):**

| çeşit | son 3 yıl: işlem · kazanma (gerçek) · R · kasa | son 1 yıl |
|---|---|---|
| bugün (B) | 315 · %60,6 (%51,4) · +106,0R · 3.528 $ · düşüş %8,6 | 92 · %62,0 (%53,3) · +38,1R · 1.570 $ |
| + %20 1R'de erken kâr (S2) | 322 · %63,7 (%53,7) · +82,3R · 2.670 $ · %7,8 | 95 · %65,3 (%55,8) · +27,4R · 1.380 $ |
| + %20 0,75R'de erken kâr | 331 · %64,4 (%46,5) · +73,6R · 2.395 $ · %9,4 | 99 · %64,6 (%48,5) · +21,9R · 1.290 $ |

- Erken kâr %65'e yaklaşıyor ama kârın ~%24'ünü (3 yıl) / %12'sini (son yıl) götürüyor.
- Yeni hipotez: aynı tepede v1 ve H birlikte → hiç olmuyor (farklı tepeler), sınanamadı. Adım 19–21 küçük ya da ölçütten geçmiyor.
- Hesap: v1 + H + M2 + HL (~240 işlem, %60) kâr kaybetmeden %65'e çıkmak için, attığı işlemlerin yalnız ~%33'ü kazanan olan, nPOC kadar güçlü
  ve ondan bağımsız ikinci bir giriş süzgeci gerekiyor (~37 işlem atıp 25'i kaybeden). 23 özellikli arama böyle bir şey bulmadı.
- **Sonuç:** eldeki veriyle kârı düşürmeden %65 desteklenmiyor. Yollar: (a) bugünkü hâl (kâr), (b) S2 (kazanma oranı, kâr −%24),
  (c) motorun ileri testini biriktirip süzgeçlerin gerçekten tutup tutmadığını görmek. Karar Aykut'ta.
- Temizlik: `live/algo_check.py`'deki kullanılmayan kod silindi (sonuç değişmez).

## Denetim: her kurulum baştan, 5 Ara 2026 gece (Aykut: "testleri doğru yaptığına emin ol, her kural için; kural, grafik, test")

Kod `sources/audit_algo.py` → `reports/denetim-algo.md`; grafikler `sources/audit_gallery.py` → `reports/denetim-grafik.html`.

1. **Gelecekten bilgi: yok.** Veri 8 tarihte kesildi, motor kodu kesik veriyle yeniden çalıştı; kesimden önceki 120 günün 499 planının
   499'u (kurulum, yön, zaman, giriş, stop, ilk hedef) tam veridekiyle aynı. (Canlı = araştırma ortak sinyal kodunu kullandığı için bu
   ayrıca gerekiyordu.)
2. **Sonuç hesabı:** iki bağımsız kod işlem işlem aynı; aynı mumda stop önce; boşlukta açılıştan dolum. Funding provada yoktu, ölçüldü:
   +3,5R gelir (shortlar alıyor), hiçbir işlemin işareti değişmiyor.
3. **Yazı turadan fark** (aynı yön, stop ve ilk hedef mesafesi; rastgele 15m kapanışları; ilk hedefe stoptan önce ulaşma):
   v1 %61,9 / %37,3 (**+24,6 puan**, p < 0,001), HL %56,0 / %39,3 (+16,7, p 0,04), H %53,4 / %40,8 (+12,6, p < 0,001),
   M2 %52,2 / %44,1 (+8,1, p 0,03), **M1 %59,5 / %56,9 (+2,5, p 0,33: rastgeleden ayrılmıyor)**. Hepsi +12,2 puan; son yıl +9,8.
4. **Doğru kazanma oranı:** son 3 yıl 273 sonuçlanan işlem **%59,3**, son yıl 80 · **%61,3** (başa baş 42 / 12 ayrı). Kasa değişmedi:
   3.528 $ / 1.570 $.
5. **Grafikler:** her kurulumdan son yılın 2 kazanan + 2 kaybeden gerçek işlemi, kuralın kod tanımıyla.
6. Açık kalanlar: (a) süzgeç özelliklerinin seçimi son yılı gördü; ileri test gerekiyor. (b) M1 rastgeleden ayrılmıyor (3 yılda +4,7R
   şans olabilir); çıkarılması ya da yeniden kurulması ayrı adım. (c) H'nin 298 sinyalinin yalnız 71'i işlem oldu (yuva dolu); alınmayanlar
   da yazı turadan iyi, ama art arda saatlerde aynı tepeye ait olabilirler: ikinci H yuvası ayrı adımda ölçülmeli.

## Adım 22: M1 ve ikinci H yuvası, 5 Ara 2026 gece (Aykut: "ikisini de yap, önce M1 sonra H ikinci yuva") — İKİSİ DE GEÇMEDİ

Kod `sources/step22_m1_h2.py` → `reports/adim22-m1-h2.md`. Canlı kodun provası (araştırmayla işlem işlem aynı), 1.000 $, %1,25 risk;
kazanma oranı sonuçlanan işlemlerde (|R| > 0,1), M2'nin iki yarısı tek işlem. `replay.play`'e araştırma için `capacity` eklendi
(varsayılan 1, canlı davranış aynı; 747 test geçti).

| çeşit | son 3 yıl: işlem · kazanma · R · kasa · düşüş | son 1 yıl | ölçüt |
|---|---|---|---|
| bugün | 316 · %59,5 · +108,2R · 3.641 $ · %7,9 | 93 · %60,5 · +37,6R · 1.564 $ · %7,9 | — |
| a) M1 yok | 242 · %60,6 · +102,9R · 3.425 $ · %8,2 | 74 · %58,9 · +35,2R · 1.521 $ | geçmedi |
| b) M1 yalnız uyumsuzluklu | 261 · %59,8 · +108,9R · 3.677 $ · %8,2 | 77 · %58,1 · +35,0R · 1.516 $ | geçmedi |
| c) H iki yuva | 370 · %59,1 · +131,9R · 4.723 $ · **%11,7** | 110 · %59,2 · +45,8R · 1.712 $ | geçmedi |
| a + c / b + c | %60,0 · 4.437 $ / %59,3 · 4.765 $ · %12,8 | %57,8 / %57,1 | geçmedi |
| (karşılaştırma) bugün, risk %1,85 | aynı işlemler · **6.380 $** · %11,6 | 1.912 $ · %11,6 | — |

- **M1:** uyumsuzluklu alt grup da yazı turadan ayrılmıyor (19 plan, TP1'e %63,2 / rastgele %59,5, p 0,37; uyumsuzluksuz %58,2 /
  %57,2). M1'i çıkarmak 3 yılda kazanmayı artırıyor (%59,5 → %60,6) ama son yılda düşürüyor (%60,5 → %58,9) ve iki dönemde R'yi
  düşürüyor. **Değişiklik yok**; M1 küçük ve rastgeleden ayrılmayan bir parça olarak kalıyor.
- **İkinci H yuvası:** kârı artırıyor ama kazanma oranını biraz düşürüyor ve düşüşü %7,9'dan %11,7'ye çıkarıyor. 300 H sinyalinin 121'i
  bir öncekinden 12 saat içinde (179 ayrı tepe): ikinci yuva çoğu zaman aynı tepeye ikinci işlem, yani aynı yöne iki kat risk. Aynı
  düşüşü bugünkü algoritmanın riskini %1,85'e çıkararak almak daha çok kazandırıyor (3 yıl 6.380 $ / 4.723 $; son yıl 1.912 $ / 1.712 $).
  **Değişiklik yok.**
- Ortaya çıkan karar kuralla değil riskle ilgili: işlem başı risk (30 Kas kuralı: IQ'ya göre %1–3; bugün %1,25). Aykut'un kararı.

## Risk %1,85, 5 Ara 2026 gece (Aykut: "riski %1,85 yap") — MOTORDA

- `plan.ALGO_RISK` 1,25 → **1,85** (en çok %3; kaynak işlemi uyumsuzlukla 2 kat → %3'e kırpılır). Araştırma provası da aynı
  (`prova_final.RISK = 0.0185`). İşlemler ve R değişmez; değişen kasa ve düşüş.
- `live/algo_check` (canlı = araştırma yine işlem işlem aynı): son 3 yıl canlı 6.380 $ / araştırma 6.015 $, en büyük düşüş %11,6 / %11,4;
  son yıl 1.912 $ / 1.945 $, düşüş %11,6 / %11,2. (%1,25'te: 3.641 $ / 1.564 $, düşüş %7,9.)
- Motor yeni riskle yeniden başlatıldı (açık işlem yoktu); 747 test geçti.
- **Düzeltme (aynı gece):** M2 golden iki yarım açtığı için %3 sınırı yarım başına uygulanıyordu; uyumsuzlukla iki kat işlem
  %1,85'te 2 × 1,85 = **%3,7** risk alıyordu (%1,25'te %2,5'ti, sorun görünmüyordu). `plan.size(..., share)`: yarımlar (share 0,5)
  sınırın yarısını alır, işlem toplamı ≤ %3 (araştırmadaki gibi); test `test_market.py`. Yeniden: son 3 yıl canlı 6.326 $ (düşüş
  %11,2) / araştırma 6.015 $ (%11,4); son yıl 1.936 $ (%10,3) / 1.945 $ (%11,2). Motor yeniden başlatıldı.
- **En kötü düşüş nasıl oluyor (canlı kod, %1,85):** 27.08 – 13.11.2024, %11,2 (1.738 $ → 1.543 $, 09.12.2024'te geri geldi): 28 işlem
  kapandı; 10 tam kayıp (her biri kasanın ~%1,85'i: M2 4, v1 2, H 2, HL 1, M1 1), karşısında 4 hedefe ulaşan M2 ve birkaç küçük
  kâr (başa baş / ilk hedef sonrası girişte stop). Tek büyük kayıp yok; kazanma oranının düştüğü 2,5 aylık seri. İkinci: 02.12.2025 –
  23.01.2026, %10,3 (7 tam kayıp, 1 büyük kazanç). 3 yılda %6'yı geçen 10 düşüş dönemi.

## Son hâlin yeniden denetimi, 5 Ara 2026 gece (Aykut: "bundan emin miyiz, en son hâli recheck et")

- **v1'de canlı 70 / araştırma 69:** fazla işlem 26.11.2026 (−1,08R), verinin sonunda; araştırma ancak takip penceresi bitmiş işlemleri
  sayıyor. Hata değil.
- **M2 işlem işlem eşleştirildi (ilk kez):** 83 kurulumun 82'si aynı; biri değil: 03.01.2024'te limit dolumu ve stop **aynı 15m
  mumda**. Araştırma stop sayıyor (stop dolumun ötesinde, dolumdan sonra gelir); canlı kod takibe sonraki mumdan başladığı için kaçırıyordu
  (+1,41R / doğrusu −1,04R). **Düzeltildi:** `algo.build` dolum mumu stopa değmişse plana `stop_now` adımı koyar; `manage.Position` ilk
  takip mumunda hepsini stop fiyatından kapatır (test `test_v1.py`). Şimdi 83 / 83, en büyük fark 0,02R.
- Sınır (`share`) düzeltmesiyle birlikte **son hâl, canlı kod (%1,85):** son 3 yıl **6.141 $**, düşüş %11,2 (araştırma 6.015 $ / %11,4);
  son yıl 1.936 $ / %10,3 (araştırma 1.945 $ / %11,2). Kazanma (sonuçlanan) %59,5 / son yıl %60,5.
- Gelecekten bilgi testi son kodla yeniden: 499 / 499 aynı. 750 test geçti. Motor yeniden başlatıldı.
- R sütunlarındaki küçük farklar (M1 +2,3 / +4,7; M2 son yıl +0,4 / −1,3) birim farkı: araştırma iki kat işlemi 2R sayıyor, canlıda %3
  sınırı yüzünden 1,62R.

## Adım 23: kaynakların umut veren iki kuralı kapı olarak, 5 Ara 2026 gece (Aykut: "yeni kurallar, 59,5 → 65") — GEÇMEDİ

Kod `sources/step23_gates.py` → `reports/adim23-kapilar.md`. Kurallar önceden sabitlendi (arama yok): **kalabalık** (M4-89 / M4-125 /
M5-61: hesapların long oranı üst %10'dayken long yok, alt %10'dayken short yok; eşikler keşif yıllarından) ve **hafta sonu** (M5-26 /
M5-92: Pzt–Çar, hafta sonunun yönünde işlem yok). Tarama (işlem seçiminden sonra eleme).

| kapı | elenen (3 yıl) | keşif (ilk 2 yıl) | son 1 yıl | son 3 yıl | rastgele eleme en az bu kadar iyi |
|---|---|---|---|---|---|
| yok | — | %58,5 · +67,9R | %61,3 · +38,1R | %59,3 · +106,0R | — |
| kalabalık | 33 (%48 kazanan) | %60,1 · +70,2R | %61,3 · +36,6R | %60,5 · +106,8R | %13 |
| hafta sonu | 101 (%53) | %62,4 · +72,9R | %60,0 · **+25,0R** | %61,7 · +97,9R | %12 |
| ikisi | 125 (%52) | %64,5 · +74,1R | %61,5 · **+24,5R** | %63,6 · +98,6R | %4 |

- İkisi de keşifte artıyor, son yılda tutmuyor (hafta sonu son yılda −13R). Ölçütten geçmiyor.
- Diğer umut verenler (M4-65 / 131, M5-38, M5-48, M6-46) çok seyrek (3 yılda 20–60 olay) ya da bir işlem yönü vermiyor (kırılım hacmi,
  POC ikinci temas): kapı olarak kazanma oranını birkaç puan oynatacak kadar işlem yakalamıyorlar.

## Adım 24: kaybettiren kurulum var mı; kurulum başına risk, 5 Ara 2026 gece (Aykut) — W2 KABUL, MOTORDA

Kod `sources/step24_weights.py` → `reports/adim24-agirlik.md`.

**A. Kaybettiren:** beş kurulumun hepsi 3 yılda artı (v1 +42,9R, H +38,1R, M2 +14,3R, HL +6,0R, M1 +4,7R). Yön yön bakınca tek
kaybettiren **M1 long** (38 işlem, %50, −2,9R; 1. ve 2. yıl eksi, son yıl +0,2R). Çıkarılırsa 3 yıl %59,3 +106,0R → %60,0 +108,9R, son
yıl %61,3 +38,1R → %60,3 +37,8R: son yılda düşüyor, ölçütten geçmiyor (ayrıca 10 hücrelik bölmeden çıktı, seçim riski). M2 son yıl −2,5R
(tek yıl eksi). Değişiklik yok.

**B. Kurulum başına risk, aynı en büyük düşüşte** (canlı kodun provası; ağırlıklar yalnız ilk 2 yıldan, son yıl temiz sınav):

| çeşit | son 3 yıl (düşüş ~%11,2) | son 1 yıl (düşüş ~%10,4) | ölçüt |
|---|---|---|---|
| eşit (bugün %1,85) | 6.124 $ | 1.963 $ | — |
| W1: v1 × 1,5 | 6.865 $ (taban %1,63) | 1.914 $ | geçmedi |
| **W2: ilk 2 yılın işlem başı R'sine göre** (v1, H, HL × 1,5; M2 × 0,81; M1 × 0,5) | **7.682 $** (taban %1,52) | **2.092 $** (taban %1,45) | **geçti** |

- W2, aynı düşüşte 3 yılda +%25, son yılda +%7 daha çok kasa. Son yıl ağırlıkları görmediği için bağımsız; 3 yıl kısmen ağırlıkların
  geldiği dönemi içeriyor. İki çeşit denendi.
- Uygulama (taban %1,52, bugünkü düşüş): v1 / H / HL %2,28, M2 %1,23 (uyumsuzlukla %2,46), M1 %0,76 (uyumsuzlukla %1,52); sınır %3.
- Motora taşınmadı; Aykut'un kararı.
- **Motora taşındı (Aykut, 5 Ara gece: "ağırlıklı riski motora taşı"):** `algo.WEIGHT` (v1, H, HL × 1,5; M2 × 0,81; M1 × 0,5),
  `plan.ALGO_RISK` 1,52; araştırma provası aynı (`prova_final.RISK = 0.0152`, ağırlıklar `algo_check`'te). `algo_check`: işlem işlem yine
  aynı; son 3 yıl canlı **7.689 $** (düşüş %11,2) / araştırma 7.583 $ (%11,8); son yıl **2.162 $** (%10,8) / 2.181 $ (%11,8). 750 test
  geçti; motor yeniden başlatıldı.

## Elliott eksikleri tamamlandı + Adım 25, 5 Ara 2026 gece (Aykut: "eksikleri tamamla sonra test et") — DEĞİŞİKLİK YOK (karar Aykut'ta)

Senaryo takibine eklenenler (`rules/scenario_track.py`, isteğe bağlı; eski davranış varsayılan): **iç yapı** (her dalga alt derecenin o ana
kadar bilinen swing'leriyle bölünür: 4h → 1h, 1d → 4h; itki dalgaları beşli, düzelticiler beşli değil), **ana yol = en son doğan canlı
senaryo** (eskiden uyum puanı), **dereceler** (4h dokunuşu 1d ana yoluyla aynı yön mü), **log ölçek** (yapı %25'ten büyükse). Yolda bulunan
hata: `patterns/elliott.py` log modunda 5. dalga planı fiyatla log değeri karıştırıyordu (taşma); düzeltildi, testi var. Test sırasında
bulunan zaman sızıntısı riski: senaryo, bittiği mumun açılışında bitmiş sayılıyordu; artık mum kapanınca. 758 test geçti.

Kod `sources/scenario_test2.py` → `reports/senaryo-takibi-2.md`; `sources/step25_elliott_weight.py` → `reports/adim25-elliott-agirlik.md`.

**1. Bölgeye dokunuşta dönüş (kontrol = kaydırılmış ikiz bölge):**
- Hepsi: 3 yıl %42 / kontrol %41; keşif %38 / %43; son yıl %51 / %37. Eskisi gibi şans düzeyi.
- İç yapı ayırıyor ama kontrolü geçmiyor: iç yapı bozuk senaryolar %34 (keşif %27), ok olanlar %45; ok olanların kontrolü %36 (z +0,9).
  En iyi alt grup **abc, iç yapı ok**: 3 yıl %50 / %32 (z +1,6), keşif %43 / %32, son yıl %63 / %33; yön tutarlı, anlamlı değil, işlem
  olarak R ≈ 0.
- Ana yolu en yeniye çevirmek ve 1d ile uyum dokunuşları iyileştirmedi (1d ana yoluyla aynı yön %38, ters %48).

**2. Algoritmanın işlemleri (Adım 24 algoritması, 315 işlem / 3 yıl):**
- Bölge dokunuşuyla "onaylı" işlem yine çok az (10; iç yapı ok ile 2).
- **Yeni bulgu: 4h ana yoluna (en yeni senaryo) ters işlemler** 121 · %68,9 · +58,0R (keşif %69,7, son yıl %66,7; geri kalanlar %53,5,
  z +2,5). İşlem 4h'in bölgesine giden hareketin içindeki tepe/dibi karşılıyor. Eski (uyum puanlı) ana yolla bu fark yoktu (%56 / %54).
- Filtre olarak (yalnız bunlar) kazanma %69'a çıkar ama R yarıdan fazla düşer (3 yıl +106 → +58R) → ölçütten geçmez.
- **1h "2 / B, son bacak üçlü"** (önceden ilan edilen aday): 47 · %75,6 · +31,9R; keşif %69,7 (z +1,4), son yıl %91,7 (z +2,3; 13 işlem).

**Adım 25: bu gruplara × 1,5 risk, aynı en büyük düşüşte** (canlı kodun provası; grup canlı plandan etiketlendi; şans = aynı sayıda rastgele
plan × 1,5, 8 deneme):

| çeşit | son 3 yıl | son 1 yıl | ölçüt | şans en az bu kadar |
|---|---|---|---|---|
| bugün (%1,52) | 7.711 $ (%11,2) | 2.164 $ (%10,8) | — | — |
| 4h ana yoluna ters × 1,5 | 7.237 $ (taban %1,13) | 1.900 $ | geçmedi | 2 / 8 |
| **1h 2 / B × 1,5** | **8.337 $** (taban %1,45) | **2.339 $** | **geçti** | **3 / 8** |
| ikisinden biri × 1,5 | 7.606 $ | 1.970 $ | geçmedi | 5 / 8 |

- 4h ana yoluna ters işlemler daha çok kazanıyor ama zamanda kümeleniyor (senaryo günlerce aynı kalıyor): büyütünce düşüş artıyor,
  aynı düşüşte daha az kasa.
- 2 / B ölçütü geçiyor (3 yıl +%8, son yıl +%8) ama rastgele seçilen aynı sayıda planı büyütmek 8 denemenin 3'ünde en az bu kadar
  iyi: şanstan ayrılmıyor. Ayrıca alt derecenin eşiğine bağlı (× 3'te fark yok).
- Ağırlık kazanma oranını değiştirmez (%59,5 kalır). **Öneri: motora alınmasın**; 2 / B yeni veriyle izlenecek aday.

## Elliott son bakış + Adım 26, 6 Ara 2026 (Aykut: "eksik bir şey var mı; nasıl çözerdik, test et") — ADIM 26 GEÇTİ, KARAR AYKUT'TA

Kod: `sources/scenario_test3.py` → `reports/senaryo-takibi-3.md`, `scenario_test4.py` → `senaryo-takibi-4.md`,
`step26_elliott_against.py` → `adim26-elliott-ters.md`, `step26_lookahead.py` → `adim26-zaman-denetimi.md`.

**Bakılan eksikler (senaryo-takibi-3):**
- Alternatif yol (ana yol ölünce yerine geçen): bölgesine ulaşma %33–37, bütün senaryolar %53 → yine işe yaramıyor. Not: ikiz bölgeyle
  "ulaşma" karşılaştırması adil değil (ikiz çoğunlukla daha uzağa kayıyor); adil olan dönüş testi.
- Puan (fit) kalibre değil: dönüş düşük puanda %46 / kontrol %41, ortada %35 / %53, yüksekte %47 / %26 — tek yönlü artmıyor.
- **Saf vekil kontrolü:** "son teyitli 4h salınımına ters" işlemler %56 (geri kalan %61) → "4h ana yoluna ters" bulgusu basit salınım
  yönü değil; Elliott-ters ama vekil-ters olmayan 52 işlem %76.
- İç yapı ATR × 1,5: bilinmez 175 → 47; dönüş testi yine kontrol düzeyinde (%42 / %41).
- 1h senaryoları (iç yapı 15m): 1h ana yoluna ters %62 / geri kalan %57.5, anlamlı değil.

**Düzeltme fikirleri (senaryo-takibi-4), üçü de tutmadı:** eşikler arası uyuşan "sağlam sayım" (uyuşmayandan kötü), bölge + 15m RSI
uyumsuzluğu tetiği (kontrolden kötü, her yerdeki uyumsuzlukla aynı), bölgeyi risk tanımı olarak kullanmak (2R hedef, gerçek %28 / kontrol %30).

**Adım 26: 4h ana yoluna ters işlemler, ana yol = iç yapısı (1h, ATR × 1,5) bozuk olmayan en yeni canlı senaryo.**

| araştırma işlemleri | grup | geri kalanlar |
|---|---|---|
| 1. yıl | 31 · %82,6 · +22,7R | 73 · %48,4 · +4,4R |
| 2. yıl | 37 · %74,2 · +24,2R | 82 · %53,2 · +16,6R |
| 3. yıl (son) | 24 · %85,0 · +11,7R | 67 · %52,5 · +25,2R |
| v1 / H / HL / M1 / M2 | %85 / %73 / %100 (3) / %67 / %88 | %53 / %54 / %47 / %43 / %53 |
| long / short | %80 / %80 | %53 / %51 |

| canlı kod provası, aynı en büyük düşüşte | son 3 yıl | son 1 yıl | ölçüt | şans (rastgele aynı sayıda plan) |
|---|---|---|---|---|
| bugün (%1,52) | 7.711 $ (%11,2) | 2.164 $ (%10,8) | — | — |
| **grup × 1,5** | **9.640 $** (taban %1,30) | **2.361 $** (%1,52) | **geçti** | **0 / 8** |
| grup × 2 | 9.695 $ (%1,16) | 2.451 $ | geçti | 1 / 8 |
| yalnız grup (filtre) | 3.297 $ (düşüş %5,0) | 1.270 $ (%2,6) | R yarıya iner | — |

- **Zaman denetimi:** 30 işlemde (15 grupta, 15 dışında) veri işlem anında kesilip senaryolar baştan kuruldu: **30 / 30 aynı**.
- Uyarı: bu çeşit, × 3 iç yapılı hâli (%70,7) görüldükten sonra denenen 2 çeşitten biri; yine de her yılda, her kurulumda ve iki yönde
  aynı ayrım var, şans kontrolü 0 / 8.
- Ağırlık toplam kazanma oranını değiştirmez (%59,5); yalnız bu işlemleri almak %80 verir ama kasa yarıdan az.
- Motora taşınmadı (Aykut'un kararı). Taşınırsa: canlıda 4h senaryo takibi (spot 4h + 1h, iç yapı × 1,5) her 4h kapanışında güncellenir,
  plan anında etiket `against`, grup planları × 1,5, taban risk %1,30 (bugünkü düşüşte).
- **Neden? (`sources/step26_why.py` → `reports/adim26-neden.md`):** "ters" özel olan; "aynı" (%51) ve "senaryo yok" (%52,5) normal düzeyde.
  Ana senaryoların 90 / 92'si **abc** (4h düzeltmede, C bekleniyor, fiyat henüz C bölgesine varmamış). İkiz (bölgesi kaydırılmış)
  senaryolarla aynı kural %64,5 veriyor: etkinin bir kısmı salınım yapısından, kalanı (%64,5 → %79,7) Elliott'ın C bölgesinden. Eski
  (> 1 gün) ve bölgesi uzak (> %8) senaryolarda daha güçlü (%82–86); taze senaryoda (< 1 gün) %60. Kazanan / kaybeden R ve süre üç
  grupta aynı: fark yalnız kazanma sıklığında.
- Kazanma oranı seçenekleri (araştırma, 3 yıl / son yıl): bugün %59,3 +106,0R / %61,3 +38,1R; **"aynı" yöndekiler çıkarılırsa %64,0
  +87,1R / %67,3 +28,4R**; yalnız ters %79,7 +58,6R / %85,0 +11,7R. × 1,5 ağırlık kazanma oranını değiştirmez.

## Adım 27: Elliott ağırlık + atla birlikte, aynı en büyük düşüşte, 6 Ara 2026 (Aykut: "ikisini birlikte aynı düşüşte test et")

Kod `sources/step27_elliott_both.py` → `reports/adim27-elliott-ikisi.md` (canlı kodun provası; kazanma = canlı işlemler, |R| > 0,1).

| çeşit | son 3 yıl: kasa · kazanma | son 1 yıl: kasa · kazanma |
|---|---|---|
| bugün (%1,52) | 7.690 $ · %59,1 | 2.162 $ · %60,5 |
| **ağırlık: ters × 1,5** (taban %1,30) | **9.689 $** · %59,1 | **2.359 $** · %60,5 |
| atla: C yönündekiler yok (taban %0,98) | 3.044 $ · %63,5 | 1.548 $ · %66,7 |
| ikisi (taban %0,99) | 4.501 $ · %63,5 | 1.665 $ · %66,7 |

- Atlamak kazanmayı %63,5 / %66,7'ye çıkarıyor ama **aynı düşüşte kasayı yarıdan fazla küçültüyor**: C yönündeki işlemler ters
  işlemlerle aynı anlarda zıt yönde açılıp birbirini dengeliyor; atılınca düşüş büyüyor, risk %0,98'e inmek zorunda.
- Ağırlık parayı artırıyor, kazanmayı değiştirmiyor (ölçütteki "kazanma artmalı" şartı yüzünden "geçmedi" yazıyor; para ölçütünü geçiyor,
  Adım 26 ile aynı). Şans kontrolü ("ikisi"): 2 / 8.
- **Öneri: yalnız ağırlık (Adım 26).** Atlama ve ikisi birlikte önerilmez.

## Adım 28–29: araştırma kuralları N-01 … N-14, 6 Ara 2026 (Aykut: "araştır, kuralları yaz, tek tek test et, sonra algoritmaya ekle")

Kurallar ve sonuçlar `signals/rules/RESEARCH_RULES.md` (araştırma: akış tükenmesi, çeyrek saat açılış akışı, funding / prim / büyük oyuncu
kalabalığı, OI ile sıkışan pozisyon, tasfiye izi, oynaklık, gerilme, seans, hafta sonu, önceki gün seviyesi, funding saati).
- Adım 28 tarama: **14'ünün hiçbiri geçmedi** (keşifte z ≥ 1,5 ve son yılda ≥ 5 puan aynı yönde).
- Adım 29 motorda: yalnız **N-05 (fiyat aleyhe giderken OI güçlü artmışsa atla)** aynı düşüşte kasayı belirgin artırıyor (3 yıl 7.690 →
  9.751 $, son yıl 2.162 → 2.782 $; şans 0 / 12 ve 0 / 12) ama kazanma ~1 puan düşüyor → "kazanma da artmalı" ölçütünden geçmiyor.
  **Karar Aykut'ta.** N-09 son yılda şans; diğerleri kasayı düşürüyor.
- **Karar (Aykut, 6 Ara): N-05 aday kalır**, motora alınmadı.

## Adım 30–31: ikinci tur araştırma kuralları N-15 … N-28, 6 Ara 2026 (Aykut: "N-05 aday olarak kalsın, başka kurallara bak")

Kurallar ve sonuçlar `signals/rules/RESEARCH_RULES.md` (spot/perp akışı, küçük/büyük hesap oranı, iki borsa akışı, 7 gün ucu, haftalık
açılış, sıkışma, seri, ortalama işlem büyüklüğü, OI tepesi, funding ivmesi, ret fitili, önceki işlem, Asya seansı, günlük trend).
- Adım 30 tarama (`step30_new_rules2.py` → `adim30-yeni-kurallar-2.md`): **yalnız N-25 geçti** (sinyal mumunun işlem tarafındaki fitili
  mumun ≥ %50'si → kötü: keşif %45 / %62, z −2,0; son yıl %50 / %65).
- Adım 31 motorda (`step31_new_rules2_engine.py` → `adim31-yeni-kurallar-2-motor.md`), aynı en büyük düşüşte:
  - **N-25 atla: son 3 yıl 7.690 → 9.478 $, kazanma %59,1 → %61,5; son yıl 2.162 → 2.431 $, %60,5 → %63,1.** Ölçütün iki şartını da
    (para VE kazanma, iki dönemde) geçen ilk araştırma kuralı. Şans: rastgele aynı sayıda (149) plan atmak 1 / 12 ve 1 / 12.
  - N-25 atla + N-28 × 1,5: 9.630 $ / 2.251 $, kazanma aynı; N-28 tek başına 3 yılda kasayı düşürüyor → ek katkı yok.
  - N-16 × 1,5 para geçti ama şans 3 / 12 (3 yıl). N-18 atla 3 yılda kasayı düşürüyor.
  - **Karar Aykut'ta: N-25 kabul mü?** (Motor kodu kabul edilince ve istenince güncellenir.)

## Adım 32: N-25 kabul, araştırma toplamında (6 Ara 2026, Aykut: "N-25 kabul, araştırma toplamına ekle")

`combine4.algorithm_trades` artık varsayılan **C** = B + N-25 (`filters.wick_drop`, `WICK_CUT = 0,5`): sinyal mumunun işlem tarafındaki
fitili aralığın ≥ yarısıysa işlem yok. v1 / H / HL'de sinyal listesinde (tek işlem seçiminden önce), M2 golden ve M1 Pazartesi'de işlem
listesinde. Testler: `tests/test_filters_wick.py`. Kod: `sources/step32_wick_accept.py` → `reports/adim32-fitil-kabul.md`.

| | son 3 yıl: işlem · kazanma · R | kasa · düşüş | son yıl | kasa · düşüş |
|---|---|---|---|---|
| önce (B), risk %1,52 | 315 · %59,3 · +106,0R | 7.583 $ · %11,8 | 92 · %61,3 · +38,1R | 2.181 $ · %11,8 |
| N-25 ile (C), risk %1,52 | 253 · %62,9 · +102,9R | 7.072 $ · %10,9 | 74 · %63,6 · +38,8R | 2.172 $ · %10,9 |
| **N-25 ile, aynı düşüşte (risk %1,65)** | | **8.276 $** · %11,8 | | **2.311 $** · %11,8 |

- Kazanma iki dönemde arttı; aynı düşüşte kasa arttı. 3 yılda toplam R biraz azaldı (atılan işlemlerin bir kısmı kârlıydı), ama işlem başı
  R ve düşüş iyileşti.
- Kurulum kurulum: M1 Pazartesi %51,5 → %61,5, v1 %62,3 → %72,3, HL %55,6 → %64,3; H ve M2 golden aynı.
- **Motor henüz güncellenmedi** (Aykut isteyince): `algo_check` şimdi motorla araştırma arasında N-25'in attığı işlemleri fark olarak gösterir.

## Adım 33: algoritma eski veride, hiç görülmemiş 2020–2023 (6 Ara 2026, Aykut: "eski veride algoritmayı test et")

Veri: Binance BTCUSDT perp 5m 2020-01 … 2023-11 (`signals/data/old_perp.py`, 47 aylık arşiv, 19 MB, Binance SHA-256'sıyla doğrulandı,
araştırma verisiyle çakışan 4 günde birebir aynı; ayrı klasör `binance_perp/BTCUSDT_old/`). Metrics (OI, büyük / bütün hesap oranı) 2020-09'dan,
funding 2020'den yereldeydi. Algoritma (C, N-25 dahil) **hiç değiştirilmeden**; eşikler araştırma yıllarındaki gibi. Kod:
`sources/step33_old_data.py` → `reports/adim33-eski-veri.md`. Aynı çalıştırmada araştırma dönemi önceki sonuçla birebir aynı çıktı.

| dönem | C: işlem · kazanma · R | kasa · düşüş (risk %1,52) | B (N-25 yok) | süzgeçsiz |
|---|---|---|---|---|
| **eski veri 09.2020 – 11.2023** | 273 · %50,4 · +24,6R | 1.292 $ · %22,2 | 371 · %48,6 · +17,2R | 590 · %44,8 · +4,3R |
| 09.2020 – 2021 | 114 · %51,5 · +6,5R | 989 $ · %18,1 | %48,5 · −3,3R | %44,4 · −8,3R |
| 2022 | 116 · %49,0 · +8,8R | 1.201 $ · %17,1 | %46,3 · +2,0R | %45,9 · +9,7R |
| 2023 (11 ay) | 43 · %51,3 · +9,3R | 1.088 $ · %16,0 | %55,1 · +18,5R | %43,9 · +2,9R |
| araştırma son 3 yıl | 253 · %62,9 · +102,9R | 7.072 $ · %10,9 | | |

- **Görülmemiş veride algoritma hâlâ artıda ama çok daha zayıf:** kazanma %50, işlem başı +0,09R (araştırmada +0,41R), en büyük düşüş %22.
  Araştırma rakamlarının büyük kısmı o 3 yıla uyumdan geliyor.
- **Süzgeçler eski veride de işe yarıyor:** süzgeçsiz %44,8 · +4,3R → B %48,6 · +17,2R → C %50,4 · +24,6R. N-25 de eski veride kazanmayı
  1,8 puan, R'yi +7,4 artırdı (ama 2023'te tersine).
- Kurulumlar: M1 Pazartesi %56 · +12,0R ve HL +7,8R tutuyor; M2 golden %54 · +4,2R zayıf; **v1 %37,5 · −0,7R ve H %46 · +1,2R
  (araştırmanın en güçlü iki kurulumu) eski veride çalışmıyor.** Short +21,8R, long +2,8R.
- Bundan sonra her yeni kural iki sınavdan geçmeli: araştırma yılları VE eski veri.

## Adım 34: v1 ve H eski veride neden çalışmıyor (6 Ara 2026)

`sources/step34_v1h_why.py` → `reports/adim34-v1-h-neden.md`.
- **Asıl sinyal eski veride zayıf, süzgeçten bağımsız:** süzgeçsiz v1 eski 168 · %42 · +4,6R (araştırma 138 · %54 · +51,4R); süzgeçsiz H eski
  136 · %36 · −21,6R (araştırma 102 · %56 · +41,3R). Yıl yıl: v1 2021 artı, 2022 sıfır, 2023 eksi; H 2020, 2021, 2023 eksi, 2022 artı;
  2024–2026 ikisi de her yıl artı. v1 ve H bu 3 yılın tablosunda bulunmuştu; gücün çoğu o yıllara özgü görünüyor.
- **Büyük hesap süzgeci eski veride başka davranıyor:** sabit eşik 1,351, oran ise eski yıllarda daha düşük (ortanca 1,41 / 1,43; araştırmada
  1,86 / 1,78) → eski veride sinyallerin %65–69'unu atıyor (araştırmada %24–29); 2020–2021'de neredeyse hepsini (v1'in 2021'deki +12,9R'lik
  sinyalleri dahil). Düzey eşiği kayan bir seride sağlam değil; göreli eşik (kendi yakın geçmişine göre) denenmeli.
- **Tek bir piyasa koşulu iki dönemde de açıklamıyor:** trend, 30 gün getiri, oynaklık, stop genişliği, funding, saat; eski veride iyi olan
  dilimler araştırmada iyi değil ya da tersi. Tek istisna H'de "son 30 gün ≤ −%4": eski 13 · %92, araştırma 22 · %68 (az örnek).
- **Kapanış:** eski veride işlemlerin %53–54'ü tam stop (araştırmada %28 / %39); çıkış yönetimi değil, giriş yanlış.

## Adım 35: göreli büyük hesap süzgeci ve kurulum ağırlıkları (6 Ara 2026, Aykut: "ikisini birden yap")

`sources/step35_relative_weights.py` → `reports/adim35-goreli-agirlik.md`; göreli süzgeç `filters.ls_top_low` (oran ≤ kendi son 30 gününün alt
üçte biri), `combine4` varyant **D** (seçenek olarak duruyor; varsayılan C değişmedi). Her satır her dönemde bugünkü algoritmanın düşüşünde.

| | eski veri: kazanma · R · kasa | son 3 yıl: kazanma · R · kasa | son yıl: kazanma · R · kasa |
|---|---|---|---|
| C (sabit eşik), bugünkü ağırlık | %50,4 · +24,6R · 1.292 $ | %62,9 · +102,9R · 7.072 $ | %63,6 · +38,8R · 2.172 $ |
| C, v1 / H 1,0 | aynı · 1.387 $ | aynı · 6.762 $ | aynı · 2.106 $ |
| C, hepsi eşit | aynı · 1.387 $ | aynı · 6.711 $ | aynı · 2.085 $ |
| D (göreli eşik), bugünkü ağırlık | %46,5 · +10,5R · 965 $ | %64,7 · +103,9R · 9.346 $ | %67,8 · +36,6R · 2.296 $ |

- **Göreli eşik reddedildi:** araştırmada iyileştiriyor ama eski veride kötüleştiriyor (H eski 57 · %32 · −11,5R). Sabit eşiğin eski yıllarda
  sinyallerin çoğunu atması kazara koruyucuydu: attığı 2020–2021 H sinyalleri zaten kötüydü.
- **Ağırlık:** v1 / H'yi 1,0'a indirmek eski veride kasayı +%7 artırıyor, araştırmada −%3–4 azaltıyor (aynı düşüşte). Küçük bir takas;
  karar Aykut'ta.

## Adım 36: trap (sıkışan pozisyon) ölçümü (6 Ara 2026, Aykut: "açılan poz büyüklüğüne göre tepki ve başarı; scalp / standart / whale")

Tanımlar `signals/rules/TRAPS.md` (sonuçlara bakılmadan); kod `sources/traps.py` (testler `tests/test_traps.py`), `sources/step36_traps.py` →
`reports/adim36-trap.md`; olaylar `data/work/trap-olaylari.pkl`. Veri: Binance OI + agresör akışı 2020-09'dan; Bybit BTCUSDT OI
(`signals/data/bybit_oi.py`, Bybit API, 2023-11-20'den, 320.315 satır, eksiksiz).
- Yöntem: her 5m mumda OI artışı agresör tarafına (yeni short / long), azalış kapanışa; stok %0,25'lik fiyat dilimlerinde, 14 günde söner;
  %2,5'lik bölgeler (iki ızgara); 15m kapanışı short bölgesinin üstüne çıkınca short trap → long (aynası long trap → short). Büyüklük =
  sıkışan / toplam OI; kategoriler keşiften: scalp ≥ %1,18, standart ≥ %3,02, whale ≥ %5,19. Stop bölge ortası (~%1,4), 3 gün.
- **Sonuç: bu tanımla trap anı rastgele andan ayırt edilmiyor.** 8.369 trap (2020–2026). 1,5R başarısı her dönemde ve her kategoride
  "her an" kontrolünün ±5 puan içinde, z hep < 2; tepki (ortalama lehte hareket) de aynı. Büyüklükle tutarlı bir artış yok: whale eski veride
  biraz iyi (+2 / +4), araştırma yıllarında az örnekli ve karışık. Bybit eklemek, bölge %2 / %3, ömür 7 / 30 gün sonucu değiştirmiyor.
- Sınırlar: pozisyonlar tahmin (OI + agresör); Bybit'in akış yönü Binance'ten; tetik yalnız "bölgeden çıkış" (önce aşağı kırıp geri alma şartı yok).

## Adım 37: trap ölçümü Bybit BTCUSD.P'de + Hyperliquid toplayıcı (6 Ara 2026, Aykut: "betiği yap; Hyperliquid'e ayrı bak; biz Bybit BTCUSD.P'den bakıyoruz")

- **Bybit BTCUSD.P** (`sources/step37_traps_bybit.py` → `reports/adim37-trap-bybit.md`): kendi 5m mumu, kendi agresör akışı ve kendi OI'si
  (USD kontrat; `signals/data/bybit_oi.py BTCUSD`, 320.320 satır, 2023-11-20'den, eksiksiz), tanımlar Adım 36 ile aynı. 3.568 trap.
  **Sonuç Binance ile aynı: trap anı rastgele andan ayrılmıyor** (scalp ve üstü: keşif −1 / +2, son yıl 0 / −1 puan; bölge %2 / %3 aynı).
  Tek tutarlı hücre "long trap → short, standart": keşif +9 (z 2,0, 109), son yıl +6 (50); Binance'te aynı hücre tutarsız (−5 / −1 / +4) → aday bile değil.
- **Hyperliquid** (`signals/data/hl_collect.py`, testler `tests/test_hl_collect.py`): geçmişi ücretli (S3, indiren öder) olduğu için bugünden
  toplanır: her BTC işlemi iki hesabıyla (gzip, günde ~20 MB), dakikada bir OI / funding / fiyat, 5 dakikada ≥ 1 M $ işlem yapan ya da
  ≥ 1 M $ pozisyon tutan hesapların tam pozisyonu (yön, giriş, tasfiye fiyatı, kaldıraç; 30 dakikada bir yeniden). 6 Ara'da 75 + 90 sn
  denendi (testteki ilk dosya düz `2026-12-06.csv`, ikinci denemede eşik 50 bin $ idi: `positions.csv`'nin ilk 5 satırı küçük hesaplar).
  Sürekli açık kalmalı (ayrı terminal). 1–2 ay veri birikince trap ölçümü gerçek pozisyonlarla yapılır.

## Adım 38: trap, ikinci tanım "önce kırılım, sonra geri alma" (6 Ara 2026, Aykut: "önerini dene")

Tanım TRAPS.md'de sonuçlardan önce yazılmıştı: short trap = short bölgesinin altına 15m kapanış, sonra 24 saat içinde üstüne kapanış → long
(aynası long trap → short). Gerisi Adım 36/37 ile aynı. Kod `sources/traps.py` (`mode="reclaim"`, test `test_reclaim_needs_the_break_first`),
`sources/step38_traps_reclaim.py` → `reports/adim38-trap-geri-alma.md`; olaylar `data/work/trap-geri-alma.pkl`.
- Olay: Binance 2.827 (2020–2026), Bybit BTCUSD.P 987 (2023–2026).
- **Sonuç: bu tanım da rastgele andan ayrılmıyor.** Büyüklükten bağımsız, 1,5R başarısı kontrole göre: Binance eski veri +1 / +4 (long trap
  → short z 2,3), keşif −1 / +3, son yıl −1 / 0; Bybit keşif −4 / +3, son yıl +4 / −5. Büyüklükle tutarlı artış yok.
- Tek tekrar eden iz: **Bybit "long trap → short, standart"** Adım 37'de de artıydı; burada keşif +6 (35), son yıl +22 (12). Binance'te aynı
  hücre −12 (13) / +10 (4), eski veride +1 (111). Örnek çok az, Binance'te tutmuyor → aday değil, Hyperliquid verisiyle yeniden bakılacak.

## Adım 39: üçüncü tur kurallar N-29 … N-40, üç sınav (6 Ara 2026, Aykut: "trap şimdilik bırak, başka kurallara bak")

Kurallar `rules/RESEARCH_RULES.md`'de sonuçlardan önce yazıldı (mum şekli, bacak, kurulumlar arası etki, büyük rejim). İlk kez üç sınav:
keşifte |z| ≥ 1,5, son yılda ≥ 5 puan, eski veride (2020–2023) ≥ 3 puan, aynı tarafta. İşlemler: araştırma algoritması C, 2020'den bugüne
(`data/work/algo-trades-C-2020.pkl`). Kod `sources/step39_new_rules3.py` → `reports/adim39-yeni-kurallar-3.md`.
- **Yalnız N-36 geçti:** son 24 saatte algoritma ters yönde karar verdiyse işlem daha iyi (keşif %82 / %59, son yıl %86 / %61, eski veri
  %64 / %48; n 29 / 8 / 34).
- Keşifte güçlü görünen N-34 (hızlı bacak, z −2,9) ve N-40 (hacim patlaması, z −2,5) son yılda ve eski veride tutmadı: tek sınav yetmezdi.
- N-25'i yalnız v1 / M1'e daraltmak reddedildi: eski veride fitil H, M1 ve M2 golden'da da kötü.

## Adım 40: N-36 × 1,5 kasa provası (6 Ara 2026)

`sources/step40_opposite_signal.py` → `reports/adim40-ters-sinyal.md`. Aynı en büyük düşüşte kasa: son 3 yıl 7.072 → **8.715 $** (+%23),
son yıl 2.172 → **2.305 $** (+%6), eski veri 1.292 → **1.446 $** (+%12). Şans: 12 rastgele denemeden 1 / 2 / 0'ı geçti. Kazanma oranı
değişmez (büyüklük kuralı). **Kabul kararı Aykut'ta.**

## Adım 41: N-36 kabul, araştırma toplamında (6 Ara 2026, Aykut: "N-36 kabul, araştırma toplamına ekle")

`combine4.algorithm_trades` varsayılanı artık **E** = C + N-36 (`filters.opposite_recent`, `OPP_BOOST` 1,5, `OPP_WINDOW` 24 saat; test
`tests/test_filters_wick.py`). Yalnız büyüklük değişir; işlemler C ile aynı (doğrulandı). `sources/step41_opposite_accept.py` →
`reports/adim41-ters-sinyal-kabul.md`. Kasa 1.000 $, bugünkü risk %1,52 × kurulum ağırlıkları:

| dönem | işlem · kazanma | R | kasa (en büyük düşüş) | C'nin düşüşünde |
|---|---|---|---|---|
| son 3 yıl | 253 · %62,9 | +102,9 → **+119,4R** | 7.072 $ (%10,9) → **8.576 $** (%10,7) | 8.715 $ |
| son 1 yıl | 74 · %63,6 | +38,8 → **+42,9R** | 2.172 $ (%10,9) → **2.288 $** (%10,7) | 2.305 $ |
| eski veri | 273 · %50,4 | +24,6 → **+34,8R** | 1.292 $ (%22,2) → **1.436 $** (%23,1) | 1.446 $ |

Motor değişmedi (yalnız istenince). `algo_check` artık E ile karşılaştırır: büyüklük farkları N-36'dan gelir.

## Adım 42: dördüncü tur araştırma kuralları N-41 … N-52 (6 Ara 2026)

Aykut: "dördüncü tur kurallara bak." 12 kural sonuçlardan önce yazıldı (`signals/rules/RESEARCH_RULES.md`): 4h / 1d RSI uçta, yuvarlak
sayı, ay dönümü, OI'siz ters hareket, sönen hacim, sinyal mumunda akış lehte, ikinci test, gün kapanışı, kurulum sıcak, OI birikimi,
200 günlük ortalamadan uzak. Sınav üçüncü turla aynı (keşif |z| ≥ 1,5; son yıl ≥ 5 puan; eski veri ≥ 3 puan, aynı tarafta).
`sources/step42_new_rules4.py` → `reports/adim42-yeni-kurallar-4.md`. **Hiçbiri geçmedi; algoritma değişmedi (E).** En ilginç: N-51 OI
birikimi keşifte fark yok, son yıl ve eski veride "var" tarafı +17 / +13 puan iyi; sonuca bakılarak görüldüğü için kabul edilmedi.

## Adım 43–44: beşinci tur araştırma kuralları N-53 … N-64 (6 Ara 2026)

Aykut: "beşinci tur kurallara bak." Bu tur yalnız tutan iki alanda: mumun şekli ve kurulumların birbirine etkisi; 12 kural sonuçlardan
önce yazıldı (`signals/rules/RESEARCH_RULES.md`). Adım 43 (`sources/step43_new_rules5.py` → `reports/adim43-yeni-kurallar-5.md`): üç
sınavı yalnız **N-54 küçük gövde** (sinyal mumunun gövdesi aralığının ≤ %25'i) geçti: keşif %78 / %59 (z +2,0), son yıl %71 / %62,
eski veri %57 / %49. Adım 44 (`sources/step44_small_body.py` → `reports/adim44-kucuk-govde.md`), E'nin üstüne × 1,5, aynı düşüşte:
son 3 yıl 8.576 → 9.482 $ (şans 2/12), son yıl 2.288 → 2.388 $ (4/12), eski veri 1.436 → 1.396 $ (6/12). **Eski veride kasa düştü,
geçmedi; algoritma değişmedi (E).**

**Düzeltme (Aykut, 6 Ara):** eski veri (2020–2023) sağlıklı değil, kabul sınavından çıktı; ölçüt son 3 yıl + son 1 yıl. Bu ölçütle N-54
(küçük gövde × 1,5) geçiyor: son 3 yıl 9.482 $, son yıl 2.388 $ (E: 8.576 / 2.288 $, aynı düşüşte). Kabul bekliyor.

## Adım 45: eski veri yüzünden elenenlere yeniden bakış (7 Ara 2026)

Aykut: "şuana kadar elediğin kuralları gözden geçir, sırf eskide başarısız diye; sonra başarı oranına ve R oranına etkisi pozitifse
bakarız." Yalnız eski veri yüzünden elenen üç karar bulundu (3.–5. turun diğer kuralları zaten keşif ya da son yıl sınavında kalmıştı;
1.–2. turda eski veri kullanılmadı). `sources/step45_recheck.py` → `reports/adim45-yeniden-bakis.md`; `combine4.algorithm_trades`'e
`wick_on` (N-25'in uygulandığı kurulumlar) ve `opposite` (N-36 her varyantta) seçenekleri eklendi, varsayılan E değişmedi.

| aday | son 3 yıl: kazanma · R · kasa (E'nin düşüşünde) | son 1 yıl: kazanma · R · kasa | sonuç |
|---|---|---|---|
| E (bugün) | %62,9 · +119,4R · 8.576 $ | %63,6 · +42,9R · 2.288 $ | — |
| D + N-36 (göreli büyük hesap eşiği) | %64,5 · +119,3R · 10.636 $ | %67,8 · +39,0R · 2.347 $ | kazanma ↑, R ↓ (son yıl −3,8R) |
| N-25 yalnız v1 ve M1'de | %62,3 · +124,5R · 8.702 $ | %61,6 · +38,6R · 2.206 $ | kazanma ↓ → olumsuz |
| N-54 küçük gövde × 1,5 | %62,9 · +141,2R · 9.482 $ | %63,6 · +50,6R · 2.388 $ | **olumlu** (yalnız büyüklük, R ↑) |

## Adım 46: N-54 kabul, araştırma toplamında (7 Ara 2026)

Aykut: "N-54 kabul, araştırma toplamına ekle." `combine4` varsayılanı artık **F = E + N-54** (`filters.small_body`, `BODY_MAX = 0,25`,
`BODY_BOOST = 1,5`; sinyal mumu H / HL'de 1h, diğerlerinde 15m; N-36 ile birlikte × 2,25). İşlemler E ile aynı (doğrulandı), işaretler
Adım 43 ile aynı (47 işlem). `sources/step46_small_body_accept.py` → `reports/adim46-kucuk-govde-kabul.md`:

| dönem | işlem · kazanma | R: E → F | kasa %1,52: E → F (düşüş) | F, E'nin düşüşünde |
|---|---|---|---|---|
| son 3 yıl | 253 · %62,9 | +119,4 → **+141,2R** | 8.576 $ (%10,7) → **10.117 $** (%11,2) | 9.482 $ |
| son 1 yıl | 74 · %63,6 | +42,9 → **+50,6R** | 2.288 $ (%10,7) → **2.443 $** (%11,2) | 2.388 $ |

Motor değişmedi (yalnız istenince). `algo_check` artık F ile karşılaştırır.

## Adım 47: provada olmayan maliyetler ve motorun bugünkü kodu (7 Ara 2026)

Aykut: "2 ve 3 ayrı ayrı çalıştır." `combine4` işlemlerine `riskPct` (stop mesafesi, girişin %'si) eklendi.

**(2) Maliyetler** (`sources/step47_costs.py` → `reports/adim47-maliyetler.md`; F, %1,52 risk): funding (bütün pozisyon, üst sınır) ve
kayma (piyasa girişi + stop çıkışı; normal %0,02 / %0,05, kötü %0,05 / %0,15).

| durum | son 3 yıl: kazanma · R · kasa (düşüş) | son 1 yıl |
|---|---|---|
| prova | %62,9 · +141,2R · 10.117 $ (%11,2) | %63,6 · +50,6R · 2.443 $ |
| + funding | %62,9 · +145,4R · 10.919 $ | +51,6R · 2.497 $ |
| + kayma normal | %62,9 · +136,2R · 9.297 $ (%12,0) | +49,0R · 2.376 $ |
| + kayma kötü | %62,4 · +127,3R · 8.019 $ (%13,3) | +46,3R · 2.263 $ |
| + funding + kayma normal | %62,9 · +140,3R · 10.034 $ | +50,1R · 2.429 $ |
| + funding + kayma kötü | %62,4 · +131,4R · 8.656 $ (%12,6) | +47,4R · 2.314 $ |

Funding işlemlerin çoğu short olduğu için gelir (short −0,022R / işlem, long +0,007R maliyet). Dokunulup dolmayan limit emirler ölçülmedi.

**(3) Motorun bugünkü kodu** (`live/algo_check.py` → `reports/canli-prova-karsilastirma.md`): canlı kod (`live/algo.py`) son 3 yıl
**7.689 $** (düşüş %11,2), son yıl 2.162 $ (%10,8); araştırma (F) 10.117 / 2.443 $. Eşleşen işlemlerde R farkı ≤ 0,011R (işlem yönetimi
aynı); fark motorda olmayan kurallardan: N-25 yok (canlı v1 70 işlem / araştırma 47, M1 74 / 54, H 71 / 66, HL 18 / 14), N-36 ve N-54
büyütmesi yok.

## Adım 48: kabul edilen kurallar motorda; N-36'da gelecekten bilgi (7 Ara 2026)

Aykut: "kabul edilen kuralları motora taşı." Taşımadan önce bulunan hata: N-36, M2 golden işleminin "karar" anını bacağın onaylandığı mum
sayıyordu; M2 ise limit emirle, medyan 13,6 saat sonra doluyor. Araştırma, henüz dolmamış (o an işlem olduğu bilinmeyen) bir M2'yi ters
sinyal saydı; M2 long'un sonradan dolması fiyatın düştüğü demek, yani aynı aralıktaki short zaten kazanıyordu. Düzeltme: `combine4`
işlemlerinde `opened` (işlemin açıldığı an; M2'de ilk dolum mumunun kapanışı), `filters.opposite_recent` onu kullanır.

| | büyütülen işlem (son 3 yıl) | kazanma | E'ye etkisi (aynı düşüşte), son 3 yıl / son yıl |
|---|---|---|---|
| N-36, eski (sızıntılı) tanım | 37 | %82,4 | 7.072 → 8.715 $ / 2.172 → 2.305 $ |
| N-36, dürüst tanım (N-54 ile birlikte) | 37 (28'i farklı işlem) | %63,6 (ortalama %62,9) | 8.843 → 8.794 $ / 2.379 → 2.350 $: **katkı yok** |

N-54 N-36 olmadan da tutuyor (C → C + N-54, aynı düşüşte): son 3 yıl 7.072 → 8.125 $, son yıl 2.172 → 2.317 $ (şans 3/12, 3/12).

**Motor** (`live/algo.py`, canlı döngü `run_v1.py` aynı `build`'i kullanır): N-25 bütün kurulumlarda (`filters.wick_drop`), N-54 × 1,5
(`filters.small_body`); sinyal mumu araştırmadakiyle aynı (v1 / M1 15m karar mumu, H / HL 1h, M2 bacağı onaylayan 15m mum). N-36
taşınmadı. Araştırmada motorun kuralları = `combine4` varyant **G** (C + N-54). `python -m signals.live.algo_check G`: canlı kod son 3 yıl
**8.895 $** (düşüş %11,2) / araştırma 8.843 $; son yıl 2.353 / 2.379 $; v1 / H / HL / M1 işlemleri birebir eşleşiyor (v1'de canlıda 1 fazla),
eşleşenlerde R farkı ≤ 0,011R. Testler 775. Motor açılmadı.

## Adım 49: N-36 araştırmadan çıktı; bütün kuralların zamanlama denetimi (7 Ara 2026)

Aykut: "N-36'yı araştırmadan da çıkar; diğer kuralları da kontrol et, eksik-yanlış var mı." `combine4` varsayılanı **G** (C + N-54).

**Kesik veri testi** (`live/leak_check.py` → `reports/sizinti-kontrol.md`): `algo.build` bütün veriyle ve 8 rastgele anda kesilmiş veriyle
(5m mum, funding, OI, büyük hesap oranı) çalıştırıldı; kesime kadarki 106–452 planın **hepsi aynı** (giriş, stop, adımlar, büyüklük).

**Kodu okuyarak bulunan, testin göremediği iki zamanlama** (`sources/step49_audit.py` → `reports/adim49-denetim.md`):
1. M2 golden'ın ×2'si (Adım 18) uyumsuzluğu **dolum mumunda** okuyordu: o mum kapanınca bilinir, limit emir ise o mumun içinde dolmuştu;
   büyüklük önceden belirlenmek zorunda. Sızıntı kazandırmıyordu, tersine: ×2 kalkınca aynı düşüşte kasa son 3 yıl 8.843 → 9.962 $,
   son yıl 2.379 → 2.491 $. **Kaldırıldı** (araştırma `m2_div="none"`, motor `G["div"] = False`).
2. Binance 5m OI'si damgası t olan değer, t'de BAŞLAYAN 5 dakikanın işlemini izliyor (|ΔOI|–hacim korelasyonu o mumla 0,57, t'de biten mumla
   0,49): değer ~5 dk sonra bilinir. HL'nin "OI fiyatla düştü" şartı onu karar anında okuyordu. **Düzeltildi** (motor
   `algo.OI_KNOWN_AFTER = 5 dk`, araştırma `oi_lag="5min"`): HL son 3 yıl 14 işlem %64 → %57 (1 işlem kayba döndü). Büyük hesap oranı
   sinyal mumunun AÇILIŞINDA okunuyor (karardan 15 dk / 1 saat önce): sorun yok.

Sonuç (ikisi birlikte, %1,52 risk): son 3 yıl 253 işlem · %62,5 · +118,4R · **8.357 $** (düşüş %11,5); son yıl 74 · %63,6 · +45,9R ·
**2.385 $**. Motor (`algo_check`): son 3 yıl **8.398 $**, son yıl 2.357 $; işlemler birebir eşleşiyor (v1'de canlıda 1 fazla: araştırma
verinin son 300 mumundaki sinyali almıyor), eşleşenlerde R farkı ≤ 0,011R. Testler 775.

**Aday (kabul edilmedi):** M2 ×2'yi dolumdan ÖNCEKİ kapanmış mumun uyumsuzluğuyla vermek (emir dururken bilinir): aynı düşüşte son 3 yıl
11.029 $, son yıl 2.575 $ (×2 yokken 9.962 / 2.491 $). Sonuca bakılarak bulunan yeni bir kural; ayrı adım olarak Aykut'un kararı.

## Adım 50: M2 golden ×2, dolumdan önceki kapanmış mumdaki uyumsuzlukla (7 Ara 2026)

Aykut: "bu dediğini sına." `sources/step50_m2_before.py` → `reports/adim50-m2-once.md`; `combine4.algorithm_trades(m2_div="before")`.
İşlemler aynı, yalnız büyüklük; uyumsuzluk mumu her işlemde dolumdan önce kapanıyor, bacak onayından önce değil (doğrulandı).

| dönem | bugün (G): R · kasa (düşüş) | ×2 önceki mum: R · kasa %1,52 (düşüş) | aynı düşüşte | ×2 alan M2 | ×2 almayan M2 | şans |
|---|---|---|---|---|---|---|
| son 3 yıl | +118,4R · 8.357 $ (%11,5) | +127,6R · 9.205 $ (%12,1) | 8.241 $ | 16 · %81 · +9,2R | 56 · %54 · +4,0R | 5 / 12 |
| son 1 yıl | +45,9R · 2.385 $ (%10,3) | +48,5R · 2.457 $ (%10,3) | 2.457 $ | 5 · %80 · +2,6R | 11 · %45 · −2,0R | 2 / 12 |

R iki dönemde de arttı, kazanma oranı değişmez; ama son 3 yılda en büyük düşüş %11,5 → %12,1, aynı düşüşte kasa biraz düşük
(8.241 / 8.357 $) ve 12 rastgele denemenin 5'i bunu geçiyor. Adım 49'daki 11.029 $ OI düzeltmesinden önceki hesaptı (düşüş yolu
değişti). **Kurala göre geçmedi; kabul edilmedi** (karar Aykut'ta).

**Adım 50 kabul (Aykut, 7 Ara):** "evet ekle, araştırmaya ve motora taşı." Araştırma `combine4` varsayılanı `m2_div="before"`; motor
`algo.build`'de M2'nin ×2'si `div_at(D, L5, G.fillTime - 15 dk)`. Para ağırlıklı kazanma (riske edilen paranın kazanan işlemlere giden
payı) son 3 yıl %64,5 → %65,4, son yıl %64,2 → %64,9; işlem sayısıyla kazanma aynı. `algo_check`: canlı kod son 3 yıl **9.274 $** (düşüş
%12,0) / araştırma 9.205 $ (%12,1); son yıl 2.430 / 2.457 $. Testler 775.

## Adım 51: motoru açmadan önce yeniden denetim (7 Ara 2026)

Aykut: "motoru açıcaz, öncesinde motor kurallarımız için tekrar recheck; eksik-yanlış varsa düzelt."
- Kesik veri testi güncel kodla (M2 ×2 önceki mum, OI 5 dk): 6 kesimde 305–450 planın hepsi aynı (`reports/sizinti-kontrol.md`).
- `algo_check`: motor = araştırma (son 3 yıl 9.274 / 9.205 $; işlemler birebir).
- Canlı döngü: yalnız kapanmış mumlar (`parse` kapanış zamanı < şimdi; `perp_frames.frame` oluşan mumu atar), veri araştırmayla aynı
  dosya + aynı borsa uç noktası; büyüklük `plan.size(risk_ref)` IQ'dan bağımsız %1,52 × ağırlık (araştırmayla aynı).
- **Hata bulundu ve düzeltildi:** Binance `futures/data/openInterestHist` ve `topLongShortPositionRatio` tek başına verilen
  `startTime`'ı yok sayıyor (en yeni satırları veriyor; denendi). `algo._extend` yalnız `startTime` gönderiyordu: kayıtlı veri (29 Kas)
  ile en yeni 500 satır arasında boşluk kalıyor, döngü aynı 500 satırı sonsuza kadar istiyordu (motor her geçişte takılırdı). Artık her
  istek `startTime` + `endTime` (500 satırlık pencereler, şimdiye kadar); test `tests/test_algo_extend.py`. `fundingRate` `startTime`'a
  uyuyor (sorun yok). `run_v1 once dry`: 12 sn, sorunsuz.
- Defter (`portfolio_db`): 1 kapalı gerçek işlem (H, 30 Kas, eski kurallarla) ve 7 "kaçırılan" (1'i açık H); hesap 1.016 $. Son tarama
  06.12 05:30: motor açılınca o andan bugüne yeni kurallarla "kaçırılan" doldurulur.
- Açık konu (hata değil): 30 Kas kararı "IQ'ya göre işlem başı risk %1–3" uygulanmadı; risk sabit %1,52 × ağırlık.
Testler 776.

## Motor açıldı: 1.000 $ temiz defter, IQ'ya göre risk (7 Ara 2026)

- **Yeni hesap** `algo-2026-12-07` (IQ 50, 1.000 $). Eski "demo" kayıtları silinmedi, artık okunmuyor. Kaçırılan işlemler de hesaba bağlandı (Alembic **0006**, `virtual_missed_trades.account_id`).
- **IQ'ya göre risk** (30 Kas kararı): tek işlemde en fazla `plan.iq_risk_cap` = IQ 0 → %1, IQ 100 → %3 (doğrusal; IQ 50 → %2 = 1.000 $'da 20 $). Algoritma IQ 100'de ayarlıydı; düşük IQ bütün kurulumları aynı oranda küçültür (IQ 50: ×2/3). Kurulumların ağırlıkları birbirine göre değişmez.
- IQ 50'de normal 1R:
  - v1, H, HL: %1,52;
  - M2: %0,82;
  - M1: %0,51.
- Kontrol: IQ 100 provası öncekiyle aynı (9.274 $ / 2.430 $). Canlı kodla 1.000 $ provası:

  | dönem | IQ 50 | IQ 100 |
  |---|---|---|
  | son 3 yıl (299 işlem, %60,2) | **4.557 $**, düşüş %8,1 | 9.274 $, düşüş %12,0 |
  | son 1 yıl (85 işlem, %61,2) | **1.833 $**, düşüş %6,8 | 2.430 $, düşüş %10,1 |

- Her işlem açılırken `plan.sizing` saklanır: IQ, tavan %/$, bu işlemin 1R'si %/$.
- **Defter sayfası** `signals/live/ledger_page.py` → `reports/canli-defter.html`. Her geçişte yazılır, kopyası `LEDGER_COPY_DIR`'e gider (İndirilenler). Sayfa dakikada bir yenilenir. Gösterdikleri:
  - kasa (açık işlemler dahil);
  - toplam kâr/zarar ($ ve %);
  - IQ ve 1R tavanı;
  - her işlem için TSİ giriş/çıkış saati, ilk ve şimdiki stop, hedefler (✓ alındı), teminat, pozisyon, kaldıraç, 1R, K/Z ve R;
  - kaçırılanlar.
- Motor 7 Ara 13:12 TSİ'de açıldı. İlk geçişte bir v1 short kaçırılan olarak işlendi (06:15, stop oldu, −1,05R; kasaya yansımaz).
- Testler 779.

## Sırada, motora GİRMEDİ: uyumsuzluk şartı W96 + birleşik kural (13 Ara 2026)

- **Karar (Aykut):** aktif motor değişmez; bu kural sırada bekler, ETH sınavı ve komşu pencere kontrolünden sonra bakılır. "Sepete ekle kalsın" yok.
- **Kural:** v1 / M2 / M1 planı ancak önünde aynı yönde bir uyumsuzluk varsa açılır: son 96 saatte, 1h tepe/dip adayında (mumun ucu o saatin o ana
  kadarki ucu ve önceki saatin ucunun ötesinde) 15m / 30m / 45m / 1h'den birinde **aynı mumda RSI ve CVD** uyumsuzluğu, fiyat o ucu geçmemiş.
  **Birleşik** hali: ya bu, ya da M2/M1'in kendi x2'si (dolumdan önceki 15m mumda RSI veya CVD uyumsuzluğu). H ve HL bu şartı zaten sağlıyor.
- **Prova (IQ 100, 1.000 $):**

  | | bugünkü motor | W96 | birleşik |
  |---|---|---|---|
  | 3 yıl | 299 işlem, %60,2, +114,7R, 9.274 $ | 199, %66,3, +114,4R, 8.888 $ | 216, %66,7, +131,2R, 10.495 $ |
  | son 1 yıl | 85, %61,2, +38,8R, 2.430 $ | 60, %66,7, +42,0R, 2.455 $ | 65, %66,2, +45,2R, 2.543 $ |

- W96 tek başına 3 yılda R'de ölçütü 0,3R ile ıskalıyor; birleşik kural ölçütü geçiyor ama 96 saat ve "kendi x2'si" aynı veride seçildi (iyimser olabilir).
- Canlı kontrol: 225 planın 225'inde veriyi karar anında kesince aynı sonuç (`div_w96.py`). Veri: `veri-2026-12-12/uyumsuzluk-*.json`.
- Kalan sınavlar: ETHUSDT'de (kurallar orada hiç seçilmedi), komşu pencereler (48 / 72 / 120 saat).
- **ETH sınavı ve komşu pencereler (13 Ara, aynı gün; `veri-2026-12-12/eth-sinav.json`):**
  - BTC'de birleşik kural 48 / 72 / 96 / 120 saatin hepsinde ölçütü geçiyor (3 yıl %65,4–66,7, +117,6…+131,2R, 9.758–10.495 $; son 1 yıl %65,2–66,7). 1. yılda R hepsinde biraz düşük.
  - ETHUSDT'de bugünkü kurallar tutmuyor: 3 yıl 443 işlem, %47,6, +2,9R, 796 $ (düşüş %44,5). v1 (−12,7R) ve H (−1,9R) ETH'de kaybettiriyor; M1 (%71) ve HL tutuyor.
  - Uyumsuzluk şartı ETH'de de M2'yi (%48 → %55, +5,8 → +16,0R) ve M1'i iyileştiriyor: şartın kendisi başka piyasada da çalışıyor.
  - BTC + ETH tek kasa: kazanma ve kasa BTC tek başınadan kötü (bugünkü 6.952 $, birleşik 8.927 $, düşüş %31). Bugünkü kurallarla ETH eklenmez.
- **ATR stop denemesi (13 Ara; `veri-2026-12-12/atr-stop.json`): RED.** v1 / H / HL'de sabit % stop payı yerine "sabit % x m x ATR14% / BTC'nin
  1.–2. yıl medyan ATR%'si" (15m 0,308, 1h 0,658), m = 0,75 / 1 / 1,25 / 1,5. BTC'de her m'de kazanma oranı, R ve kasa sabit %'den düşük
  (3 yıl %57,3–58,4, 4.218–7.462 $; birleşik kuralla en iyisi x0,75: %63,3, 8.456 $ < sabit % + birleşik 10.495 $). ETH'de v1 yine kaybettiriyor
  (−11…−36R): v1'in ETH'deki sorunu stop genişliği değil. Sabit % stop kalıyor.
- **Yuva kapasitesi 2 (13 Ara; `veri-2026-12-12/yuva-2.json`), sırada, motora girmedi:** birleşik kural + yalnız H'de yuva 2 → 3 yıl 265 işlem,
  %65,3, +150,2R, 15.779 $ (düşüş %15,6, kayıp serisi 8); son 1 yıl 79, %65,8, +56,1R, 3.297 $. v1/H/HL/M1'in hepsinde yuva 2: 274, %65,0,
  +156,2R, 17.408 $, düşüş %17,4. Fazladan açılan H'ler %59 kazanıyor; kasa artışının bir kısmı aynı anda daha çok risk. ETH'de H zaten
  kaybettirdiği için yuva 2 orada kötüleştiriyor (sınav bilgi vermiyor). Canlıya girerse `services/market.open_trade`'in tek-yuva kuralı da değişir.
- **Long tarafını genişletme (13 Ara; `veri-2026-12-12/long-genisletme.json`), temel = birleşik kural + H yuva 2 (265 işlem, %65,3, 15.779 $):**
  HL OI'siz (+21 işlem, %49, ~0R) ve HL funding ≤ %0,01 (OI'li: HL %39; OI'siz: 3 yılda +21R ama son 1 yılda longlar −6,4R) ve v1 long
  (74 işlem, %32, −17,4R) RED. **L4** (4h long, uyumsuzluk şartıyla) tek aday: 3 yıl 320 işlem, %61,9, +157,9R, 18.053 $, düşüş %12,7 (temelden
  az); son 1 yıl 3.332 $ (temel 3.297 $), L4 orada ~0R. ETH sınavında L4 +12,7R (%48). Kazanma oranını %62'ye indirdiği için %66 hedefiyle çelişiyor.
- **Birleşik kural denetimi (13 Ara; `veri-2026-12-12/birlesik-denetim.json`):** (1) bağımsız yeniden yazılmış kod (kendi mum, RSI, CVD,
  kural 1/2) 60 örnekte 60/60 aynı karar; (2) bugünkü motorun kendi işlemlerinde 6 yarım yılın 6'sında tutulanlar elenenlerden iyi
  (tutulan 136 işlem %70,6 +90,8R, elenen 83 işlem %43 −16,1R); (3) aynı sayıda işlemi rastgele elemek 200 denemenin hiçbirinde kuralın
  3 yıllık kazanma / R / kasasına ulaşmadı; (4) 2 kat masrafta da üstün (%61,1 / 8.462 $ ↔ %52,8 / 7.242 $); (5) parça çıkarma: işi CVD
  yapıyor (yalnız CVD ≈ tam kural), RSI çok az katkı; 1h tepe şartı son yılda +2,4 puan; tek dilim (15m ya da 1h) daha kötü.
- **%66'yı tutup işlem sayısını artırma (13 Ara; `veri-2026-12-12/ilk-kar-alma.json`), sırada:** v1 / H / HL / L4'ün ilk kâr alması 1,5R → 1,25R
  (%30, sonra stop girişe) + birleşik kural + H yuva 2: 3 yıl 269 işlem, %67,3, +142,4R, 13.146 $ (düşüş %15,8); son 1 yıl 80, %67,5, +50,5R,
  2.884 $; 1. yıl %59,0, 2. yıl %73,6. Yuva 2 hepsinde: 278 işlem, %67,3, 15.214 $ (düşüş %17,4); son 1 yıl %66,7. 1R'de kasa düşüyor
  (8.635 $), L4 eklenince kazanma %64'e iniyor. ETH sınavında da erken ilk kâr kazanma oranını artırıyor (%47,8 → %50,0 → %53,0).
  Katman fikri ve az işlem / çok kazanç listesi: `veri-2026-12-12/NOT-katmanlar-ve-az-islem-cok-kazanc.md`.
- **İlk kâr 1,25R önerisi geri çekildi** (Aykut: kâra geçen her işlemden pay kesiyor, işlem sayısı için kâr feda edilmez).
- **R / kâr alma sistemi (13 Ara; `veri-2026-12-12/r-sistemi.json`), birleşik kural, yuva 1, v1 / H / HL:** fiyat stoptan önce BTC'de
  işlemlerin %62'sinde 1R, %57'sinde 1,5R, %48'inde 2R, %34'ünde 3R, %21'inde 5R, %9,5'inde 8R, %3,5'inde 12R'ye gidiyor, 20R'ye hiç; medyan 1,9R.
  1h / 4h tepe-dipte açılanlar diğerlerinden belirgin uzağa gitmiyor (1h medyan 2,0R, değil 1,8R). 10 plan denendi: 1.–2. yılda da son yılda da en
  iyisi **1,5 / 3 / 6 / 12R (%20-20-30-30)**: 3 yıl 214 işlem, %66,8, +134,8R, 11.039 $ (bugünkü 1,5/3/5/8: %66,7, +131,2R, 10.495 $); her yıl
  bugünküyle aynı ya da iyi, ETH'de aynı (902 $ ↔ 905 $). Fark küçük: bugünkü plan zaten iyiye yakın. Sık kâr alan planlar (1,5/2/3/5, tek 2R)
  ve yalnız uzak hedefler (3/8, tek 3R / 5R: düşüş %20–28) daha kötü. Sırada, motora girmedi.
- **R sistemi denetimi (13 Ara, `veri-2026-12-12/r-sistemi-denetim.json`), birleşik kural tabanında, motora GİRMEDİ:**
  - v1/H/HL için 1,5/3/6/12 (20-20-30-30): 3y 214 işlem %66,8 +134,8R 11.039 $ (bugünkü merdiven 216 / %66,7 / +131,2R / 10.495 $). 5m mum, IQ 50 ve 2 kat masrafta da küçük fark aynı yönde.
  - Ama fark kanıtlanmadı: her plan tek başına (317 plan) ort. +0,048R, %95 güven aralığı [−0,011, +0,113] sıfırı içeriyor; yeni plan 7 yarım yılın yalnız 2'sinde (2026) iyi, 4'ünde kötü. Komşu ayarlar 10.250–12.580 $ arası dağınık (1,5/3/6/10: 12.580 $; 30-30-20-20: 10.250 $). İlk basamak 1,5R kalmalı (2R'de %59,8, 8.043 $). ETH'de fark yok. Sonuç: v1/H/HL merdiveni değiştirmek için yeterli kanıt yok.
  - **R oranları (not):** M2 hedefi (0,382) medyan 0,95R (çeyrekler 0,8–2,05); fiyat stop/süre bitmeden medyan 1,89R gidiyor (≥1R %71, ≥2R %48, ≥3R %40). M1: TP1 medyan 0,69R, TP2 2,78R, TP3 3,09R; fiyat medyan 1,68R gidiyor (≥1R %63, ≥2R %41, ≥5R %26). ETH: M2 medyan 1,48R, M1 1,0R.
  - M2'ye R merdiveni: kötü (M2 +44,6R → 22–43R, sistem kazanma %63–64). M2'nin 0,382 hedefi kalmalı.
  - **M1'e R merdiveni (1,5/3/6/12 ya da 1,5/3/5/8): aday.** M1 +6,0R → +14,9R, kazanma aynı (20/27); BTC'de her yıl iyi (y1 23,1→27,9R, y2 65,8→67,7R, y3 45,9→48,2R; 3y 11.039 → 11.804 $), ETH'de nötr (+14,6 → +15,5R). Örnek küçük (27 işlem).
- **İşlem sayısını artırma testleri (16 Ara, `veri-2026-12-12/islem-sayisi-log.txt`, `islem-sayisi-sistem.json`), birleşik kural tabanında, motora GİRMEDİ.** Kabul şartı: 3y ve son 1y kazanma ≥ %66, kasa ≥ 10.495 $, düşüş artmasın. **Hiçbiri geçmedi; motor adayı birleşik kural olarak kalıyor (216 işlem).**
  - Risksiz ikinci yuva (ikinci H ancak birincinin stopu girişte/kârdayken): H yuva 2 → 241 işlem, %64,7, +139,2R, 12.252 $, düşüş %12,7 (aynı); fazladan 30 işlem %50, +10,1R. H yuva 3: 249, %63,9, 12.320 $. Hepsi yuva 2: 247, %64,4, 12.029 $. (Eski risk şartsız yuva 2: 265, %65,3, 15.779 $, düşüş %15,6.) %66'yı tutmuyor; düşüşü artırmadan en çok işlem/kasa ekleyen bu.
  - H/HL'nin 30m ve 45m hali (ayar 1.–2. yılda seçildi, canlı kesim kontrolü 25/25 her birinde): H30m kendi yuvası 327 işlem %61,2 16.663 $ düşüş %18,2 (ETH −9,8R, düşüş %83); H45m (CVD-dilim) ortak yuva 236 / %64,8 / 10.252 $ (3. yıl %67,6); HL30m kendi yuvası 259 / %63,7 / 13.305 $ (3. yıl %56); HL45m ortak yuva 230 / %65,7 / 9.956 $ (1.–2. yılda seçildi, 3. yıl sınavında tek başına %26). Hepsi birlikte 482 / %56,8 / 26.098 $ / düşüş %31: hayır.
  - Katman notu: H30m tek başına 3 yılda 720 sinyal, %51 kazanma, +227R; H45m 407 sinyal, %50, +111R → "çok işlem, düşük oran, yüksek kâr" katmanı için aday (`NOT-katmanlar-ve-az-islem-cok-kazanc.md`).

## Adım 51 (16 Ara 2026, Aykut onayı): uyumsuzluk şartı (birleşik kural, W96) MOTORA GİRDİ
- Kod: `signals/live/div_gate.py` (Gate), `algo.build` sonunda v1 / M2 / M1 planlarını süzer; H ve HL'ye dokunmaz. M1 / M2 planlarının kanıtına `div` (kendi x2 uyumsuzluğu) eklendi. 45m dilimi `build` içinde 5m'den üretilir. Testler `tests/test_div_gate.py` (7; biri veri kesilince olayların değişmediğini sınar).
- Prova (motorun kendi kodu, `algo.year`): son 3 yıl IQ 100 216 işlem, %66,7, +131,2R, 10.494,81 $, düşüş %12,4 (araştırmayla birebir); IQ 50 4.945 $ (önce 4.557 $); son 1 yıl 65 işlem %66,2, IQ 50 1.889 $ (önce 1.833 $), IQ 100 2.543 $.
- Canlı geçiş süresi 3,4 sn (kural 0,3 sn). Canlı dönem (7–15 Ara) kontrolü: H 9 Ara ve H 11 Ara aynen; 10 Ara iki M2 LONG kendi uyumsuzluğuyla geçer; 15 Ara 04:15 M1 LONG (kendi uyumsuzluğu yok, 96 saatte dip olayı yok) kuralla açılmazdı.
- Sırada kalanlar (girmedi): M1'e R basamakları, risksiz H yuva 2, H30m katmanı.

## Adım 52 (23 Ara 2026, Aykut kararı): Elliott kurulumu (EW) MOTORA GİRDİ, kazanma oranı ölçütüne istisna
- Kod: `signals/live/elliott.py`; `algo.build` uyumsuzluk kapısından sonra ekler (kendi 15m RSI uyumsuzluğu var, kapıdan geçmez). 1h'te onaylanan
  4. dalgadan sonra 5. dalga yönüne giriş, stop 4. dalganın %0,5 ötesi, 100 saat süre.
- Prova (motorun kendi kodu, 27 Kas 2026'ya kadar, yalnız komisyon; düşüş kapanan işlemlerden):

| | EW'siz | EW ile |
|---|---|---|
| 3 yıl işlem / kazanma / R | 216 / %66,7 / +131,2 | 243 / **%65,4** / +145,0 |
| 3 yıl kasa IQ 50 / 100 | 4.945 / 10.495 $ | 5.612 / 12.575 $ |
| 3 yıl düşüş IQ 50 / 100 | %8,3 / %12,4 | %7,5 / %11,0 |
| son 1 yıl işlem / kazanma / R | 65 / %66,2 / +45,2 | 73 / **%65,8** / +52,8 |
| son 1 yıl kasa IQ 50 / 100 | 1.889 / 2.543 $ | 2.032 / 2.831 $ |

- **İstisna:** kabul ölçütü iki dönemde hem R'nin hem kazanma oranının artmasını ister. EW'de R ve kasa artıyor, kazanma oranı 3 yılda 1,3, son 1
  yılda 0,4 puan düşüyor; ölçüt geçilmedi. EW tek başına 27 işlem, %55,6, +13,8R (az işlem). Aykut kasa ve R artışı için yine de aldı.
- **Düzeltilen iki hata:** ilk sürüm 5. dalganın ucunu geleceğe bakarak biliyordu (sonuçları geçersiz, `eb7376d`); ikinci sürüm giriş saatine mumun
  açılışını yazdığı için canlı motor her sinyali kaçırılmış sayardı (`1e7fdc5`). `tests/test_elliott_entry.py` ikisini de yakalar.
- **5R'den sonra stop 3,5R'de (v1 / H / HL'de 3R): bilerek bırakıldı.** 3R ile 3 yılda EW +13,6R, motor 5.602 / 12.542 $; 3,5R ile +13,8R,
  5.612 / 12.575 $. Yalnız 2 işlem etkileniyor, fark önemsiz; onaylanan hali değiştirilmedi.
- `year*.json` ve `year3*.json` EW ile yeniden üretildi (24 Ara). Canlıya Ahmet'in dağıtımıyla girer.

## Adım 53 (24 Ara 2026, Aykut kararı): Elliott kurulumu (EW) MOTORDAN ÇIKARILDI
- **Neden:** Adım 52'den sonra yapılan sağlamlık sınavını geçemedi. Sonuç, seçilen ayara ve mumun başladığı dakikaya bağlı. EW tek başına, son 3 yıl:

| Değişen tek şey | İşlem | Kazanma | R |
|---|---|---|---|
| Hiçbiri (Adım 52 ayarı) | 27 | %55,6 | +13,8 |
| 1h mumları 15 dk kayık | 24 | %33,3 | −6,4 |
| 1h mumları 30 dk kayık | 28 | %39,3 | −2,5 |
| 1h mumları 45 dk kayık | 31 | %38,7 | −1,2 |
| zigzag 1,5 yerine 1,75 | 20 | %35,0 | −4,1 |
| ETH, aynı ayar | 17 | %35,3 | −4,4 |

- Kayma ve zigzag satırlarını iki taraf ayrı ayrı ölçtü, aynı çıktı; ETH bir kez ölçüldü. Rastgele girişle +13,8R ve üstü %3–5 çıkıyor.
- EW 89'daki canlı motora hiç girmedi. `algo.py`, `services/market.py`, `tests/test_market.py` ve `year*.json` Adım 51'deki haline (`c591c77`) döndü; EW'nin kodu ve testi silindi, geçmişte `d3eaf7f`'te duruyor.
- **Geçerli prova yine EW'siz motor** (27 Kas 2026'ya kadar, yalnız komisyon): 3 yıl 216 işlem, %66,7, +131,2R, IQ 50 / 100 4.945 / 10.495 $; son 1 yıl 65 işlem, %66,2, +45,2R, 1.889 / 2.543 $.
- Sonraki her yeni kurulum motora girmeden önce bu sınavdan geçer: komşu ayarlar, kaydırılmış mumlar, rastgele giriş, ETH.

## Sıradaki iş (16 Ara 2026, Aykut kararı)
Teslimden (26 Ara) önce motora değişiklik yok. Teslimden sonra ilk iş: M1 için R basamakları (%30 1,5R · %30 3R · %20 5R · %20 8R; fiyat hedefleri 0,69/2,78/3,09R yerine) tam sınavdan geçer: son 3 yıl VE son 1 yıl, toplam R ve kazanma oranı ayrı ayrı artmalı, BTC yıl yıl rapor, ETH yalnız sınav. Ön bulgu: M1 +6,0R → +14,9R (R sistemi denetimi). Risksiz ikinci yuva ve H30m katmanı beklemede (kazanma oranı %66'nın altında).
