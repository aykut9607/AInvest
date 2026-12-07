# SCF verisi ve YÖK tezleri Financial IQ'yu sınıyor

AInvest'in yedi profil alanının hepsini birlikte veren, hazır ve araştırmada kabul gören bir kişi düzeyi veri seti yok. Türk veri seti de, yabancı veri seti de yok. Projeye en yakın kaynak, ABD Merkez Bankası'nın (Fed) **Survey of Consumer Finances (SCF) 2025 Summary Extract** verisi. Ücretsiz, CSV olarak hemen indiriliyor ve hane başına aynı satırda gelir, aylık toplam borç ödemesi, toplam borç, likit varlık ve yatırım tutarını veriyor. Eksik iki alan var: aylık gider ve sabırsızlık. Gider SCF'deki bir değişkenden yaklaşık olarak türetilebilir. Sabırsızlık, CFPB Financial Well-Being anketinin zaman tercihi değişkenlerinden atanabilir ([SCF](https://www.federalreserve.gov/econres/scfindex.htm), [SCF değişken tanımları](https://www.federalreserve.gov/econres/files/bulletin.macro.txt), [CFPB kod kitabı](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf)). Türkiye'de en doğru kaynak TÜİK'in HBA/GYKA mikro verisi, ama 26 Kasım'a yetişmez: "araştırmacı" lisans mezunu sayılıyor, sistem pilot aşamada ve İÜC pilot listesinde değil. TCMB, BDDK, TÜİK bültenleri ve tezlerin frekans tabloları ise yalnızca kalibrasyon ve makullük kontrolü için işe yarar ([TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)). YÖK tezleri tarafında 40'tan fazla kayıt incelendi, 10'unun tam metni indirilip okundu. Bu tezler kişisel finansı neredeyse her zaman **gelir aralığı + Likert tutum ölçeği** ile ölçüyor. Kredi skorlama tezleri ise etiketli veriyle kara kutu modeller kuruyor. Tutar tabanlı, kural tabanlı ve açıklanabilir bir "finansal sağlık skoru" kuran Türk tezi bulunamadı. Bu AInvest'in hem farkı hem de en büyük açığı, çünkü skorun dışarıdan doğrulaması yok. Eşikler tarafında rezerv ayı ve taksit/gelir eşikleri literatürle uyumlu. Tasarruf eşiği (%20) hakemli Delphi çalışmasının iki katı, gider eşiği (%40) ise ondan çok sert. Gider faktörü tasarruf faktörüyle neredeyse aynı şeyi ölçüyor. Nominal TL ile tanımlı üç özel kuralın literatürde dayanağı yok. Bu raporun önerisi şu: perşembe toplantısına "tamamen sentetik" veriyle değil, **SCF'den türetilmiş ve Türk istatistikleriyle ölçeklenmiş yarı sentetik bir test kümesi**, bir duyarlılık analizi ve somut bir v2.1 önerisiyle gidin.

> **Yöntem ve sınırlılık notu.** `tez.yok.gov.tr` ve `acikbilim.yok.gov.tr` araştırma oturumunda erişilemedi (DNS hatası). Tezler üniversite açık erişim depolarından, tezden üretilmiş makalelerden ya da kaynakçalardan doğrulandı. **Hiçbir tezin YÖK Tez No'su doğrulanamadı.** Katalogdaki Tez No sütunu elle doldurulmalı. "Bulunamadı" ifadesi "yok" demek değil, çünkü YÖK'te anahtar kelimeyle doğrudan arama yapılamadı. Bazı Türk makro rakamları (GYKA, TCMB Finansal İstikrar Raporu, BDDK kart limitleri) basın haberlerinden geliyor ve tabloda öyle işaretli.

---

## 1. Yedi alanı birden veren veri seti yok, SCF beşini doğrudan veriyor

### Türk kaynakları: doğru olanı yavaş, hızlı olanı toplulaştırılmış

