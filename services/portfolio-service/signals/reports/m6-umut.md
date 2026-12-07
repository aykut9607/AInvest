# M6: yeni kurallar ve umut verenlerin sağlamlık testi

Üç piyasa (BTC spot 2017–, altın vadelisi 2012–, S&P vadelisi 2000–), birkaç ayar, her piyasanın geçmişinin iki yarısı ve işlem olarak R. Eşikler piyasaya göre ölçeklendi (altın ve S&P için BTC eşiğinin 0,4'ü). Kod `signals/sources/m6_deep.py`.

**Sağlam sayılma şartı:** etki üç piyasada da kuralın dediği yönde ve birleşik örneğin iki yarısında da aynı yönde.

Sütunlar: kural / ayar · piyasa · n · sonuç (kontrol) · z · etki ilk yarı · ikinci yarı (puan ya da %) · ort. R (işlem olarak) · not

| kural | piyasa | n | sonuç | iki yarı | R | |
|---|---|---|---|---|---|---|
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.0 | BTC | 47 | %53 (beklenen %43) · z +1.6 | +9.5 · +11.4 | +0.57 | |
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.0 | Altın | 72 | %36 (beklenen %44) · z -1.5 | -7.6 · -7.6 | -0.05 | |
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.0 | S&P | 64 | %55 (beklenen %36) · z +3.3 | +20.8 · +15.8 | +0.07 | |
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.0 | hepsi | 183 | %47 (beklenen %41) · z +1.9 | +9.6 · +2.7 | +0.15 | |
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.5 | BTC | 32 | %53 (beklenen %35) · z +2.3 | +21.5 · +13.8 | +0.59 | |
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.5 | Altın | 34 | %44 (beklenen %44) · z +0.0 | +15.8 · -15.6 | +0.39 | |
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.5 | S&P | 33 | %64 (beklenen %34) · z +3.9 | +22.0 · +36.5 | +0.17 | |
| M6-04 sahte kırılım, 3 günde geri iniş, düşüş ×1.5 | hepsi | 99 | %54 (beklenen %38) · z +3.5 | +23.0 · +8.3 | +0.38 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.0 | BTC | 63 | %54 (beklenen %42) · z +2.2 | +12.6 · +12.1 | +0.40 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.0 | Altın | 84 | %38 (beklenen %44) · z -1.1 | -8.6 · -2.2 | -0.03 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.0 | S&P | 82 | %55 (beklenen %34) · z +4.4 | +23.2 · +18.8 | +0.07 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.0 | hepsi | 229 | %48 (beklenen %40) · z +3.1 | +12.8 · +5.1 | +0.13 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.5 | BTC | 43 | %53 (beklenen %36) · z +2.6 | +21.7 · +13.6 | +0.41 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.5 | Altın | 40 | %42 (beklenen %41) · z +0.2 | +8.6 · -5.6 | +0.33 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.5 | S&P | 48 | %62 (beklenen %31) · z +5.0 | +27.5 · +34.6 | +0.14 | |
| M6-04 sahte kırılım, 5 günde geri iniş, düşüş ×1.5 | hepsi | 131 | %53 (beklenen %36) · z +4.6 | +24.7 · +10.6 | +0.29 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.0 | BTC | 77 | %51 (beklenen %42) · z +1.7 | +5.4 · +11.4 | +0.31 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.0 | Altın | 100 | %39 (beklenen %43) · z -1.0 | -8.0 · -0.4 | -0.05 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.0 | S&P | 90 | %53 (beklenen %34) · z +4.2 | +20.8 · +17.5 | +0.06 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.0 | hepsi | 267 | %47 (beklenen %40) · z +2.7 | +8.6 · +6.1 | +0.09 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.5 | BTC | 52 | %50 (beklenen %37) · z +2.0 | +16.2 · +8.9 | +0.29 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.5 | Altın | 47 | %43 (beklenen %41) · z +0.3 | +5.8 · -2.1 | +0.25 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.5 | S&P | 54 | %57 (beklenen %31) · z +4.5 | +21.6 · +31.1 | +0.10 | |
| M6-04 sahte kırılım, 8 günde geri iniş, düşüş ×1.5 | hepsi | 153 | %50 (beklenen %36) · z +4.0 | +18.2 · +10.0 | +0.21 | |
| M6-26 son dibe dönüş, tepki ×1.0 | BTC | 260 | %63 (beklenen %57) · z +2.2 | +11.9 · +0.9 | -0.26 | |
| M6-26 son dibe dönüş, tepki ×1.0 | Altın | 130 | %45 (beklenen %61) · z -3.8 | -13.6 · -17.1 | -0.57 | |
| M6-26 son dibe dönüş, tepki ×1.0 | S&P | 228 | %57 (beklenen %51) · z +2.0 | +18.2 · -5.8 | -0.34 | |
| M6-26 son dibe dönüş, tepki ×1.0 | hepsi | 618 | %57 (beklenen %55) · z +0.9 | +9.1 · -5.6 | -0.35 | |
| M6-26 son dibe dönüş, tepki ×1.5 | BTC | 260 | %62 (beklenen %53) · z +3.1 | +12.2 · +6.1 | -0.12 | |
| M6-26 son dibe dönüş, tepki ×1.5 | Altın | 128 | %43 (beklenen %51) · z -1.9 | -4.5 · -11.9 | -0.37 | |
| M6-26 son dibe dönüş, tepki ×1.5 | S&P | 233 | %56 (beklenen %47) · z +2.9 | +21.6 · -3.8 | -0.20 | |
| M6-26 son dibe dönüş, tepki ×1.5 | hepsi | 621 | %56 (beklenen %50) · z +2.9 | +13.4 · -2.5 | -0.20 | |
| M6-26 son dibe dönüş, tepki ×2.0 | BTC | 257 | %60 (beklenen %49) · z +3.6 | +15.2 · +6.6 | -0.13 | |
| M6-26 son dibe dönüş, tepki ×2.0 | Altın | 128 | %43 (beklenen %41) · z +0.4 | +7.7 · -4.4 | -0.19 | |
| M6-26 son dibe dönüş, tepki ×2.0 | S&P | 233 | %55 (beklenen %42) · z +4.3 | +23.8 · +2.7 | -0.12 | |
| M6-26 son dibe dönüş, tepki ×2.0 | hepsi | 618 | %55 (beklenen %45) · z +5.1 | +17.1 · +2.6 | -0.14 | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | BTC | 45 | -1.12 % (taban +0.98 %) · z -1.4 | -2.3 · -1.9 | — | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | Altın | 95 | +0.38 % (taban +0.13 %) · z +1.0 | -0.2 · +0.7 | — | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | S&P | 138 | +0.57 % (taban +0.15 %) · z +1.3 | +0.0 · +0.8 | — | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | hepsi | 278 | standart sapma birimiyle +0.09 · z +1.1 | +0.05 · +0.12 | — | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | BTC | 42 | +1.00 % (taban +4.34 %) · z -1.2 | -1.6 · -5.1 | — | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | Altın | 94 | +1.12 % (taban +0.52 %) · z +1.2 | +0.1 · +1.2 | — | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | S&P | 136 | +1.34 % (taban +0.59 %) · z +1.4 | +0.2 · +1.3 | — | |
| M6-42 4 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | hepsi | 272 | standart sapma birimiyle +0.11 · z +1.5 | +0.11 · +0.10 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | BTC | 28 | -1.62 % (taban +0.98 %) · z -1.5 | -2.6 · -2.6 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | Altın | 66 | +0.30 % (taban +0.13 %) · z +0.5 | -0.3 · +0.7 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | S&P | 81 | +0.72 % (taban +0.15 %) · z +1.2 | +0.3 · +0.9 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | hepsi | 175 | standart sapma birimiyle +0.09 · z +0.8 | +0.09 · +0.10 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | BTC | 26 | +0.75 % (taban +4.34 %) · z -1.3 | -3.0 · -4.2 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | Altın | 65 | +0.87 % (taban +0.52 %) · z +0.6 | +0.0 · +0.7 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | S&P | 79 | +2.12 % (taban +0.59 %) · z +1.9 | +1.2 · +1.9 | — | |
| M6-42 8 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | hepsi | 170 | standart sapma birimiyle +0.16 · z +1.7 | +0.20 · +0.13 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | BTC | 22 | -0.50 % (taban +0.98 %) · z -0.8 | -3.0 · +0.0 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | Altın | 49 | +0.02 % (taban +0.13 %) · z -0.3 | -0.5 · +0.3 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | S&P | 59 | +0.65 % (taban +0.15 %) · z +0.8 | -0.3 · +1.3 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 1 hafta (eksi = kural doğru) | hepsi | 130 | standart sapma birimiyle +0.05 · z +0.4 | +0.03 · +0.06 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | BTC | 21 | +0.65 % (taban +4.34 %) · z -1.2 | -3.5 · -3.9 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | Altın | 48 | +0.83 % (taban +0.52 %) · z +0.5 | +0.4 · +0.2 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | S&P | 57 | +1.38 % (taban +0.59 %) · z +0.8 | -1.0 · +2.5 | — | |
| M6-42 13 haftalık dibin altında haftalık kapanış → 4 hafta (eksi = kural doğru) | hepsi | 126 | standart sapma birimiyle +0.08 · z +0.7 | +0.11 · +0.04 | — | |
| M6-44 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta | BTC | 10 | -1.62 % (taban +9.77 %) · z -0.9 | -7.0 · -15.8 | — | |
| M6-44 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta | Altın | 13 | +0.06 % (taban +1.06 %) · z -0.6 | -3.1 · +0.8 | — | |
| M6-44 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta | S&P | 19 | +1.05 % (taban +1.19 %) · z -0.1 | -0.1 · -0.2 | — | |
| M6-44 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta | hepsi | 42 | standart sapma birimiyle -0.14 · z -0.9 | -0.00 · -0.27 | — | |
| M6-45 100 haftalık ortalamanın üstünde ilk kapanış → 26 hafta | BTC | 1 | — | — | — | |
| M6-45 100 haftalık ortalamanın üstünde ilk kapanış → 26 hafta | Altın | 1 | — | — | — | |
| M6-45 100 haftalık ortalamanın üstünde ilk kapanış → 26 hafta | S&P | 1 | — | — | — | |
| M6-45 100 haftalık ortalamanın üstünde ilk kapanış → 26 hafta | hepsi | 3 | — | — | — | |
| M6-47 8 günlük ortalamanın üstünde ilk kapanış → 5 gün | BTC | 135 | +0.65 % (taban +0.70 %) · z -0.1 | -0.0 · -0.1 | — | |
| M6-47 8 günlük ortalamanın üstünde ilk kapanış → 5 gün | Altın | 140 | -0.11 % (taban +0.14 %) · z -1.3 | -0.2 · -0.3 | — | |
| M6-47 8 günlük ortalamanın üstünde ilk kapanış → 5 gün | S&P | 220 | -0.18 % (taban +0.15 %) · z -1.8 | -0.3 · -0.3 | — | |
| M6-47 8 günlük ortalamanın üstünde ilk kapanış → 5 gün | hepsi | 495 | standart sapma birimiyle -0.09 · z -2.0 | -0.09 · -0.09 | — | |
| M6-46 düzeltmede itki tepesinin altında kapanış → önceki dibe, tepeye dönmeden | BTC | 116 | %58 (beklenen %50) · z +1.8 | +4.1 · +10.4 | — | |
| M6-46 düzeltmede itki tepesinin altında kapanış → önceki dibe, tepeye dönmeden | Altın | 54 | %56 (beklenen %50) · z +0.9 | +11.2 · -0.6 | — | |
| M6-46 düzeltmede itki tepesinin altında kapanış → önceki dibe, tepeye dönmeden | S&P | 104 | %50 (beklenen %50) · z +0.1 | +7.5 · -7.0 | — | |
| M6-46 düzeltmede itki tepesinin altında kapanış → önceki dibe, tepeye dönmeden | hepsi | 274 | %54 (beklenen %50) · z +1.6 | +7.3 · +1.2 | — | |
