# Fiyatın tepe ve diplerinde piyasanın korkusu: VIX ve Kripto Korku-Açgözlülük endeksi

*Kod: `signals/news/fear_study.py` · S&P 500 + VIX 1991–2026, BTC + Korku-Açgözlülük 2019–2026*

> **Bu bir alım-satım sinyali değildir.** Amaç, fiyatın haftalık tepe ve diplerinde piyasanın ruh halini göstermek ve kullanıcıyı korku ya da FOMO (kaçırma korkusu) ile karar vermeye karşı uyarmaktır. Soru: dipler korkunun en yüksek olduğu haftalarda, tepeler piyasanın en rahat olduğu haftalarda mı oluşuyor?

## Özet

Korku puanı: haftanın korku değeri, önceki 52 haftaya göre sıralandı (100 = son bir yılın en korkulu haftası, 0 = en sakini). "Rastgele" = aynı bölgeler zamanda kaydırılınca beklenen.

| Piyasa, salınım | Bölge (dip / tepe) | Dipte korku zirvesi (puan ≥ 80) | rastgele | p | Tepede en sakin (puan ≤ 20) | rastgele | p | Ort. korku puanı dip / tepe / diğer | Ort. gösterge dip / tepe / diğer |
|---|---|---|---|---|---|---|---|---|---|
| S&P 500 %5 | 152 / 151 | **%58** | %23 | < 0,001 | %32 | %39 | 0,953 | 74 / 41 / 43 | VIX 26,0 / 19,2 / 18,2 |
| S&P 500 %10 | 39 / 40 | **%79** | %22 | < 0,001 | %25 | %40 | 0,982 | 86 / 44 / 45 | VIX 33,9 / 19,2 / 18,9 |
| Bitcoin %20 | 34 / 34 | **%47** | %24 | 0,006 | %38 | %34 | 0,277 | 63 / 40 / 46 | FNG 33,6 / 53,1 / 48,5 |
| Bitcoin %30 | 15 / 16 | **%60** | %24 | 0,004 | %38 | %33 | 0,368 | 67 / 33 / 47 | FNG 27,3 / 56,5 / 47,9 |

**Ne gösteriyor:**

1. **Dipler korkuda oluşuyor (güçlü, anlamlı).** S&P 500'ün büyük düzeltmelerinde (%10) diplerin %79'ü, son bir yılın en korkulu %20'lik haftalarına denk geldi; rastgele beklenen %22 (p < 0,001). Dip haftalarında ortalama VIX 33,9, diğer haftalarda 18,9. BTC'de %30'luk diplerin %60'ı (rastgele %24, p 0,004); dipte Korku-Açgözlülük ortalaması 27,3.
2. **Fiyat ve korku ters yönde.** Tepe haftalarında korku, dip haftalarına göre çok düşük: S&P'de VIX tepede 19,2, dipte 33,9; BTC'de endeks tepede 56,5 (açgözlülüğe yakın), dipte 27,3 (korku). Dip ile tepe arasındaki korku puanı farkı anlamlı (p: S&P < 0,001, BTC 0,002).
3. **Tepeler kendi çevresinden biraz daha sakin, ama uç bir sakinlik yok.** Her tepe kendi önceki 8 haftasıyla karşılaştırılınca S&P'de tepelerin %65'inde VIX daha düşük (p < 0,001), ama fark küçük: medyan -0,6 VIX puanı. BTC'de tepelerin %66'ı öncesinden daha açgözlü (medyan -5,2 puan, p 0,068). Son bir yıla göre "en sakin %20"ye düşen tepe payı ise rastgeleden yüksek değil (S&P %25, rastgele %40). Yani tepede piyasa öncesine göre biraz rahatlıyor ama göstergeyi uç bir sakinliğe götürmüyor; korku göstergesi tepeyi önceden yüksek sesle haber vermiyor.
4. **Sakin dönemde almak tek başına kötü değil.** S&P'de en sakin haftalardan sonra 26 haftalık medyan getiri +5,5%, en korkulu haftalardan sonra +7,2%; BTC'de sırasıyla +33,5% ve +20,7% (yükseliş trendi sürüyor). Fakat en sakin haftaların S&P'de %25'i, BTC'de %29'u bir tepe bölgesinin içindeydi; en korkulu haftalarda bu pay %16 / %20.

**Kullanıcı için ders:**

