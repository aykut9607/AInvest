# Adım 37: trap ölçümü, Bybit BTCUSD.P (kendi mumu, kendi akışı, kendi OI'si)

.\venv\Scripts\python.exe -m signals.sources.step37_traps_bybit -> signals/reports/adim37-trap-bybit.md

Hücreler Adım 36 ile aynı: başarı = stoptan (bölge ortası) önce hedef, 3 gün; 'her an' = aynı dönemden rastgele 20 an, aynı yön ve stop yüzdesi; fark = trap − her an (puan). Tepki = stoptan önceki en büyük lehte hareket (%).

Kategori eşikleri (keşif, Bybit OI payı): scalp ≥ %1.20, standart ≥ %3.74, whale ≥ %7.19. Trap sayısı: 3568.

## 1. Bölge %2,5, ömür 14 gün

### Kategori kategori

**keşif (araştırmanın ilk 2 yılı)**

| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |
|---|---|---|---|---|---|---|---|
| short trap → long · küçük (< %50) | 474 | %50 · %41 · %33 | %39 · **+3** (z +1.3) | %2.72 / %1.40 (her an %2.59) | %1.38 | 5.0 M $ | %0.42 |
| short trap → long · **scalp trap** (%50–80) | 447 | %51 · %39 · %32 | %38 · **+1** (z +0.4) | %2.60 / %1.52 (her an %2.56) | %1.37 | 27.9 M $ | %2.31 |
| short trap → long · **standart trap** (%80–95) | 261 | %49 · %38 · %31 | %39 · **-1** (z -0.5) | %2.43 / %1.38 (her an %2.59) | %1.37 | 63.5 M $ | %4.93 |
| short trap → long · **whale trap** (≥ %95) | 87 | %45 · %33 · %29 | %39 · **-5** (z -1.0) | %2.59 / %1.01 (her an %2.54) | %1.36 | 118.6 M $ | %8.80 |
| long trap → short · küçük (< %50) | 760 | %49 · %38 · %31 | %38 · **-0** (z -0.1) | %2.54 / %1.30 (her an %2.55) | %1.37 | 4.2 M $ | %0.25 |
| long trap → short · **scalp trap** (%50–80) | 294 | %50 · %37 · %32 | %39 · **-1** (z -0.5) | %2.74 / %1.43 (her an %2.65) | %1.38 | 24.7 M $ | %2.13 |
| long trap → short · **standart trap** (%80–95) | 109 | %55 · %47 · %39 | %38 · **+9** (z +2.0) | %3.02 / %1.71 (her an %2.54) | %1.41 | 56.9 M $ | %5.03 |
| long trap → short · **whale trap** (≥ %95) | 37 | %59 · %43 · %35 | %38 · **+5** (z +0.7) | %3.06 / %1.98 (her an %2.57) | %1.48 | 91.1 M $ | %9.60 |

**son yıl**

| grup | trap | 1R · 1,5R · 2R başarı | her an (1,5R) · fark | tepki ort. / ortanca | stop (ortanca) | ort. sıkışan | OI payı (ortanca) |
|---|---|---|---|---|---|---|---|
| short trap → long · küçük (< %50) | 264 | %47 · %36 · %27 | %34 · **+2** (z +0.7) | %2.19 / %1.32 (her an %2.13) | %1.38 | 2.5 M $ | %0.40 |
| short trap → long · **scalp trap** (%50–80) | 186 | %48 · %36 · %27 | %35 · **+1** (z +0.3) | %2.36 / %1.26 (her an %2.19) | %1.36 | 12.0 M $ | %2.15 |
| short trap → long · **standart trap** (%80–95) | 91 | %47 · %33 · %24 | %33 · **+0** (z +0.0) | %2.22 / %1.30 (her an %2.10) | %1.35 | 25.7 M $ | %4.91 |
| short trap → long · **whale trap** (≥ %95) | 18 | %28 · %22 · %22 | %36 · **-14** (z -1.2) | %1.63 / %1.15 (her an %2.49) | %1.32 | 55.3 M $ | %8.23 |
| long trap → short · küçük (< %50) | 331 | %47 · %36 · %31 | %40 · **-4** (z -1.4) | %2.52 / %1.31 (her an %2.58) | %1.36 | 2.1 M $ | %0.29 |
| long trap → short · **scalp trap** (%50–80) | 143 | %48 · %38 · %32 | %41 · **-3** (z -0.7) | %2.83 / %1.46 (her an %2.67) | %1.38 | 11.4 M $ | %2.02 |
| long trap → short · **standart trap** (%80–95) | 50 | %64 · %46 · %38 | %40 · **+6** (z +0.8) | %2.84 / %1.97 (her an %2.56) | %1.36 | 27.4 M $ | %4.80 |
| long trap → short · **whale trap** (≥ %95) | 12 | %50 · %33 · %25 | %45 · **-12** (z -0.8) | %2.00 / %1.29 (her an %2.74) | %1.33 | 60.3 M $ | %8.80 |

