# Sentetik profil yerine gerçek / araştırmada kabul gören veri kaynakları (AInvest Financial IQ)

> Kapsam: AInvest `FinancialProfile` alanlarına (monthlyIncome, monthlyExpenses, monthlyDebtPayment, totalDebt, cashReserve, investmentAmount, riskPreference, impatienceLevel, + isteğe bağlı yaş) satır satır karşılık gelebilecek **kişi/hane düzeyinde** veri setleri ve kalibrasyon için **toplulaştırılmış** Türk istatistikleri. Tarih: 22 Kasım 2026. Doğrulanmamış her şey "(doğrulanmadı)" diye işaretli.

## 1. Türk kaynakları: TÜİK HBA / GYKA mikro verisi, TCMB / BDDK / TBB toplulaştırılmış istatistikleri, Findex Türkiye

### Takeaway
TÜİK'in HBA (Hanehalkı Bütçe Araştırması) ve GYKA (Gelir ve Yaşam Koşulları) mikro verileri Türkiye için en doğru kişi/hane düzeyindeki kaynaklardır. Ancak bunlara erişim için başvuru, taahhütname ve ücret gerekiyor; "araştırmacı" tanımı lisans mezununu esas alıyor ve sistem şu an pilot aşamada, İÜC de pilot listesinde yok. Bu yüzden bu veriler 2 günlük bir iş için gerçekçi değil. TCMB, BDDK, TBB Risk Merkezi ve TÜİK bültenleri ücretsizdir ve hemen kullanılabilir, ama yalnızca **toplulaştırılmış** veridir. Bu yüzden kalibrasyon ve doğrulama hedefi olarak işe yararlar, satır olarak yüklenemezler.