- **Korkunun zirvesinde panikle satmayın.** Dipler tarihsel olarak tam da herkesin en çok korktuğu haftalarda oluştu.
- **Herkes rahat ve iyimserken bunu güvence sanmayın (FOMO).** Tepeler, korku göstergesinin hiçbir uyarı vermediği sakin haftalarda oluşuyor. Fiyat hızla yükseldiği için "kaçırıyorum" diye plansız alım yapmak, tepe bölgesinde alım yapma riskini taşır; alım kararı korkuya ya da coşkuya değil plana ve risk sınırına dayanmalı.
- **Korku endeksi tek başına zamanlama aracı değildir.** Korku zirvelerinin bir kısmı daha büyük düşüşün ortasındaydı (aşağıdaki "13 hafta içinde ≥%10 düşüş" sütunu), sakinlik de tek başına "sat" demek değildir.

## Her bölge kendi çevresiyle

Soru: bir tepe (dip) haftasında korku, **aynı dönemin** komşu haftalarından düşük (yüksek) mü? Her bölgenin ortalama gösterge değeri, önceki ve/veya sonraki 8 sıradan haftanın ortalamasıyla karşılaştırıldı. "Beklenen yönde" = dipte daha korkulu, tepede daha sakin. p (işaret): bölgelerin beklenen yönde olma payı yazı-tura olsaydı bu kadar yüksek çıkma olasılığı. p (fark): ortalama farkın işaretler rastgele çevrilince bu kadar büyük çıkma olasılığı. **Öncesi** o gün bilinen haftalardır; **sonrası** kısmen mekaniktir (tepeden sonra düşüş korkuyu artırır, dipten sonra yükseliş azaltır).

