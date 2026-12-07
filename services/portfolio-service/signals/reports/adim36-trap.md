# Adım 36: trap (sıkışan pozisyon) ölçümü

Main measure on Binance (OI + its own aggressor flow), 2020-09 .. 2026-11: the old years (never used to choose anything here), the discovery years (the first 2 of the research 3) and the last year. Size categories from the discovery years only. Then Binance + Bybit OI on the research years, and the sensitivity to the zone width (2 %, 3 %) and the stock's lifetime (7, 30 days).

Tanımlar: `signals/rules/TRAPS.md` (sonuçlara bakılmadan yazıldı). Hücreler: başarı = stoptan (bölge ortası) önce hedef, 3 gün içinde; 'her an' = aynı dönemden rastgele 20 an, aynı yön ve aynı stop yüzdesiyle; fark = trap − her an (puan), z = binom. Tepki = stoptan önceki en büyük lehte hareket (%). OI payı = bölgede sıkışan / toplam OI.

Kategori eşikleri (keşif, OI payı): scalp ≥ %1.18, standart ≥ %3.02, whale ≥ %5.19. Trap sayısı: 8369 (09.2020 – 11.2026).

## 1. Binance (OI + kendi akışı), bölge %2,5, ömür 14 gün

### Kategori kategori

**eski veri (09.2020 – 11.2023, hiç görülmemiş)**

| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |
|---|---|---|---|---|---|---|---|
| short trap → long · küçük (< %50) | 851 | %46 · %37 · %31 | %39 · **-3** (z -1.6) | %3.10 / %1.28 (her an %3.15) | %1.41 | 11.7 M $ | %0.45 |
| short trap → long · **scalp trap** (%50–80) | 677 | %49 · %40 · %32 | %38 · **+2** (z +1.2) | %2.97 / %1.46 (her an %3.06) | %1.42 | 45.6 M $ | %1.98 |
| short trap → long · **standart trap** (%80–95) | 442 | %49 · %40 · %35 | %38 · **+2** (z +0.7) | %3.29 / %1.47 (her an %3.06) | %1.40 | 88.6 M $ | %3.91 |
| short trap → long · **whale trap** (≥ %95) | 457 | %52 · %40 · %33 | %38 · **+2** (z +0.9) | %3.82 / %1.50 (her an %3.05) | %1.42 | 154.1 M $ | %7.50 |
| long trap → short · küçük (< %50) | 989 | %48 · %40 · %32 | %37 · **+3** (z +1.8) | %3.37 / %1.41 (her an %2.76) | %1.42 | 10.9 M $ | %0.42 |
| long trap → short · **scalp trap** (%50–80) | 687 | %50 · %40 · %31 | %37 · **+3** (z +1.5) | %3.33 / %1.59 (her an %2.91) | %1.45 | 45.2 M $ | %1.92 |
| long trap → short · **standart trap** (%80–95) | 353 | %44 · %33 · %25 | %38 · **-5** (z -1.9) | %2.86 / %1.26 (her an %2.89) | %1.43 | 88.9 M $ | %3.95 |
| long trap → short · **whale trap** (≥ %95) | 288 | %47 · %41 · %34 | %37 · **+4** (z +1.4) | %3.22 / %1.38 (her an %2.83) | %1.46 | 149.2 M $ | %7.26 |

**keşif (araştırmanın ilk 2 yılı)**

| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |
|---|---|---|---|---|---|---|---|
| short trap → long · küçük (< %50) | 457 | %49 · %39 · %31 | %40 · **-1** (z -0.6) | %2.60 / %1.33 (her an %2.68) | %1.39 | 29.4 M $ | %0.37 |
| short trap → long · **scalp trap** (%50–80) | 420 | %51 · %38 · %34 | %39 · **-0** (z -0.2) | %2.59 / %1.49 (her an %2.57) | %1.37 | 138.2 M $ | %1.98 |
| short trap → long · **standart trap** (%80–95) | 291 | %53 · %41 · %33 | %39 · **+2** (z +0.6) | %2.50 / %1.56 (her an %2.63) | %1.39 | 253.2 M $ | %3.88 |
| short trap → long · **whale trap** (≥ %95) | 112 | %54 · %44 · %38 | %39 · **+5** (z +1.0) | %3.12 / %1.70 (her an %2.60) | %1.38 | 362.5 M $ | %5.89 |
| long trap → short · küçük (< %50) | 774 | %49 · %38 · %30 | %37 · **+1** (z +0.7) | %2.59 / %1.41 (her an %2.48) | %1.38 | 29.7 M $ | %0.37 |
| long trap → short · **scalp trap** (%50–80) | 319 | %49 · %42 · %31 | %38 · **+4** (z +1.4) | %2.70 / %1.32 (her an %2.53) | %1.38 | 120.5 M $ | %1.74 |
| long trap → short · **standart trap** (%80–95) | 78 | %51 · %35 · %27 | %36 · **-1** (z -0.3) | %2.91 / %1.35 (her an %2.36) | %1.38 | 264.8 M $ | %3.68 |
| long trap → short · **whale trap** (≥ %95) | 12 | %58 · %33 · %33 | %37 · **-3** (z -0.2) | %3.90 / %1.89 (her an %2.60) | %1.38 | 353.1 M $ | %5.61 |

