# 4.4 motoru: kurallar ve geçmiş başarı (veri, 12 Aralık 2026)

Kaynak: `signals/live/algo.py` (motorun çalıştırdığı kod) ve prova dosyaları `year3_iq100.json` (28.11.2023–27.11.2026) /
`year_iq100.json` (27.11.2025–27.11.2026). IQ 100, 1.000 $ kasa, her kurulum kendi yuvasında (aynı yön + aynı kurulum = tek açık işlem).
Kurulum adları yalnız bu iç belgede; ekranlarda gösterilmez.

## Kurallar (motor)

**Ortak**
1. Yalnız kapanmış mumlar kullanılır; BTCUSDT perp, Binance herkese açık veri.
2. Kâr planı (v1, H, HL): %30 1,5R · %30 3R · %20 5R · %20 8R; ilk kârda stop girişe, sonra bir önceki kâra. Süre sınırı: sinyal mumunun 300 mumu.
3. Aynı yön + aynı kurulumda açık işlem varken yeni sinyal açılmaz (yuva).
4. Risk: kasanın %1,52'si × kurulum ağırlığı (v1/H/HL 1,5; M2 0,81; M1 0,5), işlem başı en çok %3; IQ ölçeği (IQ 100 = 1, IQ 50 = 2/3).
5. N-25: sinyal mumunun işlem yönündeki fitili mum boyunun en az yarısıysa işlem yok.
6. N-54: sinyal mumunun gövdesi boyunun en çok %25'iyse boyut ×1,5.
7. Ücret %0,10 (giriş + çıkış).

**v1 (15m short)**
1. Kırılmış 15m pivotuna (S/R dönüşü) fitilli dönüş (SFP).
2. RSI + CVD uyumsuzluğu.
3. Hacim profili vetosu.
4. Stop: tepe + %0,911 pay (adım 4).
5. 1,86% içinde çıplak günlük POC varsa işlem yok.
6. Büyük hesapların long/short oranı ≤ 1,351 ise işlem yok.

**H (1h short)**
1. RSI uyumsuzluğu 1h + 30m + 15m aynı anda; CVD uyumsuzluğu 15m, ayrıca 30m CVD (adım 9).
2. 4h'de aktif bacak yok.
3. 0 ≤ funding ≤ %0,01.
4. Stop payı %1,747.
5. Büyük hesapların long/short oranı ≤ 1,351 ise işlem yok.

**HL (1h long)**
1. RSI + CVD uyumsuzluğu 1h, dipte.
2. Funding ≤ 0.
3. OI fiyatla birlikte düşmüş (adım 13 + 17).
4. Stop payı %1,547.

**M1 Pazartesi**
1. Pazartesi aralığı ≥ %3.
2. Aralık dışına 1,114–1,214 sapma ve geri dönüş; yalnız Salı–Perşembe.
3. Stop ≥ %1,5.
4. %50 TP1 (VWAP / EQ) → stop giriş + %0,15; %25 aralığın karşı ucu → stop TP1; %25 ilk sapmasında.
5. Aralığa geri kapanış → stop giriş + %0,15; hafta sonunda çıkış.
6. Fitilde 15m RSI/CVD uyumsuzluğu varsa boyut ×2.

**M2 golden + 0,786**
1. 4h bacak ≥ %8,7.
2. İki yarım emir: 0,64 ve 0,786 seviyesinde (bacağı onaylayan mumda dolum yok).
3. Stop: planlanan ortalama ± %2,5.
4. Hepsi bacağın 0,382 seviyesinde kapanır; kurulum ömrü 14 gün.
5. Dolumdan önceki mumda 15m RSI/CVD uyumsuzluğu varsa boyut ×2.

## Geçmiş başarı (IQ 100)

| Dönem | Kurulum | İşlem | Kazanan | Kaybeden | Kazanma | Ort. R | Ort. kazanç R | Ort. kayıp R | Kâr faktörü | En uzun kayıp serisi | Medyan süre (saat) | Çıkışlar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Son 3 yıl | HEPSİ | 299 | 180 | 119 | %60.2 | +0.384 | +1.30 | -1.00 | 1.96 | 5 | 21.2 | STOP 113, PROFIT_STOP 69, TARGET_0.382 59, ENTRY_STOP 36, TIME_EXIT 10, TP_8R 7, TP3 5 |
| Son 3 yıl | v1 | 48 | 34 | 14 | %70.8 | +0.825 | +1.61 | -1.08 | 3.62 | 2 | 20.9 | ENTRY_STOP 16, STOP 14, PROFIT_STOP 11, TP_8R 4, TIME_EXIT 3 |
| Son 3 yıl | H | 66 | 40 | 26 | %60.6 | +0.499 | +1.50 | -1.05 | 2.21 | 3 | 61.5 | STOP 26, ENTRY_STOP 17, PROFIT_STOP 14, TIME_EXIT 7, TP_8R 2 |
| Son 3 yıl | HL | 14 | 8 | 6 | %57.1 | +0.525 | +1.71 | -1.05 | 2.17 | 2 | 71.1 | STOP 6, PROFIT_STOP 4, ENTRY_STOP 3, TP_8R 1 |
| Son 3 yıl | M1 Pazartesi | 54 | 39 | 15 | %72.2 | +0.091 | +0.39 | -0.68 | 1.48 | 3 | 1.6 | PROFIT_STOP 40, STOP 9, TP3 5 |
| Son 3 yıl | M2 golden | 117 | 59 | 58 | %50.4 | +0.256 | +1.54 | -1.05 | 1.49 | 8 | 23.0 | TARGET_0.382 59, STOP 58 |
| Son 1 yıl | HEPSİ | 85 | 52 | 33 | %61.2 | +0.457 | +1.40 | -1.02 | 2.15 | 3 | 37.8 | STOP 32, PROFIT_STOP 24, TARGET_0.382 12, ENTRY_STOP 8, TP_8R 4, TIME_EXIT 4, TP3 1 |
| Son 1 yıl | v1 | 17 | 11 | 6 | %64.7 | +0.975 | +2.10 | -1.08 | 3.55 | 1 | 29.0 | PROFIT_STOP 6, STOP 6, ENTRY_STOP 3, TP_8R 2 |
| Son 1 yıl | H | 20 | 12 | 8 | %60.0 | +0.669 | +1.81 | -1.05 | 2.6 | 2 | 97.2 | STOP 8, TIME_EXIT 4, ENTRY_STOP 3, PROFIT_STOP 3, TP_8R 2 |
| Son 1 yıl | HL | 8 | 5 | 3 | %62.5 | +0.541 | +1.50 | -1.05 | 2.37 | 2 | 99.1 | STOP 3, PROFIT_STOP 3, ENTRY_STOP 2 |
| Son 1 yıl | M1 Pazartesi | 14 | 12 | 2 | %85.7 | +0.183 | +0.31 | -0.56 | 3.27 | 1 | 2.0 | PROFIT_STOP 12, STOP 1, TP3 1 |
| Son 1 yıl | M2 golden | 26 | 12 | 14 | %46.2 | +0.075 | +1.38 | -1.05 | 1.13 | 6 | 41.0 | STOP 14, TARGET_0.382 12 |