| Piyasa, salınım | Dönem | Karşılaştırma | Bölge | Sayı | Beklenen yönde | Ortalama fark | Medyan fark | p (işaret) | p (fark) |
|---|---|---|---|---|---|---|---|---|---|
| S&P 500 %5 | hepsi | önce + sonra | Dip | 152 | %87 | 4,1 | 3,4 | < 0,001 | < 0,001 |
| S&P 500 %5 | hepsi | önce + sonra | Tepe | 150 | %66 | -0,8 | -1,0 | < 0,001 | 0,006 |
| S&P 500 %5 | hepsi | yalnız önce | Dip | 124 | %85 | 4,3 | 3,2 | < 0,001 | < 0,001 |
| S&P 500 %5 | hepsi | yalnız önce | Tepe | 130 | %65 | -0,2 | -0,6 | < 0,001 | 0,353 |
| S&P 500 %5 | hepsi | yalnız sonra | Dip | 127 | %91 | 4,0 | 4,1 | < 0,001 | < 0,001 |
| S&P 500 %5 | hepsi | yalnız sonra | Tepe | 129 | %60 | -1,5 | -1,0 | 0,011 | 0,001 |
| S&P 500 %5 | son 3 yıl | önce + sonra | Dip | 9 | %78 | 6,1 | 6,0 | 0,090 | 0,008 |
| S&P 500 %5 | son 3 yıl | önce + sonra | Tepe | 9 | %89 | -2,7 | -3,2 | 0,020 | 0,006 |
| S&P 500 %5 | son 3 yıl | yalnız önce | Dip | 8 | %100 | 6,7 | 5,0 | 0,004 | 0,004 |
| S&P 500 %5 | son 3 yıl | yalnız önce | Tepe | 8 | %75 | -1,2 | -1,6 | 0,145 | 0,028 |
| S&P 500 %10 | hepsi | önce + sonra | Dip | 39 | %95 | 7,7 | 5,4 | < 0,001 | < 0,001 |
| S&P 500 %10 | hepsi | önce + sonra | Tepe | 40 | %78 | -2,5 | -3,3 | < 0,001 | 0,001 |
| S&P 500 %10 | hepsi | yalnız önce | Dip | 38 | %97 | 8,9 | 5,4 | < 0,001 | < 0,001 |
| S&P 500 %10 | hepsi | yalnız önce | Tepe | 40 | %65 | -0,2 | -1,7 | 0,040 | 0,434 |
| S&P 500 %10 | hepsi | yalnız sonra | Dip | 39 | %85 | 6,0 | 6,5 | < 0,001 | < 0,001 |
| S&P 500 %10 | hepsi | yalnız sonra | Tepe | 40 | %92 | -5,0 | -3,9 | < 0,001 | < 0,001 |
| S&P 500 %10 | son 3 yıl | önce + sonra | Dip | 1 | %100 | 19,6 | 19,6 | 0,500 | 0,501 |
| S&P 500 %10 | son 3 yıl | önce + sonra | Tepe | 2 | %100 | -3,6 | -3,6 | 0,250 | 0,250 |
| S&P 500 %10 | son 3 yıl | yalnız önce | Dip | 1 | %100 | 19,7 | 19,7 | 0,500 | 0,501 |
| S&P 500 %10 | son 3 yıl | yalnız önce | Tepe | 2 | %50 | -0,9 | -0,9 | 0,750 | 0,501 |
| Bitcoin %20 | hepsi | önce + sonra | Dip | 34 | %88 | 11,8 | 11,3 | < 0,001 | < 0,001 |
| Bitcoin %20 | hepsi | önce + sonra | Tepe | 33 | %82 | -7,6 | -8,8 | < 0,001 | 0,002 |
| Bitcoin %20 | hepsi | yalnız önce | Dip | 27 | %78 | 11,4 | 10,4 | 0,003 | < 0,001 |
| Bitcoin %20 | hepsi | yalnız önce | Tepe | 29 | %66 | -3,6 | -5,2 | 0,068 | 0,087 |
| Bitcoin %20 | hepsi | yalnız sonra | Dip | 27 | %85 | 10,8 | 8,3 | < 0,001 | < 0,001 |
| Bitcoin %20 | hepsi | yalnız sonra | Tepe | 29 | %79 | -13,8 | -13,7 | 0,001 | < 0,001 |
| Bitcoin %20 | son 3 yıl | önce + sonra | Dip | 9 | %89 | 12,1 | 15,5 | 0,020 | 0,004 |
| Bitcoin %20 | son 3 yıl | önce + sonra | Tepe | 10 | %80 | -9,3 | -11,4 | 0,055 | 0,033 |
| Bitcoin %20 | son 3 yıl | yalnız önce | Dip | 7 | %86 | 13,7 | 12,8 | 0,062 | 0,016 |
| Bitcoin %20 | son 3 yıl | yalnız önce | Tepe | 10 | %60 | -3,1 | -3,2 | 0,377 | 0,264 |
| Bitcoin %30 | hepsi | önce + sonra | Dip | 15 | %87 | 11,4 | 14,8 | 0,004 | < 0,001 |
| Bitcoin %30 | hepsi | önce + sonra | Tepe | 16 | %94 | -15,5 | -15,7 | < 0,001 | < 0,001 |
| Bitcoin %30 | hepsi | yalnız önce | Dip | 15 | %73 | 13,7 | 9,1 | 0,059 | < 0,001 |
| Bitcoin %30 | hepsi | yalnız önce | Tepe | 16 | %69 | -6,9 | -10,8 | 0,105 | 0,016 |
| Bitcoin %30 | hepsi | yalnız sonra | Dip | 15 | %87 | 8,1 | 7,9 | 0,004 | 0,037 |
| Bitcoin %30 | hepsi | yalnız sonra | Tepe | 16 | %94 | -24,9 | -27,9 | < 0,001 | < 0,001 |
| Bitcoin %30 | son 3 yıl | önce + sonra | Dip | 4 | %100 | 13,7 | 15,5 | 0,062 | 0,063 |
| Bitcoin %30 | son 3 yıl | önce + sonra | Tepe | 5 | %100 | -17,5 | -18,3 | 0,031 | 0,031 |
| Bitcoin %30 | son 3 yıl | yalnız önce | Dip | 4 | %75 | 10,0 | 9,3 | 0,312 | 0,125 |
| Bitcoin %30 | son 3 yıl | yalnız önce | Tepe | 5 | %80 | -9,6 | -12,1 | 0,188 | 0,063 |

Fark = bölge − çevre, gösterge biriminde (VIX puanı; BTC için Korku-Açgözlülük puanı, işareti korku yönüne çevrildi: eksi = daha sakin / açgözlü). Son 3 yıl = 27.11.2023'ten sonra biten bölgeler (haber çalışmasıyla aynı dönem); sayı az olduğu için p'ler zayıf.

## Yöntem

