"""Frequently asked questions: the knowledge the assistant may quote about the platform itself.

Written from the scoring rules (FinancialIqCommandManager.cs, ScoringRules.cs, CLAUDE.md 5.4 and 8.4; scoring v3:
evaluation/IQ_V3_PROPOSAL.md section 8), so the answers describe what the code really does. Entries that depend on the
scoring rules exist once per version; the assistant searches those of the version of the user's latest IQ result.
This is the document set the RAG step indexes (rag/indexer.py: pgvector + HNSW in ai_db); rag/retriever.py fuses that
vector search with keyword overlap, or uses keywords alone when RAG is off.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FaqEntry:
    id: str
    question: str
    answer: str
    # extra words people use for this topic (matched by stem, see rag/retriever.py)
    keywords: tuple[str, ...] = ()
    # scoring versions the answer is true for
    versions: tuple[str, ...] = ("v2", "v3")


FAQ: tuple[FaqEntry, ...] = (
    FaqEntry(
        "what-is-iq", "Finansal IQ nedir?",
        "Finansal IQ, finansal durumunu ve davranışını 0 ile 100 arasında özetleyen bir skordur. Bilgi ya da zekâ "
        "düzeyini ölçmez. Gelir, gider, taksit, toplam borç, nakit, yatırım ve sabırsızlık bilgilerinden sabit "
        "kurallarla hesaplanır; yapay zekâ skoru hesaplamaz, yalnızca açıklar.",
        ("iq", "skor", "puan", "ne", "anlam", "ölç"),
    ),
    FaqEntry(
        "how-calculated", "Finansal IQ nasıl hesaplanıyor?",
        "Skor beş faktörün toplamıdır: nakit rezervi en fazla 25 puan, borç/gelir oranı en fazla 25 puan, tasarruf "
        "oranı en fazla 25 puan, gider/gelir oranı en fazla 15 puan ve sabır en fazla 10 puan. Nakit rezervi 6 aylık "
        "gideri karşılıyorsa tam puan alır; nakit rezervine yatırımlarının yarısı da sayılır. Borç faktörü hem "
        "taksitin gelire oranına hem de net borcun yıllık gelire oranına bakar ve kötü olanı alır.",
        ("hesap", "faktör", "formül", "ağırlık", "nasıl", "puan"), ("v2",),
    ),
    FaqEntry(
        "how-calculated", "Finansal IQ nasıl hesaplanıyor?",
        "Skor beş faktörün toplamıdır: nakit rezervi en fazla 30 puan, taksit/gelir oranı en fazla 25 puan, net "
        "borç/gelir oranı en fazla 10 puan, tasarruf oranı en fazla 30 puan ve sabır en fazla 5 puan. Puanlar "
        "basamakla değil doğrusal olarak hesaplanır, bu yüzden küçük bir değişiklik skoru az oynatır. Nakit rezervi, "
        "nakit paranın ve yatırımlarının yarısının aylık gider ve taksitinin kaç ayını karşıladığıdır; 6 ay tam puan "
        "alır. Taksitin borcunun tahmini aylık faizinden (%3,5) azsa hesapta taksit yerine bu faiz sayılır. Bir "
        "faktör en yüksek puanının %60'ının altına düşerse uyarısı her zaman gösterilir.",
        ("hesap", "faktör", "formül", "ağırlık", "nasıl", "puan"), ("v3",),
    ),
    FaqEntry(
        "segments", "Segmentler ne anlama geliyor?",
        "Skor 0 ile 40 arasındaysa DÜŞÜK, 41 ile 70 arasındaysa ORTA, 71 ile 100 arasındaysa YÜKSEK segmenttesin. "
        "DÜŞÜK öncelikli iyileştirme gerektiğini, ORTA dengeli ama güçlendirilecek alanlar olduğunu, YÜKSEK ise "
        "finansal durumunun güçlü olduğunu gösterir.",
        ("segment", "düşük", "orta", "yüksek", "seviye", "grup"),
    ),
    FaqEntry(
        "special-rules", "Skorum neden doğrudan 100 ya da 0 oldu?",
        "Üç özel kural vardır. Aylık gelir 1.000.000 TL veya üstündeyse ve net borç bir yıllık geliri aşmıyorsa skor "
        "100 olur. Net servet (nakit ve yatırımlardan borç çıkınca kalan) 10.000.000 TL veya üstündeyse skor 100 olur. "
        "Gelir 1.000.000 TL'nin altındayken net borç 100.000.000 TL veya üstündeyse skor 0 olur.",
        ("kural", "100", "sıfır", "doğrudan", "servet", "aşırı", "neden"), ("v2",),
    ),
    FaqEntry(
        "special-rules", "Skorum neden doğrudan 100 ya da 0 oldu?",
        "Güncel kurallarda skoru doğrudan 100 ya da 0 yapan bir kural yoktur; skor her zaman faktör puanlarının "
        "toplamıdır. İki durum faktörleri etkiler. Ödeme gücü tavanı: net borç 5 yıllık gelirin üstüne çıktıkça "
        "bütün faktörlerin puanı azalır, net borç 15 yıllık gelire ulaştığında skor 0 olur. Servet pisti: likit "
        "servetin (nakit ve yatırımlarının yarısından borç çıkınca kalan) kaç yıllık giderini karşıladığına göre "
        "tasarruf ve taksit puanların yukarı çekilebilir; 25 yıllık gider tam etki verir. Skor dökümünde bu durum, likit "
        "servet en az 5 yıllık gideri karşıladığında ayrıca belirtilir.",
        ("kural", "100", "sıfır", "doğrudan", "servet", "aşırı", "neden", "tavan", "pist"), ("v3",),
    ),
    FaqEntry(
        "improve", "Skorumu nasıl yükseltebilirim?",
        "En hızlı etki genellikle zayıf faktörden gelir. Acil durum fonunu en az 3, ideal olarak 6 aylık gidere "
        "çıkarmak, taksitlerin gelirin %36'sının altında kalmasını sağlamak, gelirinin en az %20'sini "
        "biriktirmek ve giderleri gelirin %80'inin altında tutmak skoru yükseltir. Acele etmeden "
        "bekleyebilmek de sabır faktörünü artırır.",
        ("yüksel", "artır", "iyileş", "geliştir", "nasıl", "öneri", "tavsiye"), ("v2",),
    ),
    FaqEntry(
        "improve", "Skorumu nasıl yükseltebilirim?",
        "En hızlı etki genellikle zayıf faktörden gelir. Acil durum fonunu aylık gider ve taksitinin en az 3, ideal "
        "olarak 6 katına çıkarmak, taksitlerini gelirinin %20'sinin, ideal olarak %10'unun altında tutmak, "
        "taksitinin borcunun faizini karşılamasını sağlamak ve gelirinin en az %10'unu, ideal olarak %20'sini "
        "biriktirmek skoru yükseltir. Acele etmeden bekleyebilmek de sabır faktörünü artırır.",
        ("yüksel", "artır", "iyileş", "geliştir", "nasıl", "öneri", "tavsiye"), ("v3",),
    ),
    FaqEntry(
        "privacy", "Verilerim nereye gidiyor?",
        "Finansal verilerin AInvest'in kendi sunucularında kalır. Açıklamaları yazan dil modeli de bizim sunucumuzda "
        "çalışır; verilerin başka bir yapay zekâ şirketine gönderilmez. Asistan yalnızca senin oturumunla, yalnızca "
        "senin verilerini okuyabilir.",
        ("veri", "gizli", "güven", "nereye", "paylaş", "sunucu", "kişisel"),
    ),
    FaqEntry(
        "no-risk-question", "Neden risk tercihimi sormuyorsunuz?",
        "Risk tercihi artık skoru etkilemiyor. Önce Finansal IQ hesaplanır; portföy oluştururken risk seviyeni sen "
        "seçersin ama en fazla skorunun izin verdiği seviyeye kadar: DÜŞÜK segment en fazla düşük, ORTA segment en "
        "fazla orta, YÜKSEK segment yüksek risk seçebilir.",
        ("risk", "tercih", "sorm", "seviye", "agresif"),
    ),
    FaqEntry(
        "investable-share", "Ne kadar yatırım yapabilirim?",
        "Yatırılabilir pay Finansal IQ'ndan hesaplanır: skorundan 30 çıkarılır ve sonuç %0 ile %70 arasında tutulur; "
        "bu oran aylık artan paraya ve 3 aylık acil durum fonunun üstündeki nakde uygulanır. Acil durum fonun 3 "
        "ayın altındaysa önce fonu tamamlaman gerekir.",
        ("yatırım", "ne kadar", "pay", "tutar", "yatır", "portföy"),
    ),
    FaqEntry(
        "not-advice", "Bu uygulama yatırım tavsiyesi veriyor mu?",
        "Hayır. AInvest'in açıklamaları ve önerileri eğitim amaçlıdır, yatırım tavsiyesi değildir. Belirli bir hisse, "
        "kripto para ya da al-sat önerisi verilmez.",
        ("tavsiye", "hisse", "kripto", "al", "sat", "öneri", "yasal"),
    ),
    FaqEntry(
        "emergency-fund", "Acil durum fonu nedir?",
        "Acil durum fonu, gelirin kesilse bile giderlerini karşılayacak birikimdir. AInvest nakit paranı ve "
        "yatırımlarının yarısını bu fona sayar. En az 3 aylık gider önerilir, 6 aylık gider tam puan alır.",
        ("acil", "fon", "rezerv", "birikim", "nakit"), ("v2",),
    ),
    FaqEntry(
        "emergency-fund", "Acil durum fonu nedir?",
        "Acil durum fonu, gelirin kesilse bile giderlerini ve taksitlerini karşılayacak birikimdir. AInvest nakit "
        "paranı ve yatırımlarının yarısını bu fona sayar. En az 3 aylık gider ve taksit önerilir, 6 aylık tutar tam "
        "puan alır.",
        ("acil", "fon", "rezerv", "birikim", "nakit"), ("v3",),
    ),
    FaqEntry(
        "impatience", "Sabırsızlık skoru neden etkiliyor?",
        "Bugün küçük bir kazancı yarın daha büyük bir kazanca tercih etme eğilimi uzun vadeli birikimi zorlaştırır. "
        "Bu yüzden sabırsızlık 1 ile 5 arasında seçilir: 1 en sabırlı (10 puan), 5 en sabırsız (0 puan) demektir.",
        ("sabır", "sabırsız", "acele", "bekle"), ("v2",),
    ),
    FaqEntry(
        "impatience", "Sabırsızlık skoru neden etkiliyor?",
        "Bugün küçük bir kazancı yarın daha büyük bir kazanca tercih etme eğilimi uzun vadeli birikimi zorlaştırır. "
        "Bu yüzden sabırsızlık 1 ile 5 arasında seçilir: 1 en sabırlı (5 puan), 5 en sabırsız (0 puan) demektir. "
        "Kendi beyanına dayandığı için skora etkisi küçük tutulmuştur.",
        ("sabır", "sabırsız", "acele", "bekle"), ("v3",),
    ),
    # --- the platform's other features (13 Dec): written from the services' code and READMEs, so the assistant can
    # answer "how does X work" questions without a model inventing the behaviour
    FaqEntry(
        "notifications", "Bildirimler nasıl çalışıyor?",
        "Bildirim servisi profilindeki gelir, gider ve ödeme kalemlerinden nakdini önümüzdeki 3 ay için gün gün "
        "tahmin eder ve bir sorun olmadan önce uyarır: yaklaşan ödeme, nakdin bir ödemeyi karşılayamama riski, "
        "aylık açık, harcama limitine yaklaşma ya da limiti aşma, büyük harcama ve eksik profil bilgisi. Her uyarı "
        "gelen kutuna bir kez düşer. Kontrol her sabah saat 08:00'de ve uygulamayı açtığında yapılır. Uyarılardaki "
        "rakamları ve cümleleri kod üretir; Koç yalnızca onları kendi sözleriyle anlatır.",
        ("bildirim", "uyarı", "gelen kutu", "haber", "alarm", "mesaj"),
    ),
    FaqEntry(
        "payment-reminders", "Ödeme hatırlatmaları nasıl çalışır?",
        "Profiline günü belli bir ödeme kalemi (kira, fatura, kredi taksiti) eklediğinde, ödeme gününden birkaç gün "
        "önce hatırlatma alırsın. Kaç gün önce hatırlatılacağını 0 ile 7 gün arasında seçebilirsin; varsayılan 3 "
        "gündür. Ayın 31'inde ödenen bir kalem kısa aylarda ayın son günü sayılır.",
        ("hatırlat", "ödeme", "kira", "fatura", "gün", "vade", "unut"),
    ),
    FaqEntry(
        "cash-forecast", "Nakit tahmini nedir, böyle giderse ne demek?",
        "Nakit tahmini, bugünkü nakdinden başlayıp maaşını maaş gününde ekleyerek ve ödemelerini günlerinde düşerek "
        "önümüzdeki 3 ayı gün gün hesaplar. İki senaryo vardır: planındaki harcamalarla ve son 30 gündeki harcama "
        "hızınla (böyle giderse). Nakdin bir ödemeyi karşılayamayacaksa, hangi gün ve ne kadar eksik kalacağı "
        "gösterilir.",
        ("tahmin", "nakit", "senaryo", "böyle", "gider", "yet", "para", "bitecek", "ay sonu"),
    ),
    FaqEntry(
        "salary-day", "Maaş günü ne işe yarar?",
        "Maaş günü, gelirinin ayın hangi günü hesabına geçtiğidir (1 ile 31 arası). Nakit tahmini ve ödeme "
        "hatırlatmaları bu günü kullanır: maaştan önce gelen bir ödeme için nakdinin yetip yetmeyeceği buna göre "
        "hesaplanır. Sabit bir maaş günün yoksa boş bırakabilirsin.",
        ("maaş", "gün", "gelir", "yatıyor", "ödeme günü"),
    ),
    FaqEntry(
        "payment-items", "Aylık ödeme kalemleri ne işe yarar?",
        "Aylık ödemelerini (kira, fatura, abonelik, kredi taksiti) tek tek ekleyebilirsin. Kalem eklediysen "
        "toplamlar kalemlerden hesaplanır: kredi olarak işaretlenen kalemler borç taksitine, diğerleri giderlere "
        "sayılır. Günü belli kalemler için ödeme hatırlatması gelir ve nakit tahmini ödemeyi o gün düşer.",
        ("kalem", "kira", "fatura", "abonelik", "taksit", "ekle", "ödeme"),
    ),
    FaqEntry(
        "spending-limit", "Harcama kaydı ve aylık harcama limiti ne işe yarar?",
        "Bildirimler sayfasında günlük harcamalarını kaydedebilir ve aylık bir harcama limiti koyabilirsin. Limite "
        "yaklaştığında ve limiti aştığında uyarı alırsın; tek seferde yapılan büyük bir harcama da ayrıca "
        "bildirilir. Kaydedilen harcamalar nakit tahminindeki böyle giderse senaryosunu da günceller. Harcama Finansal "
        "IQ skorunu kendiliğinden değiştirmez: kaydettikten sonra sorulur, onaylarsan nakit birikimin güncellenir ve "
        "skorun yeniden hesaplanır.",
        ("harcama", "limit", "bütçe", "kaydet", "aş", "masraf"),
    ),
    FaqEntry(
        "portfolio-options", "Portföy türleri nelerdir?",
        "Dört seçenek vardır. Kurum tarzı portföy, üç kurumun (Ziraat, İş Bankası, Yapı Kredi) yayımladığı fon "
        "dağılımlarını kullanır. Kendi seçtiğin alana odaklı portföyde varlıkları sen seçersin; istemediğin "
        "varlıkların yerine bir alternatif konur. Standart dengeli sepet, varlıklara oynaklıklarıyla ters orantılı "
        "ağırlık verir. AInvest önerisi, geçmiş verilerle test edilmiş kural tabanlı sanal işlemlerdir ve Piyasa "
        "sayfasındadır. Dağılımı Portföy servisi hesaplar; Koç yalnızca gerekçelerini açıklar.",
        ("portföy", "sepet", "kurum", "dağılım", "tür", "seçenek", "fon"),
    ),
    FaqEntry(
        "risk-ceiling", "Neden daha yüksek risk seçemiyorum?",
        "Seçebileceğin en yüksek risk seviyesi Finansal IQ'na ve durumuna göre sınırlanır. Acil durum fonun 3 aylık "
        "gideri karşılamıyorsa ya da aylık artan paran yoksa tavan düşük olur. Taksitlerin gelirinin %36'sını ya da "
        "net borcun 3 yıllık gelirini aşıyorsa tavan en çok orta olur. Yatırım sabrın düşükse (4 ya da 5) tavan bir "
        "kademe düşer.",
        ("risk", "tavan", "seviye", "kilitli", "seçemiyorum", "yüksek", "sınır"),
    ),
    FaqEntry(
        "portfolio-stale", "Portföy önerim neden eskimiş görünüyor?",
        "Portföy önerisi, hesaplandığı andaki Finansal IQ sonucuna göre yapılır. Profilini değiştirip skorunu yeniden "
        "hesaplattığında öneri eskimiş olarak işaretlenir; yeni skora göre öneriyi yeniden oluşturman gerekir.",
        ("eski", "güncel", "portföy", "yenile", "değişti"),
    ),
    FaqEntry(
        "virtual-trading", "Piyasa sayfasındaki sanal işlemler nedir?",
        "Piyasa sayfasında, kural tabanlı bir motorun Bitcoin üzerinde açtığı sanal işlemleri görürsün. Gerçek emir "
        "verilmez, gerçek para kullanılmaz. Motor herkese açık piyasa verisiyle çalışır; her işlemde sanal kasanın "
        "%1 ile %3'ü arasında bir kısmını riske eder ve bu oran Finansal IQ'na göre belirlenir. Kuralların geçmiş verilerdeki "
        "sonuçları da aynı sayfada gösterilir.",
        ("piyasa", "sanal", "işlem", "bitcoin", "motor", "al", "sat", "4.4", "kripto"),
    ),
    FaqEntry(
        "asset-returns", "Türkiye'deki varlıkların getirisi nasıl hesaplanıyor?",
        "Bir varlığa konan 1 TL'nin seçtiğin dönemde ne olduğu hem TL olarak hem de enflasyondan sonra gösterilir. "
        "Enflasyondan sonra 1'in üstü alım gücünün arttığını, altı eridiğini gösterir. Tek seferde yatırım ve her ay "
        "düzenli yatırım ayrı hesaplanır; birden fazla varlık seçersen eşit ağırlıklı sepetin sonucu da verilir. "
        "Hisse endekslerinde temettüler dahil değildir.",
        ("getiri", "enflasyon", "reel", "altın", "dolar", "borsa", "mevduat", "kazandır"),
    ),
    FaqEntry(
        "debt-payoff", "Borcum ne zaman biter?",
        "Borç planı, toplam borcunu ve aylık taksitini kullanarak borcun ay ay nasıl azalacağını hesaplar: her ay "
        "kalan borca faiz eklenir ve taksit düşülür. Faiz oranı bilinmiyorsa aylık %3,5 varsayılır. Plan kaç ayda "
        "biteceğini ve toplam ne kadar faiz ödeyeceğini gösterir. Taksit faizi bile karşılamıyorsa borç kapanmaz ve "
        "plan bunu belirtir.",
        ("borç", "bit", "kapan", "plan", "faiz", "taksit", "ay"),
    ),
    FaqEntry(
        "iq-history", "Skor geçmişim nasıl gösteriliyor?",
        "Her hesaplama skor geçmişine bir satır olarak eklenir. Panelde son 12 hesaplama eskiden yeniye bir grafikte "
        "gösterilir ve Koç skorunun nasıl değiştiğini açıklar.",
        ("geçmiş", "trend", "grafik", "değişim", "önceki"),
    ),
    FaqEntry(
        "payment-habits", "Ödeme alışkanlıkları soruları skoru etkiliyor mu?",
        "Profildeki ödeme alışkanlıkları soruları (faturaları zamanında ödeme, kredi kartında yalnız asgari ödeme, "
        "30 günden fazla geciken ödeme) şimdilik skoru etkilemez. Cevapların panelde ayrı bir kartta gösterilir.",
        ("alışkanlık", "asgari", "gecik", "zamanında", "kredi kartı", "fatura"),
    ),
    FaqEntry(
        "coach", "Koç açıklamaları nasıl yazılıyor?",
        "Bütün rakamları kod hesaplar. Açıklamayı bizim sunucumuzda çalışan bir dil modeli yazar ve her metin dil, "
        "rakam ve tavsiye kontrolünden geçer. Metin kontrolü geçemezse ya da model o an çalışmıyorsa, aynı bilgileri "
        "veren sabit bir şablon cevap gösterilir.",
        ("koç", "açıklama", "yapay zekâ", "model", "şablon", "yazıyor"),
    ),
    FaqEntry(
        "assistant", "Asistana neler sorabilirim?",
        "Asistan finansal profilini, Finansal IQ skorunu ve geçmişini, uyarılarını, portföy önerini, döviz kurunu ve "
        "uygulamanın nasıl çalıştığını cevaplar. Bilgiyi yalnızca senin oturumunla okur; bilmediği bir şeyi "
        "uydurmak yerine bilmediğini söyler. Belirli bir hisse ya da kripto para için al-sat önerisi vermez.",
        ("asistan", "sor", "soru", "cevap", "neler"),
    ),
    FaqEntry(
        "fx-source", "Döviz kurları nereden geliyor?",
        "Kurlar Avrupa Merkez Bankası'nın yayımladığı referans kurlardır. Dolar/TL, Euro/TL ve Euro/Dolar saatte bir "
        "kontrol edilir ve kur değiştiyse saklanır. Merkez bankası kurları yalnızca iş günlerinde yayımladığı için "
        "hafta sonu bir önceki iş gününün kuru görünür.",
        ("kur", "döviz", "dolar", "euro", "nereden", "kaynak"),
    ),
    FaqEntry(
        "email-verification", "E-posta adresimi neden doğrulamalıyım?",
        "Doğrulama, e-posta adresinin doğru ve sana ait olduğunu gösterir; şifreni unuttuğunda sıfırlama kodu bu "
        "adrese gönderilir. Kayıttan sonra e-postana 6 haneli "
        "bir kod gönderilir ve kod 15 dakika geçerlidir. Doğrulamayı sonraya bırakabilirsin; uygulamayı kullanmaya "
        "devam edersin ve doğrulayana kadar bir hatırlatma görürsün.",
        ("doğrula", "e-posta", "kod", "onay", "mail"),
    ),
    FaqEntry(
        "password-reset", "Şifremi unuttum, ne yapmalıyım?",
        "Giriş ekranındaki Şifremi unuttum bağlantısına bas ve e-posta adresini yaz. E-postana gelen kodla yeni bir "
        "şifre belirlersin. Kod yalnızca hesabındaki e-posta adresine gönderilir.",
        ("şifre", "unut", "sıfırla", "parola", "giriş"),
    ),
)