### Cited Findings
**TÜİK mikro veri erişimi (resmî sayfa)**
- TÜİK mikro verisi "Mikro Veriye Erişim ve Mikro Veri Kullanımı Hakkında Yönerge" ile veriliyor. Veri iki gruba ayrılıyor. **A Grubu** yalnızca Ankara'daki ve 12 bölgedeki Veri Araştırma Merkezlerinde (VAM) ya da uzaktan E-VAM üzerinden kullanılabiliyor. **B Grubu** ise taahhütname imzalandıktan sonra veriliyor; birimleri tanımlayan bilgiler gizlenmiş durumda — [TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)
- Listede HBA için `hba-tuketim` (A grubu) ve `hba_btc` (B grubu), GYKA için `gyka_kesit` ve `gyka_mikro_veri_panel` (B grubu) dosya adları görünüyor. Sayfa veri setlerini yalnızca görsel dosya adlarıyla veriyor; kapsadıkları yıllar yazmıyor — [TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)
- Başvuru `ty.tuik.gov.tr` üzerinden yapılıyor. Ücretler 08.01.2026 tarihli Döner Sermaye kararına göre: **B grubu yıl başına 665 TL** (her ek yıl için 665 TL daha); A grubu VAM'da saat başına 130 TL, uzman desteği/tablo kontrolü için saat başına 331 TL. Kamu kurumları ücretsiz, ama **üniversiteler bu muafiyetin dışında** — [TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)
- **Pilot uygulama:** A grubu protokolleri şimdilik Ankara Üniv., Ankara Hacı Bayram Veli Üniv., İstanbul Medeniyet Üniv. ve Kırşehir Ahi Evran Üniv. ile sınırlı; B grubu pilotunda İstanbul Medeniyet yok. Pilot bittikten sonra sistem herkese açılacak. **İÜC listede yok** — [TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)
- Yönerge eki "araştırmacı"yı "Lisans öğrenimini tamamlamış kullanıcı" olarak tanımlıyor. Başvuru formu (EK-1) bağlı olunan kuruma onaylatılıyor; üniversite üzerinden başvuruda bölüm başkanı ya da enstitü 15 gün içinde bilgilendiriliyor. Yükümlülüğünü yerine getirmeyen araştırmacının sonraki talepleri karşılanmıyor — [Eurostat'ta barındırılan TÜİK yönerge eki](https://ec.europa.eu/eurostat/cache/metadata/Annexes/isoc_i_simsih2_tr_an_6.pdf)
- TÜİK sayfası B grubu için "dağıtım kısıtı yok" ifadesini kullanıyor. Yine de verinin yeniden paylaşımına (örneğin GitHub'a koyma) dair açık bir hüküm sayfada yok; taahhütnamenin okunması gerekiyor — [TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)

**GYKA'dan yayımlanmış borç göstergeleri (toplulaştırılmış, haber kaynaklı)**
- Konut alımı ve konut giderleri dışında borcu ya da taksit ödemesi olan hanelerin payı 2014'te %66,5, 2023'te %58,0, **2024'te %56,8**. 2024'te nüfusun %5,2'si bu ödemeleri "yük değil", %39,1'i "biraz yük", **%12,5'i "çok yük"** olarak tanımlıyor — [bianet](https://bianet.org/haber/tuik-yayimladi-turkiye-nin-yuzde-60-i-borclu-278354), [alomaliye – Yoksulluk ve Yaşam Koşulları 2023](https://www.alomaliye.com/2024/01/30/yoksulluk-ve-yasam-kosullari-istatistikleri-2023/) (ikincil kaynak; resmî TÜİK bülteninden teyit edilmeli)

**TCMB / BDDK / TBB (toplulaştırılmış, ücretsiz)**
- Hanehalkı borcunun GSYH'ye oranı Kasım 2024'te **%9,30** ve emsal ülkelerin altında — [TCMB Yıllık Rapor 2024, 2.4](https://www3.tcmb.gov.tr/yillikrapor/2024/en/m-2-4/)
- Hanehalkı finansal borcunun GSYH'ye oranı 2026'nın ilk çeyreğinde **%10,1**'e çıktı (Finansal İstikrar Raporu haberi) — [Dünya](https://www.dunya.com/ekonomi/hanehalki-borclulugu-artti-sirketler-dis-finansmana-yoneldi-haberi-826043). Halk TV'ye göre bu oran harcanabilir gelirin yaklaşık **%25**'i — [Halk TV](https://halktv.com.tr/ekonomi/merkez-bankasi-ilk-ceyrek-raporunu-acikladi-borc-yuku-firladi-1045999h) (ikincil kaynak; TCMB tablosundan teyit edilmeli)
- Hanehalkının finansal varlıklarının %54'ü para ve mevduatta (Finansal Hesaplar haberi) — [Dünya](https://www.dunya.com/ekonomi/vatandasin-finansal-varliklarinin-yuzde-54u-para-ve-mevduatta-haberi-844746) (başlıktan; ayrıntısı okunmadı)
- Bir TCMB analizi, kişi bazında kredi kartı bakiyesi, brüt gelir ve kart limiti içeren **kurum içi** mikro veri kullanıyor. Bu veri kamuya açık değil — [BloombergHT haberi](https://www.bloomberght.com/tcmb-kredi-karti-kullanim-egilimlerine-dair-analiz-3764988)
- BDDK Aylık Bülten'de "Rapor Oluştur" aracıyla kalem ve dönem seçilebiliyor. Bireysel krediler, taksitli ve taksitsiz bireysel kredi kartları gibi kalemler var; ayrıca ayrı bir "Kredi Kartı Bilgileri" sayfası bulunuyor — [BDDK Aylık Bülten](https://www.bddk.org.tr/BultenAylik/tr/Home/Gelismis), [BDDK Veri](https://www.bddk.org.tr/Veri)
- TBB Risk Merkezi aylık bülteni bireysel kredi ve kredi kartı verilerini; doluluk oranını, il analizini ve limit aralığına göre risk dağılımını TL olarak veriyor — [Risk Merkezi bülten örneği](https://www.riskmerkezi.org/download/node/14735/field_raporlar_ekler/17196)

**Global Findex – Türkiye**
- Global Findex 2025 Türkiye verisi Dünya Bankası Microdata Library'de katalog 7990 numarasıyla duruyor: "Turkiye, 2024", `TUR_2024_FINDEX_v02_M`, DOI 10.48529/1bt1-wf64 — [Microdata Library](https://microdata.worldbank.org/catalog/7990/data-dictionary/F1)
- Kullanım koşulları: veri yalnızca kullanıcı tarafından kullanılabilir; Microdata Library'nin önceden yazılı izni olmadan **yeniden dağıtılamaz ve satılamaz**; sonuçlar yalnızca toplulaştırılmış olarak raporlanabilir; atıf zorunlu — [Get Microdata](https://microdata.worldbank.org/catalog/7990/get-microdata)

### Inferences
- TÜİK mikro verisine öğrenci olarak doğrudan başvurmak büyük olasılıkla mümkün değil, çünkü "araştırmacı" lisans mezunu olarak tanımlanıyor. Başvuru danışman öğretim üyesi üzerinden yapılmalı. Pilot aşama da bitmeli, çünkü İÜC listede yok. Bu yüzden 2 günlük takvime sığmaz, ancak tezin "gelecek çalışma" bölümü için doğru hedeftir.
- AInvest'in skoru büyük ölçüde **oranlara** dayanıyor (rezerv ayı, taksit/gelir, net borç/yıllık gelir, tasarruf oranı, gider/gelir). Bu yüzden Türk toplulaştırılmış verisi en çok iki iş için gerekli: (1) TL cinsinden mutlak eşikleri (`VERY_HIGH_INCOME` için 1.000.000 TL, `EXTREME_DEBT` için 100.000.000 TL) ve dış veri setlerinin TL'ye ölçeklenmesini doğrulamak; (2) "borcu olan hane payı ~%57", "borç/harcanabilir gelir ~%25" gibi hedef dağılımlara karşı kontrol yapmak.
- Findex Türkiye'de borç, birikim ve tasarruf tutar olarak değil, evet/hayır olarak var (bu benim bilgim, kod kitabında doğrulanmadı). Satır olarak AInvest'e yüklenemez; ancak "son 12 ayda birikim yaptı mı / borç aldı mı" payları için kalibrasyon hedefi olarak kullanılabilir.

### Gaps
- HBA ve GYKA mikro veri dosyalarındaki **değişken adlarını** (gelir, harcama, kredi/taksit ödemesi, borç stoku, mevduat) resmî metaveriden doğrulayamadım. TÜİK sayfası veri setlerini yalnızca görsel adıyla listeliyor. HBA'da kredi/borç ödemesi kaleminin ve GYKA'da borç tutarı (stok) değişkeninin var olup olmadığı **doğrulanmadı**. EU-SILC'teki "borç ödemelerinin mali yükü" (HS140) gibi öznel değişkenlerin GYKA'da bulunduğu bilinen bir şey ama burada doğrulanmadı.
- HBA ve GYKA mikro verisinin en son hangi yılı kapsadığı TÜİK sayfasında yazmıyor.
- Taahhütnamenin yeniden paylaşım (GitHub) hükmünü göremedim.
- TCMB Finansal İstikrar Raporu Mayıs 2026'nın tam metnine ulaşamadım. Hanehalkı rakamları basın haberlerinden alındı.
- SPK / OECD-INFE Türkiye finansal okuryazarlık anketinin indirilebilir bir mikro verisi bulunamadı (aranmadı/doğrulanmadı).
- Findex Türkiye gözlem sayısı ve kayıt (login) gerekip gerekmediği sayfada açık değil.

## 2. Uluslararası kaynaklar: SCF, HFCS, CFPB FWB, FINRA NFCS, Kaggle/UCI

### Takeaway
AInvest profiline en yakın, ücretsiz indirilebilen ve akademide en çok kabul gören kaynak **ABD Fed Survey of Consumer Finances (SCF) 2025 Summary Extract**'tir. Gelir, aylık toplam borç ödemesi (TPAY), toplam borç, likit varlık, yatırım, risk tutumu ve yaş, hane başına tek satırda var. **CFPB National Financial Well-Being Survey (2016, n=6.394)** tutarları yalnızca aralık olarak veriyor; ama sabırsızlık için doğrudan kullanılabilecek DISCOUNT, SELFCONTROL ve SCFHORIZON değişkenlerini içeriyor. HFCS'ye başvuruyla erişiliyor ve Türkiye kapsamda yok. Kaggle/UCI kredi veri setleri kredi başvurusu bağlamında toplanmış, tutar bilgileri eksik ve kaynakları yanlı.

### Cited Findings
**SCF (Federal Reserve)**
- En son dalga **2025 SCF**. Ana rapor "Changes in U.S. Family Finances from 2022 to 2025", 9 Ekim 2026'da yayımlandı. Kamuya açık veri SAS, Stata, ASCII ve SDA formatında var. "**Summary Extract Public Data**" Fed raporunda kullanılan özet değişkenleri içeriyor; dolar değişkenleri **2025 dolarına** göre ayarlanmış; SAS, Stata ve **CSV** olarak indirilebiliyor. Atıf DOI'si 10.17016/8799.1 — [SCF index](https://www.federalreserve.gov/econres/scfindex.htm)
- 2025 sonuçları: medyan aile geliri **82.200 $**, medyan net servet **215.900 $**. Borç ödemesi gelirin %40'ını aşan ailelerin payı %6,5'ten **%8,6**'ya çıktı — [Fed basın bülteni 9 Eki 2026](https://federalreserve.gov/newsevents/pressreleases/other20261009a.htm), [ICBA](https://www.icba.org/w/fed-survey-shows-growth-in-families-net-worth)
- Değişken tanımları SAS makrosundan ([bulletin.macro.txt](https://www.federalreserve.gov/econres/files/bulletin.macro.txt)):
  - `INCOME` = max(0, X5729): bir önceki takvim yılının hane geliri, **yıllık**. `WAGEINC` ücret geliri.
  - `LIQ` = CHECKING + SAVING + MMA + CALL + PREPAID (vadesiz, tasarruf ve para piyasası hesapları).
  - `FIN` = LIQ + CDS + NMMF + STOCKS + BOND + RETQLIQ + SAVBND + CASHLI + OTHMA + OTHFIN (toplam finansal varlık). `STOCKS` doğrudan tutulan hisse, `NMMF` para piyasası dışındaki fonlar, `BOND` tahvil, `RETQLIQ` yarı likit emeklilik varlıkları (IRA, thrift).
  - `DEBT` = MRTHEL + RESDBT + OTHLOC + CCBAL + INSTALL + ODEBT. `MRTHEL` ana konut ipoteği + HELOC. `CCBAL` kredi kartı bakiyesi. `INSTALL` taksitli krediler (taşıt, eğitim, diğer, BNPL 2022+).
  - `TPAY` = **aylık** toplam borç ödemesi. Kredi kartı için `CCPAY = 0,025 × CCBAL` varsayılıyor.
  - `PIRTOTAL` = TPAY / (INCOME/12), yani aylık ödeme/aylık gelir. `PIR40` = 1 eğer PIRTOTAL > 0,4. `DEBT2INC` = DEBT/INCOME.
  - `NETWORTH` = ASSET − DEBT. `ASSET` = FIN + NFIN.
  - `YESFINRISK` = (X3014=1) ve `NOFINRISK` = (X3014=4): finansal risk alma isteği.
  - `WSAVED`: geçen yıl harcama gelire göre 1 = fazla, 2 = eşit, 3 = az. `SAVED` = (WSAVED=3).
  - `EXPENSHILO`: son 12 aydaki giderler olağandışı yüksek / düşük / normal. `FOODHOME`, `FOODAWAY` yıllık gıda harcaması. `RENT` aylık kira.
  - `EMERGSAV` (2016+): acil durumda kendi birikimini kullanır mı, 0/1.
  - `AGE` referans kişinin yaşı. `KNOWL` öz-değerlendirmeli finans bilgisi (0–10).
  - `LATE`, `LATE60`, `TURNDOWN`, `BNKRUPLAST5`: gecikme, ret ve iflas göstergeleri.
  - `WGT` = X42001/5 (beş imputasyon için ağırlık). `Y1` ve `YY1` kimlik değişkenleri.
- Makro dosyasının görünen kısmında **toplam tüketim/gider** değişkeni yok. Planlama ufku ya da sabırsızlık değişkeni de summary extract tanımlarında görünmedi — [bulletin.macro.txt](https://www.federalreserve.gov/econres/files/bulletin.macro.txt)
- Çoklu imputasyonlu veride standart hata hesabının buna göre yapılması gerektiği uyarısı var — [SCF index](https://www.federalreserve.gov/econres/scfindex.htm)

**CFPB National Financial Well-Being Survey (NFWBS) PUF**
- Anket 2016'da yapıldı. CSV dosyası Eylül 2017'de yayımlandı; Python, R, SAS, SPSS ve Stata okuma kodları var. Kişiyi tanımlayan bilgi içermiyor. Sayfada lisans/kullanım koşulu yazmıyor — [CFPB FWB veri sayfası](https://www.consumerfinance.gov/data-research/financial-well-being-survey-data/)
- 217 değişken var. İlgili olanlar: `PPINCIMP` hane geliri (yıllık, 9 aralık: <20k$, 20–29.999$, … , 100–149.999$, 150k$+), `SAVINGSRANGES` "bugün birikiminiz ne kadar" (1 = 0$, 2 = 1–99$, 3 = 100–999$, 4 = 1.000–4.999$, 5 = 5.000–19.999$, 6 = 20.000–74.999$, 7 = 75.000$+, 98 = bilmiyorum %2,5, 99 = söylemek istemiyorum %15,5), `MORTGAGE` (ev için borç, aralık), `HOUSERANGES` (aylık konut ödemesi, aralık), `PRODHAVE_6` (emeklilik dışı yatırım var/yok, %31,5 evet), `PRODHAVE_8` (öğrenim kredisi var/yok), `ENDSMEET`, `ABSORBSHOCK` (30 günde 2.000$ bulabilir mi), `COLLECT`, `REJECTED_1`, `DISCOUNT` ("seçme şansınız olsa … almayı mı tercih edersiniz", zaman tercihi), `SELFCONTROL_1..3`, `SCFHORIZON` (finansal planlama ufku), `agecat` (8 aralık), `FWBscore`, `finalwt` — [NFWBS PUF Codebook](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf)
- Örneklem: `agecat` frekanslarının toplamı **6.394** yanıtlayıcı — [NFWBS PUF Codebook](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf)

**ECB HFCS**
- Veri araştırma amacıyla araştırmacılara veriliyor. Yüksek lisans ve doktora öğrencileri, üniversiteleri Eurostat listesindeyse başvurabiliyor. **Lisans ve yüksek lisans öğrencileri formu, profesörleri "lead researcher" olacak şekilde doldurmalı.** Başvuru hfcs.access@ecb.europa.eu adresine; erişim ECB ASTRA platformundan SMS koduyla. Veri yalnızca onaylanan amaç için kullanılabiliyor, ticari kullanım yasak, amaç tamamlanınca ya da 5 yıl sonra imha ediliyor — [HFCS erişim formu](https://ECB.eu/home/pdf/research/hfcn/access_form_leadresearchersurname_researchersurname.pdf), [ECB pilot FAQ](https://www.ecb.europa.eu/stats/accessing-our-data/pdf/Pilot_project_access_statistical_data-FAQ.en.pdf)
- HFCS avro bölgesini kapsıyor; İrlanda verisi bile ayrı başvuruyla alınıyor (aynı form). Türkiye kapsamda değil (çıkarım: HFCS bir Eurosystem anketi).

**FINRA Foundation NFCS**
- 2024 State-by-State verisi FINRA Foundation sitesinden ücretsiz indirilebiliyor; .dta, .csv ve .sav formatında; veri sözlüğü, anket formu ve metodoloji PDF'leriyle birlikte. Saha çalışması Haziran–Ekim 2024; eyalet başına yaklaşık 500 yanıtlayıcı (+ D.C.). 2024 Investor Survey (yatırımcı 2.861 yetişkin) `NFCSID` ile eşleşebiliyor — [FINRA data and downloads](https://www.finrafoundation.org/data-and-downloads), [NFCS 2024 S×S Methodology](https://www.finrafoundation.org/sites/finrafoundation/files/2025-07/NFCS-2024-State-by-State-Methodology.pdf)

**UCI / Kaggle**
- UCI Statlog German Credit: **1.000 örnek, 1994'te bağışlandı, CC BY 4.0**. Gelir tutarı **yok**. "Savings account/bonds" kategorik; "Installment rate in percentage of disposable income" 1–4 kategorik; "Credit amount", "Duration (ay)", "Age" var — [UCI](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data)

### Inferences
- **SCF, AInvest'e en uygun tek kaynak.** `TPAY` zaten aylık ve AInvest'in `monthlyDebtPayment` alanıyla aynı kavram. `PIRTOTAL` doğrudan AInvest'in taksit/gelir oranı. SCF'nin kendi `PIR40` (%8,6) göstergesi, AInvest'in %36 eşiğinin dağılımını kıyaslamak için hazır bir dış referans.
- SCF'de **toplam aylık gider yok**. Bu, AInvest için en büyük boşluk; gider ancak türetilebilir ya da imputasyonla bulunabilir (Bölüm 3).
- CFPB tutarları aralık olarak veriyor (gelir 9, birikim 7 aralık). Satır olarak yüklenebilir, ama aralık orta noktası seçimi kaçınılmaz bir varsayım; üst açık aralıklar (150k$+, 75k$+) için ayrıca varsayım gerekiyor. Gider, taksit, toplam borç (ipotek dışı) ve yatırım tutarı yok. Asıl değeri **sabırsızlık (`impatienceLevel`) kalibrasyonunda**: DISCOUNT, SELFCONTROL ve SCFHORIZON doğrudan zaman tercihi ölçüleri.
- NFCS büyük ve ücretsiz (yaklaşık 25.000 yanıtlayıcı, 500 × 51 hesabıyla tahmin). Değişkenlerinin çoğu evet/hayır veya aralık; risk tutumu ve acil durum fonu soruları içerdiği biliniyor ama **burada doğrulanmadı**.
- Kaggle kredi veri setleri (Give Me Some Credit, Lending Club, Home Credit) kredi başvurusu ve temerrüt tahmini için toplanmış verilerdir. Yalnızca kredi kullananları kapsar, nakit/yatırım bilgisi yoktur ya da sınırlıdır, lisansları yarışma kurallarına bağlıdır. Bu üç setin ayrıntıları bu oturumda **doğrulanmadı**. German Credit küçük, 1990'lar Almanyası'na ait (DM) ve gelir içermiyor; AInvest için uygun değil.

### Gaps
- SCF 2025 summary extract'in satır (aile) sayısını ve Fed "Website Policies" sayfasındaki yeniden dağıtım koşulunu doğrulayamadım. ABD federal kurum verisi genelde kamu malıdır, ama bu teyit edilmeli.
- SCF summary extract'te X3014 risk sorusunun 2 ve 3 kodlarının ayrı değişkenleri var mı, bilmiyorum; makroda yalnızca 1 ve 4 için dummy görünüyor. Dört seviyeli sorunun tam metni kod kitabından (`codebk2025.txt`) teyit edilmeli.
- SCF tam kamu dosyasında planlama ufku sorusu (X3008 olarak biliniyor) **doğrulanmadı**.
- CFPB `DISCOUNT` ve `SCFHORIZON` değişkenlerinin cevap kodlarını okumadım (kod kitabının ilgili sayfaları açılmadı).
- NFCS 2024 değişken adları (gelir aralığı, acil durum fonu, risk tutumu 1–10) ve kullanım koşulları doğrulanmadı.
- Kaggle setlerinin (GMSC 150k satır/2011, Lending Club 2007–2018, Home Credit 2018) boyut ve lisans bilgileri doğrulanmadı.

## 3. Karşılaştırma tablosu ve en iyi 2–3 aday için alan alan eşleme

### Takeaway
Hiçbir gerçek veri seti AInvest'in 8 alanının hepsini birebir vermiyor. **SCF** 8 alandan 5'ini doğrudan ya da basit formülle karşılıyor (gelir, taksit, borç, nakit, yatırım) ve risk tutumunu da veriyor; **gider ve sabırsızlık eksik**. **CFPB** gelir ve nakdi aralık olarak, sabırsızlığı doğrudan veriyor; geri kalanı eksik. TÜİK HBA/GYKA gelir ve gider için en iyisi, ama erişimi uzun sürüyor.

### Cited Findings
Tablodaki her hücre Bölüm 1–2'deki kaynaklara dayanıyor: [SCF macro](https://www.federalreserve.gov/econres/files/bulletin.macro.txt), [CFPB codebook](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf), [TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri), [UCI](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data), [Findex koşulları](https://microdata.worldbank.org/catalog/7990/get-microdata), [HFCS formu](https://ECB.eu/home/pdf/research/hfcn/access_form_leadresearchersurname_researchersurname.pdf), [FINRA](https://www.finrafoundation.org/data-and-downloads). "?" = doğrulanmadı.

Lejant: ✅ birebir · 🔧 formülle türetilir · 📊 aralık/kategorik (orta nokta gerekir) · ❌ yok

| Veri seti | Birim | monthlyIncome | monthlyExpenses | monthlyDebtPayment | totalDebt | cashReserve | investmentAmount | risk | impatience | yaş | Erişim / maliyet | Lisans / yeniden dağıtım | Türkiye ilgisi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **SCF 2025 Summary Extract** | hane | 🔧 INCOME/12 | ❌ (WSAVED ile imputasyon) | ✅ TPAY (aylık) | ✅ DEBT | ✅ LIQ | 🔧 STOCKS+NMMF+BOND(+RETQLIQ) | 📊 YESFINRISK/NOFINRISK (X3014) | ❌ | ✅ AGE | Ücretsiz, CSV, anında | Kamu verisi (koşul ? ) | Yok (ABD, USD) |
| **CFPB NFWBS PUF (2016)** | kişi (gelir hane) | 📊 PPINCIMP (9 aralık, yıllık) | ❌ | ❌ | 📊 sadece MORTGAGE (ev) | 📊 SAVINGSRANGES (7 aralık) | ❌ (PRODHAVE_6 var/yok) | ❌ | ✅ DISCOUNT, SELFCONTROL_1-3, SCFHORIZON | 📊 agecat | Ücretsiz CSV | Koşul yazmıyor (?) | Yok |
| **FINRA NFCS 2024** | kişi | 📊 (aralık ?) | ❌ ? | ❌ ? | ❌ ? | 📊 acil durum fonu var/yok ? | 📊 ? | 📊 1–10 ölçek ? | ❌ ? | 📊 | Ücretsiz csv/dta | ? | Yok |
| **TÜİK HBA (B: hba_btc)** | hane | ✅ (gelir) ? | ✅ (tüketim harcaması) ? | ? | ? | ? | ? | ❌ | ❌ | ✅ | Başvuru + taahhütname, 665 TL/yıl, pilot | Taahhütname; GitHub'a konamaz varsayılmalı | **Tam (TL)** |
| **TÜİK GYKA (gyka_kesit/panel)** | hane + fert | ✅ yıllık gelir ? | ❌ ? | 📊 borç yükü (öznel) ? | ? | ❌ ? | ❌ ? | ❌ | ❌ | ✅ | Aynı | Aynı | **Tam (TL)** |
| **ECB HFCS** | hane | ✅ | 📊 (tüketim soruları ?) | ✅ ? | ✅ | ✅ | ✅ | 📊 ? | ❌ | ✅ | Başvuru, profesör lead, ~hafta(lar) | Yeniden dağıtım yok, 5 yılda imha | Yok (avro bölgesi) |
| **Global Findex TR 2024** | kişi | 📊 gelir beşte biri ? | ❌ | ❌ | ❌ (borç aldı mı) | ❌ (birikim yaptı mı) | ❌ | ❌ | ❌ | ✅ | Microdata Library | **İzinsiz yeniden dağıtım yok** | Var ama tutar yok |
| **UCI German Credit** | başvuru | ❌ | ❌ | 📊 taksit % (1–4) | 🔧 credit amount (tek kredi) | 📊 tasarruf kategorisi | ❌ | ❌ | ❌ | ✅ | Ücretsiz | CC BY 4.0 (repoya konabilir) | Yok (DM, 1994) |
| **Lending Club / GMSC / Home Credit (Kaggle)** | kredi başvurusu | ? | ❌ | ? | ? | ❌ | ❌ | ❌ | ❌ | ? | Kaggle hesabı | Yarışma kuralları ? | Yok |
| **TCMB / BDDK / TBB / TÜİK bültenleri** | toplulaştırılmış | dağılım/ortalama | ortalama harcama | borç yükü payları | toplam stok | mevduat payı | — | — | — | — | Ücretsiz | Kamu | **Tam**, ama satır yok |

**SCF 2025 Summary Extract: AInvest eşlemesi** (kaynak: [bulletin.macro.txt](https://www.federalreserve.gov/econres/files/bulletin.macro.txt))
| AInvest alanı | SCF değişkeni / formül | Dönüşüm notu |
|---|---|---|
| monthlyIncome | `INCOME / 12` | INCOME bir önceki takvim yılının hane geliri (yıllık), 2025 dolarına ayarlı |
| monthlyDebtPayment | `TPAY` | Zaten **aylık**. Kredi kartı payı 0,025 × CCBAL olarak varsayılmış |
| totalDebt | `DEBT` (ipotek hariç istenirse `DEBT − MRTHEL`) | AInvest'te konut kredisi ayrımı yok; tercih belgelenmeli |
| cashReserve | `LIQ` (+ istenirse `CDS`) | Vadesiz, tasarruf, para piyasası ve call hesapları |
| investmentAmount | `STOCKS + NMMF + BOND` (+ `RETQLIQ` istenirse) ya da `FIN − LIQ` | AInvest yatırımın %50'sini rezerve sayıyor; emeklilik hesabını dahil edip etmemek bir karar |
| monthlyExpenses | **yok** → imputasyon: `WSAVED=2` ise gider ≈ gelir − TPAY; `=1` ise > gelir − TPAY; `=3` ise < gelir − TPAY. Bant içindeki değer bir varsayımla seçilir | **Tek sentetik bileşen**; tezde açıkça yazılmalı |
| riskPreference | X3014: 1 → HIGH, 2–3 → MEDIUM, 4 → LOW (`YESFINRISK`/`NOFINRISK` 1 ve 4'ü veriyor) | 2/3 kodlarının ayrı değişkeni doğrulanmadı |
| impatienceLevel | **yok** | CFPB DISCOUNT/SELFCONTROL dağılımından atanabilir |
| yaş / ağırlık | `AGE`, `WGT` | Her aile 5 imputasyon satırıyla geliyor: ya ilk imputasyon seçilir ya da 5'i ağırlıkla birlikte kullanılır |

**CFPB NFWBS: AInvest eşlemesi** (kaynak: [codebook](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf))
| AInvest alanı | CFPB değişkeni | Dönüşüm |
|---|---|---|
| monthlyIncome | `PPINCIMP` (1–9) | Aralık orta noktası / 12 (150k$+ için varsayım). Hane geliri |
| cashReserve | `SAVINGSRANGES` (1–7; 98/99 eksik, %18) | Aralık orta noktası; 75k$+ için varsayım |
| totalDebt | `MORTGAGE` (sadece ev) + `PRODHAVE_8` var/yok | İpotek dışı borç tutarı yok |
| impatienceLevel (1–5) | `DISCOUNT`, `SELFCONTROL_1..3`, `SCFHORIZON` | Ölçekleri 1–5'e eşle (örn. SELFCONTROL_2 "ayartmaya direnirim" ters kodlanır) |
| yaş | `agecat` (8 aralık) | — |
| diğerleri | — | Gider, taksit, yatırım tutarı, risk tutumu yok |

**TÜİK HBA/GYKA: AInvest eşlemesi.** Değişken adları doğrulanamadı. Beklenen içerik: HBA'da hane kullanılabilir geliri ve ayrıntılı tüketim harcaması (gelir ve gider için en doğru kaynak), GYKA'da yıllık gelir ve borç/taksit yükü (öznel). Dönüşüm: yıllık → /12; yıl farkı için TÜFE ile 2026 TL'sine taşıma; hane ↔ fert ayrımı (AInvest kişi profili, anketler hane düzeyinde).

### Inferences
- **USD → TL sorunu sınırlı:** AInvest'in 5 faktörü oranlara dayandığı için USD verisiyle de doğru çalışır. Para birimi yalnızca `appliedRule` eşiklerini (1.000.000 TL gelir, 100.000.000 TL net borç) etkiliyor. Bunun için tek bir belgelenmiş ölçek katsayısı yeterli; örneğin "SCF medyan geliri ↔ TÜİK medyan hane geliri" oranı. Döviz kuru kullanmak yanlış olur, çünkü göreli gelir düzeyini bozar.
- **Hane ↔ kişi:** SCF ve TÜİK hane düzeyinde, AInvest ise "kullanıcı" düzeyinde. Tezde "profil = hane bütçesi" varsayımı açıkça yazılmalı.

### Gaps
- TÜİK değişken adları, SCF satır sayısı ve CFPB DISCOUNT ile SCFHORIZON cevap kodları doğrulanmadı (Bölüm 1–2).

## 4. Hangi kaynak neye yarar? Karar ve 2 günlük pratik yol

### Takeaway
**Karar:** (1) **Doğrudan test profili olarak yüklenebilen:** SCF 2025 Summary Extract (gider imputasyonuyla) ve CFPB NFWBS (yalnızca kısmi profil, aralık orta noktalarıyla). (2) **Yalnızca üreteç kalibrasyonu / doğrulama için:** TÜİK yayımlanmış tabloları, TCMB, BDDK, TBB Risk Merkezi, Global Findex Türkiye, FINRA NFCS. (3) **Bu amaç için kullanışsız ya da gerçekçi değil:** UCI German Credit, Kaggle kredi setleri, ECB HFCS (erişim süresi, Türkiye yok) ve 2 gün içinde TÜİK mikro verisi (başvuru ve pilot engeli). Önerilen yol: "SCF'den gerçek satırlar + Türk toplulaştırılmış hedeflerle ölçekleme ve doğrulama + CFPB'den sabırsızlık dağılımı"dır. Bu, akademik olarak "tamamen sentetik" değil, **gerçek mikro veriden türetilmiş yarı sentetik** bir test kümesi olarak savunulabilir.

### Cited Findings
- (a) Gerçekçi test profilleri için SCF, gelir, TPAY, DEBT, LIQ ve yatırım alanlarını hane başına aynı satırda veriyor — [bulletin.macro.txt](https://www.federalreserve.gov/econres/files/bulletin.macro.txt)
- (b) Eşik doğrulaması için SCF'nin kendi `PIR40` göstergesi (aylık ödeme > gelirin %40'ı) 2025'te ailelerin **%8,6**'sında — [Fed basın bülteni](https://federalreserve.gov/newsevents/pressreleases/other20261009a.htm). Türkiye tarafında: borcu/taksidi olan hane payı **%56,8**, "çok yük" diyenler **%12,5** (2024) — [bianet](https://bianet.org/haber/tuik-yayimladi-turkiye-nin-yuzde-60-i-borclu-278354); hanehalkı borcu/GSYH yaklaşık **%10** — [TCMB Yıllık Rapor 2024](https://www3.tcmb.gov.tr/yillikrapor/2024/en/m-2-4/), [Dünya](https://www.dunya.com/ekonomi/hanehalki-borclulugu-artti-sirketler-dis-finansmana-yoneldi-haberi-826043)
- (c) Akademik savunulabilirlik: SCF'nin DOI'li resmî atfı var (10.17016/8799.1) — [SCF index](https://www.federalreserve.gov/econres/scfindex.htm). CFPB FWB ölçeği ve Lusardi–Mitchell finansal okuryazarlık skoru (`LMscore`) yayımlanmış ölçeklere dayanıyor — [CFPB codebook](https://files.consumerfinance.gov/f/documents/cfpb_nfwbs-puf-codebook.pdf)
- Türkiye mikro verisi için doğru uzun vadeli yol, danışman öğretim üyesinin başvurusuyla TÜİK B grubu (taahhütname, 665 TL/yıl); ancak pilot aşama sürüyor — [TÜİK Mikro Veri](https://www.tuik.gov.tr/Kurumsal/Mikro_Veri)

### Inferences
**Bir öğrenci ekibi için yaklaşık 2 günlük pratik plan**
- **Gün 1 (SCF → AInvest satırları):**
  1. SCF 2025 Summary Extract CSV'sini bir kez indir. Ham dosyayı repoya koyma; dönüştürme betiğini ve eşleme dokümanını commit et.
  2. Python/pandas betiği: her ailenin ilk imputasyonunu al (ya da `WGT` ile 5 imputasyonu birlikte kullan). Bölüm 3'teki tabloya göre alanları üret. `monthlyExpenses` için WSAVED bantlarına göre imputasyon yap ve varsayımı belgele. `riskPreference` için X3014'ü eşle.
  3. Bu satırları IQ'nun skor fonksiyonundan geçir; .NET tarafında `CalculateScore` `internal` ve testlere açık, ya da `POST /calculate` kullanılabilir. Çıktılar: skor dağılımı, segment payları, her faktörün eşik geçme oranları. **AInvest'in taksit/gelir > %36 payını SCF'nin `PIR40` (%8,6) ve `PIRTOTAL` dağılımıyla karşılaştır**; rezerv ayı (LIQ / aylık gider) dağılımını çıkar.
- **Gün 2 (Türkiye'ye uyarlama ve doğrulama):**
  1. TL ölçekleme: tek katsayı (TÜİK medyan hane geliri / SCF medyan gelir 82.200 $). Hangi TÜİK tablosunun kullanıldığı belgelenmeli. Tüm tutarlar bu katsayıyla çarpılır; oranlar değişmez, yalnızca `appliedRule` eşikleri anlam kazanır.
  2. Türk hedeflerine karşı kontrol: borcu olan profil payı (~%57 hedefi), borç/gelir düzeyi (TCMB ~%25 harcanabilir gelir). Fark büyükse bunu raporla; gerekirse yeniden ağırlıklandır (post-stratification).
  3. `impatienceLevel` için CFPB `DISCOUNT` ve `SELFCONTROL` dağılımını 1–5'e eşle ve SCF satırlarına yaşa göre (agecat ↔ AGE) olasılıksal olarak ata. Bu da belgelenmiş bir varsayım.
  4. Raporda üç katmanı ayrı ayrı yaz: gerçek gözlem (SCF alanları), türetilmiş (gider, sabırsızlık), ölçeklenmiş (TL). 1.200 sentetik profille çıkan sonuçları gerçek türetilmiş kümeyle yan yana koy.
- **Tez için savunulabilir cümle:** "Test profilleri, ABD Federal Rezerv SCF 2025 kamu mikro verisinden türetilmiş, Türkiye'ye TÜİK/TCMB toplulaştırılmış istatistikleriyle ölçeklenmiş ve doğrulanmıştır. Türk mikro verisi (TÜİK HBA/GYKA) erişim süreci nedeniyle gelecek çalışmaya bırakılmıştır."
- **Riskler:** SCF ABD'ye ait; Türkiye'de kredi kartı kullanımı, konut kredisi payı ve yatırım bileşimi farklı. Gider imputasyonu, savings-rate faktörünü kısmen varsayıma bağlıyor; bu sınırlılık açıkça yazılmalı.

### Gaps
- Bu planda kullanılacak "TÜİK medyan hane geliri" değerinin hangi tablodan alınacağı belirlenmedi (GYKA eşdeğer hanehalkı kullanılabilir geliri ya da HBA).
- SCF verisini GitHub'a koymanın yasal durumu doğrulanmadı. Öneri: ham veriyi koyma, betik koy.

## 5. Türk tez ve makalelerinde HBA/GYKA mikro verisinin hanehalkı finansı için kullanım emsalleri

### Takeaway
HBA mikro verisi Türk akademik literatüründe tasarruf ve tüketim analizleri için yaygın olarak kullanılıyor. Doğrudan "hanehalkı borcu ve finansal kırılganlık" için HBA ya da GYKA mikro verisi kullanan, burada doğrulanmış bir çalışma bulamadım. En yakın 2026 kırılganlık çalışması EBRD/Dünya Bankası LiTS IV mikro verisini kullanıyor.

### Cited Findings
- Güngör Parlakyiğit, M. & Özçiçek, Ö. (2022). "Türk Hanehalkı Tasarruf Davranışlarının Sentetik Panel Veri ile Tahmin Edilmesi". *Gaziantep University Journal of Social Sciences* 21(2), 645–674. **2002–2013 TÜİK HBA mikro verisi** ile yaşam döngüsü ve ihtiyati tasarruf hipotezlerini test ediyor; kohort/sentetik panel ve sistem-GMM kullanıyor. Makale yazarın 2020 tarihli doktora tezinden ("Hanehalkı Tasarruf Eğiliminin Belirleyicileri: Türkiye Üzerine Bir Uygulama") türetilmiş — [DergiPark PDF](https://dergipark.org.tr/tr/download/article-file/2008819)
- 2002–2016 HBA mikro veri setleriyle hane tasarrufunun belirleyicileri (araç sayısı, eşdeğer hane büyüklüğü, hane reisinin yaşı ve eğitimi, sağlık sigortası, eşin çalışma durumu) — [DergiPark 840294](https://dergipark.org.tr/tr/download/article-file/840294) (arama özetinden; tam metin okunmadı)
- 2003–2013 HBA ile kantil regresyonla tasarruf eğilimi; 2019 tarihli bir HBA çalışmasında ortalama tasarruf eğilimi **%11,6** (arama özetinden; hangi makaleye ait olduğu tam teyit edilmedi) — [DergiPark arama sonuçları, örn. 1267294](https://dergipark.org.tr/en/download/article-file/1267294)
- Türkiye'de hanehalkı finansal kırılganlığının belirleyicileri (Gazi İktisat ve İşletme Dergisi, 2026): **EBRD ve Dünya Bankası Life in Transition Survey IV (2022–2023)** mikro verisiyle hanelerin yaklaşık **%52,5**'ini kırılgan buluyor (beklenmedik harcamayı karşılayamama) — [DergiPark gjeb 1836129](https://dergipark.org.tr/en/pub/gjeb/article/1836129)
- Boğaziçi (2009) yüksek lisans tezi: hanehalkı borçluluğunu 2.576 kredi kartı kullanıcısının Kredi Kartı Kullanım Anketi verisiyle inceliyor (GYKA ya da HBA değil) — [Boğaziçi dijital arşiv](https://digitalarchive.library.bogazici.edu.tr/bitstreams/0dbc9ec9-2cf7-40e7-8c4d-b701640ebdc2/download)
- KHAS (2003–2012) doktora tezi: Türkiye'de borçlanmanın hane tasarruf davranışına etkisi (veri kaynağı özetten net değil) — [YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/639802?show=full)
- KHAS 2025 "en zenginler" raporu, sağlamlık kontrolü için GYKA'yı HBA ile birlikte analiz etmiş — [KHAS rapor](https://point.khas.edu.tr/wp-content/uploads/2025/09/en_zenginler_sonuc_raporu_30nisan.pdf)

### Inferences
- Emsaller, tez bölümünde "Türkiye'de hanehalkı finansı çalışmaları HBA mikro verisine dayanıyor; bu çalışmada erişim nedeniyle uluslararası kamu mikro verisi kullanıldı" demek için yeterli.
- **LiTS IV (EBRD/Dünya Bankası)** Türkiye'yi kapsayan, hane düzeyinde ve finansal kırılganlık değişkeni içeren bir alternatif aday olarak görünüyor. Erişim ve değişkenleri doğrulanmadı; ayrıca araştırılmaya değer.

### Gaps
- Doğrudan "HBA/GYKA mikro verisiyle hanehalkı borç servis oranı / finansal kırılganlık" yapan bir DergiPark makalesi ya da YÖK tezi bu oturumda doğrulanamadı. YÖK Ulusal Tez Merkezi'nde "GYKA mikro veri borçluluk" ve "EU-SILC Türkiye borç yükü" aramaları önerilir.
- LiTS IV'ün indirme koşulları ve gelir, borç, birikim tutarı değişkenleri doğrulanmadı.
- Diğer DergiPark makalelerinin (840294, 1267294, 4708723) tam metinleri okunmadı.