- **Tepe ve dip bölgeleri.** Haftalık mumlarda yüzdelik zigzag ile dönüş noktaları bulundu. Bölge tek bir mum değil: dönüş haftasının çevresinde kapanışın uca bir medyan haftalık aralık kadar yakın kaldığı ardışık haftalar (tepede dağıtım, dipte birikim). İki eşikle bakıldı: S&P 500 %5 (her düzeltme) ve %10 (büyük düzeltmeler), BTC %20 ve %30.
- **Korku puanı.** Her haftanın ortalama korku değeri, yalnız **önceki 52 haftayla** karşılaştırıldı: 100 = son bir yılın en korkulu haftası, 0 = en sakin haftası. Böylece o gün bilinen bilgiyle ölçülür ve VIX'in yıllar içindeki seviye farkı (2008 ile 2017) karşılaştırmayı bozmaz.
- **Dip ölçüsü:** bölgedeki en korkulu hafta ≥ 80 mü? **Tepe ölçüsü:** bölgedeki en sakin hafta ≤ 20 mü?
- **Anlamlılık.** Bütün bölge takvimi zamanda haftalarca kaydırılıp (dairesel, bütün kaydırmalar) aynı oranlar yeniden hesaplandı. "Rastgele beklenen" bu kaydırmaların ortalaması; p, kaydırmaların kaçta birinin gerçek takvim kadar uç sonuç verdiği.
- **Sonrası tablosu.** Haftalar korku puanına göre beşe ayrıldı; her grupta fiyatın sonraki 4 / 13 / 26 haftası. Pencereler üst üste bindiği için bu tablo betimleyicidir, p verilmez.

## S&P 500 (VIX (yüksek = korku))

Veri: 1991-01-06 – 2026-12-06, 1875 hafta (ilk 52 hafta korku puanı için kullanıldı).

### %5 salınımlar (152 dip, 151 tepe bölgesi)

| Ölçü | Gerçek | Rastgele beklenen | p |
|---|---|---|---|
| Dipte korku puanı ≥ 80 olan bölge payı | %58 | %23 | < 0,001 |
| Tepede korku puanı ≤ 20 olan bölge payı | %32 | %39 | 0,953 |
| Ortalama korku puanı, dip haftaları (diğer: 43) | 74 | — | < 0,001 |
| Ortalama korku puanı, tepe haftaları | 41 | — | 0,205 |
| Ortalama VIX (dip / tepe / diğer) | 26,0 / 19,2 / 18,2 | — | — |

**Korkuya göre sonrası** (o haftanın kapanışında alım yapılsaydı):

| Korku puanı | Hafta | Tepe bölgesinde | Dip bölgesinde | 4 hf medyan | 13 hf medyan | 26 hf medyan | 26 hf sonra yukarıda | 13 hf içinde medyan en derin düşüş | 13 hf içinde ≥%10 düşüş |
|---|---|---|---|---|---|---|---|---|---|
| 0–20 (en sakin / açgözlü) | 547 | %25 | %1 | +0,9% | +2,6% | +5,5% | %78 | -2,0% | %6 |
| 20–40 | 317 | %25 | %7 | +1,1% | +2,6% | +4,6% | %74 | -2,3% | %11 |
| 40–60 | 299 | %26 | %11 | +1,5% | +3,6% | +5,3% | %72 | -2,2% | %12 |
| 60–80 | 298 | %22 | %15 | +1,7% | +4,6% | +7,4% | %75 | -2,0% | %14 |
| 80–100 (en korkulu) | 388 | %16 | %27 | +1,6% | +4,1% | +7,2% | %72 | -2,6% | %13 |

### %10 salınımlar (39 dip, 40 tepe bölgesi)

| Ölçü | Gerçek | Rastgele beklenen | p |
|---|---|---|---|
| Dipte korku puanı ≥ 80 olan bölge payı | %79 | %22 | < 0,001 |
| Tepede korku puanı ≤ 20 olan bölge payı | %25 | %40 | 0,982 |
| Ortalama korku puanı, dip haftaları (diğer: 45) | 86 | — | < 0,001 |
| Ortalama korku puanı, tepe haftaları | 44 | — | 0,468 |
| Ortalama VIX (dip / tepe / diğer) | 33,9 / 19,2 / 18,9 | — | — |

**Korkuya göre sonrası** (o haftanın kapanışında alım yapılsaydı):

| Korku puanı | Hafta | Tepe bölgesinde | Dip bölgesinde | 4 hf medyan | 13 hf medyan | 26 hf medyan | 26 hf sonra yukarıda | 13 hf içinde medyan en derin düşüş | 13 hf içinde ≥%10 düşüş |
|---|---|---|---|---|---|---|---|---|---|
| 0–20 (en sakin / açgözlü) | 547 | %5 | %0 | +0,9% | +2,6% | +5,5% | %78 | -2,0% | %6 |
| 20–40 | 317 | %6 | %0 | +1,1% | +2,6% | +4,6% | %74 | -2,3% | %11 |
| 40–60 | 299 | %9 | %2 | +1,5% | +3,6% | +5,3% | %72 | -2,2% | %12 |
| 60–80 | 298 | %7 | %2 | +1,7% | +4,6% | +7,4% | %75 | -2,0% | %14 |
| 80–100 (en korkulu) | 388 | %5 | %9 | +1,6% | +4,1% | +7,2% | %72 | -2,6% | %13 |