## 2. Bölge genişliği (scalp ve üstü birlikte, eşikler kendi keşfinden)

| bölge | dönem | yön | trap | 1R · 1,5R · 2R | her an · fark | tepki ort. / ortanca | stop | ort. sıkışan | OI payı |
|---|---|---|---|---|---|---|---|---|---|
| %2,5 (ana) | keşif | short trap → long | 795 | %50 · %38 · %31 | %39 · **-1** (z -0.3) | %2.55 / %1.41 (her an %2.57) | %1.37 | 49.5 M $ | %3.43 |
| %2,5 (ana) | keşif | long trap → short | 440 | %52 · %40 · %34 | %38 · **+2** (z +0.7) | %2.84 / %1.52 (her an %2.62) | %1.39 | 38.3 M $ | %2.71 |
| %2,5 (ana) | son yıl | short trap → long | 295 | %46 · %34 · %26 | %34 · **-0** (z -0.0) | %2.27 / %1.27 (her an %2.18) | %1.36 | 18.9 M $ | %2.93 |
| %2,5 (ana) | son yıl | long trap → short | 205 | %52 · %40 · %33 | %41 · **-1** (z -0.4) | %2.78 / %1.61 (her an %2.65) | %1.38 | 18.2 M $ | %2.58 |
| %2 | keşif | short trap → long | 943 | %50 · %39 · %33 | %40 · **-1** (z -0.4) | %2.45 / %1.22 (her an %2.40) | %1.12 | 44.1 M $ | %2.97 |
| %2 | keşif | long trap → short | 534 | %50 · %37 · %32 | %39 · **-1** (z -0.6) | %2.45 / %1.15 (her an %2.36) | %1.13 | 34.8 M $ | %2.60 |
| %2 | son yıl | short trap → long | 352 | %44 · %35 · %29 | %37 · **-2** (z -0.6) | %2.08 / %0.95 (her an %1.96) | %1.11 | 17.6 M $ | %2.79 |
| %2 | son yıl | long trap → short | 240 | %50 · %42 · %33 | %39 · **+2** (z +0.8) | %2.57 / %1.16 (her an %2.35) | %1.14 | 16.3 M $ | %2.24 |
| %3 | keşif | short trap → long | 692 | %48 · %37 · %30 | %37 · **+0** (z +0.1) | %2.75 / %1.55 (her an %2.75) | %1.62 | 53.8 M $ | %3.72 |
| %3 | keşif | long trap → short | 369 | %49 · %38 · %30 | %37 · **+1** (z +0.6) | %2.88 / %1.71 (her an %2.72) | %1.65 | 40.7 M $ | %2.92 |
| %3 | son yıl | short trap → long | 261 | %46 · %33 · %23 | %31 · **+2** (z +0.7) | %2.33 / %1.48 (her an %2.31) | %1.63 | 19.8 M $ | %3.22 |
| %3 | son yıl | long trap → short | 166 | %49 · %39 · %27 | %39 · **+0** (z +0.1) | %2.95 / %1.82 (her an %2.72) | %1.63 | 19.2 M $ | %2.85 |