**son yıl**

| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |
|---|---|---|---|---|---|---|---|
| short trap → long · küçük (< %50) | 304 | %49 · %37 · %28 | %36 · **+1** (z +0.4) | %2.43 / %1.43 (her an %2.20) | %1.37 | 32.9 M $ | %0.40 |
| short trap → long · **scalp trap** (%50–80) | 187 | %52 · %39 · %30 | %35 · **+4** (z +1.1) | %2.25 / %1.51 (her an %2.12) | %1.35 | 143.0 M $ | %1.95 |
| short trap → long · **standart trap** (%80–95) | 60 | %42 · %28 · %20 | %37 · **-8** (z -1.4) | %1.73 / %1.18 (her an %2.30) | %1.38 | 286.5 M $ | %3.69 |
| short trap → long · **whale trap** (≥ %95) | 7 | %43 · %29 · %14 | %31 · **-2** (z -0.1) | %1.52 / %0.87 (her an %1.89) | %1.39 | 424.8 M $ | %5.93 |
| long trap → short · küçük (< %50) | 351 | %53 · %43 · %35 | %39 · **+4** (z +1.4) | %2.80 / %1.57 (her an %2.55) | %1.36 | 30.5 M $ | %0.34 |
| long trap → short · **scalp trap** (%50–80) | 144 | %47 · %33 · %27 | %38 · **-5** (z -1.2) | %2.70 / %1.30 (her an %2.55) | %1.40 | 138.7 M $ | %1.92 |
| long trap → short · **standart trap** (%80–95) | 48 | %52 · %40 · %25 | %36 · **+4** (z +0.5) | %2.17 / %1.48 (her an %2.32) | %1.37 | 269.1 M $ | %3.70 |
| long trap → short · **whale trap** (≥ %95) | 9 | %44 · %33 · %22 | %38 · **-4** (z -0.3) | %2.22 / %0.65 (her an %2.55) | %1.40 | 481.8 M $ | %5.81 |

## 2. Binance + Bybit OI (araştırma yılları)

Eşikler (kendi keşfinden): scalp ≥ %1.12, standart ≥ %2.94, whale ≥ %5.24.

### Kategori kategori

**keşif (araştırmanın ilk 2 yılı)**

| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |
|---|---|---|---|---|---|---|---|
| short trap → long · küçük (< %50) | 395 | %51 · %37 · %29 | %40 · **-3** (z -1.3) | %2.50 / %1.45 (her an %2.65) | %1.39 | 49.5 M $ | %0.34 |
| short trap → long · **scalp trap** (%50–80) | 432 | %53 · %42 · %32 | %40 · **+2** (z +1.0) | %2.73 / %1.57 (her an %2.59) | %1.35 | 230.6 M $ | %1.97 |
| short trap → long · **standart trap** (%80–95) | 322 | %51 · %41 · %33 | %40 · **+1** (z +0.4) | %2.55 / %1.53 (her an %2.65) | %1.37 | 440.2 M $ | %3.93 |
| short trap → long · **whale trap** (≥ %95) | 122 | %52 · %44 · %34 | %41 · **+4** (z +0.8) | %2.85 / %1.81 (her an %2.70) | %1.41 | 628.2 M $ | %6.22 |
| long trap → short · küçük (< %50) | 830 | %46 · %37 · %28 | %38 · **-0** (z -0.2) | %2.40 / %1.16 (her an %2.52) | %1.37 | 43.2 M $ | %0.30 |
| long trap → short · **scalp trap** (%50–80) | 303 | %50 · %38 · %32 | %38 · **-0** (z -0.0) | %2.79 / %1.42 (her an %2.53) | %1.40 | 194.2 M $ | %1.59 |
| long trap → short · **standart trap** (%80–95) | 46 | %57 · %46 · %37 | %39 · **+6** (z +0.9) | %3.61 / %1.74 (her an %2.56) | %1.41 | 426.0 M $ | %3.47 |
| long trap → short · **whale trap** (≥ %95) | 1 | %0 · %0 · %0 | %40 · **-40** (z -0.8) | %1.44 / %1.44 (her an %1.90) | %1.51 | 366.1 M $ | %5.69 |

**son yıl**

| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |
|---|---|---|---|---|---|---|---|
| short trap → long · küçük (< %50) | 280 | %48 · %35 · %26 | %35 · **+0** (z +0.0) | %2.28 / %1.25 (her an %2.11) | %1.36 | 48.2 M $ | %0.38 |
| short trap → long · **scalp trap** (%50–80) | 208 | %42 · %33 · %22 | %36 · **-3** (z -1.0) | %2.03 / %0.89 (her an %2.20) | %1.35 | 211.4 M $ | %1.83 |
| short trap → long · **standart trap** (%80–95) | 59 | %51 · %47 · %41 | %37 · **+10** (z +1.6) | %2.52 / %1.77 (her an %2.34) | %1.36 | 417.6 M $ | %3.49 |
| short trap → long · **whale trap** (≥ %95) | 5 | %0 · %0 · %0 | %29 · **-29** (z -1.4) | %0.58 / %0.62 (her an %2.18) | %1.46 | 581.0 M $ | %5.58 |
| long trap → short · küçük (< %50) | 329 | %53 · %43 · %34 | %39 · **+4** (z +1.5) | %2.73 / %1.64 (her an %2.50) | %1.36 | 42.9 M $ | %0.29 |
| long trap → short · **scalp trap** (%50–80) | 155 | %50 · %41 · %33 | %39 · **+2** (z +0.5) | %2.96 / %1.38 (her an %2.60) | %1.39 | 203.9 M $ | %1.71 |
| long trap → short · **standart trap** (%80–95) | 45 | %62 · %44 · %36 | %39 · **+5** (z +0.7) | %2.95 / %1.78 (her an %2.49) | %1.38 | 430.6 M $ | %3.62 |
| long trap → short · **whale trap** (≥ %95) | 13 | %38 · %23 · %23 | %33 · **-10** (z -0.8) | %1.72 / %0.88 (her an %2.29) | %1.28 | 742.8 M $ | %6.48 |

## 3. Duyarlılık (Binance; scalp ve üstü birlikte, eşikler her çeşidin kendi keşfinden)