### Bölge bölge (%10 salınımlar)

| Bölge | Tarih | Uç fiyat | Sonraki hareket | VIX (en uç) | Korku puanı |
|---|---|---|---|---|---|
| Tepe | 1996-05-13 – 1996-06-30 | 681 | -11,0% | 14,9 | 63 |
| Dip | 1996-07-15 – 1996-07-21 | 606 | +35,0% | 18,9 | 100 |
| Tepe | 1997-02-10 – 1997-02-23 | 818 | -10,3% | 19,7 | 88 |
| Dip | 1997-04-07 – 1997-04-20 | 734 | +34,0% | 18,9 | 63 |
| Tepe | 1997-09-29 – 1997-10-12 | 983 | -13,0% | 20,9 | 75 |
| Dip | 1997-10-27 – 1997-11-02 | 855 | +39,2% | 33,9 | 100 |
| Tepe | 1998-07-06 – 1998-07-26 | 1.191 | -21,0% | 17,4 | 0 |
| Dip | 1998-08-31 – 1998-09-06 | 940 | +13,4% | 40,5 | 100 |
| Tepe | 1998-09-21 – 1998-09-27 | 1.066 | -13,4% | 35,4 | 92 |
| Dip | 1998-10-05 – 1998-10-11 | 923 | +53,8% | 43,1 | 100 |
| Tepe | 1999-06-28 – 1999-07-25 | 1.420 | -13,1% | 19,1 | 2 |
| Dip | 1999-10-11 – 1999-10-24 | 1.234 | +19,8% | 24,9 | 48 |
| Tepe | 1999-12-20 – 2000-01-23 | 1.478 | -10,3% | 21,4 | 12 |
| Dip | 2000-02-14 – 2000-03-05 | 1.325 | +17,2% | 24,8 | 69 |
| Tepe | 2000-03-20 – 2000-03-26 | 1.553 | -13,7% | 22,3 | 29 |
| Dip | 2000-04-10 – 2000-04-16 | 1.339 | +14,2% | 29,0 | 100 |
| Tepe | 2000-08-14 – 2000-09-10 | 1.530 | -14,7% | 17,1 | 0 |
| Dip | 2000-10-16 – 2000-10-22 | 1.306 | +10,2% | 26,5 | 90 |
| Tepe | 2000-10-30 – 2000-11-12 | 1.438 | -12,8% | 24,2 | 73 |
| Dip | 2000-12-18 – 2000-12-24 | 1.254 | +10,3% | 28,8 | 96 |
| Tepe | 2001-01-22 – 2001-02-04 | 1.383 | -21,8% | 22,2 | 35 |
| Dip | 2001-03-19 – 2001-03-25 | 1.081 | +21,7% | 31,2 | 100 |
| Tepe | 2001-05-14 – 2001-05-27 | 1.316 | -28,2% | 21,1 | 27 |
| Dip | 2001-09-17 – 2001-09-23 | 945 | +24,6% | 41,5 | 100 |
| Tepe | 2001-12-24 – 2002-01-13 | 1.177 | -34,1% | 22,0 | 21 |
| Dip | 2002-07-22 – 2002-07-28 | 776 | +24,4% | 40,3 | 98 |
| Tepe | 2002-08-19 – 2002-08-25 | 965 | -20,3% | 28,7 | 71 |
| Dip | 2002-10-07 – 2002-10-13 | 769 | +24,2% | 39,8 | 98 |
| Tepe | 2002-11-18 – 2002-12-08 | 954 | -17,3% | 25,5 | 58 |
| Dip | 2003-03-10 – 2003-03-16 | 789 | +97,2% | 32,6 | 71 |
| Tepe | 2007-07-02 – 2007-07-22 | 1.556 | -11,9% | 15,1 | 88 |
| Dip | 2007-08-13 – 2007-08-19 | 1.371 | +15,0% | 29,1 | 100 |
| Tepe | 2007-10-01 – 2007-10-14 | 1.576 | -20,2% | 17,4 | 79 |
| Dip | 2008-03-10 – 2008-03-23 | 1.257 | +14,6% | 28,6 | 96 |
| Tepe | 2008-05-12 – 2008-05-25 | 1.440 | -21,3% | 17,2 | 19 |
| Dip | 2008-09-15 – 2008-09-21 | 1.134 | +10,8% | 32,7 | 100 |
| Tepe | 2008-09-22 – 2008-09-28 | 1.255 | -33,1% | 34,5 | 100 |
| Dip | 2008-10-06 – 2008-10-12 | 840 | +24,4% | 59,4 | 100 |
| Tepe | 2008-10-13 – 2008-10-19 | 1.044 | -19,1% | 63,5 | 100 |
| Dip | 2008-10-27 – 2008-11-02 | 845 | +19,2% | 68,0 | 100 |
| Tepe | 2008-11-03 – 2008-11-09 | 1.008 | -26,5% | 55,1 | 92 |
| Dip | 2008-11-17 – 2008-11-23 | 741 | +27,4% | 72,9 | 100 |
| Tepe | 2008-12-29 – 2009-01-11 | 944 | -29,4% | 41,2 | 75 |
| Dip | 2009-03-02 – 2009-03-08 | 667 | +82,9% | 50,1 | 79 |
| Tepe | 2010-04-05 – 2010-05-02 | 1.220 | -12,6% | 16,3 | 0 |
| Dip | 2010-05-03 – 2010-05-09 | 1.066 | +10,1% | 28,5 | 83 |
| Tepe | 2010-05-10 – 2010-05-16 | 1.174 | -13,9% | 28,1 | 83 |
| Dip | 2010-06-28 – 2010-07-04 | 1.011 | +35,6% | 32,1 | 92 |
| Tepe | 2011-04-18 – 2011-05-15 | 1.371 | -19,6% | 15,2 | 0 |
| Dip | 2011-08-08 – 2011-08-21 | 1.102 | +11,7% | 40,3 | 100 |
| Tepe | 2011-08-29 – 2011-09-04 | 1.231 | -12,7% | 32,5 | 94 |
| Dip | 2011-10-03 – 2011-10-09 | 1.075 | +20,3% | 39,3 | 96 |
| Tepe | 2011-10-24 – 2011-10-30 | 1.293 | -10,4% | 28,3 | 79 |
| Dip | 2011-11-21 – 2011-11-27 | 1.159 | +22,8% | 33,3 | 85 |
| Tepe | 2012-03-12 – 2012-04-08 | 1.422 | -10,9% | 15,1 | 0 |
| Dip | 2012-05-28 – 2012-06-10 | 1.267 | +68,5% | 24,0 | 62 |
| Tepe | 2015-04-06 – 2015-06-28 | 2.135 | -12,5% | 12,5 | 25 |
| Dip | 2015-08-24 – 2015-08-30 | 1.867 | +13,4% | 31,8 | 100 |
| Tepe | 2015-10-19 – 2015-11-08 | 2.116 | -14,5% | 14,7 | 50 |
| Dip | 2016-02-08 – 2016-02-14 | 1.810 | +58,7% | 26,5 | 96 |
| Tepe | 2018-01-15 – 2018-01-28 | 2.873 | -11,8% | 11,3 | 63 |
| Dip | 2018-02-05 – 2018-02-11 | 2.533 | +16,1% | 31,5 | 100 |
| Tepe | 2018-08-20 – 2018-10-07 | 2.941 | -20,2% | 12,3 | 40 |
| Dip | 2018-12-24 – 2018-12-30 | 2.347 | +44,6% | 31,2 | 98 |
| Tepe | 2020-02-03 – 2020-02-23 | 3.394 | -35,4% | 14,4 | 48 |
| Dip | 2020-03-23 – 2020-03-29 | 2.192 | +63,7% | 62,8 | 98 |
| Tepe | 2020-08-24 – 2020-09-06 | 3.588 | -10,6% | 23,0 | 54 |
| Dip | 2020-09-21 – 2020-09-27 | 3.209 | +50,1% | 27,6 | 58 |
| Tepe | 2021-12-20 – 2022-01-09 | 4.819 | -14,6% | 17,3 | 25 |
| Dip | 2022-02-21 – 2022-02-27 | 4.115 | +12,7% | 29,4 | 98 |
| Tepe | 2022-03-21 – 2022-04-03 | 4.637 | -21,6% | 19,6 | 62 |
| Dip | 2022-06-13 – 2022-06-19 | 3.637 | +18,9% | 32,1 | 96 |
| Tepe | 2022-08-08 – 2022-08-21 | 4.325 | -19,3% | 19,9 | 29 |
| Dip | 2022-10-10 – 2022-10-16 | 3.492 | +31,9% | 32,7 | 98 |
| Tepe | 2023-07-10 – 2023-07-30 | 4.607 | -10,9% | 13,6 | 2 |
| Dip | 2023-10-23 – 2023-10-29 | 4.104 | +49,8% | 20,3 | 71 |
| Tepe | 2025-01-13 – 2025-02-23 | 6.147 | -21,3% | 15,0 | 50 |
| Dip | 2025-04-07 – 2025-04-13 | 4.835 | +62,2% | 42,2 | 100 |
| Tepe | 2026-08-03 – 2026-10-18 | 7.845 | -12,3% | 14,8 | 6 |