TÜİK mikro verisi iki gruba ayrılıyor. A grubu yalnızca Veri Araştırma Merkezlerinde ya da E-VAM üzerinden kullanılabiliyor. B grubu ise taahhütnameyle veriliyor ve yıl başına **665 TL**. Üniversiteler ücret muafiyetinin dışında. HBA için `hba_btc` (B grubu), GYKA için `gyka_kesit` ve `gyka_mikro_veri_panel` dosyaları listeleniyor. Protokoller şimdilik dört üniversiteyle pilot aşamada ve **İÜC listede yok** ([TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)). Yönerge eki "araştırmacı"yı "lisans öğrenimini tamamlamış kullanıcı" olarak tanımlıyor ve başvuru kurum onayıyla yapılıyor ([TÜİK yönerge eki](https://ec.europa.eu/eurostat/cache/metadata/Annexes/isoc_i_simsih2_tr_an_6.pdf)). Buradan çıkan sonuç: başvuruyu ancak Dr. Öğr. Üyesi Fatih Keleş yapabilir, o da pilot bittikten sonra. Bu yüzden TÜİK mikro verisi bu dönem için değil, tezin "gelecek çalışma" bölümü için doğru hedef. Türk akademisinde emsal de var. Güngör Parlakyiğit ve Özçiçek (2022), 2002–2013 HBA mikro verisiyle hane tasarrufunu sentetik panelle tahmin ediyor ([DergiPark](https://dergipark.org.tr/tr/download/article-file/2008819)). Bir KHAS doktora tezi ise 2003–2012 HBA verisiyle borçlanmanın tasarrufa etkisini inceliyor ([YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/639802?show=full)). Değişken adları (gelir, harcama, taksit, borç stoku, mevduat) resmî metaveriden **doğrulanamadı**.

Ücretsiz ve hemen erişilebilen Türk verisi toplulaştırılmış. Konut dışı borcu ya da taksiti olan hanelerin payı 2024'te **%56,8**. Bu ödemeleri "çok yük" olarak görenlerin payı **%12,5** ([bianet](https://bianet.org/haber/tuik-yayimladi-turkiye-nin-yuzde-60-i-borclu-278354), ikincil kaynak). Hanehalkı borcunun GSYH'ye oranı Kasım 2024'te **%9,30** ([TCMB Yıllık Rapor 2024](https://www3.tcmb.gov.tr/yillikrapor/2024/en/m-2-4/)), 2026'nın ilk çeyreğinde **%10,1** ([Dünya](https://www.dunya.com/ekonomi/hanehalki-borclulugu-artti-sirketler-dis-finansmana-yoneldi-haberi-826043)). Bu borç harcanabilir gelirin yaklaşık %25'ine denk geliyor ([Halk TV](https://halktv.com.tr/ekonomi/merkez-bankasi-ilk-ceyrek-raporunu-acikladi-borc-yuku-firladi-1045999h), ikincil kaynak). BDDK bülteni ([BDDK](https://www.bddk.org.tr/BultenAylik/tr/Home/Gelismis)) ve TBB Risk Merkezi ([Risk Merkezi](https://www.riskmerkezi.org/download/node/14735/field_raporlar_ekler/17196)) kalem bazında kredi ve kart dağılımı veriyor. Ama hiçbirinde satır düzeyinde veri yok. Global Findex Türkiye 2024 kişi düzeyinde, ancak borç ve birikimi tutar olarak değil evet/hayır olarak tutuyor. Üstelik **izinsiz yeniden dağıtılamaz** ([Findex koşulları](https://microdata.worldbank.org/catalog/7990/get-microdata)).

### Uluslararası kaynaklar: SCF açık ara önde

SCF 2025 sonuçları 9 Ekim 2026'da yayımlandı. Medyan aile geliri **82.200 $**. Borç ödemesi gelirin %40'ını aşan ailelerin payı %6,5'ten **%8,6**'ya çıktı ([Fed basın bülteni](https://federalreserve.gov/newsevents/pressreleases/other20261009a.htm)). Summary Extract CSV olarak iniyor ve DOI'li resmî atfı var (10.17016/8799.1) ([SCF](https://www.federalreserve.gov/econres/scfindex.htm)). Değişken tanımları SAS makrosunda açık. `TPAY` **aylık** toplam borç ödemesi, yani AInvest'in `monthlyDebtPayment` alanının birebir karşılığı. `PIRTOTAL` = TPAY/(INCOME/12), AInvest'in taksit/gelir oranının ta kendisi. Ayrıca `DEBT` toplam borç, `LIQ` vadesiz, tasarruf ve para piyasası hesapları, `STOCKS+NMMF+BOND` yatırım. `X3014` dört seviyeli risk alma sorusu, `WSAVED` ise "geçen yıl harcama gelirden fazla mı, eşit mi, az mı" sorusu ([bulletin.macro.txt](https://www.federalreserve.gov/econres/files/bulletin.macro.txt)). Eksik olan şunlar: toplam tüketim/gider değişkeni yok, sabırsızlık ya da planlama ufku değişkeni de summary extract'te görünmüyor.

CFPB National Financial Well-Being Survey (2016, **n=6.394**) tutarları yalnızca aralık olarak veriyor: gelir 9, birikim 7 aralıkta. Ama AInvest'in en zayıf alanı olan sabırsızlık için doğrudan değişkenler içeriyor: `DISCOUNT` (zaman tercihi), `SELFCONTROL_1..3` ve `SCFHORIZON`. Ayrıca her satırda `FWBscore` (finansal iyi oluş puanı) var ([CFPB kod kitabı](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf), [CFPB veri sayfası](https://www.consumerfinance.gov/data-research/financial-well-being-survey-data/)). ECB HFCS'de lisans ve yüksek lisans öğrencileri ancak profesörleri "lead researcher" olarak başvurabiliyor. Veri 5 yılda imha ediliyor ve Türkiye kapsamda değil ([HFCS formu](https://ECB.eu/home/pdf/research/hfcn/access_form_leadresearchersurname_researchersurname.pdf)). FINRA NFCS 2024 ücretsiz, ama değişkenlerinin çoğu kategorik ve değişken adları doğrulanmadı ([FINRA](https://www.finrafoundation.org/data-and-downloads)). UCI German Credit 1.000 satırlık, 1994 tarihli bir veri seti ve **gelir alanı yok** ([UCI](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data)). Tayvan kredi kartı verisi ödeme davranışı içeriyor ama gelir, gider ve nakit yok ([UCI](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients)).

### Veri seti × AInvest alanı karşılaştırması

Lejant: ✅ birebir · 🔧 formülle türetilir · 📊 aralık/kategorik (orta nokta gerekir) · ❌ yok · ? doğrulanmadı

| Veri seti | Birim | monthlyIncome | monthlyExpenses | monthlyDebtPayment | totalDebt | cashReserve | investmentAmount | impatienceLevel | riskPreference (v2'de isteğe bağlı) | Erişim / lisans | Türkiye | **Karar** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **SCF 2025 Summary Extract** | hane | 🔧 INCOME/12 | ❌ (WSAVED ile imputasyon) | ✅ TPAY | ✅ DEBT | ✅ LIQ | 🔧 STOCKS+NMMF+BOND | ❌ | 📊 X3014 | Ücretsiz CSV, anında. Yeniden dağıtım koşulu ? | Yok (USD) | **Doğrudan test profili** (gider + sabırsızlık türetilir) |
| **CFPB NFWBS PUF 2016** | kişi | 📊 PPINCIMP (9 aralık) | ❌ | ❌ | 📊 sadece MORTGAGE | 📊 SAVINGSRANGES (7 aralık, %18 eksik) | ❌ (var/yok) | ✅ DISCOUNT, SELFCONTROL, SCFHORIZON | ❌ | Ücretsiz CSV, koşul yazmıyor | Yok | **Sabırsızlık kalibrasyonu** + kısmi profil + yakınsak geçerlik (FWBscore) |
| **Give Me Some Credit (Kaggle)** | kredi kullanıcısı | ✅ MonthlyIncome (eksikli) | 🔧 DebtRatio'nun içinde, ayrılamaz | 🔧 DebtRatio'nun içinde | ❌ | ❌ | ❌ | ❌ | ❌ | Yarışma kuralları ? | Yok | **Yalnızca sınırlı vekil-etiket sınaması** (aşağıda) |
| **FINRA NFCS 2024** | kişi | 📊 ? | ❌ ? | ❌ ? | ❌ ? | 📊 acil fon var/yok ? | 📊 ? | ❌ ? | 📊 ? | Ücretsiz | Yok | Kalibrasyon (paylar) |
| **TÜİK HBA (hba_btc)** | hane | ✅ ? | ✅ (tüketim) ? | ? | ? | ? | ? | ❌ | ❌ | Başvuru, 665 TL/yıl, pilot | **Tam (TL)** | Gelecek çalışma (en doğru kaynak) |
| **TÜİK GYKA** | hane + fert | ✅ yıllık ? | ❌ ? | 📊 öznel borç yükü ? | ? | ❌ ? | ❌ ? | ❌ | ❌ | Aynı | **Tam (TL)** | Gelecek çalışma |
| **ECB HFCS** | hane | ✅ | 📊 ? | ✅ ? | ✅ | ✅ | ✅ | ❌ | 📊 ? | Profesör başvurusu, haftalar sürer | Yok | Gerçekçi değil |
| **Global Findex TR 2024** | kişi | 📊 gelir beşte biri ? | ❌ | ❌ | ❌ (borç aldı mı) | ❌ (biriktirdi mi) | ❌ | ❌ | ❌ | İzinsiz yeniden dağıtım yok | Var, tutar yok | Kalibrasyon (paylar) |
| **UCI German Credit** | kredi başvurusu | ❌ | ❌ | 📊 taksit % (1–4) | 🔧 tek kredi tutarı | 📊 tasarruf sınıfı | ❌ | ❌ | ❌ | CC BY 4.0 | Yok (DM, 1994) | Kullanışsız |
| **UCI Tayvan kredi kartı** | kart sahibi | ❌ | ❌ | 🔧 ödeme tutarları | 🔧 fatura tutarları | ❌ | ❌ | ❌ | ❌ | CC BY 4.0 | Yok | Kullanışsız |
| **Lending Club / Home Credit** | kredi başvurusu | ? | ❌ | ? | ? | ❌ | ❌ | ❌ | ❌ | Kaggle ? | Yok | Doğrulanmadan önerilmez |
| **TCMB / BDDK / TBB / TÜİK bültenleri** | toplulaştırılmış | dağılım | ortalama | borç yükü payları | stok | mevduat payı | — | — | — | Ücretsiz, kamu | **Tam** | **Kalibrasyon ve makullük hedefi** |
| **Tez frekans tabloları** (Tosun, Kuyumcu, Balcı, Oktay) | tek il anketi | 📊 aralık | 📊 aralık | ❌ | 📊 en yüksek kart borcu | 📊 "acil parayı nereden bulursunuz" | 📊 araç türü | 📊 Likert | 📊 tek madde | Ham veri yok | Tek il | Makullük kontrolü (paylar) |

Kaynaklar: [SCF makro](https://www.federalreserve.gov/econres/files/bulletin.macro.txt), [CFPB kod kitabı](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf), [OpenML GMSC](https://api.openml.org/d/45577), [TÜİK](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri), [HFCS](https://ECB.eu/home/pdf/research/hfcn/access_form_leadresearchersurname_researchersurname.pdf), [Findex](https://microdata.worldbank.org/catalog/7990/get-microdata), [UCI German](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data), [UCI Tayvan](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients), [FINRA](https://www.finrafoundation.org/data-and-downloads).

**SCF → AInvest alan eşlemesi** (kaynak: [bulletin.macro.txt](https://www.federalreserve.gov/econres/files/bulletin.macro.txt))

| AInvest alanı | SCF değişkeni / formül | Not |
|---|---|---|
| monthlyIncome | `INCOME / 12` | Bir önceki yılın yıllık hane geliri. Brüt/net tanımı `codebk2025.txt`'ten teyit edilmeli; Türk kullanıcılar net maaş giriyor |
| monthlyDebtPayment | `TPAY` | Zaten aylık. Kart ödemesi 0,025 × CCBAL olarak varsayılmış. İpotek ödemesi dahil |
| totalDebt | `DEBT` ya da `DEBT − MRTHEL` | AInvest konut kredisini ayırmıyor, seçim belgelenmeli |
| cashReserve | `LIQ` (+ `CDS` istenirse) | |
| investmentAmount | `STOCKS + NMMF + BOND` (+ `RETQLIQ` istenirse) | Emeklilik hesaplarının dahil edilip edilmeyeceği bir karar |
| monthlyExpenses | **Yok.** Imputasyon: WSAVED=2 → gider ≈ gelir − TPAY; =1 → bunun üstünde; =3 → altında | **Tek sentetik bileşen.** Tezde açıkça yazılmalı |
| impatienceLevel | **Yok.** CFPB `DISCOUNT`/`SELFCONTROL` dağılımından yaşa göre olasılıksal atama | Belgelenmiş varsayım |
| riskPreference | X3014: 1 → HIGH, 2–3 → MEDIUM, 4 → LOW | v2'de skora girmiyor. 2/3 kodlarının ayrı değişkeni doğrulanmadı |
| ağırlık | `WGT`, 5 imputasyon | Ya ilk imputasyon kullanılır ya da 5'i ağırlıkla birlikte |

Para birimi sorunu düşünüldüğünden küçük. Beş faktörün beşi de oran: rezerv ayı, taksit/gelir, net borç/yıllık gelir, tasarruf oranı, gider/gelir. Bu yüzden USD verisi faktör puanlarını değiştirmez. TL'ye çevirme yalnızca `VERY_HIGH_INCOME`, `VERY_HIGH_WEALTH` ve `EXTREME_DEBT` kuralları için anlamlı. Bunun için tek ve belgelenmiş bir ölçek katsayısı yeter: TÜİK medyan hane geliri ÷ SCF medyan geliri (82.200 $). Döviz kuru kullanmak yanlış olur, çünkü göreli refah düzeyini bozar. Hangi TÜİK tablosunun kullanılacağı henüz seçilmedi (GYKA eşdeğer kullanılabilir gelir mi, HBA mı).

### Araştırmacılar Give Me Some Credit konusunda ayrışıyor: karar "sınırlı sınama, profil kaynağı değil"

İki araştırma notu GMSC hakkında farklı sonuca varıyor. Mühendislik tezleri notu GMSC'yi "AInvest alanlarına en yakın kamuya açık veri" sayıyor ve IQ'yu etiketli veride AUC/Gini ile sınamak için en iyi aday olarak gösteriyor. Veri kaynakları notu ise Kaggle kredi setlerini kullanışsız sınıfına koyuyor: kredi başvurusu bağlamında toplanmışlar, nakit/yatırım bilgisi içermiyorlar ve lisansları yarışma kurallarına bağlı. İki not farklı sorulara cevap verdiği için ikisi de kısmen haklı. GMSC 150.000 satırlık ve `MonthlyIncome`, `age` ile `DebtRatio` = (aylık borç ödemeleri + nafaka + yaşam giderleri) / brüt aylık gelir alanlarını içeriyor. Hedef değişkeni "2 yıl içinde ciddi gecikme" ([OpenML](https://api.openml.org/d/45577), [empulse](https://empulse.readthedocs.io/en/latest/guide/datasets/give_me_some_credit.html)). AInvest diliyle `DebtRatio` ≈ (gider + taksit)/gelir = **1 − tasarruf oranı**. Yani GMSC tek bir nakit akışı oranını taşıyor. Gideri taksitten ayırmadığı için DebtToIncomeRatio, SavingsRate ve ExpenseRatio faktörlerini ayrı ayrı sınayamaz. Nakit, yatırım, toplam borç ve sabırsızlık alanları da yok. Rezerv ayı ve net borç ölçüleri bu yüzden hiç hesaplanamıyor. Etiket kredi temerrüdü, yani finansal sağlığın yalnızca bir yüzü. Örneklem de yalnızca kredi kullananlardan oluşuyor. Karar: GMSC **ne profil kaynağı ne de kalibrasyon kaynağı**. Dağılımlar için SCF hem daha geniş hem de ağırlıklı ve nüfusu temsil eden bir örneklem. GMSC yalnızca "nakit akışı alt skoru gecikmeyi doğru yönde sıralıyor mu?" sorusunu cevaplayan, isteğe bağlı, 2–3 saatlik bir vekil-etiket testi olarak kullanılabilir. AUC 0,5'e yakın çıkarsa bu bir uyarıdır. Yüksek çıkarsa IQ'nun bütününü değil, yalnızca bir bileşenini destekler. Lisans doğrulanmadığı için ham veri repoya konmaz.

### 1.200 rastgele profil neyi kanıtlar, neyi kanıtlamaz

Rastgele üretilmiş 1.200 profilin segment dağılımı nüfusu değil, **üretecin** dağılımını gösterir. "Skorların %X'i LOW" gibi bir sonuç, üreteç gelir ve gideri nasıl çektiyse onun yansımasıdır. Eşiklerin gerçek hanelerde makul olup olmadığını söyleyemez. Yine de bu değerlendirme atılmamalı. Sınır durumları (gelir ≈ 0, negatif tasarruf, çok büyük tutarlar), monotonluk ve duyarlılık analizi için hâlâ değerli. Yapılması gereken, "gerçekçilik" iddiasını SCF'den türetilmiş kümeye taşımak ve iki kümeyi yan yana raporlamak. Türk tezlerinin hiçbiri sentetik kullanıcı verisi kullanmıyor. ODTÜ'deki BNPL tezinin yazarı, Türkiye'de bu tür veriye şirket işbirliği olmadan erişmenin imkânsız olduğunu açıkça yazıyor ([Taş 2023](https://open.metu.edu.tr/bitstream/handle/11511/104525/Comparison_of_Machine_Learning_and_Standard_Credit_Risk_Models__Performances_in_Credit_Risk_Scoring_of_Buy_Now_Pay_Later_Customers.pdf)). AInvest de sentetik ve kamu verisini neden kullandığını aynı açıklıkla yazmalı: KVKK, gizli banka verisine erişim olmaması ve TÜİK'in pilot süreci.

### İki günlük pratik plan (Pzt 23 – Sal 24 Kasım; Çarşamba sunuma hazırlık)

Bir proje tuzağı var: `POST /api/financial-iq/calculate` sonucu `usp_SaveIqResult` ile `iq_history`'ye **yazıyor**. On binlerce SCF satırını bu endpoint'ten geçirmek veritabanını kirletir. Doğru yol, kayıt yazmayan bir toplu skorlama aracı. Bu araç CSV alıp CSV üretir ve `CalculateScore`'u doğrudan çağırır (`InternalsVisibleTo` ile test projesinden ya da küçük bir konsol projesinden). Böylece formülün Python'da ikinci bir kopyası da oluşmaz ve iki kopyanın zamanla birbirinden farklılaşması riski ortadan kalkar.

| Gün | Kim | İş | Çıktı |
|---|---|---|---|
| Pzt 23 | Ahmet | SCF 2025 Summary Extract CSV'sini indir. Ham veri repoya girmez, yerelde `.gitignore`'lu bir klasörde durur. pandas ile dönüştürme betiği yaz (yukarıdaki eşleme). WSAVED'a göre gider imputasyonu yap, ilk imputasyonu al ya da 5 imputasyonu `WGT` ile kullan. | `scf_to_ainvest.py` + eşleme dokümanı + yerel `scf_profiles.csv` |
| Pzt 23 | Aykut | Kayıt yazmayan toplu skorlama aracı (CSV → skor, segment, faktörler, uyarılar, appliedRule). Varyant parametresi: v2 ve önerilen v2.1 (Bölüm 4). | `IqBatchScorer` (test ya da konsol), 2–3 saat |
| Pzt 23 akşam | İkisi | SCF satırlarını skorla. Skor dağılımı, segment payları, her faktörün eşik geçme oranları. **Taksit/gelir > %40 payını SCF'nin kendi PIR40 değeriyle (%8,6) karşılaştır** ([Fed](https://federalreserve.gov/newsevents/pressreleases/other20261009a.htm)). Böylece tutarlılık kontrolü bedavaya gelir. | İlk tablo ve grafikler |
| Sal 24 | Ahmet | TL ölçek katsayısı (tek, belgelenmiş). Türk hedefleriyle kontrol: borcu olan profil payı (~%57) ([bianet](https://bianet.org/haber/tuik-yayimladi-turkiye-nin-yuzde-60-i-borclu-278354)) ve tasarruf yapan payı (tezlerde %73–81). CFPB `DISCOUNT`/`SELFCONTROL` dağılımını 1–5'e eşleyip yaşa göre ata. 1.200 sentetik profil ile SCF türevi kümeyi yan yana koy. | Karşılaştırma tablosu |
| Sal 24 | Aykut | Duyarlılık analizi: her eşik ±%20, ağırlık varyantları (v1, v2, eşit 20×5, v2.1). Segment değiştiren profil payı ve faktörler arası korelasyon matrisi. | 1 sayfalık sağlamlık özeti |
| Çar 25 | İkisi | Tez No'ları `tez.yok.gov.tr`'den elle doldur. Konuşma notları ve sonuçları 2–3 sayfalık bir "doğrulama ön raporu"na çevir. | Toplantı paketi |

Raporda üç katman ayrı ayrı yazılmalı. **Gözlenen** alanlar SCF'den geliyor: gelir, taksit, borç, nakit, yatırım. **Türetilen** alanlar gider ve sabırsızlık. **Ölçeklenen** ise TL tutarları. Tezde kullanılabilecek cümle şu: "Test profilleri ABD Federal Rezerv SCF 2025 kamu mikro verisinden türetilmiş, Türkiye'ye TÜİK/TCMB toplulaştırılmış istatistikleriyle ölçeklenmiş ve bu istatistiklere karşı doğrulanmıştır. Türk mikro verisi (TÜİK HBA/GYKA) erişim süreci nedeniyle gelecek çalışmaya bırakılmıştır." Riskler de saklanmamalı. SCF ABD'ye ait. Kart kullanımı, konut kredisi payı ve yatırım bileşimi Türkiye'den farklı. Gider imputasyonu, tasarruf ve gider faktörlerini kısmen varsayıma bağlıyor.

---

## 2. YÖK tezleri kişisel finansı aralık ve Likert ile ölçüyor, kimse tutar tabanlı skor kurmamış

### Sosyal bilimler: tek il, kolay ulaşılan örneklem, frekans tabloları

Sarıgül (2020), YÖK Tez'deki finansal okuryazarlık konulu **63 lisansüstü tezi** içerik analiziyle inceledi. Bu tezler 32 ilde 40 üniversiteden geliyor. Tezlerin %31,74'ü üniversite öğrencileriyle yapılmış. En sık bağımsız değişken demografi, en sık bağımlı değişkenler bilgi, davranış ve tutum ([Sarıgül 2020](https://dergipark.org.tr/en/pub/higheredusci/article/918359)). İncelenen tam metinler de bu kalıba uyuyor. Tosun (2022) Bartın'da 476 çalışanla 20 maddelik Likert ölçeği ve 5 bilgi sorusu kullanıyor. "En az 3 doğru" kuralıyla okuryazar olanları **%35,7** buluyor ([Tosun 2022](https://acikerisim.bartin.edu.tr/bitstream/handle/11772/16030/Sema%20Tosun.pdf?sequence=1)). Kuyumcu (2018, Bursa, n=790) ile Balcı (2022, Bilecik, n=600) OECD'nin 2011/2012 anketlerinden uyarlanmış **aynı 4 bölümlü formu** kullanıyor. Kuyumcu'da gelir hiç sorulmuyor. Buna karşılık aylık harcama aralığı, kart sayısı, en yüksek kart borcu ve "acil parayı nereden bulursunuz" soruluyor ([Kuyumcu 2018](https://acikerisim.uludag.edu.tr/bitstream/11452/935/1/541680.pdf), [Balcı 2022](https://acikkaynak.bilecik.edu.tr/server/api/core/bitstreams/3f74df9f-f401-4eec-aff2-89753c55c223/content)). Albulut (2020) İnönü'de 460 öğrenciyle 3 faktörlü ve 22 maddelik bir ölçek geliştiriyor ([Albulut 2020](https://abakus.inonu.edu.tr/server/api/core/bitstreams/51ec2ce3-1489-46e0-8ef8-7b497b81f436/content)). Ayzit (2014) bu kalıbın dışında kalan tek tez. Sabırsızlığı Likert'le değil, **seçim titrasyonuyla** ölçüyor: "1 gün sonra M TL mi, 1 ay sonra 200 TL mi?" sorusunda M'yi değiştirerek kayıtsızlık noktasını buluyor. Ancak örneklemi yalnızca 34 girişimci ([Ayzit 2014](https://openaccess.bilgi.edu.tr/server/api/core/bitstreams/14701b1a-50f2-4542-bd36-2cc275732a86/content)). Tezlerin eşikleri veriden türetilmiyor. Ya Lusardi/OECD geleneğinden ya da ölçeğin orijinal yazarından alınıyor. **Hiçbir tez ham veri yayımlamıyor**; eklerde yalnızca anket formu var.

### Mühendislik, YBS ve finans mühendisliği: etiketli veri, algoritma karşılaştırması, AUC

Kredi skorlama tezlerinin ortak kalıbı şu: tek bir veri seti, 4–8 algoritmanın karşılaştırması ve AUC, doğruluk ya da Tip I/II hata. Koç (2019, ODTÜ Finansal Matematik) UCI German ve Australian verisinde 8 algoritmayı karşılaştırıyor ([Koç 2019](https://open.metu.edu.tr/bitstream/handle/11511/43610/index.pdf)). Taş (2023, ODTÜ Bilişim Sistemleri) Colendi'nin gizli BNPL verisinde lojistik regresyonla **AUC 0,77** elde ediyor ([Taş 2023](https://open.metu.edu.tr/bitstream/handle/11511/104525/Comparison_of_Machine_Learning_and_Standard_Credit_Risk_Models__Performances_in_Credit_Risk_Scoring_of_Buy_Now_Pay_Later_Customers.pdf)). İTÜ'deki iki tez de banka verisiyle SVM ve YSA'yı karşılaştırıyor ([Kaya 2016](https://polen.itu.edu.tr/items/e0ca6c56-261d-4c52-8c49-07e48787816a), [Donel 2012](https://polen.itu.edu.tr/items/f38106f0-17e3-431c-ac18-75d582fb41c2)). Hiçbiri kullanıcıya açıklanabilir bir faktör dökümü sunmuyor. Duygu analizi tezlerinin sonuçları mütevazı. Özdemir (2020, Boğaziçi YBS) 69.806 KAP bildiriminde BERTurk'ü de denedi. En iyi sonucu TF-IDF + LightGBM verdi ve o bile **%39,7 F1-makro**'da kaldı ([Özdemir 2020](https://digitalarchive.library.bogazici.edu.tr/bitstreams/99d00082-c350-46a2-8096-e27a52057c40/download)). Gültekin (2025, İTÜ) GPT-4o-mini, Gemini ve Llama 4 ile sıfır-atış duygu skoru üretti (temperature 0). Günlük yön doğruluğu **%49–52** çıktı, yani şansa yakın. Yazar işlem maliyetini sıfır varsaydığını ve LLM'in opak olduğunu kısıt olarak yazıyor ([Gültekin 2025](https://polen.itu.edu.tr/entities/publication/8e27fff6-e9ef-4e12-9e85-ecfe96f7b06b)). AInvest'e en yakın ad Marmara'daki "Robo Danışman" tezi, ama bu aslında kullanıcı profili almayan bir teknik analiz/backtest asistanı ([Yıldırım 2021](https://katalog.marmara.edu.tr/veriler/yordambt/cokluortam/1C/61e6cd53e98fa.pdf), künye kısmen doğrulanmadı). Öztürk (2022, İstanbul Ticaret) 508 yatırımcıyla gelir, aylık yatırım ve risk düzeyi gibi değişkenleri çapraz tablolarla inceliyor. Yatırımcıları üç profile ayırıyor: riskten kaçan, riski seven, riske kayıtsız ([Öztürk 2022](https://avesis.ticaret.edu.tr/dosya?id=6763b752-c071-45e0-a5a2-cc4a6a700bd2)).

### AInvest bu literatürün neresinde duruyor

Tablo AInvest'in farkını net gösteriyor. Türk tezleri ya **kavramları** ölçüyor ama tutar toplamıyor (sosyal bilimler), ya da **etiketli bir tahmin problemi** çözüyor ama kullanıcıya açıklama sunmuyor (mühendislik). AInvest kullanıcının nakit akışını ve bilançosunu tutar olarak alıyor. Eşikleri `ScoringRules.cs`'te açıkça duran, faktör dökümlü bir skor hesaplıyor. Bunu bir mikroservis sistemi içinde, rakam üretmeyen bir LLM açıklama katmanıyla birleştiriyor. Savunulabilir yenilik iddiaları bunlar. Açık sözlü bir uyarı da gerekiyor. v1'in en özgün fikri olan "beyan edilen risk ile verilerden çıkan risk kapasitesinin çaprazlanması" (`riskProfile.inconsistent`) Türk tezlerinde yoktu. `faz2/iq-v2` dalındaki 742727f commit'i hem RiskAlignment'ı hem `riskProfile`'ı kaldırıyor. Skordan çıkarmak doğru (Bölüm 4). Ama bu karşılaştırmayı **skor dışı bir bilgi kartı** olarak tutmazsanız bir yenilik iddiasını kaybedersiniz.

**Tez × AInvest karşılaştırma tablosu**

| Çalışma | Problem | Kullanıcı/girdi değişkenleri | Yöntem | Veri (gerçek/sentetik, açık/gizli) | Değerlendirme |
|---|---|---|---|---|---|
| **AInvest** (İÜC Bilg. Müh., 2026) | Finansal sağlığı 0–100 puanlamak, açıklamak, öneri ve portföy seçeneği sunmak | Gelir, gider, taksit, toplam borç, nakit, yatırım, sabırsızlık 1–5 (v2'de risk beyanı isteğe bağlı ve skora girmiyor). Yaş ve demografi yok | Kural tabanlı 5 faktör (v2) + 3 özel kural. LLM (Ollama) açıklama, tool-calling ve RAG (Faz 3) | **Sentetik** (elle girilen + 1.200 rastgele profil) | Kural başına birim testi. **Dışarıdan doğrulama yok** |
| Tosun 2022, Bartın (İşletme YL) | Okuryazarlık ve tasarruf | Gelir aralığı, tasarruf evet/hayır, kart kullanımı, demografi | Likert + 5 bilgi sorusu, eşik "≥3 doğru" | Gerçek anket, n=476, paylaşılmamış | Frekans, ilişki testleri |
| Kuyumcu 2018, Uludağ / Balcı 2022, Bilecik (YL) | Okuryazarlık düzeyi | Harcama aralığı, kart sayısı, en yüksek kart borcu, acil para kaynağı. Gelir yok (Kuyumcu) | OECD 2011/2012 formu | Gerçek anket, 790 / 600 | Frekans, α=0,884 |
| Ayzit 2014, Bilgi (YL) | Zaman tercihi | Kayıtsızlık noktası, yıllık gelir | Seçim titrasyonu, hiperbolik iskonto | Gerçek, n=34 | İskonto faktörü |
| Öztürk 2022, İstanbul Ticaret (YL) | Yatırımcı özellikleri → portföy | Yaş, gelir, aylık yatırım, risk düzeyi, finans eğitimi | Çapraz tablo | Gerçek anket, 508 | Anlamlılık testleri |
| Yıldırım 2021, Marmara (İş Analitiği YL) | Kripto "Robo Danışman" | Kullanıcı profili yok (doğrulanmadı) | Kümeleme + RSI/CCI/SAR + backtest | Gerçek fiyat | Backtest |
| Koç 2019, ODTÜ (Fin. Mat. MS) | Kredi iyi/kötü | German: yaş, tasarruf sınıfı, taksit oranı… | 8 ML algoritması, k-katlı CV | Gerçek, açık (UCI) | Doğruluk, AUC, Tip I/II |
| Taş 2023, ODTÜ (Bilişim Sist. MS) | BNPL kredi riski | Kredi tutarı, otomatik ödeme, KYC | LR, Probit, RF, LightGBM | Gerçek, **gizli** (Colendi) | AUC 0,77 (LR) |
| Özdemir 2020, Boğaziçi (YBS MA) | KAP → hisse yönü | Metin | TF-IDF/BERTurk + GBM | Gerçek, açık (KAP) | F1-makro %39,7 |
| Gültekin 2025, İTÜ (Büyük Veri YL) | LLM duygu → yön | Metin | Sıfır-atış LLM, temp 0 | Gerçek, **ticari** (Refinitiv) | Yön doğruluğu %49–52 |
| Karaçam 2025, İTÜ (MSc) | Aracı kurum davranışı | İşlem geçmişi + 7 gösterge | IRL + 9 denetimli model | Gerçek BIST | Sınıflandırma; "reproducibility" bölümü var |

Kaynaklar katalogda (Bölüm 2 sonu) ve kaynakçada.

### Literatürden çıkan akademik yönlendirme

Tez literatürü jürinin AInvest'ten ne bekleyeceğini de gösteriyor. Mühendislik tezlerinin hepsi her modül için bir **baseline ve metrik** raporluyor (C1, C2, S1). Kısıtlarını açıkça yazıyorlar (S2'nin işlem maliyeti ve opaklık notu). İTÜ 2025 tezinde ayrı bir "reproducibility and code management" alt bölümü var ([Karaçam 2025](https://polen.itu.edu.tr/server/api/core/bitstreams/1877ee05-d431-4078-a62b-b955f59d159f/content)). AInvest bunlara dört şey eklemeli. Birincisi, adı konmuş bir yenilik iddiası: tutar tabanlı, açıklanabilir, kural tabanlı skor ve rakam üretmeyen LLM katmanı. İkincisi, "Skor doğrulaması" başlıklı bir bölüm (Bölüm 4.3). Üçüncüsü, veri kaynağının gerekçesi. Dördüncüsü, Türk ölçek ve tezlerine atıf. Sosyal bilimler tezlerinin eşikleri de normatif. AInvest bu açıdan iyi bir çevrede, ama bunu gizlememeli. Tezde şu cümle yer almalı: "Eşikler uluslararası literatürden ve uzman uzlaşısından alınmış normatif kurallardır, Türk verisiyle istatistiksel olarak kalibre edilmemiştir." AI modülleri (Faz 3) için de tezlerden doğrudan alınabilecek yöntemler var: S2'nin temperature 0 kullanımı ve veri kesim saatiyle ileriye bakma yanlılığını (look-ahead) önlemesi, S1'in KAP'ı Türkçe finansal duygu verisi olarak kullanması ve duygu → fiyat yönü iddiasını abartmama dersi.

Bir uyarı daha: "bulunamadı" YÖK'te doğrudan arama yapılamadığı için zayıf bir kanıt. Perşembeden önce `tez.yok.gov.tr`'de şu anahtar kelimelerle elle 30 dakikalık bir tarama yapılmalı: "finansal sağlık", "finansal kırılganlık endeksi", "hanehalkı finansal durum endeksi", "robo danışman", "portföy öneri sistemi", "büyük dil modeli finans", "sohbet botu bankacılık", "GYKA mikro veri borçluluk", "Finansal İyi Oluş Ölçeği".

### Tez kataloğu

**Tez No hiçbir kayıtta doğrulanamadı**, çünkü tez.yok.gov.tr erişilemedi. Sütun `tez.yok.gov.tr`'de başlıkla aranarak elle doldurulmalı. "Doğrulama" sütununun anlamı: **TM** = tam metin okundu; **TM↓** = tam metin indirildi ve okundu; **Mk** = tezden üretilmiş makale ya da depo kaydıyla doğrulandı; **Kç** = yalnızca kaynakça veya arama özetinden biliniyor (doğrulanmadı).

*A. Sosyal bilimler (işletme, iktisat, finans)*

| # | Yazar | Yıl | Üniversite / enstitü | Derece | Konu | Örneklem / veri | Doğr. | Bağlantı | Tez No |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Sema Tosun (dan. Dr. Öğr. Üyesi İ. F. Ceyhan) | 2022 | Bartın Ü. LEE, İşletme | YL | Finansal okuryazarlık ve tasarruf | 476 kamu/özel çalışan, Bartın, 2020 H1 | TM↓ | [PDF](https://acikerisim.bartin.edu.tr/bitstream/handle/11772/16030/Sema%20Tosun.pdf?sequence=1) | elle doldurulacak |
| 2 | Oğuz Kuyumcu (dan. Dr. Öğr. Üyesi E. Yücel) | 2018 | Bursa Uludağ Ü. SBE, İşletme | YL | Okuryazarlık düzeyi, Bursa | 790 kişi, OECD 2011/2012 formu | TM↓ | [PDF](https://acikerisim.uludag.edu.tr/bitstream/11452/935/1/541680.pdf) | elle doldurulacak |
| 3 | Sıla Balcı (dan. Dr. Öğr. Üyesi S. Varsak) | 2022 | Bilecik Şeyh Edebali Ü. LEE, İktisat | YL | Okuryazarlık düzeyi, Bilecik | 600 kişi, aynı OECD formu | TM↓ | [PDF](https://acikkaynak.bilecik.edu.tr/server/api/core/bitstreams/3f74df9f-f401-4eec-aff2-89753c55c223/content) | kapakta "10494614" var, Tez No olduğu doğrulanmadı |
| 4 | İlhan İlker Albulut (dan. Doç. Dr. N. Tetik) | 2020 | İnönü Ü. SBE, İşletme | YL | Öğrenci okuryazarlık ölçeği (3 faktör, 22 madde) | Pilot 400 + 460 öğrenci | TM↓ | [PDF](https://abakus.inonu.edu.tr/server/api/core/bitstreams/51ec2ce3-1489-46e0-8ef8-7b497b81f436/content) | elle doldurulacak |
| 5 | Zehra Civan Ayzit (dan. E. Volkan, U. Keskin) | 2014 | İstanbul Bilgi Ü. SBE | YL (MSc Fin. Econ.) | Bölgelere göre zaman tercihi | 34 girişimci, Diyarbakır, titrasyon | TM↓ | [PDF](https://openaccess.bilgi.edu.tr/server/api/core/bitstreams/14701b1a-50f2-4542-bd36-2cc275732a86/content) | elle doldurulacak |
| 6 | Mehdi Oktay (dan. Dr. Öğr. Üyesi İ. E. Kandil Göker) | ? (makale 2020) | Kırıkkale Ü. SBE, İşletme | YL | Okuryazarlık, Lusardi (2008) | 438 akademik/idari personel | Mk | [Makale](https://www.isakder.org/2020/vol.1_issue.1_article03.pdf) | elle doldurulacak |
| 7 | Muhammed Akif Albayrak | 2023 | Marmara Ü. | doktora (doğrulanmadı) | Ulusal öğrenci okuryazarlık ölçeği | 617 öğrenci, 51 il, 78 üniversite | Mk (PDF 403) | [Kayıt](https://openaccess.marmara.edu.tr/entities/publication/25477288-88e7-412d-9240-d51f8e468d0f) | elle doldurulacak |
| 8 | Kutlu Ergün | 2018 | Balıkesir Ü. SBE | Doktora | Öğrenci okuryazarlığı | 2.050 öğrenci | Mk | [Makale](https://dergipark.org.tr/tr/pub/itobiad/article/560067) | elle doldurulacak |
| 9 | ? (Tokat kamu çalışanları) | ? | ? (Açık Bilim kaydı) | ? | Okuryazarlığın tasarrufa etkisi | İlgili makale: 427 kamu çalışanı | Kç | [Kayıt](https://acikbilim.yok.gov.tr/handle/20.500.12812/619037), [makale](https://dergipark.org.tr/ckuiibfd/issue/31317/332555) | elle doldurulacak |
| 10 | Güler | 2015 | Sakarya Ü. | YL | Okuryazarlık ve borçlanma | 453 finansal tüketici | Kç | [Oktay 2020 literatürü](https://www.isakder.org/2020/vol.1_issue.1_article03.pdf), [RG](https://www.researchgate.net/publication/322085233_Finansal_Okuryazarlik_Hane_Halki_Uzerine_Bir_Arastirma) | elle doldurulacak |
| 11 | İbrahim Kuzkun | 2013 | Hitit Ü. | YL | Yatırımcı risk alma düzeyi | 392 kişi, Çorum | Kç | [Arslantürk Çöllü vd. 2019](https://dergipark.org.tr/tr/download/article-file/746732) | elle doldurulacak |
| 12 | Ateş | 2014 | Galatasaray Ü. | YL | Hisse yatırımcılarında okuryazarlık ve önyargılar | ? | Kç | [Sarıgül 2020](https://dergipark.org.tr/en/pub/higheredusci/article/918359) | elle doldurulacak |
| 13 | Doğan | 2018 | Sakarya Ü. | YL | Kuşaklar arası medya etkisi | ? | Kç | [Sarıgül 2020](https://dergipark.org.tr/en/pub/higheredusci/article/918359) | elle doldurulacak |
| 14 | Bilgin | 2019 | Gümüşhane Ü. | YL | Okuryazarlık ve BES'ten çıkış | Kamu çalışanları | Kç | [Sarıgül 2020](https://dergipark.org.tr/en/pub/higheredusci/article/918359) | elle doldurulacak |
| 15 | Pamukçuoğlu | 2019 | Hacettepe Ü. | YL | Medyanın okuryazarlığa etkisi | ? | Kç | [Sarıgül 2020](https://dergipark.org.tr/en/pub/higheredusci/article/918359) | elle doldurulacak |
| 16 | ? | ? | ? | ? | Okuryazarlık ve riske karşı tutum | ? | Kç | [Açık Bilim 738063](https://acikbilim.yok.gov.tr/handle/20.500.12812/738063) | elle doldurulacak |
| 17 | ? | ? | ? | ? | Risk toleransı, kontrol odağı, kişilik | 1.347 bireysel yatırımcı | Kç | [Açık Bilim 733427](https://acikbilim.yok.gov.tr/handle/20.500.12812/733427) | elle doldurulacak |
| 18 | ? | ? (2003–2012 verisi) | Kadir Has Ü. | Doktora | Borçlanmanın hane tasarrufuna etkisi | **TÜİK HBA 2003–2012 mikro verisi** | Kç | [Açık Bilim 639802](https://acikbilim.yok.gov.tr/handle/20.500.12812/639802?show=full) | elle doldurulacak |
| 19 | M. Güngör Parlakyiğit | 2020 | ? | Doktora | Hane tasarruf eğiliminin belirleyicileri | TÜİK HBA 2002–2013 | Mk | [Makale 2022](https://dergipark.org.tr/tr/download/article-file/2008819) | elle doldurulacak |
| 20 | ? | 2009 | Boğaziçi Ü. | YL | Hanehalkı borçluluğu | 2.576 kart kullanıcısı (Kredi Kartı Kullanım Anketi) | Kç | [Arşiv](https://digitalarchive.library.bogazici.edu.tr/bitstreams/0dbc9ec9-2cf7-40e7-8c4d-b701640ebdc2/download) | elle doldurulacak |

*B. Mühendislik, YBS, finans mühendisliği ve sermaye piyasası*

| # | Yazar | Yıl | Üniversite / enstitü | Derece | Konu | Örneklem / veri | Doğr. | Bağlantı | Tez No |
|---|---|---|---|---|---|---|---|---|---|
| 21 | İlkan Yıldırım | 2021 | Marmara Ü. SBE, İş Analitiği | YL | Kripto sanal ticaret asistanı ("Robo Danışman") | Kripto fiyatları | Kç (PDF 403) | [PDF](https://katalog.marmara.edu.tr/veriler/yordambt/cokluortam/1C/61e6cd53e98fa.pdf) | elle doldurulacak |
| 22 | Elmas Öztürk (dan. Prof. Dr. S. Çankaya) | 2022 | İstanbul Ticaret Ü. Finans Enst., Sermaye Piyasası | YL | Yatırımcı özelliklerinin portföy yönetimine etkisi | 508 yatırımcı anketi | TM↓ | [PDF](https://avesis.ticaret.edu.tr/dosya?id=6763b752-c071-45e0-a5a2-cc4a6a700bd2) | elle doldurulacak |
| 23 | ? | 2019 | Balıkesir Ü. | YL | Optimum portföy, BİST | BİST hisseleri | Kç | [DSpace](https://dspace.balikesir.edu.tr/xmlui/handle/20.500.12462/5578) | elle doldurulacak |
| 24 | ? | ? | ? | YL | Seçilmiş endekslerde portföy optimizasyonu | Markowitz | Mk | [BMIJ](https://www.bmij.org/index.php/1/en/article/download/1641/1498/7868) | elle doldurulacak |
| 25 | Meryem Özdemir (dan. Dr. Öğr. Üyesi A. O. Durahim) | 2020 | Boğaziçi Ü. SBE, YBS | MA | KAP metinleriyle hisse yönü | 69.806 KAP bildirimi | TM↓ | [PDF](https://digitalarchive.library.bogazici.edu.tr/bitstreams/99d00082-c350-46a2-8096-e27a52057c40/download) | elle doldurulacak |
| 26 | Ahmet Berkay Gültekin (dan. A. Üstündağ) | 2025 | İTÜ LEE, Büyük Veri ve İş Analitiği | YL | LLM duygu skoru ile kısa vadeli yön tahmini | Refinitiv haberleri, S&P 100 | Mk (depo) | [Polen](https://polen.itu.edu.tr/entities/publication/8e27fff6-e9ef-4e12-9e85-ecfe96f7b06b) | elle doldurulacak |
| 27 | ? | ? | ? | ? | USD/TRY hibrit model + Twitter duygu | 2018 TR/EN tweetler | Kç | [Açık Bilim 605410](https://acikbilim.yok.gov.tr/handle/20.500.12812/605410) | elle doldurulacak |
| 28 | Akdoğan (& Anbar) | 2024 (makale) | Bursa Uludağ Ü. | doktora (doğrulanmadı) | Sosyal medya ile BIST tahmini | 2012–2020 tweetler | Kç | [Borsa İstanbul Review](https://www.sciencedirect.com/science/article/pii/S2214845024001571) | elle doldurulacak |
| 29 | Oğuz Koç (dan. Prof. Dr. A. S. Kestel, Prof. Dr. Ö. Uğur) | 2019 | ODTÜ UME, Finansal Matematik | MS | Tüketici kredisi sınıflandırma | UCI German (1.000) + Australian (690) | TM↓ | [PDF](https://open.metu.edu.tr/bitstream/handle/11511/43610/index.pdf) | elle doldurulacak |
| 30 | Caner Taş (dan. Doç. Dr. A. Atak, Prof. Dr. S. Özkan Yıldırım) | 2023 | ODTÜ Enformatik, Bilişim Sistemleri | MS | BNPL kredi riski | Colendi gizli verisi, 2021–2022 | TM↓ | [PDF](https://open.metu.edu.tr/bitstream/handle/11511/104525/Comparison_of_Machine_Learning_and_Standard_Credit_Risk_Models__Performances_in_Credit_Risk_Scoring_of_Buy_Now_Pay_Later_Customers.pdf) | elle doldurulacak |
| 31 | Toprak Enes Tütüncü (dan. S. Gürsakal) | 2022 | Bursa Uludağ Ü. SBE, Ekonometri | YL | Kredi temerrüt tahmini | ? | Mk (depo) | [Açık Erişim](https://acikerisim.uludag.edu.tr/handle/11452/29339) | elle doldurulacak |
| 32 | Wuday Colley | 2019 | Gebze Teknik Ü. | ? | Finansal değerlendirmede ML | 20.880 franchise başvurusu (gizli) + German | Mk (depo) | [GTÜ](https://acikerisim.gtu.edu.tr/items/679a1be9-a515-455a-8dfa-2247252ff7fe) | elle doldurulacak |
| 33 | Kayahan Kaya (dan. F. Çebi) | 2016 | İTÜ FBE, İşletme Müh. | YL | SVM ile tüketici kredisi sınıflandırma | 524 banka müşterisi (gizli) | Mk (depo) | [Polen](https://polen.itu.edu.tr/items/e0ca6c56-261d-4c52-8c49-07e48787816a) | elle doldurulacak |
| 34 | Burak Donel (dan. C. Ekinci) | 2012 | İTÜ FBE, İşletme Müh. | YL | YSA ile kredi skorlama | Ticari banka 2008 (gizli) | Mk (depo) | [Polen](https://polen.itu.edu.tr/items/f38106f0-17e3-431c-ac18-75d582fb41c2) | elle doldurulacak |
| 35 | Oğuzhan Çelik (dan. M. Öner) | 2019 | Marmara Ü. SBE, İşletme | YL | Kriptoda teknik analiz | 2013–2018 fiyatlar | Mk (AVESİS) | [AVESİS](https://avesis.marmara.edu.tr/yonetilen-tez/19252733-4157-4095-936f-e98ec938be08/implementation-of-technical-analysis-on-selected-cryptocurrencies) | elle doldurulacak |
| 36 | Bahtlı (dan. Salur) | 2025 (makale) | Necmettin Erbakan Ü. SBE, İşletme | YL | RSI + Stokastik al/sat robotu | 6 endeks + BTC/USD, MT5 | Mk | [Makale](https://dergipark.org.tr/en/download/article-file/5418374) | elle doldurulacak |
| 37 | Kubilay Karaçam (dan. Dr. Öğr. Üyesi M. Y. Ulukuş) | 2025 | İTÜ LEE, Veri Müh. ve İş Analitiği | MSc | IRL ile aracı kurum davranışı | 10 hisse, 587 gün | TM↓ | [PDF](https://polen.itu.edu.tr/server/api/core/bitstreams/1877ee05-d431-4078-a62b-b955f59d159f/content) | elle doldurulacak |
| 38 | Mehmet Ozan (dan. İ. Dalkıran) | 2020 | Erciyes Ü. FBE | YL | LSTM/GRU ile banka hisse tahmini | 5 banka + USD/TRY, BIST30 | Mk (AVESİS) | [AVESİS](https://avesis.erciyes.edu.tr/yonetilen-tez/8367bb76-ec88-40b1-bf1a-162f42e683f4/derin-ogrenme-teknikleri-kullanilarak-borsadaki-hisse-degerlerinin-tahmin-edilmesi) | elle doldurulacak |
| 39 | Akpınar | 2019 | Yıldız Teknik Ü. | YL | ML ile kredi başvuru skor kartı | ? | Kç (künye ve URL yok) | — | elle doldurulacak |
| 40 | ? | ? | Hacettepe Ü. | YL | Sohbet robotları, e-hizmet | ? | Kç | [PDF](https://openaccess.hacettepe.edu.tr/server/api/core/bitstreams/2976bd33-e900-4a10-9ea5-794ad09790be/content) | elle doldurulacak |
| 41 | Ahmet Er | ? | İzmir Kâtip Çelebi Ü., Yazılım Müh. | tezsiz YL projesi (tür tutarsız) | RFM ile müşteri segmentasyonu | E-ticaret | Kç | [İKÇÜ](https://acikerisim.ikcu.edu.tr/yayin/1743099&dil=4&q=) | tez değil olabilir |

*C. Tez olmayan ama atıf için gerekli Türk ölçek ve makaleleri*

| Çalışma | Ne | Örneklem | Bağlantı |
|---|---|---|---|
| Sarıgül (2020), *Yükseköğretim ve Bilim Dergisi* | 63 finansal okuryazarlık tezinin içerik analizi | 63 tez, toplam örneklem 30.663 | [DergiPark](https://dergipark.org.tr/en/pub/higheredusci/article/918359) |
| Erişen & Yılmaz (2021) | Finansal Yönetim Davranışı Ölçeği (Dew & Xiao), Türkçe 13 madde/4 boyut | 258 | [IDEAS](https://ideas.repec.org/a/atj/journl/v7y2021i3p194-202.html) |
| Sunal (2012), *Ege Akademik Bakış* | Finansal İyi Oluş Ölçeği (Norvilitis; CFPB değil), 2 faktör, α=0,79 | 246 öğrenci | [DergiPark](https://dergipark.org.tr/en/pub/eab/article/473710) |
| Özkılıççı & Onay Kılıç (2025) | Finansal Stres Ölçeği (Heo vd.), 24 madde, 3 boyut, α=0,95 | 317 beyaz yaka | [DergiPark](https://dergipark.org.tr/en/pub/huefd/article/1476722) |
| Sarıgül (2015) | Finansal tutum ve davranış ölçeği | 407 öğrenci | [DergiPark](https://dergipark.org.tr/en/pub/yead/article/234376) |
| Arslantürk Çöllü, Akgün & Altın (2019) | Grable & Lytton risk toleransı ölçeğinin Türkçe tam metni ve puan anahtarı (Ek-1) | 430 | [PDF](https://dergipark.org.tr/tr/download/article-file/746732) |
| Şahin & Barış (2017) | Okuryazarlık ve tasarruf, lojistik regresyon | 427 | [DergiPark](https://dergipark.org.tr/ckuiibfd/issue/31317/332555) |
| *Gazi İktisat ve İşletme Dergisi* (2026) | Hanehalkı finansal kırılganlığı | LiTS IV (2022–2023), ~%52,5 kırılgan | [DergiPark](https://dergipark.org.tr/en/pub/gjeb/article/1836129) |

Notlar arasındaki iki çelişki burada çözüldü. Finansal Stres Ölçeği uyarlaması bir notta "Eğitim Fakültesi Dergisi", diğerinde "Edebiyat Fakültesi Dergisi" diye geçiyor. Tam metni okuyan not ve DergiPark adresindeki `huefd` kısaltması **Hacettepe Ü. Edebiyat Fakültesi Dergisi**ni gösteriyor. Kırılganlık makalesinin verisi bir notta "TÜİK Geçiş Dönemi Yaşam Araştırması IV", diğerinde "EBRD/Dünya Bankası LiTS IV" olarak geçiyor. Life in Transition Survey bir EBRD ve Dünya Bankası anketi. Bu yüzden "TÜİK" atfı büyük olasılıkla hatalı, ama makalenin kendisinden teyit edilmeli.

### İndirilen tez PDF'leri (`C:\Users\HP\Downloads\YÖK\tezler\`)

Geçerli ve okunmuş tam metinler on dosya. Sosyal bilimler: `Bartin_Tosun_2022_FO_tasarruf_YL.pdf`, `Uludag_Kuyumcu_2018_FO_Bursa_YL.pdf`, `Bilecik_Balci_2022_FO_Bilecik_YL.pdf`, `Inonu_Albulut_2020_FO_olcek_YL.pdf`, `Bilgi_Ayzit_2014_time_preferences_YL.pdf`. Mühendislik ve finans: `ODTU_Koc_2019_consumer_credit_ML.pdf`, `ODTU_Tas_2023_BNPL_credit_risk.pdf`, `BOUN_Ozdemir_2020_KAP_BERTurk_stock_movement.pdf`, `ITU_Karacam_2025_BIST_brokerage_IRL.pdf`, `IstTicaret_Ozturk_2022_yatirimci_ozellikleri_portfoy.pdf`. Klasördeki diğer dosyalar bu listede yok. Örneğin `Albayrak_2023_...pdf` aslında 1,2 KB'lık bir HTML hata sayfası (403). Bu dosyalara kaynak olarak dayanılmamalı.

---

## 3. AInvest'in girdileri tezlerin kavramlarıyla örtüşüyor, ölçüm biçimiyle ayrışıyor

İncelenen tezlerin hepsi demografi topluyor. Geliri neredeyse her zaman **TL aralığı** olarak soruyorlar, tasarrufu "evet/hayır" ya da oran aralığı olarak, borcu ise "kredi kartı var mı / kaç tane / en yüksek borç" düzeyinde. **Toplam borç stoku, nakit rezerv ve yatırım tutarını hiçbir anket tezi tutar olarak toplamıyor.** AInvest'in yedi alanından yalnızca gelir ve harcama tezlerde düzenli olarak görülüyor, o da aralık olarak. Bunun pratik bir nedeni var. Ayzit, bazı katılımcıların gelirini söylemek istemediğini yazıyor ([Ayzit 2014](https://openaccess.bilgi.edu.tr/server/api/core/bitstreams/14701b1a-50f2-4542-bd36-2cc275732a86/content)). Tosun ise TL aralıklarının enflasyonla hızla eskimesini kendi tezinin sınırlılığı olarak kaydediyor ([Tosun 2022](https://acikerisim.bartin.edu.tr/bitstream/handle/11772/16030/Sema%20Tosun.pdf?sequence=1)). AInvest'in oran tabanlı faktörleri bu sorunu yaşamıyor. Danışmana katkı olarak şöyle sunulabilir: "Anket literatürü oranları hesaplayamıyor, AInvest veri girişini tutara çevirerek hesaplayabiliyor."

**AInvest alanı × tezler**

| AInvest alanı | Tosun 2022 | Kuyumcu 2018 / Balcı 2022 | Oktay 2020 | Albulut 2020 | Ayzit 2014 | Albayrak 2023 | Öztürk 2022 | Diğer | **Tutarlılık yorumu** |
|---|---|---|---|---|---|---|---|---|---|
| `monthlyIncome` | Aralık (kişisel + hane) | **Toplanmıyor** (Kuyumcu) | Aralık | Aralık (kişisel) | Yıllık, açık uçlu, eksik yanıtlı | Aralık (hane + kişisel) | Gelir düzeyi (aralık) | Ergün: aile geliri | Kavram aynı, AInvest tutar istiyor (daha ayrıntılı) |
| `monthlyExpenses` | Yok | **Aralık** ("aylık harcama toplamı") | Yok | Yok | Yok | Yok | Yok | — | Yalnızca OECD formunda var |
| `monthlyDebtPayment` | Yok | Yok (yalnızca kredi kullanım sayısı/sebebi) | Yok | Kart borcu **ödeme sıklığı** | Yok | Yok | Yok | SCF'de TPAY | **Tezlerde karşılığı yok**, AInvest'e özgü |
| `totalDebt` | Yok ("kart kullanıyor mu") | **En yüksek kart borcu aralığı**, kart sayısı, konut kredisi | Yok | Nakit avans sıklığı | Yok | Yok | Yok | HBA tezleri (kayıt 18–19) | Yalnızca kategorik vekiller |
| `cashReserve` | "Tasarruf yapıyor mu" | **"Acil parayı nereden bulursunuz"** | Tasarruf evet/hayır + oran aralığı | Yok | Yok | Yok | Yok | Kırılganlık: beklenmedik harcamayı karşılayabilir mi | Niteliksel karşılık var, tutar yok |
| `investmentAmount` | Tasarruf **aracı** | Birikim biçimi, yatırım kâr/zarar | Yatırım aracı evet/hayır | Yok | Yok | Yok | **Aylık yatırım miktarı** | — | Araç türü var, stok tutarı yok |
| `impatienceLevel` (1–5) | Yok | Likert ("Bugün için yaşıyorum…", "harcamak daha mutlu ediyor") | Yok | "Finansal ihtiyat" faktörü | **Seçim titrasyonu** (kayıtsızlık noktası) | Yok | Elde tutma süresi | — | Kavram var. AInvest'in tek maddesi geçerlenmemiş |
| `riskPreference` (v2'de skor dışı) | Yok | 1 Likert maddesi | Yok | Yok | Yok | Yok | Risk düzeyi (3 profil) | Grable & Lytton 13 madde | Beyan tezlerde yaygın, kapasite hesabı yok |
| Demografi (AInvest'te yok) | Cinsiyet, yaş, medeni durum, eğitim, sektör | Cinsiyet, yaş, eğitim, meslek | Cinsiyet, yaş, unvan, eğitim | Yaş, fakülte, sınıf, aile | Yaş, cinsiyet, meslek | Cinsiyet, yaş, çalışma, sınıf | Yaş, cinsiyet, eğitim, meslek | — | AInvest'te bilinçli olarak yok (ayrımcılık riski) |
| Bilgi testi (AInvest'te yok) | 5 soru | OECD bilgi bölümü | Lusardi | 22 madde | — | Ölçek | Finans eğitimi | — | IQ adı "okuryazarlık" sanılabilir, ayrım belirtilmeli |

Kaynaklar: [Tosun](https://acikerisim.bartin.edu.tr/bitstream/handle/11772/16030/Sema%20Tosun.pdf?sequence=1), [Kuyumcu](https://acikerisim.uludag.edu.tr/bitstream/11452/935/1/541680.pdf), [Balcı](https://acikkaynak.bilecik.edu.tr/server/api/core/bitstreams/3f74df9f-f401-4eec-aff2-89753c55c223/content), [Oktay](https://www.isakder.org/2020/vol.1_issue.1_article03.pdf), [Albulut](https://abakus.inonu.edu.tr/server/api/core/bitstreams/51ec2ce3-1489-46e0-8ef8-7b497b81f436/content), [Ayzit](https://openaccess.bilgi.edu.tr/server/api/core/bitstreams/14701b1a-50f2-4542-bd36-2cc275732a86/content), [Albayrak](https://openaccess.marmara.edu.tr/entities/publication/25477288-88e7-412d-9240-d51f8e468d0f), [Öztürk](https://avesis.ticaret.edu.tr/dosya?id=6763b752-c071-45e0-a5a2-cc4a6a700bd2).

Bu tablodan danışmanın üçüncü sorusuna net bir cevap çıkıyor. Kavramlar örtüşüyor: gelir, gider, borç yükü, tasarruf, acil durum fonu, yatırım ve sabırsızlık tez literatürünün de kavramları. Yani "doğru şeyleri ölçüyoruz" savunulabilir. Fark ölçüm biçiminde (tutar ya da aralık/Likert) ve kapsamda. Tezlerde demografi ve bilgi testi var, AInvest'te yok. AInvest'te borç stoku ve rezerv tutarı var, tezlerde yok. Risk tarafında Türk bulguları v2 kararını destekliyor. Beyan edilen risk toleransı cinsiyet ve medeni duruma göre değişiyor: erkekler ve bekarlar daha yüksek ([Arslantürk Çöllü vd. 2019](https://dergipark.org.tr/tr/download/article-file/746732)). Bu özelliklerin finansal kapasiteyle ilgisi yok, dolayısıyla kapasiteyi verilerden ölçmek daha savunulabilir.

Tezler hiçbir IQ eşiğini Türk verisiyle kalibre etmeye yetmiyor, ama **makullük kontrolü** için kullanılabilecek paylar veriyor. Tasarruf yapanların payı Tosun'da %80,9, Oktay'da %73,1. Oktay'da tasarruf edenlerin %36,3'ü ≤%10, %30,8'i %10–20, %19,4'ü >%20 oranında biriktiriyor ([Oktay & Kandil Göker 2020](https://www.isakder.org/2020/vol.1_issue.1_article03.pdf)). Kuyumcu'da acil durumda **%49,4** aileden borç alıyor, **%10,6** "hiçbir yerden bulamam" diyor ([Kuyumcu 2018](https://acikerisim.uludag.edu.tr/bitstream/11452/935/1/541680.pdf)). LiTS IV verisine göre hanelerin yaklaşık **%52,5**'i finansal olarak kırılgan ([DergiPark](https://dergipark.org.tr/en/pub/gjeb/article/1836129)). SCF'den türetilen ve TL'ye ölçeklenen kümede "Low cash reserve" uyarısı alan profil payı bu değerlerden çok uzaksa, bu ya ölçeklemenin ya da eşiğin sorgulanması için bir işarettir. Kavramlar birebir aynı olmadığı için bu yalnızca kaba bir kontrol. Kısa vadede eklenebilecek üç şey var (karar ekibin): Kuyumcu'nun "acil parayı nereden bulursunuz" sorusu `cashReserve` için bir çapraz kontrol olabilir, sabırsızlık için tek bir titrasyon sorusu sorulabilir, tezlerle kıyas yapılabilsin diye de isteğe bağlı bir yaş aralığı alanı eklenebilir.

---

## 4. Eşiklerin çoğu literatürle uyumlu, tasarruf, gider ve özel kurallar ayrışıyor

### Kıyas çerçeveleri

Üç kaynak ağırlık taşıyor. Financial Health Network'ün **FinHealth Score**'u 8 sorunun basit ortalaması: her soru 0–100 puan alıyor ve %12,5 ağırlık taşıyor. Kademeler: 0–39 Vulnerable, 40–79 Coping, 80–100 Healthy. Likit birikim sorusunda 6+ ay 100, 3–5 ay 75, 1–2 ay 50, 1–3 hafta 25 puan alıyor ([FinHealth Toolkit 2021](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf)). Araştırma kullanımı ücretsiz, ticari kullanım lisans gerektiriyor ([FinHealth metodoloji](https://finhealthnetwork.org/tools/financial-health-score/finhealth-score-methodology/)). Hakemli tek oran kaynağı **Greninger, Hampton, Kitt & Achacoso (1996)**. 156 planlamacı ve eğitimciyle üç turluk bir Delphi çalışması. Uzlaşılan değerler şunlar: likit varlık ≥ 2,5 aylık gider (medyan 3), tasarruf ≥ brüt gelirin %10'u, vergi sonrası gelire göre toplam borç ödemesi ≤ %35 (tehlike ≥ %45), konut dışı borç ödemesi ≤ %15 (tehlike ≥ %20), toplam gider ≤ %80 (tehlike ≥ %90). Önemli bir ayrıntı: çalışmada **aylık giderin içine borç ödemeleri de dahil** ([Greninger vd. 1996](https://openjournals.libs.uga.edu/fsr/article/download/3790/3237)). ECB ise likit varlıkları borç servisi ve temel tüketimin 1 ayını karşılamayan haneyi **"illiquid"** sayıyor ([ECB FSR Kasım 2022](https://www.ecb.europa.eu/pub/financial-stability/fsr/special/html/ecb.fsrart202211_02~8c5b8be620.ga.html)). Yaygın olarak anılan %43 DTI tavanı bir ABD konut kredisi kuralı. CFPB bu tavanı Aralık 2020'de fiyat temelli bir testle **değiştirdi** ([Federal Register 85 FR 86308](https://www.govinfo.gov/content/pkg/FR-2020-12-29/html/2020-27567.htm)). Greninger'in kendisi de oranların bir "kırmızı bayrak" olduğunu, sınırın dışında kalmanın finansal sağlıksızlık anlamına gelmediğini vurguluyor.

### Faktör faktör kıyas (v2 = `faz2/iq-v2`, 742727f; main'de henüz v1)

| Faktör (v1 → v2 puan) | AInvest v2 kuralı | Kıyas | Uyum | Öneri |
|---|---|---|---|---|
| **CashReserveMonths** (20 → 25) | Rezerv = nakit + %50 yatırım. **Payda = gider (taksit hariç).** ≥6 ay 25, ≥3 ay 15, ≥1 ay 8, <1 ay 0 | FinHealth: 6+/3–5/1–2 ay/1–3 hafta = 100/75/50/25. Greninger: medyan 3 ay, profil ≥2,5, giderin içinde borç ödemesi var. ECB: <1 ay "illiquid" | **Kırılma noktaları uyumlu.** Ara puanlar sert (%60 ve %32, FinHealth'te %75 ve %50). Payda borçlu kullanıcıda rezervi şişiriyor. Yatırımın yarısını saymak FinHealth ve Greninger'den cömert | Payda = **gider + taksit**. Ara puanları FinHealth oranlarına çek: 25/19/12/6/0 (≥6/≥3/≥1 ay/≥1 hafta/altı) |
| **DebtToIncomeRatio** (20 → 25) | min(taksit/gelir: ≤%10 25, ≤%20 15, ≤%36 8, >%36 0 ; net borç/yıllık gelir: ≤0,5 25, ≤1 15, ≤3 8, >3 0) | Greninger konut dışı: makul ≤%15 (medyan %10), tehlike ≥%20. Toplam: makul ≤%35, tehlike ≥%45. SCF: %8,6'nın ödemesi gelirin %40'ından fazla | Taksitler çoğunlukla konut dışıysa uyumlu. %36 bir ABD kuralı ve tehlike eşiğinden katı. **Net borç yılı eşiklerinin literatürde karşılığı yok** | Koru. %36'yı "pratik kural" diye belgele. Formda **kart ödemelerinin dahil olduğunu** yaz. Net borç yılı eşiklerini duyarlılık analizine sok |
| **SavingsRate** (20 → 25) | (gelir − gider − taksit)/gelir: ≥%20 25, ≥%10 15, ≥0 8, <0 0 | Greninger: ≥%10 (uzlaşı). %20 yalnızca popüler 50/30/20 kuralı (birincil kaynak doğrulanmadı) | **İki kat sert** | ≥%10 → **20**, ≥%20 → 25. Yani %20 "üst hedef" olur |
| **ExpenseRatio** (15 → 15) | gider/gelir: ≤%40 15, ≤%60 9, ≤%80 5, >%80 0 | Greninger: makul ≤%80, tehlike ≥%90. Uzmanların %40'ı bunu en yararlı oran seçmiş | **Çok sert.** Uzmanların "makul" bulduğu kullanıcı 15'te 5 alıyor. **Tasarrufla eşdoğrusal** | A (hemen): ≤%60 15, ≤%80 10, ≤%90 4, >%90 0. B (v3): Tasarrufla birleştir ve 15 puanı eksik bir boyuta ver |
| **Impatience** (10 → 10) | Öz bildirim 1–5 → 10/8/5/2/0 | GPS: nicel titrasyon + nitel öz değerlendirme, deneysel ağırlıklarla geçerlenmiş. Ayzit: titrasyon. Kuyumcu: OECD Likert maddeleri | **Geçerlenmemiş tek madde** | Ağırlık 10 kalsın. GPS tipi iki soruya ya da 2–3 Türkçe OECD maddesine geç. O zamana kadar "öz bildirim (geçerlenmemiş)" diye etiketle |
| **RiskAlignment** (15 → kaldırıldı) | v2'de skor dışı, `riskProfile` da kaldırıldı | CFA RF 2017: kapasite ile tolerans ayrı şeyler. MiFID II/SPK ikisini birlikte ister. Türk bulguları: beyan cinsiyet ve medeni duruma göre değişiyor | **Doğru karar** (danışmanın 2. notu) | Skora geri koyma. Beyan isteğe bağlı verilirse "beyan ↔ kapasite" kartını **skor dışı** göster (yenilik iddiası korunur) |
| **Segmentler** | LOW 0–40, MEDIUM 41–70, HIGH 71–100 | FinHealth 0–39 / 40–79 / 80–100. CFPB resmî eşik yok demiş | LOW sınırı yakın. **HIGH daha gevşek** | HIGH ≥ 80'e çek ya da farkı belgele. HIGH yatırım önerisinin kapısını açtığı için katı olan daha güvenli |
| **Ağırlıklar** | 25/25/25/15/10 | FinHealth eşit ağırlık. OECD/JRC: ağırlık bir tercihtir, duyarlılıkla sınanmalı | Puanın %90'ı öz bildirimli tutarlardan hesaplanan oranlarda. Ödeme davranışı, sigorta ve plan boyutu yok | Eşit 20×5 alternatifiyle sağlamlık raporla |

Kaynaklar: [FinHealth](https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf), [Greninger](https://openjournals.libs.uga.edu/fsr/article/download/3790/3237), [ECB](https://www.ecb.europa.eu/pub/financial-stability/fsr/special/html/ecb.fsrart202211_02~8c5b8be620.ga.html), [SCF](https://federalreserve.gov/newsevents/pressreleases/other20261009a.htm), [GPS / Falk vd.](https://www.nber.org/papers/w23943.pdf), [IZA DP 9504](https://docs.iza.org/dp9504.pdf), [CFA RF](https://rpc.cfainstitute.org/en/research/foundation/2017/new-vistas-in-risk-profiling), [ESMA](https://www.esma.europa.eu/sites/default/files/library/esma35-43-869-_fr_on_guidelines_on_suitability.pdf), [OECD/JRC](https://knowledge4policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf).

Payda sorunu küçük görünüyor, ama borçlu kullanıcının skorunu doğrudan değiştiriyor. Bir örnek: aylık gider 10.000, taksit 5.000, rezerv 30.000. Bugünkü formül 30.000/10.000 = **3,0 ay** ve 15 puan veriyor. Greninger ve ECB'nin tanımıyla hesap 30.000/15.000 = **2,0 ay** ve 8 puan. Gelir kesildiğinde taksit de ödenmeye devam ettiği için ikinci tanım kullanıcının gerçek dayanma süresini veriyor.

### Gider faktörü tasarrufu ikinci kez sayıyor

Kod düzeyindeki en önemli tasarım bulgusu şu: tanım gereği **tasarruf oranı = 1 − gider oranı − taksit oranı** (`FinancialIqCommandManager.cs`). Gelir, gider ve taksitten oluşan üç girdi, v2'de SavingsRate (25) ve ExpenseRatio (15) olmak üzere 40 puanı tamamen, DebtToIncomeRatio'nun taksit ayağını (25) da kısmen belirliyor. Somut bir örnek: borcu olmayan ve gelirinin yarısını biriktiren bir kullanıcı SavingsRate'ten tam 25 alıyor, ama gider oranı %50 olduğu için ExpenseRatio'dan 15 yerine 9 alıyor. Aynı davranış hem ödüllendiriliyor hem cezalandırılıyor. Gider oranı %85, borcu yok ve %15 biriktiren bir kullanıcı ise ExpenseRatio'dan **0** alıyor. Oysa Greninger'in uzmanlarına göre bu kullanıcı "makul" (%80) ile "tehlike" (%90) arasında bir yerde. OECD/JRC el kitabı ağırlıklandırmadan önce iç tutarlılık kontrolü yapılmasını istiyor ([JRC 10 adım](https://knowledge4policy.ec.europa.eu/composite-indicators/toolkit_en/navigation-page/10-step-guide_en)). SCF türevi kümede SavingsRate–ExpenseRatio korelasyonunun çok yüksek çıkması beklenir, bu da çift sayımı sayıyla gösterir. İki seçenek var. Kısa vadede ExpenseRatio'yu Greninger eşiklerine çekin (seçenek A). Bu "sertliği" giderir ama çift sayımı gidermez. v3'te ExpenseRatio'yu SavingsRate'le birleştirip 15 puanı literatürde olup AInvest'te olmayan bir boyuta verin (seçenek B). Adaylar: faturaları zamanında ödeme (FinHealth Q2), kart borcunu devretme (Türkiye'de kartların hanehalkı finansal borcundaki payı ~%50) ([Dünya](https://www.dunya.com/ekonomi/hanehalki-borclulugu-artti-sirketler-dis-finansmana-yoneldi-haberi-826043)), sigorta ya da plan yapma. B yeni bir girdi alanı gerektirir. `factorBreakdown` alan adları sözleşme olduğu için iki kişinin onayıyla ve isteğe bağlı alan olarak eklenmeli.

### Nominal TL kurallarının dayanağı yok ve enflasyonda anlamını yitiriyor

`VERY_HIGH_INCOME` (aylık gelir ≥ 1.000.000 TL ve net borç ≤ 1 yıllık gelir → 100), `VERY_HIGH_WEALTH` (net servet ≥ 10.000.000 TL → 100) ve `EXTREME_DEBT` (net borç ≥ 100.000.000 TL → 0) danışmanın "girdileri sınırlamayın" notuna verilmiş akıllıca bir cevap. Ama incelenen hiçbir çerçevede karşılıkları yok. Ayrıca yüksek enflasyonda reel anlamları her yıl değişiyor. Servet kuralının bir sorunu daha var: nakit akışını tamamen yok sayıyor. Oysa yukarıdaki her çerçeve nakit akışını temel boyut sayıyor. Öneri: kuralları **orana** çevirin. `VERY_HIGH_WEALTH` yerine "rezerv ≥ 120 aylık (gider + taksit)" gibi bir kural düşünülebilir. Örnekteki 10.000.000 net servet ve 50.000 aylık gider zaten ~200 ay ediyor. Böylece kural enflasyondan bağımsız olur ve likiditeye bakar. `EXTREME_DEBT` yerine "net borç ≥ 10 yıllık gelir" gibi bir kural düşünülebilir. Mevcut `HighNetDebtYears = 3` ile tutarlı ve oran tabanlı. `VERY_HIGH_INCOME` için eşik net asgari ücretin katı olarak tanımlanıp her yıl güncellenebilir. Asgari ücret değeri resmî kaynaktan alınmalı. Bu sayıların hepsi bir tasarım tercihi. Duyarlılık analiziyle sınanmalı ve `ScoringVersion` yükseltilerek yayımlanmalı.

### Yatırılabilir pay = clamp(IQ−30, 0, 70) tek başına duramaz

Planlanan formül IQ 30'da %0, HIGH segmentin başladığı 71'de %41, 100'de %70 veriyor. Kaynaklarda −30 kaydırmayı ya da %70 tavanını destekleyen hiçbir şey yok. Daha önemlisi, formül kapasite ile dağılım kararını birbirine karıştırıyor. CFA Institute Research Foundation, sektörün risk toleransını "sahte bir kesinlikle" ölçmeye fazla, risk kapasitesini anlamaya ise çok az çaba harcadığını yazıyor ([CFA RF 2017](https://rpc.cfainstitute.org/en/research/foundation/2017/new-vistas-in-risk-profiling)). ESMA'nın MiFID II uygunluk kılavuzu hem risk toleransını hem kayıp taşıma kapasitesini istiyor ([ESMA](https://www.esma.europa.eu/sites/default/files/library/esma35-43-869-_fr_on_guidelines_on_suitability.pdf)). SPK'nın yerindelik testi de yatırım amacını, vadeyi ve risk/getiri tercihini, uygunluk testi bilgi ve tecrübeyi soruyor ([SPK](https://spk.gov.tr/kurumlar/yatirim-kuruluslari/araci-kurumlar/uygunluk-ve-yerindelik-testleri)). Türk portföy şirketleri de yatırım süresini soruyor ([Ahlatcı Portföy](https://www.ahlatciportfoy.com.tr/ana-sayfa/risk-profili)). Öneri: clamp formülünü yalnızca **kapasite tavanı** olarak kullanın. Yüzdeyi göstermeden önce dört kısa soru sorun: vade, amaç, bilgi/tecrübe ve beyan edilen tolerans. Çıktıyı projenin "gerekçe, karar değil" ilkesine uygun olarak eğitsel bir dille sunun.

### Etiket olmadan doğrulama

Etiket yokken standart referans OECD/JRC *Handbook on Constructing Composite Indicators* (2008). El kitabı ağırlıklandırmadan önce iç tutarlılık kontrolü, ağırlık ve eşik tercihleri için de belirsizlik ve duyarlılık analizi istiyor ([OECD](https://www.oecd.org/en/publications/handbook-on-constructing-composite-indicators-methodology-and-user-guide_9789264043466-en.html), [JRC PDF](https://knowledge4policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf)). Model tercihlerinin skorlara ve sıralamalara yayıldığı, bu yüzden sağlamlığın sınanması gerektiği ayrıca gösterilmiş ([KU Leuven](https://lirias.kuleuven.be/bitstream/123456789/119295/1/Dps0603.pdf)). CFPB kendi ölçeğini kredi notu ve maddi sıkıntı gibi nesnel göstergelerle doğruladı ([CFPB kullanım kılavuzu](https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf)). AInvest için uygulanabilir yedi katmanlı bir plan:

| # | Yöntem | Ne gösterir | Veri | Sahip | Ne zaman |
|---|---|---|---|---|---|
| 1 | **Persona tablosu** (görünüş geçerliliği): 8–10 kanonik profil ve beklenen segment. Seed betiğinde ve birim testlerinde kısmen hazır | Kurallar sezgiyle uyumlu mu | `seed_demo_users.py`, xUnit | Aykut | Toplantıdan önce |
| 2 | **Dış dağılım kıyası**: SCF türevi kümede taksit/gelir > %40 payı ↔ SCF PIR40 %8,6. Rezerv < 1 ay payı ↔ ECB "illiquid" tanımı | Faktör hesapları gerçek verideki bilinen paylarla tutarlı mı | SCF | Ahmet | Pzt–Sal |
| 3 | **Duyarlılık**: eşikler ±%20, ağırlıklar v1/v2/eşit/v2.1 | Kaç profil segment değiştiriyor, hangi varsayım kritik | SCF + 1.200 sentetik | Aykut | Sal |
| 4 | **İç tutarlılık**: faktörler arası Spearman korelasyonu | Çift sayım (Savings ↔ Expense) | SCF | Aykut | Sal |
| 5 | **Yakınsak geçerlik**: 20–40 gönüllü AInvest profili + geçerli bir Türkçe ölçek (Sunal 2012 Finansal İyi Oluş ya da Özkılıççı & Onay Kılıç 2025 Finansal Stres). İsteğe bağlı CFPB FWB-5 (çevirisi geçerlenmemiş) | IQ ile öznel iyi oluş arasındaki Spearman ρ | Pilot anket | Ahmet | Toplantıdan sonra |
| 6 | **Bilinen gruplar**: "acil parayı hiçbir yerden bulamam" ya da "faturaları geciktiriyorum" diyenlerin IQ'su daha düşük mü | Ayırt edicilik | Pilot anket | Ahmet | Toplantıdan sonra |
| 7 | **Mini-Delphi**: 3–5 uzman (danışman, finans öğretim üyesi, banka kredi analisti), iki turda eşik ve ağırlık puanlaması (Greninger'in yöntemi) | Uzman uzlaşısı | Form | Aykut | Aralık başı |
| (8) | **GMSC vekil-etiket** (isteğe bağlı): (gider + taksit)/gelir ile türetilen alt skorun gecikmeyi sıralama AUC'si | Yalnızca nakit akışı bileşeni | GMSC | Ahmet | Zaman kalırsa |

CFPB FWB'nin Türkçe geçerlenmiş bir uyarlaması bulunamadı. CFPB madde ifadelerinin değiştirilmesinin puan tablolarını geçersiz kıldığını açıkça söylüyor. Bu yüzden pilotta asıl ölçüt olarak Türkçede geçerlenmiş bir ölçek kullanılmalı. Sunal'ın örneklemi yalnızca öğrencilerden oluşuyor, bu da sınırlılık olarak yazılmalı ([Sunal 2012](https://dergipark.org.tr/en/pub/eab/article/473710), [Özkılıççı & Onay Kılıç 2025](https://dergipark.org.tr/en/pub/huefd/article/1476722)). Pilot anket için İÜC'de etik kurul onayı gerekip gerekmediği danışmana sorulmalı. Bu araştırmada bu konu incelenmedi.

### Önerilen değişiklikler: v2.1 (hemen, toplantıda onaylatarak) ve v3

| Sürüm | Değişiklik | Gerekçe | Sözleşme etkisi |
|---|---|---|---|
| v2.1 | Rezerv paydası = gider + taksit | Greninger, ECB | Yok (aynı alan adı) |
| v2.1 | Rezerv ara puanları 25/19/12/6/0 (≥6/≥3/≥1 ay/≥1 hafta/altı) | FinHealth Q3 oranları | Yok |
| v2.1 | SavingsRate ≥%10 → 20 | Greninger %10 uzlaşısı | Yok |
| v2.1 | ExpenseRatio ≤%60/≤%80/≤%90 → 15/10/4/0 | Greninger makul %80, tehlike %90 | Yok |
| v2.1 | Özel kurallar oran tabanlı (rezerv ayı, net borç yılı, asgari ücret katı) | Dayanak yok, enflasyon | `appliedRule` değerleri korunabilir |
| v2.1 | `ScoringVersion = "v2.1"`, tasarım tercihlerini `docs/`'ta bir kural tablosunda belgele | Danışmanın "IQ kural tablosu" isteği | Yok |
| Karar | HIGH ≥ 80 (FinHealth) ya da 71'de kal ve belgele | Yatırım önerisinin kapısı | Segment sınırları (iki kişi onaylar) |
| v3 | ExpenseRatio'yu Savings'e kat, 15 puanı yeni bir davranış boyutuna ver (fatura gecikmesi / kart borcu devri) | Çift sayım, eksik boyut | **Yeni isteğe bağlı alan, iki kişi onaylar** |
| v3 | Sabırsızlık: GPS tipi iki soru ya da 2–3 Türkçe OECD maddesi | Tek madde geçerlenmemiş | `impatienceLevel` korunur, yeni isteğe bağlı alanlar |
| v3 | Yatırımın rezerve katkısını varlık türüne göre ayır (TL mevduat/PPF %100, döviz/altın kısmi, hisse düşük) | Enflasyon, likidite | Yeni isteğe bağlı alanlar |
| v3 | Kart borcu > 2× aylık gelir uyarısı | BDDK kart limiti katları (2×/4×), tasarım tercihi | Yeni uyarı metni |

BDDK'nın kart limiti kuralı tüm bankalarda limiti ilk 2 yılda aylık gelirin 2 katı, sonra 4 katıyla sınırlıyor. Basında 400.000 TL'lik toplam tavan da geçiyor ([Sözcü](https://www.sozcu.com.tr/resmi-gazete-de-yayimlandi-bu-siniri-asan-kredi-karti-limitlerinin-tamami-dusurulecek-p288813), [Alomaliye](https://www.alomaliye.com/2026/01/31/bddk-basin-aciklamasi-30-ocak-2026/), ikincil kaynaklar, Resmî Gazete'den teyit edilmeli). Bu kural hane için bir eşik değil. Yalnızca Türkiye'ye özgü bir makullük dayanağı olarak kullanılmalı. Koç (AI) açıklamaları her sürüm değişikliğinde güncellenmeli. `appliedRule` doluysa skoru kuralla açıklama kuralı korunmalı.

---

## 5. Danışmana ne söyleriz (26 Kasım)

| Danışmanın isteği | Söyleyeceğimiz | Elimizdeki kanıt | Danışmandan istediğimiz |
|---|---|---|---|
| 1. Sentetik yerine hazır veri | "AInvest'in yedi alanını birlikte veren hazır veri yok. ABD Fed SCF 2025 beş alanı hane başına veriyor. Test kümesini SCF'den türettik, TÜİK/TCMB istatistikleriyle TL'ye ölçekleyip kontrol ettik. Gider ve sabırsızlık türetilmiş alanlar, bunu açıkça yazıyoruz. 1.200 rastgele profili yalnızca sınır durumları ve duyarlılık için tutuyoruz." | SCF eşlemesi, skor dağılımı, PIR40 kıyası | TÜİK B grubu başvurusunu (HBA/GYKA, 665 TL/yıl, pilot bitince) sizin adınıza yapabilir miyiz? |
| 2. YÖK tez incelemesi | "40'tan fazla kayıt, 10 tam metin. Sosyal bilimler tezleri aralık ve Likert ile ölçüyor, tek ilde, ham veri paylaşmıyor. Mühendislik tezleri etiketli veriyle kara kutu kredi modelleri kuruyor. Tutar tabanlı, açıklanabilir bir finansal sağlık skoru kuran tez bulamadık. Tez No'ları YÖK'ten elle doğruluyoruz." | Katalog + karşılaştırma tablosu | Bakmamızı istediğiniz belirli bir tez ya da ekol var mı? |
| 3. Girdiler tezlerle tutarlı mı | "Kavramlar örtüşüyor, ölçüm biçimi farklı. Tezlerde gelir ve harcama aralıkla var, taksit, borç stoku, rezerv ve yatırım tutarı hiç yok. Bizde demografi ve bilgi testi yok. Risk beyanını skordan çıkardık, çünkü Türk bulgularında beyan cinsiyet ve medeni duruma göre değişiyor; bu sizin 2. notunuzla da uyumlu." | Alan × tez tablosu | Yaş aralığını isteğe bağlı ekleyelim mi? |
| 3b. Eşikler | "Rezerv ve taksit eşiklerimiz FinHealth ve Greninger (1996) ile uyumlu. Tasarruf ve gider eşiklerimiz literatürden sert, gider faktörü tasarrufu ikinci kez sayıyor. TL ile tanımlı üç kuralın dayanağı yok, oran tabanlı hale getiriyoruz (v2.1)." | Faktör kıyas tablosu + duyarlılık sonucu | v2.1'i onaylıyor musunuz? HIGH eşiği 71 mi kalsın, 80 mi olsun? |
| Doğrulama | "Etiketimiz yok. OECD/JRC yöntemini izliyoruz: duyarlılık, iç tutarlılık, Türkçe geçerli bir ölçekle yakınsak geçerlik ve sizin de katılacağınız küçük bir uzman paneli." | Doğrulama planı | Pilot anket için etik kurul gerekir mi? Uzman paneline katılır mısınız? |
| Söylemeyeceklerimiz | "Türkiye'yi temsil ediyoruz", "AUC IQ'yu doğruladı", "eşikler Türk verisiyle kalibre edildi" | — | — |

---

## 6. Öncelikli iş listesi

| Öncelik | İş | Sahip | Süre | Bitiş | Çıktı |
|---|---|---|---|---|---|
| P0 | SCF 2025 → AInvest dönüştürme betiği (gider imputasyonu, eşleme dokümanı). Ham veri repoya girmez | **Ahmet** | 1 gün | Pzt 23 | `scf_to_ainvest.py`, yerel CSV |
| P0 | Kayıt yazmayan toplu skorlama aracı (`CalculateScore`, v2 ve v2.1 varyantları). `POST /calculate` `iq_history`'yi kirletir | **Aykut** | 2–3 sa | Pzt 23 | `IqBatchScorer` |
| P0 | SCF kümesini skorla. PIR40 kıyası, segment payları, faktör geçme oranları | **Ahmet** | ½ gün | Sal 24 | Tablo + grafik |
| P0 | TL ölçekleme (tek katsayı), Türk hedefleriyle kontrol, CFPB'den sabırsızlık ataması, 1.200 sentetik ile SCF kümesini yan yana koyma | **Ahmet** | ½ gün | Sal 24 | Karşılaştırma tablosu |
| P0 | Duyarlılık (±%20, ağırlık varyantları) ve faktör korelasyon matrisi | **Aykut** | ½ gün | Sal 24 | Sağlamlık özeti |
| P0 | Tez No'ları elle doldurma. Bölüm 2'deki anahtar kelimelerle YÖK'te 30 dk tarama | **Aykut** (A), **Ahmet** (B) | 1 sa | Çar 25 | Güncel katalog |
| P0 | Toplantı paketi: 2–3 sayfalık doğrulama ön raporu + konuşma notları | **Aykut** (IQ), **Ahmet** (veri) | ½ gün | Çar 25 | PDF/slayt |
| P1 | Onay gelirse v2.1 (payda, ara puanlar, tasarruf, gider, oran tabanlı kurallar, `ScoringVersion`) + testler + kural tablosu | **Aykut** | 1 gün | 28 Kas | PR (iki kişi review eder) |
| P1 | Koç ve Asistan promptlarını v2/v2.1'e göre güncelle (`appliedRule`, `version`, `riskProfile`'ın kalkması) | **Ahmet** | 2 sa | 28 Kas | Faz 3 PR'ı |
| P1 | Pilot anket: AInvest profili + Türkçe geçerli ölçek + "acil para" ve "fatura gecikmesi" soruları, 20–40 gönüllü | **Ahmet** | 1 hafta | Aralık 1. hafta | Yakınsak geçerlik ve bilinen gruplar |
| P1 | Mini-Delphi formu (eşikler ve ağırlıklar, 2 tur) | **Aykut** | 3 sa + bekleme | Aralık 2. hafta | Uzman uzlaşısı |
| P1 | Yatırılabilir pay: kapasite tavanı + vade, amaç, bilgi ve tolerans soruları, eğitsel dil | **Aykut** (alanlar), **Ahmet** (AI anlatımı) | 1 gün | Faz 3 içinde | Tasarım notu |
| P2 | GMSC vekil-etiket testi | **Ahmet** | 2–3 sa | Zaman kalırsa | AUC, sınırlılık notu |
| P2 | v3: Expense ↔ Savings birleşmesi + yeni davranış boyutu. Sabırsızlık için GPS/OECD maddeleri. Varlık türüne göre rezerv | **Aykut** (+ Ahmet onayı) | 2–3 gün | Ocak | Sözleşme PR'ı |
| P2 | TÜİK B grubu başvurusu (danışman üzerinden), LiTS IV erişim kontrolü | **Aykut** + danışman | — | Pilot bitince | Gelecek çalışma |

---

## Sonuç

Danışmanın üç isteği aslında tek bir eksiğe işaret ediyor: Financial IQ'nun dışarıdan bir dayanağı yok. Bu araştırmanın gösterdiği şey, dayanağın tek bir "doğru veri setinden" gelmeyeceği. Dayanak üç parçanın birleşiminden kurulabilir. Gerçek dağılımları SCF verecek. Eşiklerin gerekçesini hakemli bir uzman uzlaşısı (Greninger) ve yaygın kullanılan bir çerçeve (FinHealth) verecek. Skorun ne kadar sağlam olduğunu da OECD/JRC'nin duyarlılık yöntemi gösterecek. Türk tezleri bu yapıya veri katmıyor, ama iki şey kazandırıyor. Birincisi, kavram düzeyinde bir meşruiyet: AInvest literatürün ölçtüğü şeyleri ölçüyor. İkincisi, net bir fark: AInvest literatürün aralıkla ölçtüğünü tutarla ölçüyor ve açıklanabilir bir skora çeviriyor. Bu fark ancak skor doğrulanırsa bir katkı sayılır. Doğrulanmazsa jüri bunu "keyfî eşikler" olarak okur.

Bu araştırmanın IQ'nun yönü hakkındaki bulgusu da var. v2'deki en riskli şey ağırlıkların kaydırılması değil. Asıl risk, aynı nakit akışı bilgisinin üç faktöre dağılarak skorun üçte ikisini belirlemesi, ödeme davranışı ve likidite kalitesi gibi gerçekten eksik boyutların ise hiç ölçülmemesi. Bu yüzden v2.1'in hedefi eşikleri literatüre yaklaştırmak, v3'ün hedefi de çift sayımı yeni ve isteğe bağlı bir davranış sorusuyla değiştirmek olmalı. Perşembe günü bu sırayı kanıtla birlikte sunmak, "tamamen sentetik veriyle değerlendirdik" cümlesini "gerçek mikro veriden türetilmiş, sınanmış ve sınırları yazılmış bir skor" cümlesine çevirir.

---

## Kaynakça

**Veri kaynakları ve Türk istatistikleri**
1. TÜİK, Mikro Veri Erişimi. https://www.tuik.gov.tr/Kurumsal/Mikro_Veri
2. TÜİK, Mikro Veriye Erişim Yönergesi eki (Eurostat'ta). https://ec.europa.eu/eurostat/cache/metadata/Annexes/isoc_i_simsih2_tr_an_6.pdf
3. bianet, "TÜİK yayımladı: Türkiye'nin yüzde 60'ı borçlu". https://bianet.org/haber/tuik-yayimladi-turkiye-nin-yuzde-60-i-borclu-278354
4. Alomaliye, Yoksulluk ve Yaşam Koşulları İstatistikleri 2023. https://www.alomaliye.com/2024/01/30/yoksulluk-ve-yasam-kosullari-istatistikleri-2023/
5. TCMB, Yıllık Rapor 2024, Bölüm 2.4. https://www3.tcmb.gov.tr/yillikrapor/2024/en/m-2-4/
6. Dünya, "Hanehalkı borçluluğu arttı". https://www.dunya.com/ekonomi/hanehalki-borclulugu-artti-sirketler-dis-finansmana-yoneldi-haberi-826043
7. Halk TV, TCMB ilk çeyrek raporu. https://halktv.com.tr/ekonomi/merkez-bankasi-ilk-ceyrek-raporunu-acikladi-borc-yuku-firladi-1045999h
8. Dünya, "Vatandaşın finansal varlıklarının yüzde 54'ü para ve mevduatta". https://www.dunya.com/ekonomi/vatandasin-finansal-varliklarinin-yuzde-54u-para-ve-mevduatta-haberi-844746
9. BloombergHT, TCMB kredi kartı analizi. https://www.bloomberght.com/tcmb-kredi-karti-kullanim-egilimlerine-dair-analiz-3764988
10. BDDK, Aylık Bülten ve Veri. https://www.bddk.org.tr/BultenAylik/tr/Home/Gelismis ; https://www.bddk.org.tr/Veri
11. TBB Risk Merkezi, aylık bülten. https://www.riskmerkezi.org/download/node/14735/field_raporlar_ekler/17196
12. TCMB, Finansal Hesaplar, Hanehalkı. https://tcmb.gov.tr/wps/wcm/connect/6087dd02-1219-4347-ac08-c468c7f17327/VI.+Hanehalk%C4%B1.pdf?MOD=AJPERES&CACHEID=ROOTWORKSPACE-6087dd02-1219-4347-ac08-c468c7f17327-pDdUF6A
13. World Bank Microdata Library, Global Findex Türkiye 2024. https://microdata.worldbank.org/catalog/7990/data-dictionary/F1 ; https://microdata.worldbank.org/catalog/7990/get-microdata
14. Federal Reserve, Survey of Consumer Finances. https://www.federalreserve.gov/econres/scfindex.htm
15. Federal Reserve, basın bülteni, 9 Ekim 2026. https://federalreserve.gov/newsevents/pressreleases/other20261009a.htm
16. ICBA, "Fed survey shows growth in families' net worth". https://www.icba.org/w/fed-survey-shows-growth-in-families-net-worth
17. Federal Reserve, SCF bulletin SAS makrosu. https://www.federalreserve.gov/econres/files/bulletin.macro.txt
18. CFPB, Financial Well-Being Survey Data. https://www.consumerfinance.gov/data-research/financial-well-being-survey-data/
19. CFPB, NFWBS PUF Codebook. https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf
20. ECB, HFCS erişim formu ve pilot SSS. https://ECB.eu/home/pdf/research/hfcn/access_form_leadresearchersurname_researchersurname.pdf ; https://www.ecb.europa.eu/stats/accessing-our-data/pdf/Pilot_project_access_statistical_data-FAQ.en.pdf
21. FINRA Foundation, Data and downloads; NFCS 2024 metodolojisi. https://www.finrafoundation.org/data-and-downloads ; https://www.finrafoundation.org/sites/finrafoundation/files/2025-07/NFCS-2024-State-by-State-Methodology.pdf
22. UCI, Statlog (German Credit Data). https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data
23. UCI, Default of Credit Card Clients. https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients
24. OpenML, Give Me Some Credit; empulse dokümanı. https://api.openml.org/d/45577 ; https://empulse.readthedocs.io/en/latest/guide/datasets/give_me_some_credit.html
25. Güngör Parlakyiğit, M. & Özçiçek, Ö. (2022), *Gaziantep Üniversitesi SBD* 21(2). https://dergipark.org.tr/tr/download/article-file/2008819
26. DergiPark, HBA 2002–2016 tasarruf çalışması. https://dergipark.org.tr/tr/download/article-file/840294
27. DergiPark, HBA kantil regresyon çalışması. https://dergipark.org.tr/en/download/article-file/1267294
28. *Gazi İktisat ve İşletme Dergisi* (2026), hanehalkı finansal kırılganlığı (LiTS IV). https://dergipark.org.tr/en/pub/gjeb/article/1836129
29. KHAS, "En zenginler" sonuç raporu (2025). https://point.khas.edu.tr/wp-content/uploads/2025/09/en_zenginler_sonuc_raporu_30nisan.pdf

**Sosyal bilimler tezleri ve Türk ölçekleri**
30. Tosun, S. (2022), YL, Bartın Ü. https://acikerisim.bartin.edu.tr/bitstream/handle/11772/16030/Sema%20Tosun.pdf?sequence=1
31. Kuyumcu, O. (2018), YL, Bursa Uludağ Ü. https://acikerisim.uludag.edu.tr/bitstream/11452/935/1/541680.pdf
32. Balcı, S. (2022), YL, Bilecik Şeyh Edebali Ü. https://acikkaynak.bilecik.edu.tr/server/api/core/bitstreams/3f74df9f-f401-4eec-aff2-89753c55c223/content
33. Albulut, İ. İ. (2020), YL, İnönü Ü. https://abakus.inonu.edu.tr/server/api/core/bitstreams/51ec2ce3-1489-46e0-8ef8-7b497b81f436/content ; https://abakus.inonu.edu.tr/items/4e2c4e1b-6154-4976-9d61-f6ba7881a5eb
34. Ayzit, Z. C. (2014), YL, İstanbul Bilgi Ü. https://openaccess.bilgi.edu.tr/server/api/core/bitstreams/14701b1a-50f2-4542-bd36-2cc275732a86/content ; https://openaccess.bilgi.edu.tr/items/9dcb0a36-5634-45d7-801d-221daf3842ed/full
35. Oktay, M. & Kandil Göker, İ. E. (2020), *İşletme Akademisi Dergisi* 1(1). https://www.isakder.org/2020/vol.1_issue.1_article03.pdf
36. Albayrak, M. A. (2023), Marmara Ü. https://openaccess.marmara.edu.tr/entities/publication/25477288-88e7-412d-9240-d51f8e468d0f
37. Ergün, K. & Serel (2019), *İTOBİAD* 8(2). https://dergipark.org.tr/tr/pub/itobiad/article/560067
38. Sarıgül, H. (2020), *Yükseköğretim ve Bilim Dergisi* 10(1). https://dergipark.org.tr/en/pub/higheredusci/article/918359 ; https://dergipark.org.tr/en/download/article-file/1711850
39. YÖK Açık Bilim, Tokat kamu çalışanları tezi. https://acikbilim.yok.gov.tr/handle/20.500.12812/619037
40. Şahin & Barış (2017), *Çankırı Karatekin Ü. İİBF Dergisi* 7(2); GOPSBAD makalesi. https://dergipark.org.tr/ckuiibfd/issue/31317/332555 ; https://dergipark.org.tr/en/pub/gopsbad/article/617354
41. ResearchGate, "Finansal Okuryazarlık: Hane Halkı Üzerine Bir Araştırma". https://www.researchgate.net/publication/322085233_Finansal_Okuryazarlik_Hane_Halki_Uzerine_Bir_Arastirma
42. Arslantürk Çöllü, Akgün & Altın (2019), *KTÜ SBE Sosyal Bilimler Dergisi* 9(17). https://dergipark.org.tr/tr/download/article-file/746732
43. YÖK Açık Bilim 738063 (okuryazarlık ve risk tutumu). https://acikbilim.yok.gov.tr/handle/20.500.12812/738063
44. YÖK Açık Bilim 733427 (1.347 bireysel yatırımcı). https://acikbilim.yok.gov.tr/handle/20.500.12812/733427
45. YÖK Açık Bilim 639802 (KHAS doktora, HBA 2003–2012). https://acikbilim.yok.gov.tr/handle/20.500.12812/639802?show=full
46. Boğaziçi Ü. (2009), hanehalkı borçluluğu YL tezi. https://digitalarchive.library.bogazici.edu.tr/bitstreams/0dbc9ec9-2cf7-40e7-8c4d-b701640ebdc2/download
47. Erişen & Yılmaz (2021), *Journal of Academic Value Studies* 7(3); Dew & Xiao (2011). https://ideas.repec.org/a/atj/journl/v7y2021i3p194-202.html ; https://papers.ssrn.com/abstract=2061265
48. Sunal, O. (2012), *Ege Akademik Bakış*. https://dergipark.org.tr/en/pub/eab/article/473710
49. Özkılıççı & Onay Kılıç (2025), *Hacettepe Ü. Edebiyat Fakültesi Dergisi* 42(2). https://dergipark.org.tr/en/pub/huefd/article/1476722 ; https://dergipark.org.tr/en/download/article-file/3898464
50. Sarıgül, H. (2015), *Yönetim ve Ekonomi Araştırmaları Dergisi*. https://dergipark.org.tr/en/pub/yead/article/234376
51. Garanti BBVA, "Acil durum fonu hakkında her şey". https://www.garantibbva.com.tr/blog/acil-durum-fonu-hakkinda-her-sey

**Mühendislik, YBS ve finans tezleri ve bağlam**
52. Yıldırım, İ. (2021), YL, Marmara Ü. https://katalog.marmara.edu.tr/veriler/yordambt/cokluortam/1C/61e6cd53e98fa.pdf
53. Öztürk, E. (2022), YL, İstanbul Ticaret Ü. https://avesis.ticaret.edu.tr/dosya?id=6763b752-c071-45e0-a5a2-cc4a6a700bd2
54. Balıkesir Ü. (2019), optimum portföy YL. https://dspace.balikesir.edu.tr/xmlui/handle/20.500.12462/5578
55. BMIJ, portföy optimizasyonu makalesi (YL tezinden). https://www.bmij.org/index.php/1/en/article/download/1641/1498/7868
56. Özdemir, M. (2020), MA, Boğaziçi Ü. https://digitalarchive.library.bogazici.edu.tr/bitstreams/99d00082-c350-46a2-8096-e27a52057c40/download
57. Gültekin, A. B. (2025), YL, İTÜ. https://polen.itu.edu.tr/entities/publication/8e27fff6-e9ef-4e12-9e85-ecfe96f7b06b
58. YÖK Açık Bilim 605410 (USD/TRY hibrit model). https://acikbilim.yok.gov.tr/handle/20.500.12812/605410
59. Akdoğan & Anbar (2024), *Borsa Istanbul Review*; Uludağ AVESİS. https://www.sciencedirect.com/science/article/pii/S2214845024001571 ; https://avesis.uludag.edu.tr/yayin/84627137-967a-4295-9ca1-025fede22f39/more-than-just-sentiment-using-social-cognitive-and-behavioral-information-of-social-media-to-predict-stock-markets-with-artificial-intelligence-and-big-data
60. Koç, O. (2019), MS, ODTÜ. https://open.metu.edu.tr/bitstream/handle/11511/43610/index.pdf
61. Taş, C. (2023), MS, ODTÜ. https://open.metu.edu.tr/bitstream/handle/11511/104525/Comparison_of_Machine_Learning_and_Standard_Credit_Risk_Models__Performances_in_Credit_Risk_Scoring_of_Buy_Now_Pay_Later_Customers.pdf
62. Tütüncü, T. E. (2022), YL, Bursa Uludağ Ü. https://acikerisim.uludag.edu.tr/handle/11452/29339
63. Colley, W. (2019), GTÜ. https://acikerisim.gtu.edu.tr/items/679a1be9-a515-455a-8dfa-2247252ff7fe
64. Kaya, K. (2016), YL, İTÜ. https://polen.itu.edu.tr/items/e0ca6c56-261d-4c52-8c49-07e48787816a
65. Donel, B. (2012), YL, İTÜ. https://polen.itu.edu.tr/items/f38106f0-17e3-431c-ac18-75d582fb41c2
66. Çelik, O. (2019), YL, Marmara Ü. https://avesis.marmara.edu.tr/yonetilen-tez/19252733-4157-4095-936f-e98ec938be08/implementation-of-technical-analysis-on-selected-cryptocurrencies
67. Bahtlı & Salur (2025), *Necmettin Erbakan Ü. SBF Dergisi* 7(2). https://dergipark.org.tr/en/download/article-file/5418374
68. Karaçam, K. (2025), MSc, İTÜ. https://polen.itu.edu.tr/server/api/core/bitstreams/1877ee05-d431-4078-a62b-b955f59d159f/content
69. Ozan, M. (2020), YL, Erciyes Ü. https://avesis.erciyes.edu.tr/yonetilen-tez/8367bb76-ec88-40b1-bf1a-162f42e683f4/derin-ogrenme-teknikleri-kullanilarak-borsadaki-hisse-degerlerinin-tahmin-edilmesi
70. Hacettepe Ü., sohbet robotları YL tezi. https://openaccess.hacettepe.edu.tr/server/api/core/bitstreams/2976bd33-e900-4a10-9ea5-794ad09790be/content
71. İKÇÜ, RFM ile müşteri segmentasyonu. https://acikerisim.ikcu.edu.tr/yayin/1743099&dil=4&q=
72. Para Dergi, Riskolog örnek portföy çalışması. https://www.paradergi.com.tr/finans/2022/05/11/robo-danisman-is-birligiyle-ornek-portfoy-calismasi
73. İş Portföy, Ahlatcı Portföy, Infina risk profili sayfaları. https://www.isportfoy.com.tr/risk-profili-anketi ; https://www.ahlatciportfoy.com.tr/ana-sayfa/risk-profili ; https://infina.com.tr/yatirimci-risk-profillemesi/
74. Robo-danışman risk profili literatürü. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7861303/ ; https://arxiv.org/pdf/1911.02067 ; https://arxiv.org/pdf/2010.01687
75. Türkçe finansal duygu analizi bağlamı. https://www.cell.com/heliyon/fulltext/S2405-8440(23)10992-3 ; https://dergipark.org.tr/tr/pub/ausbf/article/523199 ; https://dergipark.org.tr/tr/pub/gazimmfd/article/501551 ; https://dergipark.org.tr/en/pub/ngumuh/article/1839166 ; https://github.com/furkngoksu/FinTurkBERT ; http://arno.uvt.nl/show.cgi?fid=187964 ; https://arxiv.org/html/2606.29614v1
76. DDPG ile BIST30 portföyü (EPFAD). https://dergipark.org.tr/en/pub/epfad/article/1811319
77. Finansal Sağlık Endeksi Modeli (İSMMMO e-kitap). https://archive.ismmmo.org.tr/YAYINLAR/e_kitap/20102021_makine_ogrenmesinin_muhasebe_ve_finansman_alaninda_kullanimi_kitapcik.pdf
78. InCharge Finansal Sıkıntı ve Finansal Refah Ölçeği uygulaması (DergiPark). https://dergipark.org.tr/tr/download/article-file/4727790
79. Türkçe bankacılık QA sistemi (DergiPark). https://dergipark.org.tr/tr/download/article-file/1361881

**Finansal sağlık çerçeveleri, düzenleme ve yöntem**
80. Financial Health Network, FinHealth Score Toolkit 2021; metodoloji; Pulse 2025. https://finhealthnetwork.org/wp-content/uploads/2021/11/FinHealthScoreToolkit-2021.pdf ; https://finhealthnetwork.org/tools/financial-health-score/finhealth-score-methodology/ ; https://finhealthnetwork.org/score/ ; https://finhealthnetwork.org/wp-content/uploads/2025/09/Financial-Health-Pulse-2025-U.S.-Trends-Report.pdf
81. CFPB, Financial Well-Being Scale user guide (2015). https://files.consumerfinance.gov/f/201512_cfpb_financial-well-being-user-guide-scale.pdf
82. CFPB, Financial well-being in America (2017); Data spotlight 2017–2020; tüketici aracı. https://files.consumerfinance.gov/f/documents/201709_cfpb_financial-well-being-in-America.pdf ; https://www.consumerfinance.gov/data-research/research-reports/data-spotlight-financial-well-being-in-america-2017-2020/ ; https://www.consumerfinance.gov/consumer-tools/financial-well-being/results/
83. Greninger, Hampton, Kitt & Achacoso (1996), *Financial Services Review* 5(1), 57–70. https://openjournals.libs.uga.edu/fsr/article/download/3790/3237 ; https://ideas.repec.org/a/eee/finser/v5y1996i1p57-70.html
84. Federal Register 85 FR 86308 (General QM Final Rule); CFPB kural sayfası. https://www.govinfo.gov/content/pkg/FR-2020-12-29/html/2020-27567.htm ; https://www.consumerfinance.gov/rules-policy/final-rules/qualified-mortgage-definition-under-truth-lending-act-regulation-z-general-qm-loan-definition/
85. ECB, Financial Stability Review Kasım 2022, özel bölüm. https://www.ecb.europa.eu/pub/financial-stability/fsr/special/html/ecb.fsrart202211_02~8c5b8be620.ga.html
86. BDDK kart limitleri (basın). https://bianet.org/haber/bddkden-kredi-karti-ihtiyac-ve-konut-kredilerine-es-zamanli-duzenleme-316212 ; https://www.sozcu.com.tr/resmi-gazete-de-yayimlandi-bu-siniri-asan-kredi-karti-limitlerinin-tamami-dusurulecek-p288813 ; https://www.alomaliye.com/2026/01/31/bddk-basin-aciklamasi-30-ocak-2026/
87. BDDK ihtiyaç kredisi vade sınırları (basın). https://www.ntv.com.tr/ntvpara/kredilerde-vade-siniri-esnetildi,vx_T_G40EE6vfu_wYTNMPQ ; https://www.paradergi.com.tr/finans/2025/02/18/ihtiyac-kredisi-limitleri-ve-vade-sinirlari-degisti
88. TCMB Finansal İstikrar Raporu (Kasım 2025) ve özetleri. https://www.tcmb.gov.tr/wps/wcm/connect/f5a27589-73fc-4a5e-b9d9-3d5f374d57dc/Tam+Metin.pdf?MOD=AJPERES ; https://www.forbes.com.tr/ekonomi/tcmb-hanehalki-borcu-dusuk-bankalar-guclu ; https://www.bloomberght.com/finansal-istikrar-raporu-yayimlandi-3778374
89. Falk vd., "Global evidence on economic preferences" (NBER w23943); GPS geçerleme (IZA DP 9504). https://www.nber.org/papers/w23943.pdf ; https://docs.iza.org/dp9504.pdf
90. Kosfeld vd. (2026), GPS replikasyonu (SIOE). https://extranet.sioe.org/uploads/sioe2026/kosfeld-2026-01-12_121.pdf
91. Frederick (2005), Cognitive Reflection Test, *JEP*. https://www.aeaweb.org/articles?id=10.1257/089533005775196732
92. CFA Institute Research Foundation (2017), *New Vistas in Risk Profiling*. https://rpc.cfainstitute.org/en/research/foundation/2017/new-vistas-in-risk-profiling
93. ESMA, MiFID II suitability guidelines (2018) ve danışma belgesi (2017). https://www.esma.europa.eu/sites/default/files/library/esma35-43-869-_fr_on_guidelines_on_suitability.pdf ; https://www.esma.europa.eu/sites/default/files/library/2017-esma35-43-748_-_cp_on_draft_guidelines_on_suitability.pdf
94. CMS, robo-danışmanlarda uygunluk; *Journal of Digital Banking* 3(2); Oxford Risk. https://cms.law/en/bel/publication/do-humans-dream-of-electronic-advisors ; https://econpapers.repec.org/RePEc:aza:jdb000:y:2018:v:3:i:2:p:142-154 ; https://www.oxfordrisk.com/blog-posts/demonstrating-suitability-and-appropriateness-in-relation-to-mifid-ii
95. SPK, Uygunluk ve Yerindelik Testleri; Yatırım Hizmetleri ve Kuruluşları Rehberi. https://spk.gov.tr/kurumlar/yatirim-kuruluslari/araci-kurumlar/uygunluk-ve-yerindelik-testleri ; https://spk.gov.tr/data/61e496a11b41c60d1404d6b2/9%20Yat%C4%B1r%C4%B1m%20Hizmetleri%20ve%20Kurulu%C5%9Flar%C4%B1%20Rehberi%20(i-SPK.37.10)%20v3.pdf
96. OECD/JRC (2008), *Handbook on Constructing Composite Indicators*. https://www.oecd.org/en/publications/handbook-on-constructing-composite-indicators-methodology-and-user-guide_9789264043466-en.html ; https://knowledge4policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf
97. JRC, 10-step guide. https://knowledge4policy.ec.europa.eu/composite-indicators/toolkit_en/navigation-page/10-step-guide_en
98. KU Leuven / JRC bağlantılı çalışma, bileşik göstergelerde sağlamlık. https://lirias.kuleuven.be/bitstream/123456789/119295/1/Dps0603.pdf