| çeşit | dönem | yön | trap | 1R · 1,5R · 2R | her an · fark | tepki ort. / ortanca | stop | ort. sıkışan | OI payı |
|---|---|---|---|---|---|---|---|---|---|
| bölge %2,5, ömür 14 gün (ana) | eski veri | short trap → long | 1576 | %50 · %40 · %33 | %38 · **+2** (z +1.6) | %3.31 / %1.48 (her an %3.06) | %1.41 | 89.1 M $ | %3.44 |
| bölge %2,5, ömür 14 gün (ana) | eski veri | long trap → short | 1328 | %48 · %38 · %30 | %37 · **+1** (z +0.8) | %3.18 / %1.43 (her an %2.89) | %1.45 | 79.3 M $ | %2.94 |
| bölge %2,5, ömür 14 gün (ana) | keşif | short trap → long | 823 | %52 · %40 · %34 | %39 · **+1** (z +0.6) | %2.63 / %1.54 (her an %2.60) | %1.38 | 209.4 M $ | %2.95 |
| bölge %2,5, ömür 14 gün (ana) | keşif | long trap → short | 409 | %50 · %40 · %31 | %38 · **+3** (z +1.1) | %2.78 / %1.39 (her an %2.50) | %1.38 | 154.9 M $ | %1.98 |
| bölge %2,5, ömür 14 gün (ana) | son yıl | short trap → long | 254 | %49 · %36 · %28 | %35 · **+1** (z +0.3) | %2.10 / %1.39 (her an %2.16) | %1.36 | 184.6 M $ | %2.27 |
| bölge %2,5, ömür 14 gün (ana) | son yıl | long trap → short | 201 | %48 · %35 · %26 | %38 · **-3** (z -0.9) | %2.55 / %1.35 (her an %2.49) | %1.40 | 185.2 M $ | %2.26 |
| bölge %2 | eski veri | short trap → long | 1889 | %49 · %38 · %32 | %39 · **-1** (z -0.9) | %2.92 / %1.19 (her an %2.84) | %1.16 | 78.0 M $ | %3.01 |
| bölge %2 | eski veri | long trap → short | 1607 | %48 · %38 · %32 | %38 · **+0** (z +0.2) | %2.88 / %1.22 (her an %2.61) | %1.19 | 70.4 M $ | %2.63 |
| bölge %2 | keşif | short trap → long | 996 | %50 · %40 · %34 | %41 · **-1** (z -0.6) | %2.35 / %1.20 (her an %2.42) | %1.12 | 184.5 M $ | %2.57 |
| bölge %2 | keşif | long trap → short | 519 | %47 · %39 · %30 | %39 · **+0** (z +0.0) | %2.47 / %1.02 (her an %2.32) | %1.13 | 139.6 M $ | %1.81 |
| bölge %2 | son yıl | short trap → long | 313 | %50 · %36 · %29 | %38 · **-2** (z -0.8) | %2.02 / %1.19 (her an %2.02) | %1.11 | 163.1 M $ | %2.03 |
| bölge %2 | son yıl | long trap → short | 252 | %54 · %40 · %33 | %40 · **+0** (z +0.0) | %2.55 / %1.29 (her an %2.35) | %1.12 | 162.6 M $ | %1.89 |
| bölge %3 | eski veri | short trap → long | 1383 | %50 · %38 · %32 | %37 · **+1** (z +0.4) | %3.57 / %1.74 (her an %3.33) | %1.66 | 97.4 M $ | %3.73 |
| bölge %3 | eski veri | long trap → short | 1152 | %48 · %36 · %28 | %35 · **+1** (z +0.9) | %3.34 / %1.64 (her an %3.04) | %1.71 | 86.8 M $ | %3.24 |
| bölge %3 | keşif | short trap → long | 702 | %50 · %40 · %32 | %38 · **+2** (z +1.0) | %2.79 / %1.68 (her an %2.79) | %1.63 | 228.7 M $ | %3.18 |
| bölge %3 | keşif | long trap → short | 343 | %48 · %38 · %32 | %37 · **+2** (z +0.7) | %3.06 / %1.67 (her an %2.69) | %1.67 | 166.8 M $ | %2.13 |
| bölge %3 | son yıl | short trap → long | 216 | %46 · %32 · %21 | %33 · **-1** (z -0.3) | %2.13 / %1.52 (her an %2.36) | %1.62 | 192.3 M $ | %2.34 |
| bölge %3 | son yıl | long trap → short | 173 | %48 · %35 · %24 | %39 · **-3** (z -0.9) | %2.94 / %1.62 (her an %2.76) | %1.64 | 193.9 M $ | %2.31 |
| ömür 7 gün | eski veri | short trap → long | 1543 | %49 · %39 · %33 | %38 · **+1** (z +0.8) | %3.32 / %1.40 (her an %3.09) | %1.41 | 63.9 M $ | %2.46 |
| ömür 7 gün | eski veri | long trap → short | 1324 | %47 · %38 · %30 | %37 · **+1** (z +0.8) | %3.19 / %1.39 (her an %2.89) | %1.44 | 59.2 M $ | %2.28 |
| ömür 7 gün | keşif | short trap → long | 765 | %52 · %39 · %33 | %39 · **+0** (z +0.1) | %2.61 / %1.51 (her an %2.60) | %1.39 | 152.5 M $ | %2.15 |
| ömür 7 gün | keşif | long trap → short | 454 | %50 · %40 · %31 | %38 · **+3** (z +1.1) | %2.78 / %1.41 (her an %2.48) | %1.38 | 118.6 M $ | %1.54 |
| ömür 7 gün | son yıl | short trap → long | 236 | %49 · %36 · %28 | %37 · **-1** (z -0.2) | %2.09 / %1.39 (her an %2.24) | %1.37 | 142.0 M $ | %1.67 |
| ömür 7 gün | son yıl | long trap → short | 203 | %50 · %37 · %30 | %40 · **-3** (z -0.8) | %2.81 / %1.42 (her an %2.61) | %1.40 | 140.7 M $ | %1.75 |
| ömür 30 gün | eski veri | short trap → long | 1655 | %50 · %40 · %33 | %38 · **+2** (z +1.7) | %3.36 / %1.50 (her an %3.10) | %1.42 | 129.1 M $ | %5.07 |
| ömür 30 gün | eski veri | long trap → short | 1305 | %47 · %38 · %30 | %37 · **+1** (z +0.9) | %3.11 / %1.41 (her an %2.86) | %1.44 | 112.2 M $ | %4.06 |
| ömür 30 gün | keşif | short trap → long | 915 | %51 · %40 · %34 | %40 · **+0** (z +0.0) | %2.63 / %1.49 (her an %2.64) | %1.37 | 300.0 M $ | %4.35 |
| ömür 30 gün | keşif | long trap → short | 324 | %51 · %40 · %30 | %38 · **+2** (z +0.8) | %2.89 / %1.50 (her an %2.54) | %1.37 | 207.2 M $ | %2.65 |
| ömür 30 gün | son yıl | short trap → long | 290 | %48 · %36 · %28 | %36 · **-1** (z -0.3) | %2.17 / %1.31 (her an %2.22) | %1.36 | 264.4 M $ | %3.15 |
| ömür 30 gün | son yıl | long trap → short | 188 | %49 · %37 · %27 | %39 · **-3** (z -0.7) | %2.56 / %1.36 (her an %2.46) | %1.37 | 256.6 M $ | %3.12 |