## Bitcoin (Kripto Korku-Açgözlülük endeksi (0 = aşırı korku, 100 = aşırı açgözlülük))

Veri: 2019-02-03 – 2026-12-06, 410 hafta (ilk 52 hafta korku puanı için kullanıldı).

### %20 salınımlar (34 dip, 34 tepe bölgesi)

| Ölçü | Gerçek | Rastgele beklenen | p |
|---|---|---|---|
| Dipte korku puanı ≥ 80 olan bölge payı | %47 | %24 | 0,006 |
| Tepede korku puanı ≤ 20 olan bölge payı | %38 | %34 | 0,277 |
| Ortalama korku puanı, dip haftaları (diğer: 46) | 63 | — | 0,002 |
| Ortalama korku puanı, tepe haftaları | 40 | — | 0,154 |
| Ortalama FNG (dip / tepe / diğer) | 33,6 / 53,1 / 48,5 | — | — |

**Korkuya göre sonrası** (o haftanın kapanışında alım yapılsaydı):

| Korku puanı | Hafta | Tepe bölgesinde | Dip bölgesinde | 4 hf medyan | 13 hf medyan | 26 hf medyan | 26 hf sonra yukarıda | 13 hf içinde medyan en derin düşüş | 13 hf içinde ≥%10 düşüş |
|---|---|---|---|---|---|---|---|---|---|
| 0–20 (en sakin / açgözlü) | 100 | %29 | %4 | +6,8% | +25,4% | +33,5% | %76 | -3,8% | %29 |
| 20–40 | 68 | %32 | %18 | -0,1% | +8,5% | +34,5% | %69 | -9,2% | %49 |
| 40–60 | 76 | %26 | %17 | -0,7% | -5,4% | +1,7% | %54 | -18,2% | %66 |
| 60–80 | 60 | %17 | %22 | -0,7% | -12,1% | -3,5% | %47 | -19,7% | %70 |
| 80–100 (en korkulu) | 80 | %20 | %25 | +1,7% | +7,9% | +20,7% | %61 | -9,7% | %45 |

