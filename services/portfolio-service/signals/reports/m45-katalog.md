# M4 / M5: bütün kurallar, tek tek test

Veri: Binance BTCUSDT perp 27.11.2023–27.11.2026 (OI, funding, long/short oranı arşivi dahil); uzun geçmiş isteyen kurallar için Binance BTCUSDT spot 2017–; M4-128 için S&P vadelisi. Kod `signals/sources/m45_all.py` (yöntem ve karar kuralı dosyanın başında). Her satır: ölçülen · son 3 yıl n · gözlenen (kontrol) · z · R | son 1 yıl.

**Karar:** BAŞARILI = 3 yılda kuralın dediği yönde z ≥ 2, son yılda da aynı yön (işlem kuralıysa ort. R iki dönemde de > 0); UMUT = z ≥ 1,5; ŞANS = fark yok; TERS = kuralın tersi z ≥ 2; İSABET VAR, R EKSİ = oran iyi ama R eksi; AZ ÖRNEK = < 20 olay.

## Özet

ŞANS: 153 · ölçülmedi: 71 · TERS: 32 · UMUT: 11 · AZ ÖRNEK: 6 · İSABET VAR, R EKSİ: 1

**Başarılı ve umut veren (kuralın en iyi testi):** M4-65 (UMUT), M4-66 (UMUT), M4-89 (UMUT), M4-125 (UMUT), M4-131 (UMUT), M5-38 (UMUT), M5-48 (UMUT), M5-61 (UMUT), M5-76 (UMUT), M5-81 (UMUT), M5-86 (UMUT)

## Kural kural

