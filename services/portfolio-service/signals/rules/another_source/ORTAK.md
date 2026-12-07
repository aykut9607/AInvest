# M1–M3'te ortak kurallar

Birden çok kaynağın ayrı ayrı söylediği kurallar. Başarılı olursa (son 3 yıl VE son 1 yıl, hem R hem kazanma oranı) **bizim motora** eklenir.
Kaynaka özgü olanlar kendi dosyasında: [M1.md](M1.md), [M3.md](M3.md), [M2.md](M2.md).

| aile | kural (ortak hâli) | kim söylüyor | durum | test |
|---|---|---|---|---|
| O-1 İlk test | Bir seviyenin ilk testi / ilk teması en güvenli; her yeni test seviyeyi zayıflatır, tekrar girişte risk düşürülür | M1 (M1-07b, M1-16, M1-23, M1-26, M1-34), M2 (M2-01), M3 (M3-07) | **yeni** | v1 / H / HL sinyalinin seviyesine kaçıncı geliş: 1. test şart ya da 3.+ test veto / yarım risk |
| O-2 Hafta sonu ve gün seçimi | Hafta sonu tepkilerine güvenilmez; Cuma–Pazartesi manipülasyon günleri, risk yarı | M1 (M1-19, M1-33), M2 (M2-07), M3 (M3-05) | **yeni** | Cumartesi–Pazar (ve Cuma, Pazartesi) sinyallerine veto ya da yarım risk |
| O-3 Kapanış onayı | Kırılım ve stop fitille değil kapanışla: aralığın altında kapanışta stop; seviye üstünde art arda kapanış = devam | M2 (M2-02, M2-03), M1 (M1-37, M1-38), M3 (4h kapanış örnekleri) | **yeni** (stop tarafı) | Kapanış bazlı stop |
| O-4 Golden / fib | Golden bölgesi (0,618–0,66), zirve değişince yeni uçtan; 0,786 da çalışabiliyor | M1 (M1-21), M2 (M2-04), M3 (M3-08) | **var** | — |
| O-5 Likidite / SFP | Destek altındaki likidite alınır (SFP), sonra dönüş; destek kaybedilirse sonraki likidite hedef | hepsi (M1-18, M1-30, M3-09, M2-04) | **var** | — |
| O-6 S/R flip | Destek olarak çalışamayan seviye dirence döner; direnç geçilemezse düşük tepe | M1 (M1-15), M2 (M2-05) | **var** | — |
| O-7 ABD endeksleri bağlamı | Nasdaq direnci / SPY 200 günlük ortalama geri testi BTC'nin tepkisini belirler | M1 (M1-10), M3 (M3-03) | **yeni** (bağlam süzgeci) | QQQ / SPY verisiyle |
| O-8 USDT dominans | USDT.D kutusu yön / spot bağlamı | M2 (M2-08), M3 (M3-10) | bağlam | veri yok |