### %30 salınımlar (15 dip, 16 tepe bölgesi)

| Ölçü | Gerçek | Rastgele beklenen | p |
|---|---|---|---|
| Dipte korku puanı ≥ 80 olan bölge payı | %60 | %24 | 0,004 |
| Tepede korku puanı ≤ 20 olan bölge payı | %38 | %33 | 0,368 |
| Ortalama korku puanı, dip haftaları (diğer: 47) | 67 | — | 0,032 |
| Ortalama korku puanı, tepe haftaları | 33 | — | 0,082 |
| Ortalama FNG (dip / tepe / diğer) | 27,3 / 56,5 / 47,9 | — | — |

**Korkuya göre sonrası** (o haftanın kapanışında alım yapılsaydı):

| Korku puanı | Hafta | Tepe bölgesinde | Dip bölgesinde | 4 hf medyan | 13 hf medyan | 26 hf medyan | 26 hf sonra yukarıda | 13 hf içinde medyan en derin düşüş | 13 hf içinde ≥%10 düşüş |
|---|---|---|---|---|---|---|---|---|---|
| 0–20 (en sakin / açgözlü) | 100 | %9 | %1 | +6,8% | +25,4% | +33,5% | %76 | -3,8% | %29 |
| 20–40 | 68 | %16 | %10 | -0,1% | +8,5% | +34,5% | %69 | -9,2% | %49 |
| 40–60 | 76 | %20 | %4 | -0,7% | -5,4% | +1,7% | %54 | -18,2% | %66 |
| 60–80 | 60 | %3 | %7 | -0,7% | -12,1% | -3,5% | %47 | -19,7% | %70 |
| 80–100 (en korkulu) | 80 | %2 | %15 | +1,7% | +7,9% | +20,7% | %61 | -9,7% | %45 |

### Bölge bölge (%30 salınımlar)