| kural | ne | test | son 3 yıl | son 1 yıl | karar |
|---|---|---|---|---|---|
| M4-01 | Balina / küçük yatırımcı konumlanması | büyük hesaplar ≥ %60 long ve hesapların ≥ %55'i short → 24 saat getirisi vs bütün saatler | 1380 · +0.03 % (kontrol +0.07 %) · z -0.1 | 14 · -1.90 % (-0.09 %) | **ŞANS** |
| M4-02 | Balina–küçük yatırımcı farkı (delta): %20+ büyük sıkışma → büyük hareket; %10–20 orta; %0– | büyük hesap ile hesap long payı farkı ≥ 20 puan → 24 saatlik |hareket| vs bütün saatler | 1787 · +1.59 % (kontrol +1.72 %) · z -0.7 | 154 · +1.29 % (+1.60 %) | **ŞANS** |
| M4-03 | OI değişimi: büyük artış (+40M ve üstü) → büyük hareket beklentisi; negatif → kâr alma / d | büyük mumda (|1h| en üst %10) OI artışı en üst %10'da → sonraki 4 saatin |hareketi| vs aynı büyüklükte OI artmayan mumlar | 615 · +1.02 % (kontrol +0.97 %) · z +0.5 | 160 · +0.93 % (+0.95 %) | **ŞANS** |
| M4-04 | Hacim alış payı: %60+ güçlü alım, %55–60 orta, %45–55 dengeli; satış tarafı simetrik | 1h alıcı payı ≥ %60 → 4 saat getirisi vs bütün saatler | 628 · +0.04 % (kontrol +0.01 %) · z +0.4 | 272 · +0.07 % (-0.01 %) | **ŞANS** |
| M4-05 | POC'un üstü boğa, altı ayı baskısı; POC'a yaklaşım test | gün dünün POC'u üstünde açıldı → gün artıda kapandı vs altında açılan | 593 · %49 (kontrol %54) · z -1.6 | 186 · %47 (%50) | **ŞANS** |
| M4-06 | RSI 70+ aşırı alım (düzeltme riski), 50–70 sağlıklı yükseliş, 30 altı aşırı satım (alım fı | 1h RSI ≥ 70 → 24 saat getirisi vs bütün saatler | 1471 · +0.23 % (kontrol +0.07 %) · z +0.5 | 414 · +0.25 % (-0.09 %) | **ŞANS** |
| ″ |  | 1h RSI ≤ 30 → 24 saat getirisi vs bütün saatler | 1260 · -0.04 % (kontrol +0.07 %) · z -0.3 | 509 · -0.18 % (-0.09 %) | **ŞANS** |
| ″ |  | 1h RSI 50–70 → 24 saat getirisi vs bütün saatler | 12165 · +0.06 % (kontrol +0.07 %) · z -0.1 | 3827 · -0.10 % (-0.09 %) | **ŞANS** |
| M4-07 | Funding: %0,01 üstü → long'lar ödüyor, short eğilimi; negatif → yükseliş eğilimi | funding > %0,01 → 24 saat getirisi | 2062 · +0.39 % (kontrol +0.07 %) · z +0.9 | — | **ŞANS** |
| ″ |  | funding < 0 → 24 saat getirisi | 3685 · +0.32 % (kontrol +0.07 %) · z +1.2 | 1922 · +0.15 % (-0.09 %) | **ŞANS** |
| M4-08 | Güçlü boğa = balina long %60+ & küçük short %55+ & yukarıda short likiditesi & OI +30M & P | M4'ün güçlü boğa birleşimi (büyük hesap long, hesaplar short, OI artıyor, RSI 50–70) | 445 · +0.16 % (kontrol +0.07 %) · z +0.2 | 5 · -1.70 % (-0.09 %) | **ŞANS** |
| M4-09 | Piyasa yapısı | 1h pivot kırılımı, giriş: 1h kapanış; 2R hedef / 0,5 ATR stop | 2972 · %35 (kontrol %33) · z +2.3 · R -0.14 | 977 · %32 (%33) · R -0.24 | **ŞANS** |
| M4-09a | Trend devam | 1h pivot kırılımı, giriş: 1h kapanış; 2R hedef / 0,5 ATR stop | 2972 · %35 (kontrol %33) · z +2.3 · R -0.14 | 977 · %32 (%33) · R -0.24 | **ŞANS** |
| M4-09b | uyarı | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M4-09c | Karar bölgesi | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M4-09d | Stop avı | pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R | 1821 · %32 (kontrol %33) · z -1.3 · R -0.24 | 627 · %29 (%33) · R -0.32 | **ŞANS** |
| M4-09e | Fiyatın oyalanmadan sert ayrıldığı bölgeler (order block) not edilir; testere yapan bölgel | önceki ölçümümüz var (SMC order block tek başına yazı-turadan ayrılmıyor; 24 Kas) | — | — | ölçülmedi |
| M4-09f | Fib nereye çizilir | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-10 | Sinyal kontrol listesi (7 madde) | long relong (1h, 4h) yaşlı düşüşte (≥ 34 gün) vs genç düşüşte; TP1 − beklenen | 35 · %1 (kontrol %1) · z +0.0 · R -0.11 | 22 · %7 (%-8) · R +0.02 | **ŞANS** |
| M4-10a | Kontrol listesi ayrıntısı (#6) | relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen | 1286 · %-2 (kontrol %-3) · z +0.9 · R -0.07 | 410 · %1 (%-3) · R -0.03 | **ŞANS** |
| M4-11 | Hacim bölgeleri | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-11a | Hacim bölgesi doğuşu (#4) | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-11b | Bölge gücü (SR-V videosu) | 3+ testte tutma vs 1. testte | 559 · %-7 (kontrol %-5) · z -1.4 | 207 · %-5 (%-6) | **ŞANS** |
| M4-12 | Likidite ve SFP | pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R | 1821 · %32 (kontrol %33) · z -1.3 · R -0.24 | 627 · %29 (%33) · R -0.32 | **ŞANS** |
| M4-13 | Zihniyet: işlem günlüğü, önce tek parite, işlemi kovalama ("işlem sana gelsin") | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-13a | Kapanışı bekle (#7) | relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş (15m + 1h + 4h, iki yön) | 2388 · %49 (kontrol %52) · z -2.6 · R -0.09 | 782 · %51 (%52) · R -0.06 | **TERS** |
| M4-14 | Scalp fib girişi | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-15 | LTF'de iki çizgili bölgeler, HTF'de tek SFP çizgisi | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-16 | aşağıdaki relongu bir kez daha test eder | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-17 | Bölge kırılana kadar aralığı trade et | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-18 | Kâr alma kademeli: her TP'de pozisyonun %50'si (13 Kas: TP3'te %50 daha) | her TP'de kalanın yarısı (TP1 %50, TP2 %25, TP3 %12,5, MS %12,5) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.10 % (kontrol -0.09 %) · z -0.3 · R -0.10 | 868 · -0.08 % (-0.07 %) · R -0.08 | **ŞANS** |
| M4-19 | Vadelerin tanımı | 1h pivot kırılımı, giriş: 4h kapanış; 2R hedef / 0,5 ATR stop | 614 · %34 (kontrol %33) · z +0.2 · R -0.15 | 217 · %30 (%33) · R -0.28 | **ŞANS** |
| M4-20 | M4'ün kendi ölçümü | veri yok: opsiyon | — | — | ölçülmedi |
| M4-21 | Opsiyonların fiyatladığı beklenen hareket (±1 sapma) günlük aralık: içinde kalma ~3'te 2;  | veri yok: opsiyon | — | — | ölçülmedi |
| M4-22 | Seviyeler: önceki ayın POC'u (pmPOC), çıplak POC (nPOC), önceki gün / hafta / ay seviyeler | test edilmemiş günlük / haftalık POC'a ilk temasta %1 tepki vs dönemin açılış fiyatı | 1074 · %61 (kontrol %59) · z +0.9 | 352 · %65 (%59) | **ŞANS** |
| M4-23 | Bot takibi | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-24 | "Klasik" giriş SFP bölgesinden | yarım 0,212 + yarım SFP −0,112 (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.08 | **TERS** |
| M4-25 | Bir oyun biterken yenisi başlar | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-26 | Her TP bölgesi destek / direnç olarak çalışır | M4'ün TP seviyelerine (0,722…1,952) ilk dönüşte 1 ATR tepki vs aynı bacakta rastgele oranlar | 39828 · %62 (kontrol %62) · z -0.5 | 13843 · %62 (%62) | **ŞANS** |
| M4-27 | Onay, tepeyi tahmin etme | relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş (15m + 1h + 4h, iki yön) | 2388 · %49 (kontrol %52) · z -2.6 · R -0.09 | 782 · %51 (%52) · R -0.06 | **TERS** |
| M4-28 | Kesişim onayları | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-29 | Onay yoksa küçük risk | R / işlem: limit girişi (relong) vs kapanışla giriş (onay) | 2625 · -0.09 % (kontrol -0.09 %) · z -0.3 | 868 · -0.07 % (-0.06 %) | **ŞANS** |
| M4-30 | Relong'da LTF onayı aranır ("30 dakikalıkta relong bölgesinde, alt zamanda onay arayın");  | relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş (15m + 1h + 4h, iki yön) | 2388 · %49 (kontrol %52) · z -2.6 · R -0.09 | 782 · %51 (%52) · R -0.06 | **TERS** |
| M4-31 | scalp | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M4-32 | İki likidite havuzu arası = karar bölgesi | veri yok: fiyat başına pozisyon / likidasyon haritası, emir defteri | — | — | ölçülmedi |
| M4-33 | Uyumsuzluk "tek başına hiçbir anlamı yok ama önemli veri" | önceki ölçümümüz var (uyumsuzluk tek başına ayırt etmiyor; RSI + CVD 4h'te biraz; `reports/cvd-etki.md`, `tetik-v2.md`) | — | — | ölçülmedi |
| M4-34 | M4'ün kendi testi (30 Eyl 2026) | önceki ölçümümüz var (uyumsuzluk tek başına ayırt etmiyor; RSI + CVD 4h'te biraz; `reports/cvd-etki.md`, `tetik-v2.md`) | — | — | ölçülmedi |
| M4-35 | SFP LONG (4h ve üstü) | 4h / 1d dip SFP'si long | 221 · %28 (kontrol %33) · z -1.8 · R -0.27 | 83 · %24 (%33) · R -0.39 | **ŞANS** |
| M4-35a | SFP ayrıntısı (#5) | pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R | 1821 · %32 (kontrol %33) · z -1.3 · R -0.24 | 627 · %29 (%33) · R -0.32 | **ŞANS** |
| M4-36 | Trend yaşı (M4'ün ölçümü) | long relong (1h, 4h) yaşlı düşüşte (≥ 34 gün) vs genç düşüşte; TP1 − beklenen | 35 · %1 (kontrol %1) · z +0.0 · R -0.11 | 22 · %7 (%-8) · R +0.02 | **ŞANS** |
| M4-37 | Limit giriş | R / işlem: limit girişi (relong) vs kapanışla giriş (onay) | 2625 · -0.09 % (kontrol -0.09 %) · z -0.3 | 868 · -0.07 % (-0.06 %) | **ŞANS** |
| M4-38 | Kademeli giriş, eşit risk | yarım 0,212 + yarım SFP −0,112 (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.08 | **TERS** |
| M4-39 | Relong bölgesi dilime göre: aynı yer 15m / 30m'de relong, 1h'de "alım bölgesi"; Golden Poc | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-40 | Ortak küme yöntemi (3 Eki, bir altcoin örneği, "sadece ücretsiz araçlar") | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-41 | Dikey yükselen bir altcoin bir bölgede durur ve orada yeni yüksek kaldıraçlı short'lar açı | veri yok: fiyat başına pozisyon / likidasyon haritası, emir defteri | — | — | ölçülmedi |
| M4-42 | Aynı oyunda ikinci giriş | yarım 0,212 + yarım SFP −0,112 (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.08 | **TERS** |
| M4-43 | Bu planda stop 89.700 (= 0 + 0,507 bacak), oranlardaki −0,412 değil → stop bazen SFP bölge | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M4-44 | stop ortalamanın %1,5'i | stop girişin %1,5 ötesi (fib stopu yerine) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.05 % (kontrol -0.09 %) · z +1.4 · R -0.05 | 868 · -0.05 % (-0.07 %) · R -0.05 | **ŞANS** |
| M4-45 | Extensions | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-46 | Tepeyi tahmin etme, onay bekle | relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş (15m + 1h + 4h, iki yön) | 2388 · %49 (kontrol %52) · z -2.6 · R -0.09 | 782 · %51 (%52) · R -0.06 | **TERS** |
| M4-47 | Yeni zirve → yapı değişimi → reshort testleri | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-48 | önceki ay kapanışı + haftalık destek + önceki hafta açılışı | önceki hafta tepe / dip / açılış: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 249 · %55 (kontrol %61) · z -1.2 | 79 · %56 (%71) | **ŞANS** |
| M4-49 | pozitif delta (CVD) uyumsuzluğu | önceki ölçümümüz var (uyumsuzluk tek başına ayırt etmiyor; RSI + CVD 4h'te biraz; `reports/cvd-etki.md`, `tetik-v2.md`) | — | — | ölçülmedi |
| M4-50 | Son 3 ayın fiyat başına OI yoğunluğu bölgeleri destek / direnç | veri yok: fiyat başına pozisyon / likidasyon haritası, emir defteri | — | — | ölçülmedi |
| M4-51 | Çoklu dilim yön (bias) | relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen | 1286 · %-2 (kontrol %-3) · z +0.9 · R -0.07 | 410 · %1 (%-3) · R -0.03 | **ŞANS** |
| M4-52 | Relong her zaman swing değildir: "bu relong günlük trade için evet, swing için hayır"; fib | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-53 | short aranacak direnç | M4'ün TP seviyelerine (0,722…1,952) ilk dönüşte 1 ATR tepki vs aynı bacakta rastgele oranlar | 39828 · %62 (kontrol %62) · z -0.5 | 13843 · %62 (%62) | **ŞANS** |
| M4-54 | EQ geçilirse golden'a gider | 0,5'in ötesinde kapanıştan sonra golden'ın uzak kenarına yeni uçtan önce ulaşma | 5099 · %91 (kontrol %91) · z -1.2 | 1751 · %91 (%92) | **ŞANS** |
| M4-55 | Önceki ayın tepesi | önceki ay tepe / dip / kapanış: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 67 · %58 (kontrol %55) · z +0.4 | 22 · %68 (%55) | **ŞANS** |
| M4-56 | Trend fib uzantısı hedefi | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-57 | Destek kaybında fib geri çekilme sırası (canlı yayın, May 2023) | M4'ün TP seviyelerine (0,722…1,952) ilk dönüşte 1 ATR tepki vs aynı bacakta rastgele oranlar | 39828 · %62 (kontrol %62) · z -0.5 | 13843 · %62 (%62) | **ŞANS** |
| M4-58 | Direncin üstüne çıkan ilk mumda girilmez; dirençte mutlaka bir tepki / yeniden test beklen | 1h pivot kırılımı, giriş: yeniden test; 2R hedef / 0,5 ATR stop | 1379 · %33 (kontrol %33) · z -0.4 · R -0.23 | 471 · %30 (%33) · R -0.34 | **ŞANS** |
| M4-59 | 15m sinyaller yatay piyasada çalışmaz | 15m relong, 4h verimlilik ≥ 0,25 (trend) vs < 0,25 (yatay); TP1 − beklenen | 615 · %-3 (kontrol %-2) · z -0.3 · R -0.11 | 184 · %-5 (%-2) · R -0.12 | **ŞANS** |
| M4-60 | Trend fib = iki uzantının ortak bölgesi (canlı yayın, 9 Haz 2026, altın) | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-61 | Oyun planı katmanları | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-62 | Kesişim (confluence) ilkesi | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-63 | Doldurulmamış iğneler dolar | 1h ≥ %0,5 fitilin ucu 7 günde yeniden test vs gövdenin öbür yanında aynı uzaklık | 3191 · %90 (kontrol %89) · z +0.8 | 909 · %88 (%88) | **ŞANS** |
| M4-64 | Sabit aralık hacim profili (FRVP) | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-65 | Kalkıştan önce dibin SFP'si | büyük dip (%25) önceki dibin SFP'si mi vs bütün %8 dipler | 40 · %12 (kontrol %6) · z +1.5 | 2 · %50 (%5) | **UMUT** |
| M4-66 | Kırılım hacimli olmalı | 1h pivot kırılımı, giriş: 1h hacimli; 2R hedef / 0,5 ATR stop | 1848 · %36 (kontrol %33) · z +2.9 · R -0.08 | 605 · %33 (%33) · R -0.21 | **ŞANS** |
| ″ |  | hacimli kırılım (≥ 2× ortalama) vs hacimsiz kırılım, aynı giriş | 1848 · %36 (kontrol %33) · z +1.7 | 605 · %33 (%32) | **UMUT** |
| M4-67 | Dipten hemen girme: yerel dipten sonra relong'a gelmesi örnekte 2 gün sürdü; onayı al, yap | relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş (15m + 1h + 4h, iki yön) | 2388 · %49 (kontrol %52) · z -2.6 · R -0.09 | 782 · %51 (%52) · R -0.06 | **TERS** |
| M4-68 | Önceki POC ile gün / hafta yönü | gün dünün POC'u üstünde açıldı → gün artıda kapandı vs altında açılan | 593 · %49 (kontrol %54) · z -1.6 | 186 · %47 (%50) | **ŞANS** |
| M4-69 | sert geri çekilmelerinde / çöküşlerinde | veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin | — | — | ölçülmedi |
| M4-70 | Yukarıdan aşağı okuma sırası (yayın, 7 Eyl 2026) | relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen | 1286 · %-2 (kontrol %-3) · z +0.9 · R -0.07 | 410 · %1 (%-3) · R -0.03 | **ŞANS** |
| M4-71 | POC'un değer alanındaki yeri | POC VA'nın üst üçte birinde → ertesi gün VAL'e iniş vs POC alt üçte birde | 291 · %65 (kontrol %63) · z +0.6 | 107 · %60 (%62) | **ŞANS** |
| M4-72 | nPOC yaşı | günlük nPOC ≥ 3 gün beklemiş vs < 1 gün; ilk temasta tepki | 130 · %62 (kontrol %61) · z +0.2 | 43 · %74 (%63) | **ŞANS** |
| M4-73 | Tek mumda ≥ %0,5 fitil doldurulur | 1h ≥ %0,5 fitilin ucu 7 günde yeniden test vs gövdenin öbür yanında aynı uzaklık | 3191 · %90 (kontrol %89) · z +0.8 | 909 · %88 (%88) | **ŞANS** |
| M4-74 | İlk testte değil, ikinci testte gir | 1h pivot seviyesinin 2. testinde tutma vs 1. testte | 876 · %-7 (kontrol %-5) · z -1.4 | 309 · %-7 (%-6) | **ŞANS** |
| M4-75 | Madenci maliyet ortalaması (TradingView'da ücretsiz bir gösterge) | veri yok: zincir verisi (madenci maliyeti, kısa vadeli alıcı maliyeti, borsa girişleri) | — | — | ölçülmedi |
| M4-76 | Kırılım → yeniden test → devam, "adım adım" | 1h pivot kırılımı, giriş: yeniden test; 2R hedef / 0,5 ATR stop | 1379 · %33 (kontrol %33) · z -0.4 · R -0.23 | 471 · %30 (%33) · R -0.34 | **ŞANS** |
| M4-77 | Fib seviyesinin önden karşılanması (front-run) | haftalık POC'a %0,3 yaklaşıp değmeden %1 dönüş (front run) vs haftanın açılışı | 141 · %28 (kontrol %23) · z +0.9 | 45 · %31 (%25) | **ŞANS** |
| M4-78 | Büyük düşüşte, yüklü pozisyon yoksa Scalp TP1 atlanır, kâr TP1 / TP2'de alınır; uyunacaksa | Scalp TP1 atlanır (TP1 %20, TP2 %30, TP3 %25, MS %25) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.09 % (kontrol -0.09 %) · z +0.1 · R -0.09 | 868 · -0.06 % (-0.07 %) · R -0.06 | **ŞANS** |
| M4-79 | Kalkış oyununun TP'leri = trend fib uzantıları (yayın, 24 Mar 2026, gümüş) | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-80 | 8h / 12h kapanışlar | 1h pivot kırılımı, giriş: 12h kapanış; 2R hedef / 0,5 ATR stop | 479 · %34 (kontrol %33) · z +0.3 · R -0.12 | 172 · %33 (%33) · R -0.17 | **ŞANS** |
| M4-81 | Relong / reshort = derin geri çekilme | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-82 | Kesişim örneği (altın, Ağu–Eyl 2026) | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-83 | Scalp TP1'in amacı | Scalp TP1 atlanır (TP1 %20, TP2 %30, TP3 %25, MS %25) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.09 % (kontrol -0.09 %) · z +0.1 · R -0.09 | 868 · -0.06 % (-0.07 %) · R -0.06 | **ŞANS** |
| M4-84 | Destek üç kez test edilip tutunca kalkış | 3. testte tutma vs 1. testte | 344 · %-8 (kontrol %-5) · z -1.4 | 119 · %0 (%-6) | **ŞANS** |
| M4-85 | Çok test edilen seviye kırılmaya yakındır | 3+ testte tutma vs 1. testte | 559 · %-7 (kontrol %-5) · z -1.4 | 207 · %-5 (%-6) | **ŞANS** |
| M4-86 | BTC'de nPOC temizlenmeden devam etmek çok nadir | günlük POC 30 gün içinde test edildi mi vs günün ortası (tepe + dip) / 2 | 1097 · %95 (kontrol %94) · z +1.0 | 366 · %95 (%93) | **ŞANS** |
| M4-87 | yeni tepe (high) oluştuktan sonra | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-88 | Golden'dan red = hızlı ve derin geri çekilme | golden'a (0,618–0,786) değip 0,5'in ötesine dönen geri çekilme → yeni uç, dönülen dibe inmeden | 1701 · %35 (kontrol %38) · z -2.3 | 570 · %37 (%38) | **TERS** |
| M4-89 | Kalabalığın tersine | hesapların long payı en üst %10'da → 24 saat getirisi | 2611 · -0.47 % (kontrol +0.07 %) · z -1.9 | 1153 · -0.49 % (-0.09 %) | **UMUT** |
| M4-90 | İki fib çizim yöntemi (May 2026) | çizim yargısı (mekanikleştirilemedi): boğa trend çizgisi + eski ATH, FRVP + 200W EMA, iki çapa, gövde fibi | — | — | ölçülmedi |
| M4-91 | Büyük hareketlerden önce fiyat, haftalıkta önceki hareketin Golden bölgesine gelip oradan  | spot 1d %20 bacak: 0,5–0,786 geri çekilmeden sonra yeni tepe vs < 0,5 geri çekilmeden sonra | 9 · %67 (kontrol %50) · z +0.7 | — | **AZ ÖRNEK** |
| M4-92 | Trend çizgisi bir bant olarak | çizim yargısı (mekanikleştirilemedi): boğa trend çizgisi + eski ATH, FRVP + 200W EMA, iki çapa, gövde fibi | — | — | ölçülmedi |
| M4-93 | Benzer yapıyı geçmişten taşıma | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M4-94 | Kalkış oyununda TP sırası 7'ye kadar uzayabiliyor ("1 2 3 4 5 gelmiş, 6'ya"); TP bölgesi + | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-95 | Sinyal = fibin relong / reshort bölgesinde oluşan hacim bölgesi | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-96 | FRVP + fib kesişimi (Mar 2026; 2021–22 örneği) | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-97 | Önceki oyunun TP1 bölgesi sonraki bacakta reshort (direnç) bölgesi gibi düşünülür; TP1'e g | M4'ün TP seviyelerine (0,722…1,952) ilk dönüşte 1 ATR tepki vs aynı bacakta rastgele oranlar | 39828 · %62 (kontrol %62) · z -0.5 | 13843 · %62 (%62) | **ŞANS** |
| M4-98 | Tepkinin geldiği derinlik gücü gösterir | relong'a (0,788–1) değip 0,5'in ötesine dönen geri çekilme → yeni uç, dönülen dibe inmeden | 918 · %54 (kontrol %53) · z +0.6 | 343 · %55 (%54) | **ŞANS** |
| M4-99 | Kilit seviyenin üstünde en az 3 günlük / haftalık kapanış | BTC spot 1d: kırılımdan sonra 3 günlük kapanışla giriş vs ilk kapanış; 2R hedef | 109 · %41 (kontrol %42) · z -0.1 | 10 · %0 (%27) | **ŞANS** |
| M4-100 | Fiyat başına açık pozisyon yoğunluğu (OI kümesi) olan bölgeler ilk temasta red getirebilir | veri yok: fiyat başına pozisyon / likidasyon haritası, emir defteri | — | — | ölçülmedi |
| M4-101 | Düşen bir oyunun uzantı TP'leri (TP3 / TP4) alım ve tepki bölgesidir | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-102 | Destek bölgesinin gücü = temas sayısı | 3+ testte tutma vs 1. testte | 559 · %-7 (kontrol %-5) · z -1.4 | 207 · %-5 (%-6) | **ŞANS** |
| M4-103 | fitille SFP | pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R | 1821 · %32 (kontrol %33) · z -1.3 · R -0.24 | 627 · %29 (%33) · R -0.32 | **ŞANS** |
| M4-104 | Bir hareketin reshort bölgesi gün içi short yeri, aynı hareketin SFP'si + relong bölgesi g | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | **TERS** |
| M4-105 | Sert çöküş fitili (flash crash) sonradan kısmen doldurulur | ≥ %2 fitiller (çöküş fitili) aynı ölçü | 61 · %72 (kontrol %77) · z -0.6 | 7 · %86 (%57) | **ŞANS** |
| M4-106 | Büyük açık pozisyon kümeleri S/R olarak çalışır | veri yok: fiyat başına pozisyon / likidasyon haritası, emir defteri | — | — | ölçülmedi |
| M4-107 | nPOC + günlük destek kesişimi = relong | günlük nPOC haftalık POC / önceki gün dibi–tepesiyle çakışık vs değil; ilk temasta tepki | 311 · %60 (kontrol %62) · z -0.5 | 106 · %68 (%64) | **ŞANS** |
| M4-108 | SFP yalnız test edilmemiş uçta olur | daha önce test edilmemiş uçta SFP vs test edilmiş seviyede | 1050 · %31 (kontrol %33) · z -0.6 | 369 · %30 (%29) | **ŞANS** |
| M4-109 | Üç kez denenen direnç kırılır | 3+ testte tutma vs 1. testte | 559 · %-7 (kontrol %-5) · z -1.4 | 207 · %-5 (%-6) | **ŞANS** |
| M4-110 | Elliott'ta 3. ve 5. dalgayı yakala | ölçülmedi: Elliott dalga sayımı (sayım yargısı) | — | — | ölçülmedi |
| M4-111 | Altcoinler TOTAL3'ü izler | veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin | — | — | ölçülmedi |
| M4-112 | Büyük hareketlerden önce büyük bacağın golden pocket'ına dönüş | spot 1d %20 bacak: 0,5–0,786 geri çekilmeden sonra yeni tepe vs < 0,5 geri çekilmeden sonra | 9 · %67 (kontrol %50) · z +0.7 | — | **AZ ÖRNEK** |
| M4-113 | Swing alım bölgesi ancak zirveden derin düşüşte | ATH'den ≥ %25 aşağıdayken → 90 gün getirisi vs bütün günler | 2277 · +14.89 % (kontrol +17.05 %) · z -1.6 | 271 · -0.32 % (-0.70 %) | **ŞANS** |
| M4-114 | Önce BTC, sonra ETH, sonra altcoinler | veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin | — | — | ölçülmedi |
| M4-115 | Relong / destek bölgesinde short açılmaz | A1 relong long'unun aynası: relong'da long rastgeleden biraz kötü (%45, beklenen %47); orada short açmamak için kanıt yok | — | — | ölçülmedi |
| M4-116 | Aşırı RSI'dan sonra derin geri çekilme | haftalık RSI ≥ 75 → sonraki 8 haftanın en derin düşüşü vs bütün haftalar | 55 · -13.29 % (kontrol -16.37 %) · z +1.7 | — | **ŞANS** |
| M4-117 | Piyasa döngüsü (mevsim) | Ekim–Aralık aylarının getirisi vs diğer aylar (spot 2017–) | 28 · +9.25 % (kontrol +2.94 %) · z +1.3 | 2 · -5.11 % (+0.37 %) | **ŞANS** |
| M4-118 | Boğa piyasası trend çizgisi + eski ATH'nin S/R flip'i = büyük relong | çizim yargısı (mekanikleştirilemedi): boğa trend çizgisi + eski ATH, FRVP + 200W EMA, iki çapa, gövde fibi | — | — | ölçülmedi |
| M4-119 | Korku endeksi aşırı uçta = dönüş bölgesi | indirme izni bekliyor: korku-açgözlülük endeksi | — | — | ölçülmedi |
| M4-120 | Savunulan seviye piyasa satışıyla kırılınca, yeniden testte destek yok | aşağı kırılım satıcı ağırlıklı (alıcı ≤ %40) iken yeniden test short'u vs değilken | 52 · %37 (kontrol %33) · z +0.6 | 23 · %35 (%31) | **ŞANS** |
| M4-121 | Kırılım onayı = en az 4h, en çok 12h kapanış ya da hacimli kırılım | 1h pivot kırılımı, giriş: 4h kapanış; 2R hedef / 0,5 ATR stop | 614 · %34 (kontrol %33) · z +0.2 · R -0.15 | 217 · %30 (%33) · R -0.28 | **ŞANS** |
| ″ |  | 1h pivot kırılımı, giriş: 12h kapanış; 2R hedef / 0,5 ATR stop | 479 · %34 (kontrol %33) · z +0.3 · R -0.12 | 172 · %33 (%33) · R -0.17 | **ŞANS** |
| M4-122 | İkili / üçlü tepe ölçülü hareketi | 1h ikili tepe / dip, boyun kırılımında giriş, ölçülü hedef | 226 · %63 (kontrol %65) · z -0.7 · R -0.09 | 86 · %55 (%66) · R -0.25 | **ŞANS** |
| M4-123 | Uzantı hedefi ancak bacak bitince çizilir | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-124 | Haftalık ve günlük nPOC aynı yerdeyse önce oraya gidilir | günlük nPOC haftalık POC / önceki gün dibi–tepesiyle çakışık vs değil; ilk temasta tepki | 311 · %60 (kontrol %62) · z -0.5 | 106 · %68 (%64) | **ŞANS** |
| M4-125 | Kalabalık hep aynı yönü söylüyorsa duygu dönebilir | hesapların long payı en üst %10'da → 24 saat getirisi | 2611 · -0.47 % (kontrol +0.07 %) · z -1.9 | 1153 · -0.49 % (-0.09 %) | **UMUT** |
| M4-126 | USDT dominansı kilit bölge | veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin | — | — | ölçülmedi |
| M4-127 | Büyük dip bölgesi önceden çizilir, içine girince kademeli toplanır | ATH'den ≥ %25 aşağıdayken → 90 gün getirisi vs bütün günler | 2277 · +14.89 % (kontrol +17.05 %) · z -1.6 | 271 · -0.32 % (-0.70 %) | **ŞANS** |
| M4-128 | BTC'nin yerel dipleri S&P'nin yerel dipleriyle aynı günlerde | BTC büyük dibinin ±7 gün içinde S&P dibi vs rastgele gün | 63 · %33 (kontrol %31) · z +0.3 | 2 · %50 (%31) | **ŞANS** |
| M4-129 | Boğa trendinin sabit aralık hacim profili + büyük fib kesişimi | çizim yargısı (mekanikleştirilemedi): boğa trend çizgisi + eski ATH, FRVP + 200W EMA, iki çapa, gövde fibi | — | — | ölçülmedi |
| M4-130 | Trend fib TP bölgesi + tepeden çekilen fib'in reshort'u = short kümesi | M4'ün TP seviyelerine (0,722…1,952) ilk dönüşte 1 ATR tepki vs aynı bacakta rastgele oranlar | 39828 · %62 (kontrol %62) · z -0.5 | 13843 · %62 (%62) | **ŞANS** |
| M4-131 | Piyasa SFP yapmadan kolay kolay yukarı kalkmaz | büyük dip (%25) önceki dibin SFP'si mi vs bütün %8 dipler | 40 · %12 (kontrol %6) · z +1.5 | 2 · %50 (%5) | **UMUT** |
| M4-132 | Koşullu tez: "fitil evet, kapanış hayır" | önceki ay tepe / dip / kapanış: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 67 · %58 (kontrol %55) · z +0.4 | 22 · %68 (%55) | **ŞANS** |
| M4-133 | Uyumsuzluk tek borsadan değil, birleşik akıştan | ayrı çalışma gerekir: borsalar arası birleşik CVD ile uyumsuzluk | — | — | ölçülmedi |
| M4-134 | Değişmez kural: dip → ilk tepki → düzeltme → asıl yükseliş | büyük dipten sonra ikinci tepe ilk tepkiyi geçti vs bütün %8 dipler | 35 · %71 (kontrol %59) · z +1.4 | 2 · %50 (%57) | **ŞANS** |
| M4-135 | Düşüş oyununun TP bölgeleri + büyük dilim desteği = tepki / kâr bölgesi | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | **ŞANS** |
| M4-136 | Büyük pozisyon açılışı tuzağa dönünce seviye tersine çalışır | OI'nin ≥ %2 arttığı saatin fiyatına ilk dönüşte %1 tepki vs rastgele saatler | 167 · %58 (kontrol %60) · z -0.3 | 40 · %60 (%58) | **ŞANS** |
| M4-137 | Altcoin kapısı ETH/BTC | veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin | — | — | ölçülmedi |
| M4-138 | Düzeltme beklenen derin bölgeyi vermeyebilir | bilgi: düşüş uzantılarının dağılımı sayıldı (m4-visuals.html: 93 düşüşün 69'unda sonraki dip 1'e ulaşmadı), kontrolü yok | — | — | ölçülmedi |
| M4-139 | Front run | haftalık POC'a %0,3 yaklaşıp değmeden %1 dönüş (front run) vs haftanın açılışı | 141 · %28 (kontrol %23) · z +0.9 | 45 · %31 (%25) | **ŞANS** |
| M4-140 | En değerli destek = aylık dip + 3 aylık dip çakışması | önceki ay dibi = son 3 ayın dibi (±%1) iken ilk temasta %5 tepki vs diğer aylık dipler | 1 · %100 (kontrol %77) · z +nan | — | **AZ ÖRNEK** |
| M4-141 | Dipten tepki kırılım seviyesine kadar gider; haftalık kapanış gelmezse ayı | kırılan 1d desteğinin %15+ altından 120 günde seviyeye dönüş vs aynı uzaklığa herhangi bir günden ulaşma | 41 · %63 (kontrol %56) · z +1.0 | 4 · %50 (%55) | **ŞANS** |
| M4-142 | Rejim asimetrisi: düşüşte long scalp, short swing | relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen | 1286 · %-2 (kontrol %-3) · z +0.9 · R -0.07 | 410 · %1 (%-3) · R -0.03 | **ŞANS** |
| M4-143 | Korku endeksi hisse senedinde 5–10 | indirme izni bekliyor: korku-açgözlülük endeksi | — | — | ölçülmedi |
| M4-K1 | Relong için LTF onayı | relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş (15m + 1h + 4h, iki yön) | 2388 · %49 (kontrol %52) · z -2.6 · R -0.09 | 782 · %51 (%52) · R -0.06 | **TERS** |
| M4-K2 | (yayın konuğu) 1h'te olumsuz yapı değişiminden sonra her reshort bölgesi çalıştı (örnekte  | relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen | 1286 · %-2 (kontrol %-3) · z +0.9 · R -0.07 | 410 · %1 (%-3) · R -0.03 | **ŞANS** |
| M4-R1 | Önce kaybı sor | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-R10 | Likidasyon stoptan önce geliyorsa risk planı geçersiz (izole teminat, %0,5 bakım marjı var | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-R11 | Risk, kurulumun türüne ve konfirme sayısına göre ölçeklenir ("bunu bana M5 öğretti") | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M4-R12 | Otomatik işlem botunun kasa bölme kuralı (sinyal ücretli göstergeden, kural alınmadı; yaln | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-R13 | Trend fib (uzantı) hedeflerinde kademeli kâr | TP1 %10, TP2 %20, TP3 %30, kalan %40 4,618'e kadar, her TP'de stop bir öncekine vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.08 % (kontrol -0.09 %) · z +0.3 · R -0.08 | 868 · -0.08 % (-0.07 %) · R -0.08 | **ŞANS** |
| M4-R14 | Spot ana pozisyonu koruma (hedge) | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-R15 | Plan önceden, stop her zaman | Scalp TP1 %10, TP1 %20, kalan TP2 / TP3 vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.10 % (kontrol -0.09 %) · z -0.1 · R -0.10 | 868 · -0.07 % (-0.07 %) · R -0.07 | **ŞANS** |
| M4-R16 | Her oyun ayrı hesapta | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-R17 | Pozisyonun %25'i hiç kapanmaz | %75 hedeflerde, %25 hiç kapanmaz (stop izleyerek, ömür sonuna kadar) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.08 % (kontrol -0.09 %) · z +0.3 · R -0.08 | 868 · -0.08 % (-0.07 %) · R -0.08 | **ŞANS** |
| M4-R18 | Scalp'i swing'e çevirmek + işlem günlüğü | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-R19 | Bölgeye kademeli (grid) giriş | bölgeye 3 kademe doğrusal giriş (0,212 / 0,164 / 0,116, 1:2:3) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.11 % (kontrol -0.09 %) · z -0.7 · R -0.11 | 868 · -0.10 % (-0.07 %) · R -0.10 | **ŞANS** |
| M4-R2 | Gerçek R komisyonla | aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem) | 2625 · -0.09 % (kontrol -0.10 %) · z +0.2 | 868 · -0.07 % (-0.09 %) | **ŞANS** |
| M4-R3 | Gereken isabet oranı | aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem) | 2625 · -0.09 % (kontrol -0.10 %) · z +0.2 | 868 · -0.07 % (-0.09 %) | **ŞANS** |
| M4-R4 | Pozisyon büyüklüğü riskten; kaldıraç ve likidasyon; çok düşük kaldıraç da sorun (teminat v | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M4-R5 | Büyüklük, komisyon dahil çözülür | aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem) | 2625 · -0.09 % (kontrol -0.10 %) · z +0.2 | 868 · -0.07 % (-0.09 %) | **ŞANS** |
| M4-R6 | Komisyon oranı | aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem) | 2625 · -0.09 % (kontrol -0.10 %) · z +0.2 | 868 · -0.07 % (-0.09 %) | **ŞANS** |
| M4-R7 | En az ödül/risk kontrolü | relong, yalnız M4 planının net R'si ≥ 1.5 olanlar (M4 planı en çok ~1,8R: 2R'yi hiçbir kurulum karşılamıyor) | 1668 · %44 (kontrol %47) · z -2.9 · R -0.06 | 516 · %46 (%47) · R -0.03 | **TERS** |
| M4-R8 | Başa baş fiyatı | aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem) | 2625 · -0.09 % (kontrol -0.10 %) · z +0.2 | 868 · -0.07 % (-0.09 %) | **ŞANS** |
| M4-R9 | Gereken isabet oranı = 1 / (1 + R) | aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem) | 2625 · -0.09 % (kontrol -0.10 %) · z +0.2 | 868 · -0.07 % (-0.09 %) | **ŞANS** |
| M5-01 | "5 mermi" risk kuralı | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-02 | Askıdaki (test edilmemiş) likidite alınır | günlük POC 30 gün içinde test edildi mi vs günün ortası (tepe + dip) / 2 | 1097 · %95 (kontrol %94) · z +1.0 | 366 · %95 (%93) | **ŞANS** |
| M5-03 | SFP her iki yönde | pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R | 1821 · %32 (kontrol %33) · z -1.3 · R -0.24 | 627 · %29 (%33) · R -0.32 | **ŞANS** |
| M5-04 | Aylık direnç yukarıdan yeniden test edilince destek olabilir | 1h pivot kırılımı, giriş: yeniden test; 2R hedef / 0,5 ATR stop | 1379 · %33 (kontrol %33) · z -0.4 · R -0.23 | 471 · %30 (%33) · R -0.34 | **ŞANS** |
| M5-05 | Hacim profili kanalı | VAL kapanışla kırıldı, alttan geri test → %1 düşüş, %0,5 üstüne çıkmadan | 362 · %28 (kontrol %33) · z -2.2 · R -0.38 | 127 · %25 (%33) · R -0.46 | **TERS** |
| M5-06 | Olumsuz görünümün dönmesi için fiyatın aralığın VAL'inin içine geri girmesi gerekir | önceki günün VA'sı dışında açılış, iki 1h kapanış içeride → öbür kenar, kenarın %0,2 dışına inmeden (24 saat) | 288 · %36 (kontrol %44) · z -3.9 · R -0.43 | 90 · %36 (%49) · R -0.50 | **TERS** |
| M5-07 | Hafta sonu (pazar kapanışına kadar) manipülatif hareketler sık | Cmt+Paz yönü Pzt–Çar'da tersine döndü vs diğer günlerde 2 gün → 3 gün | 156 · %59 (kontrol %53) · z +1.4 | 52 · %62 (%51) | **ŞANS** |
| M5-08 | SFP + iki test + güç | 1h pivot seviyesinin 2. testinde tutma vs 1. testte | 876 · %-7 (kontrol %-5) · z -1.4 | 309 · %-7 (%-6) | **ŞANS** |
| M5-09 | Düşecekse önce tepeyi yeniden test eder | büyük tepe (%20) önceki tepenin SFP'si mi vs bütün %8 tepeler | 58 · %7 (kontrol %3) · z +1.3 | 3 · %0 (%5) | **ŞANS** |
| M5-10 | Golden pocket + haftalık direnç kesişimi | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M5-11 | Hacim aralığında ping-pong | VA içinde açılış, bir kenara ilk temas → öbür kenar, kenarın %0,2 dışına çıkmadan | 609 · %17 (kontrol %14) · z +2.5 · R -0.31 | 213 · %15 (%14) · R -0.50 | **İSABET VAR, R EKSİ** |
| M5-12 | günlük kapanış | 4h kapanış onaylı giriş vs ilk 1h kapanış | 614 · %34 (kontrol %35) · z -0.8 | 217 · %30 (%32) | **ŞANS** |
| M5-13 | Trendin arkasında ol; aralık üstü kapanış | 1h pivot kırılımı, giriş: 1h kapanış; 2R hedef / 0,5 ATR stop | 2972 · %35 (kontrol %33) · z +2.3 · R -0.14 | 977 · %32 (%33) · R -0.24 | **ŞANS** |
| M5-14 | Spot alım önceden belirlenmiş HTF kademelerinde (haftalık / günlük / 3 günlük), duyguya gö | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M5-15 | Büyük dilim pusula | relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen | 1286 · %-2 (kontrol %-3) · z +0.9 · R -0.07 | 410 · %1 (%-3) · R -0.03 | **ŞANS** |
| M5-16 | Önceki aralığın VAL'ine kabul (acceptance) | önceki günün VA'sı dışında açılış, iki 1h kapanış içeride → öbür kenar, kenarın %0,2 dışına inmeden (24 saat) | 288 · %36 (kontrol %44) · z -3.9 · R -0.43 | 90 · %36 (%49) · R -0.50 | **TERS** |
| M5-17 | Elliott 5 dalga → ABC / WXY | önceki ölçümümüz var (Elliott sinyallerin %80'inde var, ayırt etmiyor; 29 Kas) | — | — | ölçülmedi |
| M5-18 | Relong / reshort'un mantığı (M4: "bu oyunu bana M5 öğretti") | R / işlem: relong girişi vs golden girişi (M4 R sistemi) | 2625 · -0.09 % (kontrol -0.08 %) · z -0.7 | 868 · -0.07 % (-0.07 %) | **ŞANS** |
| M5-19 | En az 1:2 ödül/risk | relong, yalnız M4 planının net R'si ≥ 2.0 olanlar (M4 planı en çok ~1,8R: 2R'yi hiçbir kurulum karşılamıyor) | 0 · %nan (kontrol %nan) · z +nan · R +nan | — | **AZ ÖRNEK** |
| M5-20 | Fitil bırakılan bölgeler yeniden işlem fırsatı verir | günlük POC 30 gün içinde test edildi mi vs günün ortası (tepe + dip) / 2 | 1097 · %95 (kontrol %94) · z +1.0 | 366 · %95 (%93) | **ŞANS** |
| M5-21 | Büyük hareketten önce kaldıraç temizliği | 20 mumluk dip SFP'si + OI ≥ %0,5 düştü → 24 saat vs OI düşmeyen SFP'ler | 269 · +0.41 % (kontrol +0.05 %) · z +2.0 | 60 · -0.16 % (-0.06 %) | **ŞANS** |
| M5-22 | Düşecekse önce ATH'nin üstüne küçük SFP | büyük tepe (%20) önceki tepenin SFP'si mi vs bütün %8 tepeler | 58 · %7 (kontrol %3) · z +1.3 | 3 · %0 (%5) | **ŞANS** |
| M5-23 | Relong oyununun sahibi M5 (M4: "bu oyun tamamen M5'e ait"); kâr planı | Scalp TP1 %10, TP1 %20, kalan TP2 / TP3 vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.10 % (kontrol -0.09 %) · z -0.1 · R -0.10 | 868 · -0.07 % (-0.07 %) · R -0.07 | **ŞANS** |
| M5-24 | Cuma günleri (hisse) işlem açmamak; her pazar haftalık / aylık yapı güncellemesi; kendi te | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M5-25 | Kırılım tanımı | 1h pivot kırılımı, giriş: 1h kapanış; 2R hedef / 0,5 ATR stop | 2972 · %35 (kontrol %33) · z +2.3 · R -0.14 | 977 · %32 (%33) · R -0.24 | **ŞANS** |
| M5-26 | Hafta sonu hareketi genelde hafta başında tersine döner | Cmt+Paz yönü Pzt–Çar'da tersine döndü vs diğer günlerde 2 gün → 3 gün | 156 · %59 (kontrol %53) · z +1.4 | 52 · %62 (%51) | **ŞANS** |
| M5-27 | Test edilen fiyata bir kez daha uğranır | günlük POC 30 gün içinde test edildi mi vs günün ortası (tepe + dip) / 2 | 1097 · %95 (kontrol %94) · z +1.0 | 366 · %95 (%93) | **ŞANS** |
| M5-28 | Düşüşün geri çekilmesine golden'da kademeli limit | golden 0,64 geri çekilmede limit (15m + 1h + 4h, iki yön) | 2258 · %57 (kontrol %59) · z -1.9 · R -0.08 | 776 · %58 (%59) · R -0.07 | **ŞANS** |
| M5-29 | Pazar akşamı (New York saati) hareketi haftanın önceliğini gösterir; Pazartesi ABD borsala | Pazar 20–24 UTC yönü = haftanın yönü (yazı-tura %50) | 156 · %40 (kontrol %50) · z -2.6 | 52 · %38 (%50) | **TERS** |
| M5-30 | Dirençten red gelirse geri çekilme ya SFP ile önceki dibi yeniden test eder ya da yükseliş | 1h pivot seviyesinin 2. testinde tutma vs 1. testte | 876 · %-7 (kontrol %-5) · z -1.4 | 309 · %-7 (%-6) | **ŞANS** |
| M5-31 | Toplam piyasa (TOTAL) önceki dibi SFP ile yeniden test edip tepki alırsa devam | veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin | — | — | ölçülmedi |
| M5-32 | Fib + hacim profili en önemli iki veri | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M5-33 | Devam alımı yeşil mumda değil, kırmızı günde / kırmızı mumda yapılır | destek testinde mum kırmızı kapandıysa tutma vs yeşil kapandıysa | 1488 · %-6 (kontrol %-7) · z +0.2 | 534 · %-4 (%-5) | **ŞANS** |
| M5-34 | Korku alımı (fear buy) ve aralık ortası | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M5-35 | Aralık dibinde aşırı net short = short tuzağı | 20 mumluk yeni dip mumunda satıcı payı ≥ %60 → 24 saat vs diğer yeni dipler | 89 · -0.64 % (kontrol +0.14 %) · z -3.8 | 37 · -0.98 % (-0.09 %) | **TERS** |
| M5-36 | SFP fitille sayılır, gövdeyle değil | pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R | 1821 · %32 (kontrol %33) · z -1.3 · R -0.24 | 627 · %29 (%33) · R -0.32 | **ŞANS** |
| M5-37 | Golden'a 3 temastan sonra short + kâr planı (ETH 4h örneği) | golden 0,64 geri çekilmede limit (15m + 1h + 4h, iki yön) | 2258 · %57 (kontrol %59) · z -1.9 · R -0.08 | 776 · %58 (%59) · R -0.07 | **ŞANS** |
| M5-38 | Güçlü kalkıştan sonraki geri çekilme, son kalkışın başladığı dibi süpürür, sonra devam ede | ≥ %15 kalkıştan sonra 30 günde kalkışın dibine dönüş vs aynı uzaklığa herhangi bir günden ulaşma | 58 · %36 (kontrol %25) · z +2.0 | 3 · %0 (%30) | **UMUT** |
| M5-39 | Gerçek dönüşte hacim sonradan gelir | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M5-40 | Kurulum türüne göre risk (M4'e öğrettiği) | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M5-41 | Boşluk (gap) savaşı | veri yok: CME BTC boşlukları / ABD endeks boşlukları için gün içi vadeli verisi | — | — | ölçülmedi |
| M5-42 | VAH ile POC birbirine yakınsa hedef VAL'dir | POC VA'nın üst üçte birinde → ertesi gün VAL'e iniş vs POC alt üçte birde | 291 · %65 (kontrol %63) · z +0.6 | 107 · %60 (%62) | **ŞANS** |
| M5-43 | İlk teyit = günlük desteğin üstünde 4h kapanış | 1h pivot kırılımı, giriş: 4h kapanış; 2R hedef / 0,5 ATR stop | 614 · %34 (kontrol %33) · z +0.2 · R -0.15 | 217 · %30 (%33) · R -0.28 | **ŞANS** |
| M5-44 | Çöküş sonrası giriş gövdeden (M4: "bunu bana M5 öğretti") | çizim yargısı (mekanikleştirilemedi): boğa trend çizgisi + eski ATH, FRVP + 200W EMA, iki çapa, gövde fibi | — | — | ölçülmedi |
| M5-45 | Range'e geri dönüş sırası | önceki günün VA'sı dışında açılış, iki 1h kapanış içeride → öbür kenar, kenarın %0,2 dışına inmeden (24 saat) | 288 · %36 (kontrol %44) · z -3.9 · R -0.43 | 90 · %36 (%49) · R -0.50 | **TERS** |
| M5-46 | Asya seansı baskısı | Asya seansının (00–08 UTC) günlük getirisi vs günün geri kalanı | 1097 · -0.00 % (kontrol +0.08 %) · z -1.1 | 365 · -0.05 % (-0.04 %) | **ŞANS** |
| M5-47 | Önceki ayın POC'u + önceki günün VAL / VWAP'ı kesişimi = alarm bölgesi | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | **ŞANS** |
| M5-48 | Yükseliş sonrası günlük doji = dönüş uyarısı | 5 günde ≥ %5 yükselişten sonra doji → 5 gün getirisi vs bütün o günler | 20 · -1.44 % (kontrol +0.47 %) · z -1.8 | 3 · +1.18 % (+0.12 %) | **UMUT** |
| M5-49 | Makro veri öncesi düşük risk | veri yok: makro takvim / haberler | — | — | ölçülmedi |
| M5-50 | Tepeden çizilen VWAP direnci + kesişim | tepeden başlatılan VWAP'a aşağıdan ilk temas (4h, 1 ATR tepki) vs 50'lik SMA'ya ilk temas | 51 · %75 (kontrol %71) · z +0.4 | 13 · %69 (%79) | **ŞANS** |
| M5-51 | Doğru yönde teyitte ekle, dirençte kâr al, geri çekilmede yeniden ekle | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-52 | Önceki ayın dibi test edilmeden yukarı gidilmez | önceki ayın tepesinin üstünde kapanan ay önce önceki ayın dibini test etti mi vs bütün aylar | 10 · %0 (kontrol %36) · z -2.2 | 3 · %0 (%33) | **AZ ÖRNEK** |
| M5-53 | ABD endeks boşluğu (Cuma kapanış – Pazartesi açılış) birkaç gün içinde kapanır; | veri yok: CME BTC boşlukları / ABD endeks boşlukları için gün içi vadeli verisi | — | — | ölçülmedi |
| M5-54 | New York seansının bıraktığı tekli baskılar (single print) yine NY seansında kapanır | ölçülmedi: 30m TPO tekli baskılar (ayrı çalışma) | — | — | ölçülmedi |
| M5-55 | Reshort testinde beklenmedik büyük long açılışı = short tetiği | reshort'ta (short) giriş saatinde alıcı payı ≥ %60 vs değil; TP1 − beklenen | 60 · %-2 (kontrol %-4) · z +0.3 · R -0.06 | 26 · %14 (%1) · R +0.25 | **ŞANS** |
| M5-56 | İki hesap + koruma | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-57 | Psikolojik yuvarlak seviye (100.000 $) | 10.000 $ katının altında günlük kapanış → 10 gün getirisi vs yalnız fitil | 70 · +0.54 % (kontrol -0.77 %) · z +1.2 | 25 · -1.19 % (-1.36 %) | **ŞANS** |
| M5-58 | Fiyat başına açık pozisyon haritası S/R | OI'nin ≥ %2 arttığı saatin fiyatına ilk dönüşte %1 tepki vs rastgele saatler | 167 · %58 (kontrol %60) · z -0.3 | 40 · %60 (%58) | **ŞANS** |
| M5-59 | Kısa vadeli alıcıların ortalama maliyeti (zincir verisi) | veri yok: zincir verisi (madenci maliyeti, kısa vadeli alıcı maliyeti, borsa girişleri) | — | — | ölçülmedi |
| M5-60 | Altcoinlere BTC paritesinden bakmak | veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin | — | — | ölçülmedi |
| M5-61 | Kalabalık coşkusu = tepe işareti | hesapların long payı en üst %10'da → 24 saat getirisi | 2611 · -0.47 % (kontrol +0.07 %) · z -1.9 | 1153 · -0.49 % (-0.09 %) | **UMUT** |
| M5-62 | R sistemi | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-63 | Bölge = alarm, limit emir değil | R / işlem: limit girişi (relong) vs kapanışla giriş (onay) | 2625 · -0.09 % (kontrol -0.09 %) · z -0.3 | 868 · -0.07 % (-0.06 %) | **ŞANS** |
| M5-64 | Düşerken short açılmaz, yükselişte açılır | short girişi: son 4 saat > +%1 (yükselişte) vs < −%1 (düşüşte); 24 saat getirisi | 2653 · +0.08 % (kontrol +0.26 %) · z -0.5 | 750 · +0.04 % (-0.01 %) | **ŞANS** |
| M5-65 | Yerel dipte açılan büyük short = yukarı sıkıştırma | 20 mumluk yeni dip mumunda satıcı payı ≥ %60 → 24 saat vs diğer yeni dipler | 89 · -0.64 % (kontrol +0.14 %) · z -3.8 | 37 · -0.98 % (-0.09 %) | **TERS** |
| M5-66 | Dipten başlatılan (anchored) VWAP desteği | dipten başlatılan VWAP'a yukarıdan ilk temas (4h, 1 ATR tepki) vs 50'lik SMA'ya ilk temas | 88 · %75 (kontrol %69) · z +1.0 | 19 · %74 (%61) | **ŞANS** |
| M5-67 | Gün içi işlem önceki günden, haftalık işlem önceki haftadan başlar | önceki gün tepe / dip: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 1180 · %57 (kontrol %57) · z -0.2 | 387 · %56 (%60) | **ŞANS** |
| M5-68 | Haber ve yıl sonu haftası riski | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-69 | Pazar açılışındaki hızlı hareketin en az yarısı geri alınır | Pazar 22:00 UTC sonrası ≥ %1,5 hareketin yarısı 24 saatte geri vs diğer günler | 23 · %65 (kontrol %76) · z -0.9 | 7 · %57 (%89) | **ŞANS** |
| M5-70 | Şok haberde panik, asıl hareket rahatlamada | hafta sonu ≥ %3 düşüş günü → 3 gün getirisi vs hafta içi düşüş günleri | 11 · +0.65 % (kontrol +0.18 %) · z +0.4 | 3 · +1.07 % (-1.34 %) | **AZ ÖRNEK** |
| M5-71 | En düşük karar dilimi 4h | 1h pivot kırılımı, giriş: 4h kapanış; 2R hedef / 0,5 ATR stop | 614 · %34 (kontrol %33) · z +0.2 · R -0.15 | 217 · %30 (%33) · R -0.28 | **ŞANS** |
| M5-72 | Düşüşten sonra VWAP yeniden testi | hafta VWAP'ının %2 altına inip geri gelince red (%1 düşüş, %1 yukarıdan önce) vs aynısı haftanın açılışında | 102 · %53 (kontrol %52) · z +0.1 | 30 · %60 (%43) | **ŞANS** |
| M5-73 | Kademeli spot alım + ters duygu disiplini | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-74 | Büyük düşüş aralığının VWAP'ı + POC'u = denge çizgisi | tepeden başlatılan VWAP'a aşağıdan ilk temas (4h, 1 ATR tepki) vs 50'lik SMA'ya ilk temas | 51 · %75 (kontrol %71) · z +0.4 | 13 · %69 (%79) | **ŞANS** |
| M5-75 | Kasa kârını koruma eşiği | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-76 | Test edilen seviye önemini yitirir, büyük dilim seviyesi kalır | POC'a ikinci temasta tepki vs ilk temasta | 570 · %57 (kontrol %61) · z -1.7 | 188 · %55 (%65) | **UMUT** |
| M5-77 | Seans akışı ayrı izlenir | Asya ile ABD seansının aynı gün getirileri arasındaki ilişki (çekişme = eksi) | 1097 · %-1 (kontrol %0) · z -0.2 | — | **ŞANS** |
| M5-78 | Çoklu destek kesişimi = alım iştahı bölgesi | önceki ay tepe / dip / kapanış: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 67 · %58 (kontrol %55) · z +0.4 | 22 · %68 (%55) | **ŞANS** |
| M5-79 | Veride ve kilit bölgede ilk tepkiye değil ikinciye bak | veri yok: makro takvim / haberler | — | — | ölçülmedi |
| M5-80 | Borsalara art arda büyük BTC girişi = tedbir | veri yok: zincir verisi (madenci maliyeti, kısa vadeli alıcı maliyeti, borsa girişleri) | — | — | ölçülmedi |
| M5-81 | Hacimsiz birikimden sonra bir yeniden test daha | kırılımdan önce hacim düşük (son 20 mum / önceki 100 < 0,8) iken yeniden test olma oranı vs yüksek | 1277 · %47 (kontrol %43) · z +1.8 | 413 · %50 (%44) | **UMUT** |
| M5-82 | Günlük VWAP stratejisi | 2 saat+ günlük VWAP altında, sonra iki 15m kapanış üstünde → +%1 önce vs sıradan 15m kapanış | 1038 · %51 (kontrol %50) · z +0.6 | 348 · %50 (%48) | **ŞANS** |
| M5-83 | Fed konuşması sırasında işlem yok | veri yok: makro takvim / haberler | — | — | ölçülmedi |
| M5-84 | Tasfiye çöküşünden sonra V dönüş yoksa bir düşüş daha | ≤ −%5 gün, 3 günde V yoksa 14 günde yeni dip vs herhangi bir gün | 21 · %86 (kontrol %80) · z +0.6 | 5 · %100 (%84) | **ŞANS** |
| M5-85 | Büyük bölgede pozisyon ve çıkış planı | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-86 | Kilit seviyenin SFP'sinden sonra onay kapanışı, yoksa devam | SFP + sonraki mum SFP mumunun öbür ucunun ötesinde kapanış (onaylı), girişi orada | 337 · %37 (kontrol %33) · z +1.5 · R +0.02 | 115 · %37 (%33) · R +0.02 | **ŞANS** |
| ″ |  | onaylı SFP girişi vs bütün SFP girişleri | 337 · %37 (kontrol %32) · z +1.9 | 115 · %37 (%29) | **UMUT** |
| ″ |  | 1d: 20 mumluk dibin SFP'si, ertesi mum SFP tepesinin üstünde kapanırsa 10 mum sonra yukarıda vs onaysız | 9 · %89 (kontrol %34) · z +3.0 | 1 · %100 (%20) | **AZ ÖRNEK** |
| ″ |  | 4h: 30 mumluk dibin SFP'si, ertesi mum SFP tepesinin üstünde kapanırsa 10 mum sonra yukarıda vs onaysız | 59 · %51 (kontrol %48) · z +0.4 | 13 · %54 (%41) | **ŞANS** |
| M5-87 | Kârdaki pozisyona güç görünce ekle; spot satış planı önceden | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-88 | Arka arkaya 4–5 kırmızı aylık mum nadir, ardından rahatlama yükselişi | az örnek (yıllık / aylık mumlar) | — | — | ölçülmedi |
| M5-89 | Boşluk kapanınca haftalık direnç desteğe dönüyorsa devam | veri yok: CME BTC boşlukları / ABD endeks boşlukları için gün içi vadeli verisi | — | — | ölçülmedi |
| M5-90 | Her işlemden önce dört soru | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |
| M5-91 | Kırılım kolay, kabul zor | 1h pivot kırılımı, giriş: yeniden test; 2R hedef / 0,5 ATR stop | 1379 · %33 (kontrol %33) · z -0.4 · R -0.23 | 471 · %30 (%33) · R -0.34 | **ŞANS** |
| M5-92 | Pazar hareketine ters düzeltme hafta başında | Cmt+Paz yönü Pzt–Çar'da tersine döndü vs diğer günlerde 2 gün → 3 gün | 156 · %59 (kontrol %53) · z +1.4 | 52 · %62 (%51) | **ŞANS** |
| M5-93 | Rekor kaldıraç + küçük likidite = yükseliş değil yastık | bağlam / yorum (mekanik iddiası yok) | — | — | ölçülmedi |
| M5-94 | Güçlü hacim bölgesi sert kırılır, short ancak stoplu | kırılım mumu gövdesi ≥ 1 ATR vs küçük | 1694 · %36 (kontrol %35) · z +0.5 | 539 · %33 (%32) | **ŞANS** |
| M5-95 | Yıl sonunda 6 aylık ve 12 aylık grafiğe bak | az örnek (yıllık / aylık mumlar) | — | — | ölçülmedi |
| M5-96 | Günlük nPOC gün içi işlem verir; üstteki nPOC direnci teyit eder | test edilmemiş günlük / haftalık POC'a ilk temasta %1 tepki vs dönemin açılış fiyatı | 1074 · %61 (kontrol %59) · z +0.9 | 352 · %65 (%59) | **ŞANS** |
| M5-97 | Test edilmiş aylık seviye silinmez, boştaki asıl hedef kalır | önceki ay tepe / dibinin 2. testinde %5 tepki vs 1. testte (spot 1d) | 53 · %47 (kontrol %47) · z +0.0 | 6 · %50 (%40) | **ŞANS** |
| M5-98 | Üçüncü testte spot + swing, dirençte kâr, geri çekilmede ekleme | 3. testte tutma vs 1. testte | 344 · %-8 (kontrol %-5) · z -1.4 | 119 · %0 (%-6) | **ŞANS** |
| M5-99 | Uzun pozisyon yönetimi: yanlışsa kapat, doğruysa kademeli kâr + hedge | işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi) | — | — | ölçülmedi |

## Testler (ham)

| test | ne | son 3 yıl | son 1 yıl | karar | not |
|---|---|---|---|---|---|
| A1_relong | relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.07 | TERS |  |
| A1_relong+sfp | yarım 0,212 + yarım SFP −0,112 (15m + 1h + 4h, iki yön) | 2625 · %45 (kontrol %47) · z -2.6 · R -0.09 | 868 · %46 (%47) · R -0.08 | TERS |  |
| A1_confirm | relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş (15m + 1h + 4h, iki yön) | 2388 · %49 (kontrol %52) · z -2.6 · R -0.09 | 782 · %51 (%52) · R -0.06 | TERS |  |
| A1_golden | golden 0,64 geri çekilmede limit (15m + 1h + 4h, iki yön) | 2258 · %57 (kontrol %59) · z -1.9 · R -0.08 | 776 · %58 (%59) · R -0.07 | ŞANS |  |
| A1_relong_vs_golden | R / işlem: relong girişi vs golden girişi (M4 R sistemi) | 2625 · -0.09 % (kontrol -0.08 %) · z -0.7 | 868 · -0.07 % (-0.07 %) | ŞANS | kontrol n 2258 |
| A1_limit_vs_confirm | R / işlem: limit girişi (relong) vs kapanışla giriş (onay) | 2625 · -0.09 % (kontrol -0.09 %) · z -0.3 | 868 · -0.07 % (-0.06 %) | ŞANS | kontrol n 2388 |
| A1_aligned | relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen | 1286 · %-2 (kontrol %-3) · z +0.9 · R -0.07 | 410 · %1 (%-3) · R -0.03 | ŞANS | b n 1339; değerler TP1 − rastgele beklenti (puan) |
| A1_trend_age | long relong (1h, 4h) yaşlı düşüşte (≥ 34 gün) vs genç düşüşte; TP1 − beklenen | 35 · %1 (kontrol %1) · z +0.0 · R -0.11 | 22 · %7 (%-8) · R +0.02 | ŞANS | b n 114; değerler TP1 − rastgele beklenti (puan) |
| A1_range | 15m relong, 4h verimlilik ≥ 0,25 (trend) vs < 0,25 (yatay); TP1 − beklenen | 615 · %-3 (kontrol %-2) · z -0.3 · R -0.11 | 184 · %-5 (%-2) · R -0.12 | ŞANS | b n 1356; değerler TP1 − rastgele beklenti (puan) |
| A1_conf | relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok | 250 · %-0 (kontrol %-3) · z +0.7 · R -0.07 | 88 · %-2 (%-1) · R -0.11 | ŞANS | b n 2375; değerler TP1 − rastgele beklenti (puan) |
| A1_buy_at_reshort | reshort'ta (short) giriş saatinde alıcı payı ≥ %60 vs değil; TP1 − beklenen | 60 · %-2 (kontrol %-4) · z +0.3 · R -0.06 | 26 · %14 (%1) · R +0.25 | ŞANS | b n 1303; değerler TP1 − rastgele beklenti (puan) |
| A1_min15 | relong, yalnız M4 planının net R'si ≥ 1.5 olanlar (M4 planı en çok ~1,8R: 2R'yi hiçbir kurulum karşılamıyor) | 1668 · %44 (kontrol %47) · z -2.9 · R -0.06 | 516 · %46 (%47) · R -0.03 | TERS |  |
| A1_min2 | relong, yalnız M4 planının net R'si ≥ 2.0 olanlar (M4 planı en çok ~1,8R: 2R'yi hiçbir kurulum karşılamıyor) | 0 · %nan (kontrol %nan) · z +nan · R +nan | — | AZ ÖRNEK |  |
| A1_systems | aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem) | 2625 · -0.09 % (kontrol -0.10 %) · z +0.2 | 868 · -0.07 % (-0.09 %) | ŞANS | kontrol n 2625 |
| P_M4-18 | her TP'de kalanın yarısı (TP1 %50, TP2 %25, TP3 %12,5, MS %12,5) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.10 % (kontrol -0.09 %) · z -0.3 · R -0.10 | 868 · -0.08 % (-0.07 %) · R -0.08 | ŞANS | kontrol n 2625 |
| P_M4-R13 | TP1 %10, TP2 %20, TP3 %30, kalan %40 4,618'e kadar, her TP'de stop bir öncekine vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.08 % (kontrol -0.09 %) · z +0.3 · R -0.08 | 868 · -0.08 % (-0.07 %) · R -0.08 | ŞANS | kontrol n 2625 |
| P_M4-R17 | %75 hedeflerde, %25 hiç kapanmaz (stop izleyerek, ömür sonuna kadar) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.08 % (kontrol -0.09 %) · z +0.3 · R -0.08 | 868 · -0.08 % (-0.07 %) · R -0.08 | ŞANS | kontrol n 2625 |
| P_M4-78 | Scalp TP1 atlanır (TP1 %20, TP2 %30, TP3 %25, MS %25) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.09 % (kontrol -0.09 %) · z +0.1 · R -0.09 | 868 · -0.06 % (-0.07 %) · R -0.06 | ŞANS | kontrol n 2625 |
| P_M5-23 | Scalp TP1 %10, TP1 %20, kalan TP2 / TP3 vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.10 % (kontrol -0.09 %) · z -0.1 · R -0.10 | 868 · -0.07 % (-0.07 %) · R -0.07 | ŞANS | kontrol n 2625 |
| P_M4-44 | stop girişin %1,5 ötesi (fib stopu yerine) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.05 % (kontrol -0.09 %) · z +1.4 · R -0.05 | 868 · -0.05 % (-0.07 %) · R -0.05 | ŞANS | kontrol n 2625 |
| P_M4-R19 | bölgeye 3 kademe doğrusal giriş (0,212 / 0,164 / 0,116, 1:2:3) vs M4'ün planı; aynı relong işlemleri, R / işlem | 2625 · -0.11 % (kontrol -0.09 %) · z -0.7 · R -0.11 | 868 · -0.10 % (-0.07 %) · R -0.10 | ŞANS | kontrol n 2625 |
| A2 | M4'ün TP seviyelerine (0,722…1,952) ilk dönüşte 1 ATR tepki vs aynı bacakta rastgele oranlar | 39828 · %62 (kontrol %62) · z -0.5 | 13843 · %62 (%62) | ŞANS | kontrol n 39700 |
| A2_up | yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1 | 23651 · %62 (kontrol %62) · z +0.4 | 8263 · %62 (%62) | ŞANS | kontrol n 30371 |
| A3 | 0,5'in ötesinde kapanıştan sonra golden'ın uzak kenarına yeni uçtan önce ulaşma | 5099 · %91 (kontrol %91) · z -1.2 | 1751 · %91 (%92) | ŞANS |  |
| A3_golden | golden'a (0,618–0,786) değip 0,5'in ötesine dönen geri çekilme → yeni uç, dönülen dibe inmeden | 1701 · %35 (kontrol %38) · z -2.3 | 570 · %37 (%38) | TERS |  |
| A3_relong | relong'a (0,788–1) değip 0,5'in ötesine dönen geri çekilme → yeni uç, dönülen dibe inmeden | 918 · %54 (kontrol %53) · z +0.6 | 343 · %55 (%54) | ŞANS |  |
| nPOC_1 | test edilmemiş günlük / haftalık POC'a ilk temasta %1 tepki vs dönemin açılış fiyatı | 1074 · %61 (kontrol %59) · z +0.9 | 352 · %65 (%59) | ŞANS | kontrol n 1016 |
| nPOC_2 | POC'a ikinci temasta tepki vs ilk temasta | 570 · %57 (kontrol %61) · z -1.7 | 188 · %55 (%65) | UMUT | kontrol n 1074 |
| nPOC_age | günlük nPOC ≥ 3 gün beklemiş vs < 1 gün; ilk temasta tepki | 130 · %62 (kontrol %61) · z +0.2 | 43 · %74 (%63) | ŞANS | kontrol n 694 |
| front_run | haftalık POC'a %0,3 yaklaşıp değmeden %1 dönüş (front run) vs haftanın açılışı | 141 · %28 (kontrol %23) · z +0.9 | 45 · %31 (%25) | ŞANS | kontrol n 124 |
| nPOC_taken | günlük POC 30 gün içinde test edildi mi vs günün ortası (tepe + dip) / 2 | 1097 · %95 (kontrol %94) · z +1.0 | 366 · %95 (%93) | ŞANS | kontrol n 1097 |
| nPOC_overlap | günlük nPOC haftalık POC / önceki gün dibi–tepesiyle çakışık vs değil; ilk temasta tepki | 311 · %60 (kontrol %62) · z -0.5 | 106 · %68 (%64) | ŞANS | kontrol n 626 |
| prev_poc_dir | gün dünün POC'u üstünde açıldı → gün artıda kapandı vs altında açılan | 593 · %49 (kontrol %54) · z -1.6 | 186 · %47 (%50) | ŞANS | kontrol n 503 |
| wick | 1h ≥ %0,5 fitilin ucu 7 günde yeniden test vs gövdenin öbür yanında aynı uzaklık | 3191 · %90 (kontrol %89) · z +0.8 | 909 · %88 (%88) | ŞANS | kontrol n 3191 |
| wick_big | ≥ %2 fitiller (çöküş fitili) aynı ölçü | 61 · %72 (kontrol %77) · z -0.6 | 7 · %86 (%57) | ŞANS | kontrol n 61 |
| test2 | 1h pivot seviyesinin 2. testinde tutma vs 1. testte | 876 · %-7 (kontrol %-5) · z -1.4 | 309 · %-7 (%-6) | ŞANS | b n 2105; değerler sonuç − rastgele beklenti (puan) |
| test3 | 3. testte tutma vs 1. testte | 344 · %-8 (kontrol %-5) · z -1.4 | 119 · %0 (%-6) | ŞANS | b n 2105; değerler sonuç − rastgele beklenti (puan) |
| test3p | 3+ testte tutma vs 1. testte | 559 · %-7 (kontrol %-5) · z -1.4 | 207 · %-5 (%-6) | ŞANS | b n 2105; değerler sonuç − rastgele beklenti (puan) |
| test_red | destek testinde mum kırmızı kapandıysa tutma vs yeşil kapandıysa | 1488 · %-6 (kontrol %-7) · z +0.2 | 534 · %-4 (%-5) | ŞANS | b n 368; değerler sonuç − rastgele beklenti (puan) |
| brk_1h | 1h pivot kırılımı, giriş: 1h kapanış; 2R hedef / 0,5 ATR stop | 2972 · %35 (kontrol %33) · z +2.3 · R -0.14 | 977 · %32 (%33) · R -0.24 | ŞANS |  |
| brk_vol | 1h pivot kırılımı, giriş: 1h hacimli; 2R hedef / 0,5 ATR stop | 1848 · %36 (kontrol %33) · z +2.9 · R -0.08 | 605 · %33 (%33) · R -0.21 | ŞANS |  |
| brk_4h | 1h pivot kırılımı, giriş: 4h kapanış; 2R hedef / 0,5 ATR stop | 614 · %34 (kontrol %33) · z +0.2 · R -0.15 | 217 · %30 (%33) · R -0.28 | ŞANS |  |
| brk_12h | 1h pivot kırılımı, giriş: 12h kapanış; 2R hedef / 0,5 ATR stop | 479 · %34 (kontrol %33) · z +0.3 · R -0.12 | 172 · %33 (%33) · R -0.17 | ŞANS |  |
| brk_retest | 1h pivot kırılımı, giriş: yeniden test; 2R hedef / 0,5 ATR stop | 1379 · %33 (kontrol %33) · z -0.4 · R -0.23 | 471 · %30 (%33) · R -0.34 | ŞANS |  |
| brk_4h_vs | 4h kapanış onaylı giriş vs ilk 1h kapanış | 614 · %34 (kontrol %35) · z -0.8 | 217 · %30 (%32) | ŞANS | kontrol n 2972 |
| brk_vol_vs | hacimli kırılım (≥ 2× ortalama) vs hacimsiz kırılım, aynı giriş | 1848 · %36 (kontrol %33) · z +1.7 | 605 · %33 (%32) | UMUT | kontrol n 1124 |
| brk_body | kırılım mumu gövdesi ≥ 1 ATR vs küçük | 1694 · %36 (kontrol %35) · z +0.5 | 539 · %33 (%32) | ŞANS | kontrol n 1278 |
| brk_sell | aşağı kırılım satıcı ağırlıklı (alıcı ≤ %40) iken yeniden test short'u vs değilken | 52 · %37 (kontrol %33) · z +0.6 | 23 · %35 (%31) | ŞANS | kontrol n 597 |
| brk_quiet | kırılımdan önce hacim düşük (son 20 mum / önceki 100 < 0,8) iken yeniden test olma oranı vs yüksek | 1277 · %47 (kontrol %43) · z +1.8 | 413 · %50 (%44) | UMUT | kontrol n 766 |
| brk_1d3 | BTC spot 1d: kırılımdan sonra 3 günlük kapanışla giriş vs ilk kapanış; 2R hedef | 109 · %41 (kontrol %42) · z -0.1 | 10 · %0 (%27) | ŞANS | kontrol n 153 |
| sfp_all | pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R | 1821 · %32 (kontrol %33) · z -1.3 · R -0.24 | 627 · %29 (%33) · R -0.32 | ŞANS |  |
| sfp_htf_long | 4h / 1d dip SFP'si long | 221 · %28 (kontrol %33) · z -1.8 · R -0.27 | 83 · %24 (%33) · R -0.39 | ŞANS |  |
| sfp_fresh | daha önce test edilmemiş uçta SFP vs test edilmiş seviyede | 1050 · %31 (kontrol %33) · z -0.6 | 369 · %30 (%29) | ŞANS | kontrol n 771 |
| sfp_conf | SFP + sonraki mum SFP mumunun öbür ucunun ötesinde kapanış (onaylı), girişi orada | 337 · %37 (kontrol %33) · z +1.5 · R +0.02 | 115 · %37 (%33) · R +0.02 | ŞANS |  |
| sfp_conf_vs | onaylı SFP girişi vs bütün SFP girişleri | 337 · %37 (kontrol %32) · z +1.9 | 115 · %37 (%29) | UMUT | kontrol n 1821 |
| va80 | önceki günün VA'sı dışında açılış, iki 1h kapanış içeride → öbür kenar, kenarın %0,2 dışına inmeden (24 saat) | 288 · %36 (kontrol %44) · z -3.9 · R -0.43 | 90 · %36 (%49) · R -0.50 | TERS |  |
| va_pp | VA içinde açılış, bir kenara ilk temas → öbür kenar, kenarın %0,2 dışına çıkmadan | 609 · %17 (kontrol %14) · z +2.5 · R -0.31 | 213 · %15 (%14) · R -0.50 | İSABET VAR, R EKSİ |  |
| va_shape | POC VA'nın üst üçte birinde → ertesi gün VAL'e iniş vs POC alt üçte birde | 291 · %65 (kontrol %63) · z +0.6 | 107 · %60 (%62) | ŞANS | kontrol n 350 |
| va_reject | VAL kapanışla kırıldı, alttan geri test → %1 düşüş, %0,5 üstüne çıkmadan | 362 · %28 (kontrol %33) · z -2.2 · R -0.38 | 127 · %25 (%33) · R -0.46 | TERS |  |
| lvl_pd | önceki gün tepe / dip: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 1180 · %57 (kontrol %57) · z -0.2 | 387 · %56 (%60) | ŞANS | kontrol n 1100 |
| lvl_pw | önceki hafta tepe / dip / açılış: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 249 · %55 (kontrol %61) · z -1.2 | 79 · %56 (%71) | ŞANS | kontrol n 245 |
| lvl_pm | önceki ay tepe / dip / kapanış: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye | 67 · %58 (kontrol %55) · z +0.4 | 22 · %68 (%55) | ŞANS | kontrol n 66 |
| double_top | 1h ikili tepe / dip, boyun kırılımında giriş, ölçülü hedef | 226 · %63 (kontrol %65) · z -0.7 · R -0.09 | 86 · %55 (%66) · R -0.25 | ŞANS |  |
| asia | Asya seansının (00–08 UTC) günlük getirisi vs günün geri kalanı | 1097 · -0.00 % (kontrol +0.08 %) · z -1.1 | 365 · -0.05 % (-0.04 %) | ŞANS | kontrol n 1097 |
| sessions_opp | Asya ile ABD seansının aynı gün getirileri arasındaki ilişki (çekişme = eksi) | 1097 · %-1 (kontrol %0) · z -0.2 | — | ŞANS | değer = korelasyon × 100 |
| weekend | Cmt+Paz yönü Pzt–Çar'da tersine döndü vs diğer günlerde 2 gün → 3 gün | 156 · %59 (kontrol %53) · z +1.4 | 52 · %62 (%51) | ŞANS | kontrol n 936 |
| sunday_week | Pazar 20–24 UTC yönü = haftanın yönü (yazı-tura %50) | 156 · %40 (kontrol %50) · z -2.6 | 52 · %38 (%50) | TERS |  |
| sunday_open | Pazar 22:00 UTC sonrası ≥ %1,5 hareketin yarısı 24 saatte geri vs diğer günler | 23 · %65 (kontrol %76) · z -0.9 | 7 · %57 (%89) | ŞANS | kontrol n 38 |
| month_low | önceki ayın tepesinin üstünde kapanan ay önce önceki ayın dibini test etti mi vs bütün aylar | 10 · %0 (kontrol %36) · z -2.2 | 3 · %0 (%33) | AZ ÖRNEK | kontrol n 36 |
| round | 10.000 $ katının altında günlük kapanış → 10 gün getirisi vs yalnız fitil | 70 · +0.54 % (kontrol -0.77 %) · z +1.2 | 25 · -1.19 % (-1.36 %) | ŞANS | kontrol n 70 |
| doji | 5 günde ≥ %5 yükselişten sonra doji → 5 gün getirisi vs bütün o günler | 20 · -1.44 % (kontrol +0.47 %) · z -1.8 | 3 · +1.18 % (+0.12 %) | UMUT | kontrol n 181 |
| no_v | ≤ −%5 gün, 3 günde V yoksa 14 günde yeni dip vs herhangi bir gün | 21 · %86 (kontrol %80) · z +0.6 | 5 · %100 (%84) | ŞANS | kontrol n 1082 |
| sfp_close_1d | 1d: 20 mumluk dibin SFP'si, ertesi mum SFP tepesinin üstünde kapanırsa 10 mum sonra yukarıda vs onaysız | 9 · %89 (kontrol %34) · z +3.0 | 1 · %100 (%20) | AZ ÖRNEK | kontrol n 47 |
| sfp_close_4h | 4h: 30 mumluk dibin SFP'si, ertesi mum SFP tepesinin üstünde kapanırsa 10 mum sonra yukarıda vs onaysız | 59 · %51 (kontrol %48) · z +0.4 | 13 · %54 (%41) | ŞANS | kontrol n 189 |
| rsi_weekly | haftalık RSI ≥ 75 → sonraki 8 haftanın en derin düşüşü vs bütün haftalar | 55 · -13.29 % (kontrol -16.37 %) · z +1.7 | — | ŞANS | kontrol n 474 |
| rsi_70 | 1h RSI ≥ 70 → 24 saat getirisi vs bütün saatler | 1471 · +0.23 % (kontrol +0.07 %) · z +0.5 | 414 · +0.25 % (-0.09 %) | ŞANS | kontrol n 26303 |
| rsi_30 | 1h RSI ≤ 30 → 24 saat getirisi vs bütün saatler | 1260 · -0.04 % (kontrol +0.07 %) · z -0.3 | 509 · -0.18 % (-0.09 %) | ŞANS | kontrol n 26303 |
| rsi_50_70 | 1h RSI 50–70 → 24 saat getirisi vs bütün saatler | 12165 · +0.06 % (kontrol +0.07 %) · z -0.1 | 3827 · -0.10 % (-0.09 %) | ŞANS | kontrol n 26303 |
| season | Ekim–Aralık aylarının getirisi vs diğer aylar (spot 2017–) | 28 · +9.25 % (kontrol +2.94 %) · z +1.3 | 2 · -5.11 % (+0.37 %) | ŞANS | kontrol n 83 |
| drawdown | ATH'den ≥ %25 aşağıdayken → 90 gün getirisi vs bütün günler | 2277 · +14.89 % (kontrol +17.05 %) · z -1.6 | 271 · -0.32 % (-0.70 %) | ŞANS | kontrol n 3297 |
| pullback_golden | spot 1d %20 bacak: 0,5–0,786 geri çekilmeden sonra yeni tepe vs < 0,5 geri çekilmeden sonra | 9 · %67 (kontrol %50) · z +0.7 | — | AZ ÖRNEK | kontrol n 8 |
| dip_sfp | büyük dip (%25) önceki dibin SFP'si mi vs bütün %8 dipler | 40 · %12 (kontrol %6) · z +1.5 | 2 · %50 (%5) | UMUT | kontrol n 417 |
| dip_cycle | büyük dipten sonra ikinci tepe ilk tepkiyi geçti vs bütün %8 dipler | 35 · %71 (kontrol %59) · z +1.4 | 2 · %50 (%57) | ŞANS | kontrol n 322 |
| btc_es | BTC büyük dibinin ±7 gün içinde S&P dibi vs rastgele gün | 63 · %33 (kontrol %31) · z +0.3 | 2 · %50 (%31) | ŞANS |  |
| rally_start | ≥ %15 kalkıştan sonra 30 günde kalkışın dibine dönüş vs aynı uzaklığa herhangi bir günden ulaşma | 58 · %36 (kontrol %25) · z +2.0 | 3 · %0 (%30) | UMUT |  |
| breakdown_back | kırılan 1d desteğinin %15+ altından 120 günde seviyeye dönüş vs aynı uzaklığa herhangi bir günden ulaşma | 41 · %63 (kontrol %56) · z +1.0 | 4 · %50 (%55) | ŞANS |  |
| m_low3 | önceki ay dibi = son 3 ayın dibi (±%1) iken ilk temasta %5 tepki vs diğer aylık dipler | 1 · %100 (kontrol %77) · z +nan | — | AZ ÖRNEK | kontrol n 60 |
| top_sfp | büyük tepe (%20) önceki tepenin SFP'si mi vs bütün %8 tepeler | 58 · %7 (kontrol %3) · z +1.3 | 3 · %0 (%5) | ŞANS | kontrol n 417 |
| m_tests | önceki ay tepe / dibinin 2. testinde %5 tepki vs 1. testte (spot 1d) | 53 · %47 (kontrol %47) · z +0.0 | 6 · %50 (%40) | ŞANS | kontrol n 149 |
| vwap_low | dipten başlatılan VWAP'a yukarıdan ilk temas (4h, 1 ATR tepki) vs 50'lik SMA'ya ilk temas | 88 · %75 (kontrol %69) · z +1.0 | 19 · %74 (%61) | ŞANS | kontrol n 89 |
| vwap_high | tepeden başlatılan VWAP'a aşağıdan ilk temas (4h, 1 ATR tepki) vs 50'lik SMA'ya ilk temas | 51 · %75 (kontrol %71) · z +0.4 | 13 · %69 (%79) | ŞANS | kontrol n 52 |
| vwap_day | 2 saat+ günlük VWAP altında, sonra iki 15m kapanış üstünde → +%1 önce vs sıradan 15m kapanış | 1038 · %51 (kontrol %50) · z +0.6 | 348 · %50 (%48) | ŞANS | kontrol n 5975 |
| vwap_week | hafta VWAP'ının %2 altına inip geri gelince red (%1 düşüş, %1 yukarıdan önce) vs aynısı haftanın açılışında | 102 · %53 (kontrol %52) · z +0.1 | 30 · %60 (%43) | ŞANS | kontrol n 61 |
| whale | büyük hesaplar ≥ %60 long ve hesapların ≥ %55'i short → 24 saat getirisi vs bütün saatler | 1380 · +0.03 % (kontrol +0.07 %) · z -0.1 | 14 · -1.90 % (-0.09 %) | ŞANS | kontrol n 26294 |
| whale_delta | büyük hesap ile hesap long payı farkı ≥ 20 puan → 24 saatlik |hareket| vs bütün saatler | 1787 · +1.59 % (kontrol +1.72 %) · z -0.7 | 154 · +1.29 % (+1.60 %) | ŞANS | kontrol n 26294 |
| crowd | hesapların long payı en üst %10'da → 24 saat getirisi | 2611 · -0.47 % (kontrol +0.07 %) · z -1.9 | 1153 · -0.49 % (-0.09 %) | UMUT | kontrol n 26294 |
| oi_big | büyük mumda (|1h| en üst %10) OI artışı en üst %10'da → sonraki 4 saatin |hareketi| vs aynı büyüklükte OI artmayan mumlar | 615 · +1.02 % (kontrol +0.97 %) · z +0.5 | 160 · +0.93 % (+0.95 %) | ŞANS | kontrol n 2018 |
| taker60 | 1h alıcı payı ≥ %60 → 4 saat getirisi vs bütün saatler | 628 · +0.04 % (kontrol +0.01 %) · z +0.4 | 272 · +0.07 % (-0.01 %) | ŞANS | kontrol n 26323 |
| funding_hi | funding > %0,01 → 24 saat getirisi | 2062 · +0.39 % (kontrol +0.07 %) · z +0.9 | — | ŞANS | kontrol n 26304 |
| funding_neg | funding < 0 → 24 saat getirisi | 3685 · +0.32 % (kontrol +0.07 %) · z +1.2 | 1922 · +0.15 % (-0.09 %) | ŞANS | kontrol n 26304 |
| whale_combo | M4'ün güçlü boğa birleşimi (büyük hesap long, hesaplar short, OI artıyor, RSI 50–70) | 445 · +0.16 % (kontrol +0.07 %) · z +0.2 | 5 · -1.70 % (-0.09 %) | ŞANS | kontrol n 26294 |
| flush | 20 mumluk dip SFP'si + OI ≥ %0,5 düştü → 24 saat vs OI düşmeyen SFP'ler | 269 · +0.41 % (kontrol +0.05 %) · z +2.0 | 60 · -0.16 % (-0.06 %) | ŞANS | kontrol n 1001 |
| trap | 20 mumluk yeni dip mumunda satıcı payı ≥ %60 → 24 saat vs diğer yeni dipler | 89 · -0.64 % (kontrol +0.14 %) · z -3.8 | 37 · -0.98 % (-0.09 %) | TERS | kontrol n 2254 |
| weekend_drop | hafta sonu ≥ %3 düşüş günü → 3 gün getirisi vs hafta içi düşüş günleri | 11 · +0.65 % (kontrol +0.18 %) · z +0.4 | 3 · +1.07 % (-1.34 %) | AZ ÖRNEK | kontrol n 79 |
| rally_short | short girişi: son 4 saat > +%1 (yükselişte) vs < −%1 (düşüşte); 24 saat getirisi | 2653 · +0.08 % (kontrol +0.26 %) · z -0.5 | 750 · +0.04 % (-0.01 %) | ŞANS | kontrol n 2580 |
| oi_spike | OI'nin ≥ %2 arttığı saatin fiyatına ilk dönüşte %1 tepki vs rastgele saatler | 167 · %58 (kontrol %60) · z -0.3 | 40 · %60 (%58) | ŞANS | kontrol n 351 |
