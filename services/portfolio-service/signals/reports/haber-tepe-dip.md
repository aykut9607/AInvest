# Haberler 1d tepe ve diplerde ters mi? (BTC, S&P 500)

*6 Aralık 2026. Kod: `signals/news/study.py`; veri `data/news/` (git dışı). Haber metni repoya kopyalanmadı.*

## Yöntem

- **Haberler:** tek haber kanalı, 14 Ağu – 6 Ara 2026, 2.561 mesaj. Her mesaj elle etiketlendi: **+** olumlu, **−** olumsuz; belirsiz ve ilgisiz olanlar (listeleme, dedikodu, yapay zekâ sohbeti) etiketsiz bırakıldı ve kullanılmadı.
- **Etiket türleri:** `c` kripto, `m` ABD hisse/makro, `p` fiyat haberi ("BTC 50.000'in altına düştü", tasfiyeler). BTC için c + m, S&P için yalnız m sayıldı.
- **Fiyat haberi totolojik:** dipte "düştü" haberi zaten hareketin kendisi. Bu yüzden her sonuç **p dahil** ve **p hariç** verildi; asıl kanıt p hariç olandır.
- **Aynı metin bir kez sayıldı** (bot tekrarları). Botun kapalı olduğu günler (günde < 3 mesaj: 26 Eyl – 1 Eki, 18–25 Eki civarı) ve öncesindeki 2 gün dışarıda.
- **Pencere:** tepe/dip günü ve önceki 2 gün (S&P'de 2 seans; 16:00 NY sonrası haber ertesi seansa). Haber skoru = (olumlu − olumsuz) / (olumlu + olumsuz), −1 … +1.
- **Tepe/dip:** yüzde zigzag, 1d. BTC %10 (Aykut'un 1d eşiği) ve %8; S&P %3 (oynaklığa göre: günlük aralık medyanı BTC %2,74, S&P %0,86).
- **Korku:** BTC için Kripto Fear & Greed (0 = aşırı korku), S&P için VIX (yüksek = korku).
- **Kontrol:** aynı sayıda rastgele gün (kapsanan günlerden, 20,000 çekiliş). p = rastgele günlerin en az bu kadar uç çıkma oranı.
- **Sonra ne oldu:** her gün için son 3 günün haber skoru ile sonraki 3/5/10 günün getirisi. Ters (contrarian) ise korelasyon eksi olmalı. Kontrol: haber serisini kaydırarak (blok) 2.000 deneme.

## Sonuç (6 Ara çalıştırması; veri değişirse yeniden okunmalı)

1. **BTC tepe/diplerinde haber ve korku ters taraftaydı, ama örnek çok küçük.** %10 zigzagda 2 dip + 2 tepe: dipte haber skoru −0,49 (bütün günler −0,02; p 0,03), tepede +0,53 (p 0,01). Fiyat haberleri çıkarılınca fark zayıflıyor: dip −0,20 (p 0,18), tepe +0,32 (p 0,07). Diplerde Fear & Greed ortalaması 10,5 (bütün günler 45; p 0,02). Tepelerde açgözlülük yok (40,5): 23 Kas tepesi düşüş içindeki bir tepki, korku 11'deydi. %8 zigzagda (4 dip, 4 tepe) aynı yön, daha zayıf.
2. **S&P'de haber ayırt etmiyor, korku ediyor.** Bu kanalda ABD haberleri hemen her gün olumsuz (ortalama −0,48); tepe ve diplerde farklı değil. Diplerde VIX 27,5, bütün günler 18,4 (p < 0,001). Tepelerde VIX düşük değil (20,1).
3. **Sinyal olarak ("kötü haber → al") tutmadı.** Her gün için haber skoru sonraki getiriyle BTC'de **artı** ilişkili (5 günde +0,15…+0,20): bu 4 ayda kötü haberden sonra fiyat daha da düştü (BTC 87 bin → 41 bin düşüş trendi). BTC'de en korkulu %20 günden sonraki 10 gün −%11, en sakinlerden sonra ≈ 0. S&P'de yüksek VIX'ten sonra 5 gün +%1,2 (hafif ters), 10 günde kayboluyor.
4. **Ne kanıtlandı, ne kanıtlanmadı:** gerçekleşmiş bir dipte haberin olumsuz ve korkunun yüksek olduğu (geriye bakınca) BTC'de görülüyor, S&P'de yalnız korku için. O anda "dip bu" demeye yetmiyor: 91 günün 8'inde haber ≤ −0,3 ve Fear & Greed ≤ 15 birlikteydi; 2'si dibin kendisi, 4'ü dibin bir gün öncesi/sonrası, 14–15 Kas ise erkendi (15 Kas kapanışı 65.310 $, dip 21 Kas'ta 55.127 $, %16 daha aşağıda). Ters hareketin ispatı için en az 1–2 yıllık etiketli haber ve trendi farklı dönemler gerekir.
5. **Sınırlar:** 4 ay, BTC'de 4–8, S&P'de 7 tepe/dip; tek kanal; etiketler tek kişinin (Claude) elle verdiği; bot kesintileri; dönem büyük ölçüde tek yönlü (BTC düşüş).

## BTC

Kapsanan gün: 91 (2026-08-17 – 2026-12-06). Bütün günlerin ortalama haber skoru: p dahil -0.02, p hariç -0.00; ortalama korku 45.1.

### Zigzag %10

| Tarih | Tür | Fiyat | + / − | Skor | + / − (p hariç) | Skor (p hariç) | Korku | Sonraki hareket |
|---|---|---|---|---|---|---|---|---|
| 2026-07-01 | dip | 57,759 | kapsam dışı | | | | | +51.3% |
| 2026-09-21 | tepe | 87,385 | 21 / 3 | +0.75 | 12 / 3 | +0.60 | 70 | -36.9% |
| 2026-11-21 | dip | 55,127 | 10 / 44 | -0.63 | 7 / 18 | -0.44 | 12 | +17.1% |
| 2026-11-23 | tepe | 64,573 | 26 / 14 | +0.30 | 13 / 12 | +0.04 | 11 | -36.8% |
| 2026-12-05 | dip | 40,797 | 27 / 55 | -0.34 | 27 / 25 | +0.04 | 9 | - |

| | n | Skor (p dahil) | p | Skor (p hariç) | p | Korku | p |
|---|---|---|---|---|---|---|---|
| dip | 2 | -0.49 | +0.026 | -0.20 | +0.181 | 10.5 | +0.020 |
| tepe | 2 | +0.53 | +0.014 | +0.32 | +0.067 | 40.5 | +0.616 |

### Zigzag %8

| Tarih | Tür | Fiyat | + / − | Skor | + / − (p hariç) | Skor (p hariç) | Korku | Sonraki hareket |
|---|---|---|---|---|---|---|---|---|
| 2026-07-01 | dip | 57,759 | kapsam dışı | | | | | +42.5% |
| 2026-09-03 | tepe | 82,283 | 25 / 26 | -0.02 | 21 / 25 | -0.09 | 65 | -9.0% |
| 2026-09-15 | dip | 74,909 | 17 / 31 | -0.29 | 15 / 27 | -0.29 | 69 | +16.7% |
| 2026-09-21 | tepe | 87,385 | 21 / 3 | +0.75 | 12 / 3 | +0.60 | 70 | -36.9% |
| 2026-11-21 | dip | 55,127 | 10 / 44 | -0.63 | 7 / 18 | -0.44 | 12 | +17.1% |
| 2026-11-23 | tepe | 64,573 | 26 / 14 | +0.30 | 13 / 12 | +0.04 | 11 | -11.3% |
| 2026-11-25 | dip | 57,256 | 33 / 26 | +0.12 | 25 / 20 | +0.11 | 13 | +8.6% |
| 2026-11-27 | tepe | 62,207 | 21 / 18 | +0.08 | 18 / 14 | +0.12 | 12 | -34.4% |
| 2026-12-05 | dip | 40,797 | 27 / 55 | -0.34 | 27 / 25 | +0.04 | 9 | - |

| | n | Skor (p dahil) | p | Skor (p hariç) | p | Korku | p |
|---|---|---|---|---|---|---|---|
| dip | 4 | -0.29 | +0.065 | -0.14 | +0.176 | 25.8 | +0.062 |
| tepe | 4 | +0.28 | +0.048 | +0.17 | +0.130 | 39.5 | +0.687 |

### Haberden sonra fiyat (her gün)

| Ufuk | Haber | n | Korelasyon | p (ters) | En kötü %20 haber → getiri | En iyi %20 haber → getiri | Bütün günler |
|---|---|---|---|---|---|---|---|
| 3 gün | p dahil | 88 | +0.14 | 0.838 | -1.09% | +1.09% | -1.01% |
| 3 gün | p hariç | 88 | +0.09 | 0.744 | -0.50% | +1.05% | -1.01% |
| 5 gün | p dahil | 86 | +0.20 | 0.934 | -3.45% | +1.16% | -1.56% |
| 5 gün | p hariç | 86 | +0.15 | 0.875 | -2.63% | +1.00% | -1.56% |
| 10 gün | p dahil | 81 | +0.10 | 0.936 | -3.74% | +0.11% | -2.56% |
| 10 gün | p hariç | 81 | +0.02 | 0.547 | -1.50% | -0.70% | -2.56% |

| Ufuk | n | Korku–getiri korelasyonu | En korkulu %20 → getiri | En sakin %20 → getiri | Bütün günler |
|---|---|---|---|---|---|
| 3 gün | 88 | +0.33 | -4.61% | -0.08% | -1.01% |
| 5 gün | 86 | +0.36 | -6.86% | -0.64% | -1.56% |
| 10 gün | 81 | +0.50 | -11.14% | -0.05% | -2.56% |

## SPX

Kapsanan gün: 69 (2026-08-19 – 2026-12-04). Bütün günlerin ortalama haber skoru: p dahil -0.48, p hariç -0.49; ortalama korku 18.4.

### Zigzag %3

| Tarih | Tür | Fiyat | + / − | Skor | + / − (p hariç) | Skor (p hariç) | Korku | Sonraki hareket |
|---|---|---|---|---|---|---|---|---|
| 2026-08-13 | tepe | 7,817 | kapsam dışı | | | | | -4.0% |
| 2026-09-16 | dip | 7,508 | 10 / 21 | -0.35 | 9 / 20 | -0.38 | 17.7 | +4.5% |
| 2026-10-06 | tepe | 7,845 | 6 / 8 | -0.14 | 3 / 8 | -0.45 | 15.0 | -6.3% |
| 2026-11-05 | dip | 7,350 | 10 / 17 | -0.26 | 7 / 9 | -0.12 | 28.2 | +4.1% |
| 2026-11-12 | tepe | 7,653 | 1 / 26 | -0.93 | 0 / 22 | -1.00 | 18.7 | -10.1% |
| 2026-11-20 | dip | 6,883 | 12 / 32 | -0.45 | 8 / 22 | -0.47 | 35.9 | +6.0% |
| 2026-11-23 | tepe | 7,296 | 17 / 39 | -0.39 | 8 / 25 | -0.52 | 26.6 | -4.5% |
| 2026-11-25 | dip | 6,970 | 17 / 33 | -0.32 | 8 / 25 | -0.52 | 28.3 | - |

| | n | Skor (p dahil) | p | Skor (p hariç) | p | Korku | p |
|---|---|---|---|---|---|---|---|
| dip | 4 | -0.35 | +0.830 | -0.37 | +0.784 | 27.5 | +0.000 |
| tepe | 3 | -0.49 | +0.496 | -0.66 | +0.816 | 20.1 | +0.777 |

### Haberden sonra fiyat (her gün)

| Ufuk | Haber | n | Korelasyon | p (ters) | En kötü %20 haber → getiri | En iyi %20 haber → getiri | Bütün günler |
|---|---|---|---|---|---|---|---|
| 3 gün | p dahil | 66 | +0.04 | 0.630 | -0.51% | -0.62% | -0.25% |
| 3 gün | p hariç | 66 | -0.03 | 0.447 | -0.71% | -0.39% | -0.25% |
| 5 gün | p dahil | 64 | +0.34 | 1.000 | -1.31% | -0.08% | -0.32% |
| 5 gün | p hariç | 64 | +0.32 | 1.000 | -1.78% | +0.44% | -0.32% |
| 10 gün | p dahil | 59 | +0.03 | 0.577 | -0.73% | -0.84% | -0.83% |
| 10 gün | p hariç | 59 | -0.03 | 0.389 | -1.05% | -1.80% | -0.83% |

| Ufuk | n | Korku–getiri korelasyonu | En korkulu %20 → getiri | En sakin %20 → getiri | Bütün günler |
|---|---|---|---|---|---|
| 3 gün | 66 | +0.30 | +0.19% | -0.54% | -0.25% |
| 5 gün | 64 | +0.39 | +1.17% | -0.55% | -0.32% |
| 10 gün | 59 | -0.21 | -1.63% | -0.48% | -0.83% |

## Kapsam

Günlük mesaj sayısı (UTC), bot kesintileri:

2026-08-14: 2, 2026-08-29: 1, 2026-09-27: 0, 2026-09-28: 0, 2026-09-29: 1, 2026-09-30: 0, 2026-10-04: 2, 2026-10-17: 1, 2026-10-18: 0, 2026-10-19: 2, 2026-10-23: 0, 2026-10-24: 0