| Bölge | Tarih | Uç fiyat | Sonraki hareket | FNG (en uç) | Korku puanı |
|---|---|---|---|---|---|
| Tepe | 2019-06-24 – 2019-06-30 | 13.970 | -30,4% | 81,1 | 2 |
| Dip | 2019-07-01 – 2019-07-07 | 9.727 | +35,2% | 69,9 | 6 |
| Tepe | 2019-07-08 – 2019-07-14 | 13.147 | -31,1% | 66,0 | 13 |
| Dip | 2019-07-15 – 2019-07-28 | 9.060 | +36,1% | 32,4 | 62 |
| Tepe | 2019-08-05 – 2019-08-11 | 12.331 | -40,8% | 57,1 | 25 |
| Dip | 2019-10-21 – 2019-10-27 | 7.300 | +35,6% | 36,6 | 60 |
| Tepe | 2019-10-28 – 2019-11-10 | 9.902 | -35,0% | 52,1 | 35 |
| Dip | 2019-12-09 – 2019-12-22 | 6.435 | +63,2% | 21,3 | 100 |
| Tepe | 2020-02-03 – 2020-02-23 | 10.500 | -64,0% | 60,1 | 21 |
| Dip | 2020-03-09 – 2020-03-15 | 3.782 | +1009,2% | 13,4 | 100 |
| Tepe | 2021-01-04 – 2021-01-10 | 41.950 | -31,2% | 93,3 | 0 |
| Dip | 2021-01-18 – 2021-01-24 | 28.850 | +124,8% | 70,9 | 31 |
| Tepe | 2021-03-29 – 2021-04-18 | 64.854 | -53,7% | 76,4 | 31 |
| Dip | 2021-05-17 – 2021-05-23 | 30.000 | +37,8% | 18,1 | 100 |
| Tepe | 2021-06-07 – 2021-06-20 | 41.330 | -30,3% | 27,7 | 92 |
| Dip | 2021-06-21 – 2021-06-27 | 28.805 | +139,5% | 19,7 | 94 |
| Tepe | 2021-11-01 – 2021-11-14 | 69.000 | -52,3% | 75,9 | 29 |
| Dip | 2022-01-17 – 2022-01-30 | 32.917 | +46,4% | 19,6 | 94 |
| Tepe | 2022-03-21 – 2022-04-03 | 48.190 | -63,4% | 53,3 | 33 |
| Dip | 2022-06-13 – 2022-06-19 | 17.622 | +43,1% | 7,7 | 100 |
| Tepe | 2022-07-18 – 2022-08-21 | 25.211 | -38,6% | 39,9 | 31 |
| Dip | 2022-11-07 – 2023-01-08 | 15.476 | +376,7% | 21,9 | 71 |
| Tepe | 2024-03-04 – 2024-04-07 | 73.777 | -33,6% | 82,1 | 0 |
| Dip | 2024-08-05 – 2024-08-11 | 49.000 | +123,6% | 31,3 | 98 |
| Tepe | 2025-01-13 – 2025-02-02 | 109.588 | -32,0% | 76,3 | 19 |
| Dip | 2025-03-24 – 2025-04-13 | 74.508 | +69,4% | 31,0 | 90 |
| Tepe | 2025-09-29 – 2025-10-12 | 126.200 | -52,5% | 60,1 | 56 |
| Dip | 2026-02-02 – 2026-02-08 | 60.000 | +38,1% | 11,3 | 100 |
| Tepe | 2026-04-13 – 2026-05-24 | 82.850 | -30,2% | 43,7 | 44 |
| Dip | 2026-06-15 – 2026-07-12 | 57.800 | +51,2% | 16,9 | 75 |
| Tepe | 2026-09-14 – 2026-11-01 | 87.396 | -53,3% | 72,1 | 0 |

## Sınırlar

- **Bölgeler geriye bakarak çizildi.** Bir haftanın tepe ya da dip olduğu ancak sonraki düşüş/yükselişle belli olur. Korku puanı ise yalnız geçmiş veriyle hesaplandı; yani "dipte korku yüksekti" o gün bilinebilirdi, "burası dip" bilinemezdi.
- **Korku zirvesi her zaman dip değildir.** Korku puanı yüksek haftaların bir kısmı daha büyük düşüşün ortasındaydı (2008, 2020 Mart başı, 2022). Sonrası tablosundaki "13 hafta içinde ≥%10 düşüş" sütunu bunu gösterir.
- **BTC verisi kısa.** Kripto Korku-Açgözlülük endeksi 2018'den beri var; bölge sayısı az, sonuç S&P'ye göre daha belirsiz.
- **VIX bir S&P 500 opsiyon ölçüsüdür;** kripto için kendi endeksi kullanıldı. İkisi aynı şeyi ölçmez.
