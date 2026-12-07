# SFP ve S/R flip backtesti (BYBIT:BTCUSD.P, 27.11.2023 – 27.11.2026)

Seviye = 1h / 4h / 1d / 1w ve işlem diliminin kendi pivotları (5 sol 5 sağ, 5. mumun kapanışında bilinir) ve zigzag uçları (onaylandığı kapanışta bilinir). İşlem diliminde, kapanışlarla: yaklaşma = fitil seviyenin 0,3 ATR yakınına geldi; test (değmeden) = değmeden içeride kapattı; SFP fitil = fitille geçti, içeride kapattı; SFP 2 mum = dışarıda kapattı, sonraki içeride; kırılım = iki kapanış dışarıda → seviye döner (S/R flip) ve aynı kurallar diğer taraftan; flip iki kapanışla geri kırılırsa ölür. Bir olaydan sonra seviye, fiyat X/2 % uzaklaşınca ya da dışarıda kapanınca yeniden sayılır. Seviye ömrü kendi diliminin 300 mumu. Her karar yalnız kapanmış mumlarla verilir.

## 1. Gerçek tepe ve diplerde

Tepe/dip = zigzag ucu (1h %3 … 1w %20). 'olay' = o mum bir olayın mumu (yaklaşma mumu veya SFP'nin dönüş mumu). Referans = o dilimde yeni tepe (dip) yapan sıradan mumlar. Kat = tepelerdeki oran / referanstaki oran (1 = ayırt etmiyor).

### N.U (tepeler)

| Dilim | tepe/dip | herhangi olay | referans | kat | seviye SFP (fitil + 2 mum) | S/R flip (hepsi) | seviye test (değmeden) |
|---|---|---|---|---|---|---|---|
| 1h | 379 | %46 | %19 | 2.37 | %28 / %7 (4.06) | %17 / %11 (1.58) | %13 / %4 (3.01) |
| 2h | 221 | %58 | %29 | 1.97 | %35 / %11 (3.25) | %25 / %17 (1.49) | %18 / %8 (2.35) |
| 4h | 133 | %65 | %44 | 1.46 | %44 / %18 (2.37) | %32 / %26 (1.25) | %20 / %14 (1.43) |
| 6h | 87 | %74 | %54 | 1.36 | %53 / %25 (2.11) | %44 / %34 (1.29) | %22 / %17 (1.29) |
| 8h | 68 | %68 | %59 | 1.15 | %50 / %28 (1.81) | %40 / %38 (1.05) | %21 / %19 (1.06) |
| 12h | 53 | %62 | %40 | 1.55 | %28 / %16 (1.82) | %38 / %23 (1.67) | %17 / %13 (1.29) |
| 1d | 38 | %66 | %55 | 1.20 | %42 / %23 (1.83) | %39 / %33 (1.18) | %16 / %19 (0.82) |
| 3d | 14 | %79 | %50 | 1.58 | %36 / %17 (2.11) | %50 / %27 (1.84) | %7 / %20 (0.36) |
| 1w | 10 | %70 | %57 | 1.22 | %50 / %25 (2.00) | %30 / %24 (1.26) | %10 / %29 (0.35) |

#### N.U: dallar (1h … 1w toplam, en az 30 tepe/dip)

| dal | tepe/dip | tepelerde | referansta | kat |
|---|---|---|---|---|
| seviye · SFP fitil → 4h salınım | 57 | %6 | %1 | **5.89** |
| seviye · SFP fitil → orta (0,3–1 ATR) | 101 | %10 | %2 | **5.88** |
| seviye · SFP 2 mum → 1d pivot | 33 | %3 | %1 | **5.54** |
| seviye · SFP fitil → 1h salınım | 83 | %8 | %2 | **5.33** |
| seviye · SFP 2 mum → derin (≥1 ATR) | 94 | %9 | %2 | **5.30** |
| seviye · SFP 2 mum → 4h salınım | 44 | %4 | %1 | **5.09** |
| seviye · SFP 2 mum → 1h salınım | 74 | %7 | %2 | **4.80** |
| S/R flip · SFP fitil → >20 mumda döndü | 72 | %7 | %2 | **4.57** |
| seviye · SFP fitil → 4h pivot | 93 | %9 | %2 | **4.46** |
| seviye · SFP fitil → 1. test | 162 | %16 | %4 | **4.38** |
| S/R flip · SFP 2 mum → derin (≥1 ATR) | 44 | %4 | %1 | **4.34** |
| S/R flip · test (değmeden) → 1d pivot | 31 | %3 | %1 | **4.14** |
| seviye · SFP fitil → 1h pivot | 146 | %15 | %4 | **3.97** |
| seviye · SFP fitil | 184 | %18 | %5 | **3.83** |
| S/R flip · SFP 2 mum → 4h salınım | 32 | %3 | %1 | **3.70** |
| S/R flip · SFP fitil → 3.+ test | 34 | %3 | %1 | **3.68** |
| S/R flip · SFP fitil → orta (0,3–1 ATR) | 62 | %6 | %2 | **3.60** |
| seviye · SFP 2 mum → 4h pivot | 102 | %10 | %3 | **3.58** |
| seviye · SFP 2 mum → 2h pivot | 30 | %3 | %1 | **3.55** |
| seviye · SFP fitil → 2. test | 49 | %5 | %1 | **3.37** |
| S/R flip · test (değmeden) → 4h salınım | 41 | %4 | %1 | **3.33** |
| S/R flip · SFP 2 mum → >20 mumda döndü | 57 | %6 | %2 | **3.24** |
| S/R flip · SFP fitil → 4h pivot | 72 | %7 | %2 | **3.23** |
| seviye · SFP 2 mum → 2. test | 107 | %11 | %3 | **3.21** |
| seviye · SFP 2 mum → 3.+ test | 63 | %6 | %2 | **3.16** |
| S/R flip · SFP 2 mum → 1h salınım | 38 | %4 | %1 | **3.08** |
| S/R flip · SFP 2 mum → güçlü kırılım (≥1 ATR) | 69 | %7 | %2 | **2.95** |
| S/R flip · SFP fitil → 2. test | 40 | %4 | %1 | **2.92** |
| seviye · SFP fitil → sığ (<0,3 ATR) | 100 | %10 | %3 | **2.85** |
| seviye · SFP 2 mum → 1. test | 157 | %16 | %6 | **2.82** |
| S/R flip · test (değmeden) → >20 mumda döndü | 75 | %7 | %3 | **2.81** |
| S/R flip · SFP fitil → güçlü kırılım (≥1 ATR) | 63 | %6 | %2 | **2.74** |
| seviye · SFP 2 mum | 232 | %23 | %9 | **2.66** |
| seviye · test (değmeden) → 1h salınım | 73 | %7 | %3 | **2.60** |
| S/R flip · SFP 2 mum → 3.+ test | 64 | %6 | %3 | **2.54** |
| S/R flip · SFP 2 mum → 4h pivot | 65 | %6 | %3 | **2.53** |
| seviye · SFP 2 mum → orta (0,3–1 ATR) | 155 | %15 | %6 | **2.45** |
| seviye · SFP 2 mum → 1h pivot | 178 | %18 | %7 | **2.41** |
| S/R flip · SFP fitil → 4–20 mumda döndü | 42 | %4 | %2 | **2.35** |
| S/R flip · test (değmeden) → güçlü kırılım (≥1 ATR) | 96 | %10 | %4 | **2.29** |
| S/R flip · SFP fitil → orta kırılım (0,3–1 ATR) | 64 | %6 | %3 | **2.26** |
| S/R flip · test (değmeden) → 4h pivot | 74 | %7 | %3 | **2.18** |
| seviye · test (değmeden) → 4h pivot | 77 | %8 | %4 | **2.15** |
| seviye · test (değmeden) → 4h salınım | 38 | %4 | %2 | **2.14** |
| S/R flip · SFP fitil | 123 | %12 | %6 | **2.01** |
| seviye · test (değmeden) → 1. test | 131 | %13 | %7 | **1.94** |
| S/R flip · SFP 2 mum → 4–20 mumda döndü | 60 | %6 | %3 | **1.91** |
| seviye · test (değmeden) → 1h pivot | 128 | %13 | %7 | **1.89** |
| seviye · test (değmeden) | 167 | %17 | %9 | **1.87** |
| seviye · test (değmeden) → değmeden | 167 | %17 | %9 | **1.87** |
| S/R flip · SFP fitil → 1h pivot | 90 | %9 | %5 | **1.84** |
| seviye · test (değmeden) → 2. test | 42 | %4 | %2 | **1.84** |
| herhangi olay | 575 | %57 | %31 | **1.83** |
| S/R flip · test (değmeden) → 1. test | 93 | %9 | %5 | **1.72** |
| S/R flip · SFP 2 mum | 123 | %12 | %7 | **1.71** |
| S/R flip · SFP fitil → sığ (<0,3 ATR) | 81 | %8 | %5 | **1.65** |
| S/R flip · test (değmeden) | 147 | %15 | %9 | **1.61** |
| S/R flip · test (değmeden) → değmeden | 147 | %15 | %9 | **1.61** |
| S/R flip · SFP 2 mum → orta (0,3–1 ATR) | 79 | %8 | %5 | **1.57** |
| S/R flip · SFP 2 mum → orta kırılım (0,3–1 ATR) | 57 | %6 | %4 | **1.57** |
| S/R flip · test (değmeden) → 4–20 mumda döndü | 58 | %6 | %4 | **1.56** |
| S/R flip · SFP 2 mum → 2. test | 52 | %5 | %3 | **1.53** |
| S/R flip · SFP fitil → 1. test | 62 | %6 | %4 | **1.51** |
| S/R flip · SFP 2 mum → 1h pivot | 84 | %8 | %6 | **1.46** |
| S/R flip · test (değmeden) → 2. test | 33 | %3 | %2 | **1.43** |
| S/R flip · test (değmeden) → 1h pivot | 83 | %8 | %7 | **1.17** |
| S/R flip · test (değmeden) → orta kırılım (0,3–1 ATR) | 44 | %4 | %4 | **1.00** |

### P.U (dipler)

| Dilim | tepe/dip | herhangi olay | referans | kat | seviye SFP (fitil + 2 mum) | S/R flip (hepsi) | seviye test (değmeden) |
|---|---|---|---|---|---|---|---|
| 1h | 380 | %62 | %21 | 3.00 | %43 / %8 (5.58) | %24 / %11 (2.16) | %16 / %5 (3.01) |
| 2h | 221 | %72 | %33 | 2.17 | %51 / %13 (3.89) | %34 / %19 (1.77) | %24 / %9 (2.55) |
| 4h | 133 | %77 | %48 | 1.60 | %58 / %21 (2.82) | %41 / %30 (1.38) | %24 / %15 (1.64) |
| 6h | 88 | %82 | %56 | 1.45 | %64 / %25 (2.53) | %48 / %36 (1.34) | %30 / %19 (1.52) |
| 8h | 69 | %86 | %63 | 1.35 | %74 / %32 (2.28) | %57 / %41 (1.37) | %36 / %22 (1.63) |
| 12h | 54 | %70 | %48 | 1.47 | %54 / %20 (2.75) | %37 / %28 (1.34) | %28 / %18 (1.53) |
| 1d | 38 | %82 | %65 | 1.25 | %68 / %32 (2.13) | %47 / %40 (1.17) | %26 / %28 (0.94) |
| 3d | 14 | %64 | %55 | 1.17 | %57 / %25 (2.24) | %43 / %36 (1.20) | %7 / %21 (0.34) |
| 1w | 10 | %80 | %75 | 1.07 | %70 / %38 (1.83) | %50 / %44 (1.13) | %10 / %38 (0.26) |

#### P.U: dallar (1h … 1w toplam, en az 30 tepe/dip)

| dal | tepe/dip | tepelerde | referansta | kat |
|---|---|---|---|---|
| seviye · SFP fitil → derin (≥1 ATR) | 85 | %8 | %1 | **13.73** |
| S/R flip · SFP fitil → derin (≥1 ATR) | 51 | %5 | %0 | **11.49** |
| seviye · SFP fitil → 2h salınım | 30 | %3 | %0 | **9.51** |
| seviye · SFP 2 mum → 1d salınım | 54 | %5 | %1 | **9.13** |
| seviye · SFP fitil → 1d salınım | 69 | %7 | %1 | **8.09** |
| seviye · SFP 2 mum → derin (≥1 ATR) | 179 | %18 | %2 | **7.77** |
| seviye · SFP fitil → 4h salınım | 109 | %11 | %1 | **7.55** |
| seviye · SFP fitil → 1d pivot | 92 | %9 | %1 | **7.29** |
| seviye · SFP 2 mum → 1d pivot | 63 | %6 | %1 | **7.26** |
| seviye · SFP 2 mum → 4h salınım | 87 | %9 | %1 | **7.09** |
| seviye · SFP fitil → orta (0,3–1 ATR) | 187 | %19 | %3 | **6.60** |
| seviye · SFP 2 mum → 1h salınım | 112 | %11 | %2 | **6.02** |
| S/R flip · SFP 2 mum → derin (≥1 ATR) | 92 | %9 | %2 | **5.94** |
| seviye · SFP fitil → 2. test | 121 | %12 | %2 | **5.85** |
| seviye · SFP fitil → 3.+ test | 90 | %9 | %2 | **5.74** |
| seviye · SFP fitil → 2h pivot | 43 | %4 | %1 | **5.66** |
| seviye · SFP fitil → 1h salınım | 106 | %11 | %2 | **5.36** |
| seviye · SFP fitil → 1. test | 246 | %24 | %5 | **5.29** |
| seviye · SFP fitil → 4h pivot | 159 | %16 | %3 | **5.28** |
| seviye · SFP fitil | 313 | %31 | %6 | **4.93** |
| seviye · SFP 2 mum → 3.+ test | 126 | %13 | %3 | **4.77** |
| S/R flip · SFP fitil → >20 mumda döndü | 120 | %12 | %3 | **4.74** |
| seviye · SFP 2 mum → 2. test | 156 | %15 | %3 | **4.65** |
| S/R flip · SFP 2 mum → >20 mumda döndü | 107 | %11 | %2 | **4.57** |
| seviye · SFP 2 mum → 4h pivot | 157 | %16 | %3 | **4.53** |
| S/R flip · SFP fitil → 3.+ test | 61 | %6 | %1 | **4.41** |
| seviye · SFP fitil → 1h pivot | 194 | %19 | %4 | **4.36** |
| seviye · SFP 2 mum → 2h pivot | 41 | %4 | %1 | **3.99** |
| S/R flip · SFP 2 mum → güçlü kırılım (≥1 ATR) | 89 | %9 | %2 | **3.91** |
| seviye · SFP fitil → sığ (<0,3 ATR) | 153 | %15 | %4 | **3.62** |
| S/R flip · SFP fitil → 1h salınım | 53 | %5 | %2 | **3.42** |
| seviye · test (değmeden) → 4h salınım | 69 | %7 | %2 | **3.40** |
| seviye · SFP 2 mum | 311 | %31 | %9 | **3.36** |
| S/R flip · SFP 2 mum → 1h salınım | 50 | %5 | %2 | **3.24** |
| S/R flip · SFP 2 mum → 3.+ test | 85 | %8 | %3 | **3.14** |
| S/R flip · SFP fitil → güçlü kırılım (≥1 ATR) | 91 | %9 | %3 | **3.11** |
| seviye · SFP 2 mum → 1. test | 173 | %17 | %6 | **3.10** |
| S/R flip · test (değmeden) → >20 mumda döndü | 100 | %10 | %3 | **3.09** |
| seviye · SFP 2 mum → 1h pivot | 227 | %23 | %8 | **2.95** |
| seviye · test (değmeden) → 2. test | 84 | %8 | %3 | **2.92** |
| S/R flip · SFP fitil → 2. test | 51 | %5 | %2 | **2.90** |
| seviye · test (değmeden) → 1d pivot | 39 | %4 | %1 | **2.85** |
| seviye · test (değmeden) → 2h pivot | 33 | %3 | %1 | **2.73** |
| seviye · test (değmeden) → 1h salınım | 77 | %8 | %3 | **2.62** |
| seviye · SFP 2 mum → orta (0,3–1 ATR) | 165 | %16 | %6 | **2.53** |
| seviye · test (değmeden) → 4h pivot | 108 | %11 | %4 | **2.46** |
| S/R flip · SFP fitil → orta (0,3–1 ATR) | 58 | %6 | %2 | **2.34** |
| S/R flip · SFP 2 mum → 4h pivot | 59 | %6 | %3 | **2.19** |
| S/R flip · SFP 2 mum | 165 | %16 | %8 | **2.15** |
| seviye · test (değmeden) | 223 | %22 | %10 | **2.13** |
| seviye · test (değmeden) → değmeden | 223 | %22 | %10 | **2.13** |
| herhangi olay | 715 | %71 | %34 | **2.09** |
| S/R flip · SFP fitil | 153 | %15 | %8 | **2.00** |
| S/R flip · test (değmeden) → 3.+ test | 36 | %4 | %2 | **1.99** |
| S/R flip · test (değmeden) → güçlü kırılım (≥1 ATR) | 75 | %7 | %4 | **1.99** |
| S/R flip · SFP fitil → zayıf kırılım (<0,3 ATR) | 37 | %4 | %2 | **1.96** |
| seviye · test (değmeden) → 1. test | 139 | %14 | %7 | **1.95** |
| seviye · test (değmeden) → 1h pivot | 146 | %14 | %8 | **1.92** |
| S/R flip · SFP fitil → 4h pivot | 50 | %5 | %3 | **1.81** |
| S/R flip · SFP 2 mum → 2. test | 63 | %6 | %4 | **1.75** |
| S/R flip · SFP fitil → 4–20 mumda döndü | 36 | %4 | %2 | **1.74** |
| S/R flip · SFP fitil → 1h pivot | 97 | %10 | %6 | **1.72** |
| S/R flip · SFP 2 mum → 1. test | 32 | %3 | %2 | **1.72** |
| S/R flip · SFP 2 mum → orta kırılım (0,3–1 ATR) | 62 | %6 | %4 | **1.67** |
| S/R flip · SFP 2 mum → 1h pivot | 99 | %10 | %6 | **1.67** |
| seviye · test (değmeden) → 3.+ test | 38 | %4 | %2 | **1.56** |
| S/R flip · SFP fitil → orta kırılım (0,3–1 ATR) | 54 | %5 | %4 | **1.49** |
| S/R flip · SFP 2 mum → zayıf kırılım (<0,3 ATR) | 33 | %3 | %2 | **1.37** |
| S/R flip · SFP 2 mum → orta (0,3–1 ATR) | 74 | %7 | %5 | **1.37** |
| S/R flip · SFP fitil → 1. test | 68 | %7 | %5 | **1.36** |
| S/R flip · SFP 2 mum → 4–20 mumda döndü | 41 | %4 | %3 | **1.36** |
| S/R flip · test (değmeden) | 119 | %12 | %9 | **1.28** |
| S/R flip · test (değmeden) → değmeden | 119 | %12 | %9 | **1.28** |
| S/R flip · SFP fitil → sığ (<0,3 ATR) | 70 | %7 | %6 | **1.23** |
| S/R flip · test (değmeden) → 1. test | 64 | %6 | %5 | **1.20** |
| S/R flip · test (değmeden) → 4h pivot | 32 | %3 | %3 | **0.96** |
| S/R flip · test (değmeden) → 1h pivot | 53 | %5 | %7 | **0.79** |
| S/R flip · test (değmeden) → orta kırılım (0,3–1 ATR) | 34 | %3 | %5 | **0.73** |

## 2. Tek başına sinyal olarak

Giriş = olayın kapanışı; başarılı = girişten X % (15m %1,5, 30m %2, 45m %2,5, 1h %3, 2h %4, 4h %5, 6h %6, 8h %7, 12h %8, 1d %10), olayın ucunun dışında bir kapanıştan önce, 100 mum içinde. Referans = o dilimde yeni tepe (dip) yapan her mum, aynı test. Aynı girişte birden çok seviye varsa bir kez sayılır.

### N.U: dilim × olay (başarılı, n)

| Dilim | referans | herhangi | seviye · test (değmeden) | seviye · SFP fitil | seviye · SFP 2 mum | S/R flip · test (değmeden) | S/R flip · SFP fitil | S/R flip · SFP 2 mum |
|---|---|---|---|---|---|---|---|---|
| 15m | %14 | %19 (10195) | %19 (2115) | %22 (1271) | %22 (1840) | %16 (2888) | %19 (1829) | %19 (1733) |
| 30m | %16 | %21 (5360) | %22 (1190) | %22 (712) | %27 (952) | %18 (1513) | %21 (1004) | %22 (834) |
| 45m | %17 | %21 (3486) | %21 (805) | %24 (485) | %27 (611) | %19 (1016) | %20 (638) | %22 (511) |
| 1h | %17 | %20 (2520) | %22 (558) | %23 (349) | %23 (415) | %17 (730) | %20 (465) | %21 (397) |
| 2h | %18 | %21 (2018) | %23 (482) | %25 (278) | %26 (354) | %17 (639) | %20 (394) | %23 (306) |
| 4h | %19 | %23 (1590) | %22 (434) | %28 (212) | %28 (328) | %20 (529) | %20 (331) | %30 (237) |
| 6h | %20 | %22 (1319) | %21 (353) | %25 (165) | %27 (312) | %18 (457) | %19 (291) | %30 (230) |
| 8h | %20 | %22 (1081) | %20 (307) | %25 (142) | %24 (257) | %19 (402) | %21 (271) | %31 (183) |
| 12h | %20 | %20 (465) | %19 (143) | %17 (71) | %21 (73) | %22 (154) | %24 (94) | %14 (58) |
| 1d | %19 | %21 (319) | %22 (103) | %13 (47) | %17 (60) | %25 (116) | %22 (69) | %26 (43) |

#### N.U · LTF (15m–1h): dallar (referans ortalaması %16, son 1 yıl %16)

| olay | dal | n | başarılı | son 1 yıl (n) |
|---|---|---|---|---|
| seviye · test (değmeden) | hepsi | 4668 | **%20** | %22 (1401) |
| seviye · test (değmeden) | 15m pivot | 1935 | **%19** | %20 (568) |
| seviye · test (değmeden) | 1d pivot | 118 | **%13** | %6 (33) |
| seviye · test (değmeden) | 1d salınım | 73 | **%16** | %12 (24) |
| seviye · test (değmeden) | 1h pivot | 2295 | **%22** | %26 (698) |
| seviye · test (değmeden) | 1h salınım | 720 | **%23** | %27 (182) |
| seviye · test (değmeden) | 30m pivot | 1074 | **%22** | %19 (327) |
| seviye · test (değmeden) | 45m pivot | 706 | **%22** | %23 (227) |
| seviye · test (değmeden) | 4h pivot | 710 | **%19** | %25 (197) |
| seviye · test (değmeden) | 4h salınım | 290 | **%22** | %26 (77) |
| seviye · test (değmeden) | 1. test | 3245 | **%20** | %22 (980) |
| seviye · test (değmeden) | 2. test | 1062 | **%19** | %23 (311) |
| seviye · test (değmeden) | 3.+ test | 793 | **%22** | %26 (223) |
| seviye · test (değmeden) | değmeden | 4668 | **%20** | %22 (1401) |
| seviye · SFP fitil | hepsi | 2817 | **%23** | %23 (894) |
| seviye · SFP fitil | 15m pivot | 1146 | **%22** | %21 (368) |
| seviye · SFP fitil | 1d pivot | 88 | **%24** | %29 (24) |
| seviye · SFP fitil | 1d salınım | 67 | **%33** | %29 (17) |
| seviye · SFP fitil | 1h pivot | 1569 | **%22** | %22 (522) |
| seviye · SFP fitil | 1h salınım | 500 | **%24** | %38 (149) |
| seviye · SFP fitil | 30m pivot | 629 | **%22** | %23 (199) |
| seviye · SFP fitil | 45m pivot | 425 | **%25** | %27 (146) |
| seviye · SFP fitil | 4h pivot | 551 | **%23** | %30 (164) |
| seviye · SFP fitil | 4h salınım | 214 | **%32** | %36 (74) |
| seviye · SFP fitil | 1. test | 2071 | **%23** | %22 (681) |
| seviye · SFP fitil | 2. test | 730 | **%24** | %26 (227) |
| seviye · SFP fitil | 3.+ test | 500 | **%21** | %26 (137) |
| seviye · SFP fitil | derin (≥1 ATR) | 241 | **%31** | %27 (102) |
| seviye · SFP fitil | orta (0,3–1 ATR) | 1183 | **%25** | %25 (386) |
| seviye · SFP fitil | sığ (<0,3 ATR) | 1703 | **%21** | %21 (498) |
| seviye · SFP 2 mum | hepsi | 3818 | **%24** | %23 (1211) |
| seviye · SFP 2 mum | 15m pivot | 1756 | **%22** | %22 (551) |
| seviye · SFP 2 mum | 1d pivot | 79 | **%29** | %36 (33) |
| seviye · SFP 2 mum | 1d salınım | 46 | **%39** | %15 (13) |
| seviye · SFP 2 mum | 1h pivot | 1821 | **%25** | %21 (591) |
| seviye · SFP 2 mum | 1h salınım | 367 | **%29** | %17 (106) |
| seviye · SFP 2 mum | 30m pivot | 889 | **%27** | %23 (288) |
| seviye · SFP 2 mum | 45m pivot | 571 | **%27** | %25 (174) |
| seviye · SFP 2 mum | 4h pivot | 482 | **%30** | %23 (150) |
| seviye · SFP 2 mum | 4h salınım | 141 | **%35** | %33 (58) |
| seviye · SFP 2 mum | 1. test | 1882 | **%25** | %24 (600) |
| seviye · SFP 2 mum | 2. test | 1445 | **%27** | %25 (473) |
| seviye · SFP 2 mum | 3.+ test | 1110 | **%25** | %23 (340) |
| seviye · SFP 2 mum | derin (≥1 ATR) | 1017 | **%30** | %29 (324) |
| seviye · SFP 2 mum | orta (0,3–1 ATR) | 2434 | **%23** | %21 (791) |
| seviye · SFP 2 mum | sığ (<0,3 ATR) | 588 | **%17** | %18 (165) |
| S/R flip · test (değmeden) | hepsi | 6147 | **%17** | %16 (1975) |
| S/R flip · test (değmeden) | 15m pivot | 2617 | **%16** | %15 (839) |
| S/R flip · test (değmeden) | 1d pivot | 176 | **%18** | %20 (59) |
| S/R flip · test (değmeden) | 1d salınım | 98 | **%26** | %22 (27) |
| S/R flip · test (değmeden) | 1h pivot | 2997 | **%18** | %14 (970) |
| S/R flip · test (değmeden) | 1h salınım | 626 | **%17** | %17 (170) |
| S/R flip · test (değmeden) | 30m pivot | 1337 | **%18** | %18 (428) |
| S/R flip · test (değmeden) | 45m pivot | 904 | **%19** | %18 (312) |
| S/R flip · test (değmeden) | 4h pivot | 948 | **%18** | %13 (277) |
| S/R flip · test (değmeden) | 4h salınım | 331 | **%19** | %13 (76) |
| S/R flip · test (değmeden) | 1. test | 3939 | **%16** | %15 (1337) |
| S/R flip · test (değmeden) | 2. test | 1208 | **%19** | %18 (327) |
| S/R flip · test (değmeden) | 3.+ test | 1060 | **%19** | %18 (321) |
| S/R flip · test (değmeden) | değmeden | 6147 | **%17** | %16 (1975) |
| S/R flip · test (değmeden) | güçlü kırılım (≥1 ATR) | 2686 | **%17** | %16 (834) |
| S/R flip · test (değmeden) | orta kırılım (0,3–1 ATR) | 2747 | **%17** | %15 (912) |
| S/R flip · test (değmeden) | zayıf kırılım (<0,3 ATR) | 826 | **%19** | %20 (269) |
| S/R flip · test (değmeden) | 4–20 mumda döndü | 1636 | **%14** | %13 (506) |
| S/R flip · test (değmeden) | >20 mumda döndü | 1934 | **%19** | %19 (614) |
| S/R flip · test (değmeden) | hemen döndü (≤3 mum) | 2582 | **%17** | %15 (858) |
| S/R flip · SFP fitil | hepsi | 3936 | **%20** | %18 (1439) |
| S/R flip · SFP fitil | 15m pivot | 1648 | **%19** | %18 (578) |
| S/R flip · SFP fitil | 1d pivot | 111 | **%15** | %19 (43) |
| S/R flip · SFP fitil | 1d salınım | 67 | **%9** | %6 (18) |
| S/R flip · SFP fitil | 1h pivot | 1947 | **%22** | %20 (751) |
| S/R flip · SFP fitil | 1h salınım | 403 | **%15** | %16 (137) |
| S/R flip · SFP fitil | 30m pivot | 894 | **%21** | %19 (330) |
| S/R flip · SFP fitil | 45m pivot | 573 | **%20** | %21 (222) |
| S/R flip · SFP fitil | 4h pivot | 545 | **%21** | %19 (206) |
| S/R flip · SFP fitil | 4h salınım | 180 | **%13** | %13 (47) |
| S/R flip · SFP fitil | 1. test | 2735 | **%19** | %17 (1020) |
| S/R flip · SFP fitil | 2. test | 736 | **%22** | %20 (276) |
| S/R flip · SFP fitil | 3.+ test | 595 | **%22** | %25 (199) |
| S/R flip · SFP fitil | derin (≥1 ATR) | 107 | **%37** | %39 (46) |
| S/R flip · SFP fitil | orta (0,3–1 ATR) | 1166 | **%23** | %21 (448) |
| S/R flip · SFP fitil | sığ (<0,3 ATR) | 2971 | **%19** | %17 (1078) |
| S/R flip · SFP fitil | güçlü kırılım (≥1 ATR) | 1465 | **%20** | %17 (536) |
| S/R flip · SFP fitil | orta kırılım (0,3–1 ATR) | 1647 | **%21** | %22 (615) |
| S/R flip · SFP fitil | zayıf kırılım (<0,3 ATR) | 1010 | **%18** | %17 (371) |
| S/R flip · SFP fitil | 4–20 mumda döndü | 763 | **%18** | %20 (276) |
| S/R flip · SFP fitil | >20 mumda döndü | 1251 | **%23** | %20 (451) |
| S/R flip · SFP fitil | hemen döndü (≤3 mum) | 1932 | **%18** | %17 (717) |
| S/R flip · SFP 2 mum | hepsi | 3475 | **%20** | %18 (1147) |
| S/R flip · SFP 2 mum | 15m pivot | 1574 | **%19** | %17 (490) |
| S/R flip · SFP 2 mum | 1d pivot | 102 | **%36** | %36 (25) |
| S/R flip · SFP 2 mum | 1d salınım | 47 | **%32** | %50 (10) |
| S/R flip · SFP 2 mum | 1h pivot | 1589 | **%21** | %21 (560) |
| S/R flip · SFP 2 mum | 1h salınım | 334 | **%21** | %25 (87) |
| S/R flip · SFP 2 mum | 30m pivot | 750 | **%22** | %21 (267) |
| S/R flip · SFP 2 mum | 45m pivot | 437 | **%22** | %18 (153) |
| S/R flip · SFP 2 mum | 4h pivot | 491 | **%22** | %23 (159) |
| S/R flip · SFP 2 mum | 4h salınım | 162 | **%25** | %19 (31) |
| S/R flip · SFP 2 mum | 1. test | 776 | **%21** | %18 (243) |
| S/R flip · SFP 2 mum | 2. test | 1518 | **%19** | %17 (519) |
| S/R flip · SFP 2 mum | 3.+ test | 1312 | **%22** | %21 (433) |
| S/R flip · SFP 2 mum | derin (≥1 ATR) | 460 | **%31** | %28 (183) |
| S/R flip · SFP 2 mum | orta (0,3–1 ATR) | 2278 | **%20** | %18 (756) |
| S/R flip · SFP 2 mum | sığ (<0,3 ATR) | 914 | **%15** | %14 (268) |
| S/R flip · SFP 2 mum | güçlü kırılım (≥1 ATR) | 1318 | **%20** | %17 (437) |
| S/R flip · SFP 2 mum | orta kırılım (0,3–1 ATR) | 1566 | **%20** | %19 (529) |
| S/R flip · SFP 2 mum | zayıf kırılım (<0,3 ATR) | 759 | **%23** | %23 (257) |
| S/R flip · SFP 2 mum | 4–20 mumda döndü | 1311 | **%19** | %20 (421) |
| S/R flip · SFP 2 mum | >20 mumda döndü | 1196 | **%22** | %18 (415) |
| S/R flip · SFP 2 mum | hemen döndü (≤3 mum) | 985 | **%19** | %17 (319) |

#### N.U · HTF (2h–1d): dallar (referans ortalaması %20, son 1 yıl %19)

| olay | dal | n | başarılı | son 1 yıl (n) |
|---|---|---|---|---|
| seviye · test (değmeden) | hepsi | 1822 | **%21** | %25 (496) |
| seviye · test (değmeden) | 12h pivot | 61 | **%16** | %17 (18) |
| seviye · test (değmeden) | 1d pivot | 166 | **%19** | %25 (40) |
| seviye · test (değmeden) | 1d salınım | 123 | **%19** | %11 (27) |
| seviye · test (değmeden) | 1h pivot | 1342 | **%22** | %27 (379) |
| seviye · test (değmeden) | 1h salınım | 602 | **%24** | %28 (153) |
| seviye · test (değmeden) | 2h pivot | 262 | **%23** | %30 (71) |
| seviye · test (değmeden) | 2h salınım | 96 | **%19** | %33 (21) |
| seviye · test (değmeden) | 4h pivot | 823 | **%20** | %23 (208) |
| seviye · test (değmeden) | 4h salınım | 422 | **%23** | %25 (115) |
| seviye · test (değmeden) | 6h pivot | 100 | **%17** | %20 (25) |
| seviye · test (değmeden) | 6h salınım | 46 | **%22** | %27 (11) |
| seviye · test (değmeden) | 8h pivot | 87 | **%16** | %15 (20) |
| seviye · test (değmeden) | 8h salınım | 35 | **%11** | %0 (4) |
| seviye · test (değmeden) | 1. test | 1401 | **%21** | %25 (371) |
| seviye · test (değmeden) | 2. test | 491 | **%21** | %25 (145) |
| seviye · test (değmeden) | 3.+ test | 250 | **%30** | %38 (71) |
| seviye · test (değmeden) | değmeden | 1822 | **%21** | %25 (496) |
| seviye · SFP fitil | hepsi | 915 | **%24** | %25 (272) |
| seviye · SFP fitil | 12h pivot | 31 | **%16** | %12 (16) |
| seviye · SFP fitil | 1d pivot | 104 | **%23** | %18 (38) |
| seviye · SFP fitil | 1d salınım | 75 | **%32** | %19 (27) |
| seviye · SFP fitil | 1h pivot | 675 | **%26** | %28 (206) |
| seviye · SFP fitil | 1h salınım | 311 | **%25** | %29 (99) |
| seviye · SFP fitil | 2h pivot | 169 | **%25** | %23 (52) |
| seviye · SFP fitil | 2h salınım | 69 | **%23** | %35 (20) |
| seviye · SFP fitil | 4h pivot | 430 | **%23** | %19 (149) |
| seviye · SFP fitil | 4h salınım | 207 | **%22** | %23 (84) |
| seviye · SFP fitil | 6h pivot | 53 | **%15** | %19 (21) |
| seviye · SFP fitil | 8h pivot | 34 | **%21** | %23 (13) |
| seviye · SFP fitil | 1. test | 705 | **%26** | %26 (209) |
| seviye · SFP fitil | 2. test | 292 | **%22** | %19 (107) |
| seviye · SFP fitil | 3.+ test | 140 | **%19** | %21 (43) |
| seviye · SFP fitil | orta (0,3–1 ATR) | 305 | **%31** | %25 (92) |
| seviye · SFP fitil | sığ (<0,3 ATR) | 713 | **%23** | %27 (221) |
| seviye · SFP 2 mum | hepsi | 1384 | **%26** | %25 (456) |
| seviye · SFP 2 mum | 1d pivot | 77 | **%22** | %24 (21) |
| seviye · SFP 2 mum | 1d salınım | 55 | **%33** | %59 (17) |
| seviye · SFP 2 mum | 1h pivot | 1159 | **%27** | %26 (393) |
| seviye · SFP 2 mum | 1h salınım | 243 | **%27** | %28 (75) |
| seviye · SFP 2 mum | 2h pivot | 175 | **%26** | %34 (50) |
| seviye · SFP 2 mum | 2h salınım | 45 | **%18** | %17 (12) |
| seviye · SFP 2 mum | 4h pivot | 485 | **%22** | %25 (159) |
| seviye · SFP 2 mum | 4h salınım | 141 | **%29** | %29 (42) |
| seviye · SFP 2 mum | 6h pivot | 69 | **%25** | %29 (24) |
| seviye · SFP 2 mum | 8h pivot | 44 | **%23** | %8 (13) |
| seviye · SFP 2 mum | 1. test | 899 | **%25** | %22 (293) |
| seviye · SFP 2 mum | 2. test | 528 | **%27** | %27 (172) |
| seviye · SFP 2 mum | 3.+ test | 321 | **%26** | %35 (110) |
| seviye · SFP 2 mum | derin (≥1 ATR) | 224 | **%26** | %33 (72) |
| seviye · SFP 2 mum | orta (0,3–1 ATR) | 1021 | **%26** | %25 (340) |
| seviye · SFP 2 mum | sığ (<0,3 ATR) | 272 | **%24** | %21 (86) |
| S/R flip · test (değmeden) | hepsi | 2297 | **%19** | %15 (723) |
| S/R flip · test (değmeden) | 12h pivot | 47 | **%15** | %18 (11) |
| S/R flip · test (değmeden) | 1d pivot | 157 | **%21** | %26 (50) |
| S/R flip · test (değmeden) | 1d salınım | 72 | **%15** | %25 (32) |
| S/R flip · test (değmeden) | 1h pivot | 1769 | **%18** | %11 (574) |
| S/R flip · test (değmeden) | 1h salınım | 362 | **%19** | %15 (91) |
| S/R flip · test (değmeden) | 2h pivot | 330 | **%19** | %13 (98) |
| S/R flip · test (değmeden) | 2h salınım | 87 | **%17** | %12 (16) |
| S/R flip · test (değmeden) | 4h pivot | 906 | **%19** | %19 (249) |
| S/R flip · test (değmeden) | 4h salınım | 299 | **%25** | %22 (72) |
| S/R flip · test (değmeden) | 6h pivot | 106 | **%16** | %21 (34) |
| S/R flip · test (değmeden) | 6h salınım | 33 | **%12** | %10 (10) |
| S/R flip · test (değmeden) | 8h pivot | 80 | **%14** | %12 (17) |
| S/R flip · test (değmeden) | 1. test | 1547 | **%19** | %14 (513) |
| S/R flip · test (değmeden) | 2. test | 483 | **%19** | %12 (120) |
| S/R flip · test (değmeden) | 3.+ test | 331 | **%20** | %22 (98) |
| S/R flip · test (değmeden) | değmeden | 2297 | **%19** | %15 (723) |
| S/R flip · test (değmeden) | güçlü kırılım (≥1 ATR) | 828 | **%19** | %15 (223) |
| S/R flip · test (değmeden) | orta kırılım (0,3–1 ATR) | 1229 | **%19** | %13 (409) |
| S/R flip · test (değmeden) | zayıf kırılım (<0,3 ATR) | 379 | **%18** | %19 (127) |
| S/R flip · test (değmeden) | 4–20 mumda döndü | 768 | **%20** | %10 (226) |
| S/R flip · test (değmeden) | >20 mumda döndü | 479 | **%22** | %28 (146) |
| S/R flip · test (değmeden) | hemen döndü (≤3 mum) | 1061 | **%17** | %13 (355) |
| S/R flip · SFP fitil | hepsi | 1450 | **%20** | %19 (491) |
| S/R flip · SFP fitil | 1d pivot | 97 | **%25** | %32 (31) |
| S/R flip · SFP fitil | 1d salınım | 47 | **%23** | %31 (16) |
| S/R flip · SFP fitil | 1h pivot | 1132 | **%19** | %16 (390) |
| S/R flip · SFP fitil | 1h salınım | 239 | **%19** | %11 (72) |
| S/R flip · SFP fitil | 2h pivot | 199 | **%23** | %18 (66) |
| S/R flip · SFP fitil | 2h salınım | 47 | **%19** | %10 (10) |
| S/R flip · SFP fitil | 4h pivot | 570 | **%24** | %25 (171) |
| S/R flip · SFP fitil | 4h salınım | 185 | **%24** | %28 (43) |
| S/R flip · SFP fitil | 6h pivot | 63 | **%22** | %16 (19) |
| S/R flip · SFP fitil | 8h pivot | 58 | **%26** | %38 (16) |
| S/R flip · SFP fitil | 1. test | 1048 | **%20** | %17 (344) |
| S/R flip · SFP fitil | 2. test | 270 | **%20** | %18 (93) |
| S/R flip · SFP fitil | 3.+ test | 185 | **%27** | %29 (78) |
| S/R flip · SFP fitil | orta (0,3–1 ATR) | 346 | **%23** | %23 (133) |
| S/R flip · SFP fitil | sığ (<0,3 ATR) | 1214 | **%20** | %17 (395) |
| S/R flip · SFP fitil | güçlü kırılım (≥1 ATR) | 429 | **%19** | %20 (137) |
| S/R flip · SFP fitil | orta kırılım (0,3–1 ATR) | 652 | **%20** | %19 (227) |
| S/R flip · SFP fitil | zayıf kırılım (<0,3 ATR) | 483 | **%21** | %18 (168) |
| S/R flip · SFP fitil | 4–20 mumda döndü | 360 | **%19** | %13 (109) |
| S/R flip · SFP fitil | >20 mumda döndü | 279 | **%27** | %28 (121) |
| S/R flip · SFP fitil | hemen döndü (≤3 mum) | 828 | **%19** | %18 (271) |
| S/R flip · SFP 2 mum | hepsi | 1057 | **%27** | %24 (357) |
| S/R flip · SFP 2 mum | 1d pivot | 96 | **%30** | %52 (21) |
| S/R flip · SFP 2 mum | 1d salınım | 41 | **%12** | %27 (11) |
| S/R flip · SFP 2 mum | 1h pivot | 812 | **%27** | %20 (285) |
| S/R flip · SFP 2 mum | 1h salınım | 172 | **%32** | %9 (53) |
| S/R flip · SFP 2 mum | 2h pivot | 163 | **%27** | %20 (61) |
| S/R flip · SFP 2 mum | 2h salınım | 46 | **%30** | %13 (15) |
| S/R flip · SFP 2 mum | 4h pivot | 414 | **%26** | %24 (127) |
| S/R flip · SFP 2 mum | 4h salınım | 152 | **%28** | %42 (36) |
| S/R flip · SFP 2 mum | 6h pivot | 46 | **%35** | %40 (20) |
| S/R flip · SFP 2 mum | 8h pivot | 52 | **%35** | %30 (10) |
| S/R flip · SFP 2 mum | 1. test | 296 | **%25** | %17 (99) |
| S/R flip · SFP 2 mum | 2. test | 477 | **%28** | %18 (153) |
| S/R flip · SFP 2 mum | 3.+ test | 373 | **%29** | %36 (138) |
| S/R flip · SFP 2 mum | derin (≥1 ATR) | 127 | **%40** | %40 (48) |
| S/R flip · SFP 2 mum | orta (0,3–1 ATR) | 740 | **%27** | %23 (256) |
| S/R flip · SFP 2 mum | sığ (<0,3 ATR) | 285 | **%25** | %20 (87) |
| S/R flip · SFP 2 mum | güçlü kırılım (≥1 ATR) | 305 | **%28** | %26 (86) |
| S/R flip · SFP 2 mum | orta kırılım (0,3–1 ATR) | 536 | **%28** | %25 (196) |
| S/R flip · SFP 2 mum | zayıf kırılım (<0,3 ATR) | 315 | **%25** | %21 (118) |
| S/R flip · SFP 2 mum | 4–20 mumda döndü | 471 | **%28** | %17 (148) |
| S/R flip · SFP 2 mum | >20 mumda döndü | 227 | **%30** | %41 (92) |
| S/R flip · SFP 2 mum | hemen döndü (≤3 mum) | 391 | **%25** | %18 (125) |

### P.U: dilim × olay (başarılı, n)

| Dilim | referans | herhangi | seviye · test (değmeden) | seviye · SFP fitil | seviye · SFP 2 mum | S/R flip · test (değmeden) | S/R flip · SFP fitil | S/R flip · SFP 2 mum |
|---|---|---|---|---|---|---|---|---|
| 15m | %15 | %20 (10553) | %20 (2288) | %23 (1576) | %25 (1907) | %17 (2759) | %21 (2004) | %20 (1785) |
| 30m | %17 | %23 (5662) | %21 (1257) | %25 (886) | %29 (889) | %18 (1526) | %21 (1135) | %26 (957) |
| 45m | %17 | %23 (3724) | %22 (827) | %27 (613) | %29 (598) | %19 (989) | %21 (734) | %25 (589) |
| 1h | %17 | %22 (2704) | %21 (651) | %29 (418) | %32 (432) | %15 (708) | %18 (546) | %24 (402) |
| 2h | %20 | %23 (2219) | %27 (556) | %30 (329) | %30 (388) | %19 (646) | %21 (462) | %22 (370) |
| 4h | %24 | %25 (1667) | %26 (436) | %30 (251) | %28 (307) | %22 (540) | %24 (410) | %29 (273) |
| 6h | %23 | %24 (1360) | %24 (388) | %26 (213) | %33 (261) | %20 (489) | %21 (359) | %27 (201) |
| 8h | %24 | %28 (1203) | %30 (337) | %27 (193) | %35 (266) | %23 (460) | %26 (329) | %32 (203) |
| 12h | %27 | %27 (557) | %26 (180) | %25 (99) | %31 (83) | %22 (173) | %22 (126) | %45 (67) |
| 1d | %31 | %31 (358) | %25 (131) | %30 (80) | %43 (65) | %25 (135) | %25 (83) | %41 (49) |

#### P.U · LTF (15m–1h): dallar (referans ortalaması %17, son 1 yıl %15)

| olay | dal | n | başarılı | son 1 yıl (n) |
|---|---|---|---|---|
| seviye · test (değmeden) | hepsi | 5023 | **%21** | %18 (1532) |
| seviye · test (değmeden) | 15m pivot | 2063 | **%20** | %16 (607) |
| seviye · test (değmeden) | 1d pivot | 175 | **%19** | %16 (90) |
| seviye · test (değmeden) | 1d salınım | 105 | **%22** | %22 (45) |
| seviye · test (değmeden) | 1h pivot | 2648 | **%20** | %20 (810) |
| seviye · test (değmeden) | 1h salınım | 752 | **%23** | %19 (163) |
| seviye · test (değmeden) | 30m pivot | 1131 | **%21** | %17 (368) |
| seviye · test (değmeden) | 45m pivot | 738 | **%21** | %20 (228) |
| seviye · test (değmeden) | 4h pivot | 796 | **%21** | %19 (231) |
| seviye · test (değmeden) | 4h salınım | 268 | **%21** | %16 (74) |
| seviye · test (değmeden) | 1. test | 3223 | **%21** | %18 (1004) |
| seviye · test (değmeden) | 2. test | 1257 | **%22** | %18 (393) |
| seviye · test (değmeden) | 3.+ test | 1051 | **%20** | %16 (287) |
| seviye · test (değmeden) | değmeden | 5023 | **%21** | %18 (1532) |
| seviye · SFP fitil | hepsi | 3493 | **%25** | %21 (1119) |
| seviye · SFP fitil | 15m pivot | 1404 | **%22** | %19 (437) |
| seviye · SFP fitil | 1d pivot | 194 | **%30** | %36 (70) |
| seviye · SFP fitil | 1d salınım | 110 | **%32** | %33 (42) |
| seviye · SFP fitil | 1h pivot | 1885 | **%26** | %23 (599) |
| seviye · SFP fitil | 1h salınım | 569 | **%32** | %24 (144) |
| seviye · SFP fitil | 30m pivot | 769 | **%24** | %20 (260) |
| seviye · SFP fitil | 45m pivot | 538 | **%25** | %21 (169) |
| seviye · SFP fitil | 4h pivot | 754 | **%27** | %24 (249) |
| seviye · SFP fitil | 4h salınım | 286 | **%33** | %29 (65) |
| seviye · SFP fitil | 1. test | 2478 | **%26** | %22 (847) |
| seviye · SFP fitil | 2. test | 953 | **%25** | %21 (271) |
| seviye · SFP fitil | 3.+ test | 751 | **%24** | %21 (204) |
| seviye · SFP fitil | derin (≥1 ATR) | 434 | **%38** | %33 (135) |
| seviye · SFP fitil | orta (0,3–1 ATR) | 1472 | **%26** | %23 (498) |
| seviye · SFP fitil | sığ (<0,3 ATR) | 2047 | **%22** | %19 (619) |
| seviye · SFP 2 mum | hepsi | 3826 | **%28** | %27 (1299) |
| seviye · SFP 2 mum | 15m pivot | 1793 | **%25** | %24 (595) |
| seviye · SFP 2 mum | 1d pivot | 94 | **%35** | %39 (46) |
| seviye · SFP 2 mum | 1d salınım | 55 | **%42** | %48 (27) |
| seviye · SFP 2 mum | 1h pivot | 1733 | **%30** | %26 (588) |
| seviye · SFP 2 mum | 1h salınım | 360 | **%39** | %34 (125) |
| seviye · SFP 2 mum | 30m pivot | 835 | **%28** | %27 (290) |
| seviye · SFP 2 mum | 45m pivot | 558 | **%28** | %28 (195) |
| seviye · SFP 2 mum | 4h pivot | 496 | **%35** | %32 (173) |
| seviye · SFP 2 mum | 4h salınım | 143 | **%36** | %35 (62) |
| seviye · SFP 2 mum | 1. test | 1816 | **%27** | %26 (629) |
| seviye · SFP 2 mum | 2. test | 1473 | **%29** | %27 (494) |
| seviye · SFP 2 mum | 3.+ test | 1193 | **%30** | %30 (396) |
| seviye · SFP 2 mum | derin (≥1 ATR) | 1200 | **%34** | %30 (383) |
| seviye · SFP 2 mum | orta (0,3–1 ATR) | 2395 | **%26** | %26 (839) |
| seviye · SFP 2 mum | sığ (<0,3 ATR) | 476 | **%22** | %20 (153) |
| S/R flip · test (değmeden) | hepsi | 5982 | **%17** | %15 (1904) |
| S/R flip · test (değmeden) | 15m pivot | 2455 | **%17** | %15 (802) |
| S/R flip · test (değmeden) | 1d pivot | 155 | **%21** | %21 (28) |
| S/R flip · test (değmeden) | 1d salınım | 95 | **%14** | %19 (27) |
| S/R flip · test (değmeden) | 1h pivot | 2870 | **%16** | %13 (912) |
| S/R flip · test (değmeden) | 1h salınım | 705 | **%16** | %10 (157) |
| S/R flip · test (değmeden) | 30m pivot | 1350 | **%17** | %15 (444) |
| S/R flip · test (değmeden) | 45m pivot | 867 | **%19** | %15 (286) |
| S/R flip · test (değmeden) | 4h pivot | 868 | **%16** | %15 (246) |
| S/R flip · test (değmeden) | 4h salınım | 258 | **%13** | %11 (79) |
| S/R flip · test (değmeden) | 1. test | 3868 | **%16** | %15 (1311) |
| S/R flip · test (değmeden) | 2. test | 1107 | **%18** | %14 (337) |
| S/R flip · test (değmeden) | 3.+ test | 1053 | **%19** | %15 (268) |
| S/R flip · test (değmeden) | değmeden | 5982 | **%17** | %15 (1904) |
| S/R flip · test (değmeden) | güçlü kırılım (≥1 ATR) | 2358 | **%18** | %17 (770) |
| S/R flip · test (değmeden) | orta kırılım (0,3–1 ATR) | 2796 | **%16** | %13 (875) |
| S/R flip · test (değmeden) | zayıf kırılım (<0,3 ATR) | 958 | **%20** | %14 (293) |
| S/R flip · test (değmeden) | 4–20 mumda döndü | 1424 | **%18** | %16 (442) |
| S/R flip · test (değmeden) | >20 mumda döndü | 1978 | **%20** | %16 (589) |
| S/R flip · test (değmeden) | hemen döndü (≤3 mum) | 2586 | **%15** | %13 (873) |
| S/R flip · SFP fitil | hepsi | 4419 | **%21** | %17 (1412) |
| S/R flip · SFP fitil | 15m pivot | 1802 | **%21** | %18 (575) |
| S/R flip · SFP fitil | 1d pivot | 159 | **%26** | %18 (50) |
| S/R flip · SFP fitil | 1d salınım | 88 | **%30** | %30 (23) |
| S/R flip · SFP fitil | 1h pivot | 2144 | **%20** | %16 (684) |
| S/R flip · SFP fitil | 1h salınım | 523 | **%26** | %20 (104) |
| S/R flip · SFP fitil | 1w pivot | 35 | **%23** | %40 (10) |
| S/R flip · SFP fitil | 30m pivot | 997 | **%21** | %19 (332) |
| S/R flip · SFP fitil | 45m pivot | 637 | **%21** | %16 (203) |
| S/R flip · SFP fitil | 4h pivot | 661 | **%21** | %13 (210) |
| S/R flip · SFP fitil | 4h salınım | 220 | **%21** | %9 (53) |
| S/R flip · SFP fitil | 1. test | 3049 | **%19** | %17 (997) |
| S/R flip · SFP fitil | 2. test | 824 | **%23** | %15 (264) |
| S/R flip · SFP fitil | 3.+ test | 731 | **%27** | %22 (195) |
| S/R flip · SFP fitil | derin (≥1 ATR) | 257 | **%40** | %35 (49) |
| S/R flip · SFP fitil | orta (0,3–1 ATR) | 1360 | **%22** | %19 (436) |
| S/R flip · SFP fitil | sığ (<0,3 ATR) | 3183 | **%19** | %16 (1019) |
| S/R flip · SFP fitil | güçlü kırılım (≥1 ATR) | 1812 | **%23** | %18 (566) |
| S/R flip · SFP fitil | orta kırılım (0,3–1 ATR) | 1751 | **%20** | %17 (572) |
| S/R flip · SFP fitil | zayıf kırılım (<0,3 ATR) | 1132 | **%20** | %16 (342) |
| S/R flip · SFP fitil | 4–20 mumda döndü | 801 | **%20** | %13 (252) |
| S/R flip · SFP fitil | >20 mumda döndü | 1589 | **%25** | %20 (502) |
| S/R flip · SFP fitil | hemen döndü (≤3 mum) | 2045 | **%18** | %17 (663) |
| S/R flip · SFP 2 mum | hepsi | 3733 | **%23** | %20 (1215) |
| S/R flip · SFP 2 mum | 15m pivot | 1635 | **%21** | %19 (544) |
| S/R flip · SFP 2 mum | 1d pivot | 104 | **%24** | %22 (36) |
| S/R flip · SFP 2 mum | 1d salınım | 67 | **%25** | %5 (19) |
| S/R flip · SFP 2 mum | 1h pivot | 1772 | **%23** | %19 (592) |
| S/R flip · SFP 2 mum | 1h salınım | 411 | **%28** | %29 (115) |
| S/R flip · SFP 2 mum | 30m pivot | 865 | **%26** | %23 (277) |
| S/R flip · SFP 2 mum | 45m pivot | 524 | **%25** | %21 (190) |
| S/R flip · SFP 2 mum | 4h pivot | 505 | **%23** | %17 (169) |
| S/R flip · SFP 2 mum | 4h salınım | 162 | **%25** | %22 (45) |
| S/R flip · SFP 2 mum | 1. test | 815 | **%26** | %23 (271) |
| S/R flip · SFP 2 mum | 2. test | 1700 | **%22** | %20 (573) |
| S/R flip · SFP 2 mum | 3.+ test | 1387 | **%22** | %17 (448) |
| S/R flip · SFP 2 mum | derin (≥1 ATR) | 732 | **%30** | %21 (229) |
| S/R flip · SFP 2 mum | orta (0,3–1 ATR) | 2391 | **%22** | %21 (772) |
| S/R flip · SFP 2 mum | sığ (<0,3 ATR) | 787 | **%19** | %15 (282) |
| S/R flip · SFP 2 mum | güçlü kırılım (≥1 ATR) | 1447 | **%26** | %23 (482) |
| S/R flip · SFP 2 mum | orta kırılım (0,3–1 ATR) | 1662 | **%21** | %19 (561) |
| S/R flip · SFP 2 mum | zayıf kırılım (<0,3 ATR) | 812 | **%23** | %15 (242) |
| S/R flip · SFP 2 mum | 4–20 mumda döndü | 1443 | **%22** | %20 (474) |
| S/R flip · SFP 2 mum | >20 mumda döndü | 1310 | **%25** | %19 (430) |
| S/R flip · SFP 2 mum | hemen döndü (≤3 mum) | 995 | **%22** | %21 (320) |

#### P.U · HTF (2h–1d): dallar (referans ortalaması %25, son 1 yıl %21)

| olay | dal | n | başarılı | son 1 yıl (n) |
|---|---|---|---|---|
| seviye · test (değmeden) | hepsi | 2028 | **%26** | %28 (580) |
| seviye · test (değmeden) | 12h pivot | 82 | **%23** | %39 (23) |
| seviye · test (değmeden) | 12h salınım | 43 | **%23** | %43 (7) |
| seviye · test (değmeden) | 1d pivot | 255 | **%25** | %24 (85) |
| seviye · test (değmeden) | 1d salınım | 149 | **%25** | %38 (52) |
| seviye · test (değmeden) | 1h pivot | 1413 | **%26** | %25 (420) |
| seviye · test (değmeden) | 1h salınım | 597 | **%29** | %30 (147) |
| seviye · test (değmeden) | 1w pivot | 36 | **%22** | %26 (23) |
| seviye · test (değmeden) | 1w salınım | 38 | **%32** | %26 (23) |
| seviye · test (değmeden) | 2h pivot | 315 | **%26** | %24 (98) |
| seviye · test (değmeden) | 2h salınım | 113 | **%27** | %22 (32) |
| seviye · test (değmeden) | 4h pivot | 954 | **%25** | %33 (269) |
| seviye · test (değmeden) | 4h salınım | 459 | **%26** | %23 (84) |
| seviye · test (değmeden) | 6h pivot | 133 | **%26** | %26 (35) |
| seviye · test (değmeden) | 6h salınım | 61 | **%21** | %22 (9) |
| seviye · test (değmeden) | 8h pivot | 101 | **%26** | %33 (24) |
| seviye · test (değmeden) | 8h salınım | 48 | **%31** | %50 (6) |
| seviye · test (değmeden) | 1. test | 1383 | **%27** | %28 (449) |
| seviye · test (değmeden) | 2. test | 589 | **%25** | %24 (148) |
| seviye · test (değmeden) | 3.+ test | 494 | **%21** | %36 (106) |
| seviye · test (değmeden) | değmeden | 2028 | **%26** | %28 (580) |
| seviye · SFP fitil | hepsi | 1165 | **%28** | %27 (346) |
| seviye · SFP fitil | 12h pivot | 49 | **%27** | %25 (16) |
| seviye · SFP fitil | 12h salınım | 33 | **%21** | %29 (7) |
| seviye · SFP fitil | 1d pivot | 213 | **%30** | %30 (66) |
| seviye · SFP fitil | 1d salınım | 143 | **%31** | %33 (49) |
| seviye · SFP fitil | 1h pivot | 793 | **%28** | %25 (243) |
| seviye · SFP fitil | 1h salınım | 394 | **%26** | %21 (110) |
| seviye · SFP fitil | 1w salınım | 34 | **%50** | %50 (16) |
| seviye · SFP fitil | 2h pivot | 196 | **%29** | %34 (61) |
| seviye · SFP fitil | 2h salınım | 82 | **%29** | %25 (20) |
| seviye · SFP fitil | 4h pivot | 611 | **%24** | %25 (177) |
| seviye · SFP fitil | 4h salınım | 303 | **%29** | %28 (67) |
| seviye · SFP fitil | 6h pivot | 77 | **%21** | %16 (25) |
| seviye · SFP fitil | 6h salınım | 36 | **%36** | %50 (6) |
| seviye · SFP fitil | 8h pivot | 68 | **%25** | %23 (22) |
| seviye · SFP fitil | 8h salınım | 33 | **%30** | %17 (6) |
| seviye · SFP fitil | 1. test | 862 | **%29** | %25 (263) |
| seviye · SFP fitil | 2. test | 391 | **%30** | %40 (102) |
| seviye · SFP fitil | 3.+ test | 300 | **%29** | %37 (76) |
| seviye · SFP fitil | derin (≥1 ATR) | 93 | **%35** | %32 (19) |
| seviye · SFP fitil | orta (0,3–1 ATR) | 519 | **%31** | %28 (144) |
| seviye · SFP fitil | sığ (<0,3 ATR) | 807 | **%28** | %27 (237) |
| seviye · SFP 2 mum | hepsi | 1370 | **%32** | %30 (443) |
| seviye · SFP 2 mum | 12h pivot | 30 | **%33** | %22 (9) |
| seviye · SFP 2 mum | 1d pivot | 102 | **%37** | %17 (29) |
| seviye · SFP 2 mum | 1d salınım | 68 | **%43** | %26 (19) |
| seviye · SFP 2 mum | 1h pivot | 1125 | **%30** | %28 (365) |
| seviye · SFP 2 mum | 1h salınım | 278 | **%29** | %33 (82) |
| seviye · SFP 2 mum | 2h pivot | 203 | **%35** | %41 (56) |
| seviye · SFP 2 mum | 2h salınım | 61 | **%33** | %45 (22) |
| seviye · SFP 2 mum | 4h pivot | 548 | **%31** | %33 (162) |
| seviye · SFP 2 mum | 4h salınım | 186 | **%36** | %48 (42) |
| seviye · SFP 2 mum | 6h pivot | 55 | **%25** | %29 (21) |
| seviye · SFP 2 mum | 8h pivot | 47 | **%30** | %18 (11) |
| seviye · SFP 2 mum | 1. test | 860 | **%32** | %28 (284) |
| seviye · SFP 2 mum | 2. test | 503 | **%31** | %32 (155) |
| seviye · SFP 2 mum | 3.+ test | 368 | **%31** | %39 (103) |
| seviye · SFP 2 mum | derin (≥1 ATR) | 294 | **%39** | %31 (83) |
| seviye · SFP 2 mum | orta (0,3–1 ATR) | 973 | **%31** | %29 (329) |
| seviye · SFP 2 mum | sığ (<0,3 ATR) | 233 | **%26** | %34 (71) |
| S/R flip · test (değmeden) | hepsi | 2443 | **%21** | %16 (728) |
| S/R flip · test (değmeden) | 12h pivot | 60 | **%17** | %14 (22) |
| S/R flip · test (değmeden) | 1d pivot | 235 | **%20** | %2 (52) |
| S/R flip · test (değmeden) | 1d salınım | 119 | **%17** | %4 (23) |
| S/R flip · test (değmeden) | 1h pivot | 1798 | **%21** | %17 (549) |
| S/R flip · test (değmeden) | 1h salınım | 444 | **%25** | %24 (96) |
| S/R flip · test (değmeden) | 1w pivot | 31 | **%42** | %14 (7) |
| S/R flip · test (değmeden) | 2h pivot | 318 | **%18** | %13 (89) |
| S/R flip · test (değmeden) | 2h salınım | 85 | **%16** | %12 (16) |
| S/R flip · test (değmeden) | 4h pivot | 910 | **%18** | %18 (279) |
| S/R flip · test (değmeden) | 4h salınım | 304 | **%11** | %0 (81) |
| S/R flip · test (değmeden) | 6h pivot | 101 | **%16** | %10 (30) |
| S/R flip · test (değmeden) | 6h salınım | 30 | **%10** | %0 (9) |
| S/R flip · test (değmeden) | 8h pivot | 88 | **%12** | %9 (33) |
| S/R flip · test (değmeden) | 1. test | 1656 | **%20** | %16 (514) |
| S/R flip · test (değmeden) | 2. test | 478 | **%25** | %17 (136) |
| S/R flip · test (değmeden) | 3.+ test | 367 | **%24** | %19 (90) |
| S/R flip · test (değmeden) | değmeden | 2443 | **%21** | %16 (728) |
| S/R flip · test (değmeden) | güçlü kırılım (≥1 ATR) | 754 | **%25** | %23 (180) |
| S/R flip · test (değmeden) | orta kırılım (0,3–1 ATR) | 1301 | **%20** | %14 (395) |
| S/R flip · test (değmeden) | zayıf kırılım (<0,3 ATR) | 506 | **%18** | %15 (191) |
| S/R flip · test (değmeden) | 4–20 mumda döndü | 682 | **%24** | %23 (184) |
| S/R flip · test (değmeden) | >20 mumda döndü | 581 | **%24** | %17 (150) |
| S/R flip · test (değmeden) | hemen döndü (≤3 mum) | 1191 | **%18** | %13 (394) |
| S/R flip · SFP fitil | hepsi | 1769 | **%23** | %14 (543) |
| S/R flip · SFP fitil | 12h pivot | 38 | **%13** | %0 (11) |
| S/R flip · SFP fitil | 1d pivot | 166 | **%23** | %4 (46) |
| S/R flip · SFP fitil | 1d salınım | 107 | **%30** | %7 (29) |
| S/R flip · SFP fitil | 1h pivot | 1299 | **%21** | %14 (421) |
| S/R flip · SFP fitil | 1h salınım | 360 | **%25** | %9 (80) |
| S/R flip · SFP fitil | 1w pivot | 35 | **%17** | %6 (18) |
| S/R flip · SFP fitil | 1w salınım | 32 | **%25** | %6 (18) |
| S/R flip · SFP fitil | 2h pivot | 236 | **%18** | %8 (76) |
| S/R flip · SFP fitil | 2h salınım | 68 | **%22** | %0 (16) |
| S/R flip · SFP fitil | 4h pivot | 693 | **%24** | %12 (189) |
| S/R flip · SFP fitil | 4h salınım | 209 | **%21** | %2 (46) |
| S/R flip · SFP fitil | 6h pivot | 87 | **%30** | %4 (23) |
| S/R flip · SFP fitil | 8h pivot | 58 | **%24** | %8 (13) |
| S/R flip · SFP fitil | 1. test | 1262 | **%22** | %15 (398) |
| S/R flip · SFP fitil | 2. test | 351 | **%25** | %15 (101) |
| S/R flip · SFP fitil | 3.+ test | 265 | **%28** | %9 (55) |
| S/R flip · SFP fitil | derin (≥1 ATR) | 77 | **%35** | %9 (11) |
| S/R flip · SFP fitil | orta (0,3–1 ATR) | 478 | **%27** | %15 (120) |
| S/R flip · SFP fitil | sığ (<0,3 ATR) | 1436 | **%20** | %14 (457) |
| S/R flip · SFP fitil | güçlü kırılım (≥1 ATR) | 538 | **%24** | %12 (129) |
| S/R flip · SFP fitil | orta kırılım (0,3–1 ATR) | 789 | **%23** | %15 (241) |
| S/R flip · SFP fitil | zayıf kırılım (<0,3 ATR) | 634 | **%21** | %13 (215) |
| S/R flip · SFP fitil | 4–20 mumda döndü | 416 | **%25** | %16 (122) |
| S/R flip · SFP fitil | >20 mumda döndü | 441 | **%27** | %13 (109) |
| S/R flip · SFP fitil | hemen döndü (≤3 mum) | 944 | **%21** | %15 (319) |
| S/R flip · SFP 2 mum | hepsi | 1163 | **%28** | %24 (343) |
| S/R flip · SFP 2 mum | 1d pivot | 103 | **%27** | %23 (35) |
| S/R flip · SFP 2 mum | 1d salınım | 73 | **%32** | %25 (16) |
| S/R flip · SFP 2 mum | 1h pivot | 882 | **%26** | %24 (283) |
| S/R flip · SFP 2 mum | 1h salınım | 232 | **%28** | %27 (74) |
| S/R flip · SFP 2 mum | 2h pivot | 183 | **%21** | %16 (64) |
| S/R flip · SFP 2 mum | 2h salınım | 60 | **%22** | %32 (22) |
| S/R flip · SFP 2 mum | 4h pivot | 437 | **%30** | %24 (140) |
| S/R flip · SFP 2 mum | 4h salınım | 188 | **%31** | %24 (42) |
| S/R flip · SFP 2 mum | 6h pivot | 48 | **%33** | %36 (11) |
| S/R flip · SFP 2 mum | 8h pivot | 51 | **%33** | %27 (15) |
| S/R flip · SFP 2 mum | 1. test | 277 | **%27** | %21 (90) |
| S/R flip · SFP 2 mum | 2. test | 554 | **%28** | %20 (166) |
| S/R flip · SFP 2 mum | 3.+ test | 405 | **%31** | %34 (118) |
| S/R flip · SFP 2 mum | derin (≥1 ATR) | 208 | **%39** | %30 (50) |
| S/R flip · SFP 2 mum | orta (0,3–1 ATR) | 819 | **%28** | %23 (254) |
| S/R flip · SFP 2 mum | sığ (<0,3 ATR) | 218 | **%19** | %25 (77) |
| S/R flip · SFP 2 mum | güçlü kırılım (≥1 ATR) | 331 | **%30** | %25 (75) |
| S/R flip · SFP 2 mum | orta kırılım (0,3–1 ATR) | 546 | **%29** | %25 (169) |
| S/R flip · SFP 2 mum | zayıf kırılım (<0,3 ATR) | 406 | **%26** | %24 (142) |
| S/R flip · SFP 2 mum | 4–20 mumda döndü | 466 | **%28** | %23 (139) |
| S/R flip · SFP 2 mum | >20 mumda döndü | 315 | **%32** | %32 (81) |
| S/R flip · SFP 2 mum | hemen döndü (≤3 mum) | 404 | **%26** | %20 (135) |

## 3. Motorla (tetik v2, 15m 30m 45m 1h)

Motorun sinyal mumu bir olayın mumuysa 'varken'. Başarı motorun kendi testi (girişten X %, tepenin dışında kapanıştan önce).

### N.U: motor %29 (3866; son 1 yıl %29)

| olay / dal | n | varken | yokken | fark | son 1 yıl varken |
|---|---|---|---|---|---|
| S/R flip · test (değmeden) → 3.+ test | 42 | %50 | %29 | +21 | %50 (8) |
| seviye · test (değmeden) → 15m pivot | 96 | %47 | %28 | +18 | %52 (31) |
| S/R flip · test (değmeden) → 15m pivot | 86 | %45 | %28 | +17 | %47 (19) |
| S/R flip · SFP fitil → 3.+ test | 36 | %44 | %29 | +16 | %50 (12) |
| seviye · test (değmeden) → 1h salınım | 59 | %44 | %29 | +15 | %38 (13) |
| S/R flip · SFP fitil → zayıf kırılım (<0,3 ATR) | 39 | %44 | %29 | +15 | %43 (14) |
| seviye · test (değmeden) → 4h pivot | 55 | %42 | %29 | +13 | %50 (14) |
| seviye · test (değmeden) → 2. test | 53 | %42 | %29 | +13 | %43 (14) |
| S/R flip · test (değmeden) → 4h pivot | 46 | %41 | %29 | +13 | %33 (9) |
| S/R flip · SFP 2 mum → derin (≥1 ATR) | 68 | %41 | %29 | +13 | %46 (28) |
| S/R flip · test (değmeden) → >20 mumda döndü | 118 | %41 | %28 | +12 | %39 (28) |
| S/R flip · test (değmeden) → hemen döndü (≤3 mum) | 49 | %41 | %29 | +12 | %27 (11) |
| S/R flip · SFP fitil → orta (0,3–1 ATR) | 61 | %39 | %29 | +11 | %39 (18) |
| seviye · SFP fitil → 4h pivot | 77 | %39 | %29 | +10 | %50 (32) |
| S/R flip · SFP 2 mum → 1. test | 52 | %38 | %29 | +10 | %20 (15) |
| S/R flip · test (değmeden) | 221 | %38 | %28 | +10 | %34 (56) |
| S/R flip · test (değmeden) → değmeden | 221 | %38 | %28 | +10 | %34 (56) |
| seviye · test (değmeden) → 30m pivot | 56 | %38 | %29 | +9 | %38 (16) |
| seviye · test (değmeden) → 1h pivot | 169 | %37 | %29 | +8 | %37 (46) |
| S/R flip · SFP fitil → 15m pivot | 68 | %37 | %29 | +8 | %14 (21) |
| S/R flip · test (değmeden) → orta kırılım (0,3–1 ATR) | 79 | %37 | %29 | +8 | %41 (22) |
| seviye · test (değmeden) | 279 | %36 | %28 | +8 | %41 (82) |
| seviye · test (değmeden) → değmeden | 279 | %36 | %28 | +8 | %41 (82) |
| seviye · SFP fitil → 15m pivot | 66 | %36 | %29 | +8 | %35 (23) |
| S/R flip · test (değmeden) → güçlü kırılım (≥1 ATR) | 128 | %36 | %29 | +7 | %33 (30) |
| seviye · SFP fitil → 4h salınım | 36 | %36 | %29 | +7 | %39 (23) |
| S/R flip · test (değmeden) → 2. test | 50 | %36 | %29 | +7 | %18 (11) |
| S/R flip · SFP fitil → >20 mumda döndü | 109 | %36 | %29 | +7 | %31 (35) |
| S/R flip · test (değmeden) → 1h pivot | 109 | %36 | %29 | +7 | %21 (19) |
| S/R flip · SFP 2 mum → 45m pivot | 39 | %36 | %29 | +7 | %23 (13) |
| seviye · SFP fitil → 1h salınım | 67 | %36 | %29 | +7 | %56 (32) |
| S/R flip · test (değmeden) → 1. test | 135 | %36 | %29 | +7 | %35 (37) |
| S/R flip · SFP fitil → 1h pivot | 87 | %36 | %29 | +7 | %31 (35) |
| S/R flip · SFP 2 mum → orta kırılım (0,3–1 ATR) | 107 | %36 | %29 | +7 | %37 (43) |
| seviye · test (değmeden) → 1. test | 208 | %35 | %29 | +6 | %38 (61) |
| seviye · SFP fitil → 1. test | 154 | %34 | %29 | +6 | %35 (60) |
| seviye · SFP fitil | 211 | %34 | %29 | +5 | %39 (76) |
| seviye · SFP 2 mum → 45m pivot | 90 | %33 | %29 | +5 | %33 (33) |
| seviye · SFP fitil → orta (0,3–1 ATR) | 90 | %33 | %29 | +5 | %30 (33) |
| S/R flip · SFP 2 mum → hemen döndü (≤3 mum) | 42 | %33 | %29 | +5 | %29 (17) |
| seviye · test (değmeden) → 3.+ test | 42 | %33 | %29 | +5 | %50 (12) |
| herhangi olay | 1337 | %32 | %27 | +4 | %34 (407) |
| seviye · SFP 2 mum → 1. test | 282 | %33 | %29 | +4 | %38 (80) |
| seviye · SFP 2 mum → derin (≥1 ATR) | 223 | %33 | %29 | +4 | %34 (67) |
| seviye · SFP fitil → sığ (<0,3 ATR) | 119 | %33 | %29 | +4 | %44 (45) |
| seviye · SFP 2 mum → 2. test | 242 | %33 | %29 | +4 | %36 (90) |
| S/R flip · SFP fitil → 1. test | 104 | %33 | %29 | +4 | %25 (36) |
| seviye · SFP fitil → 1h pivot | 137 | %32 | %29 | +3 | %40 (52) |
| S/R flip · SFP 2 mum → >20 mumda döndü | 160 | %32 | %29 | +3 | %22 (58) |
| S/R flip · SFP fitil | 183 | %32 | %29 | +3 | %27 (63) |
| seviye · SFP 2 mum → 4h pivot | 117 | %32 | %29 | +3 | %30 (37) |
| S/R flip · SFP 2 mum → 30m pivot | 70 | %31 | %29 | +3 | %26 (27) |
| S/R flip · SFP 2 mum → orta (0,3–1 ATR) | 182 | %31 | %29 | +3 | %23 (62) |
| S/R flip · SFP 2 mum → 4h pivot | 48 | %31 | %29 | +2 | %44 (18) |
| seviye · SFP 2 mum | 554 | %31 | %29 | +2 | %34 (170) |
| seviye · SFP 2 mum → 1h pivot | 310 | %31 | %29 | +2 | %29 (108) |
| seviye · SFP 2 mum → 3.+ test | 158 | %31 | %29 | +2 | %29 (48) |
| S/R flip · SFP 2 mum → 15m pivot | 113 | %31 | %29 | +2 | %32 (34) |
| seviye · SFP fitil → 2. test | 68 | %31 | %29 | +2 | %44 (25) |
| seviye · SFP 2 mum → 30m pivot | 133 | %31 | %29 | +2 | %36 (45) |
| S/R flip · SFP 2 mum → 2. test | 114 | %31 | %29 | +2 | %27 (44) |
| S/R flip · SFP fitil → hemen döndü (≤3 mum) | 49 | %31 | %29 | +2 | %21 (19) |
| S/R flip · SFP fitil → güçlü kırılım (≥1 ATR) | 83 | %30 | %29 | +1 | %22 (23) |
| S/R flip · SFP 2 mum → zayıf kırılım (<0,3 ATR) | 50 | %30 | %29 | +1 | %32 (22) |
| seviye · SFP 2 mum → 1h salınım | 97 | %30 | %29 | +1 | %22 (27) |
| S/R flip · test (değmeden) → 45m pivot | 37 | %30 | %29 | +1 | %9 (11) |
| seviye · SFP 2 mum → orta (0,3–1 ATR) | 316 | %29 | %29 | +1 | %31 (104) |
| S/R flip · SFP 2 mum | 283 | %29 | %29 | +0 | %25 (100) |
| seviye · SFP 2 mum → 15m pivot | 232 | %29 | %29 | +0 | %35 (60) |
| S/R flip · SFP fitil → sığ (<0,3 ATR) | 127 | %29 | %29 | +0 | %26 (43) |
| S/R flip · test (değmeden) → 4–20 mumda döndü | 55 | %29 | %29 | +0 | %29 (17) |
| seviye · SFP fitil → 30m pivot | 45 | %29 | %29 | +0 | %31 (13) |
| S/R flip · SFP 2 mum → 3.+ test | 135 | %28 | %29 | -1 | %29 (48) |
| seviye · SFP fitil → 3.+ test | 33 | %27 | %29 | -2 | %46 (13) |
| S/R flip · SFP 2 mum → 1h pivot | 154 | %27 | %29 | -2 | %25 (60) |
| S/R flip · SFP fitil → orta kırılım (0,3–1 ATR) | 67 | %27 | %29 | -2 | %25 (28) |
| S/R flip · SFP 2 mum → güçlü kırılım (≥1 ATR) | 145 | %26 | %29 | -3 | %19 (48) |
| S/R flip · test (değmeden) → 30m pivot | 44 | %25 | %29 | -4 | %21 (14) |
| seviye · SFP 2 mum → sığ (<0,3 ATR) | 57 | %25 | %29 | -4 | %27 (15) |
| S/R flip · SFP fitil → 2. test | 52 | %23 | %29 | -6 | %12 (17) |
| S/R flip · SFP fitil → 30m pivot | 44 | %23 | %29 | -6 | %27 (15) |
| S/R flip · SFP 2 mum → 4–20 mumda döndü | 83 | %22 | %29 | -7 | %27 (26) |
| seviye · test (değmeden) → 45m pivot | 48 | %21 | %29 | -8 | %0 (14) |
| S/R flip · SFP 2 mum → sığ (<0,3 ATR) | 52 | %13 | %29 | -16 | %16 (19) |

### P.U: motor %30 (3082; son 1 yıl %26)

| olay / dal | n | varken | yokken | fark | son 1 yıl varken |
|---|---|---|---|---|---|
| S/R flip · SFP 2 mum → 4–20 mumda döndü | 50 | %50 | %30 | +20 | %47 (19) |
| S/R flip · SFP 2 mum → zayıf kırılım (<0,3 ATR) | 34 | %44 | %30 | +14 | %38 (13) |
| S/R flip · SFP 2 mum → güçlü kırılım (≥1 ATR) | 122 | %43 | %30 | +13 | %34 (50) |
| S/R flip · SFP 2 mum → derin (≥1 ATR) | 81 | %43 | %30 | +13 | %27 (26) |
| S/R flip · SFP 2 mum → 1. test | 37 | %43 | %30 | +13 | %35 (17) |
| S/R flip · SFP 2 mum → 45m pivot | 41 | %41 | %30 | +11 | %44 (16) |
| seviye · SFP 2 mum → 4h salınım | 35 | %40 | %30 | +10 | %39 (18) |
| seviye · SFP 2 mum → derin (≥1 ATR) | 205 | %39 | %30 | +9 | %35 (74) |
| seviye · SFP 2 mum → 45m pivot | 82 | %39 | %30 | +9 | %42 (31) |
| seviye · SFP 2 mum → 1h salınım | 94 | %38 | %30 | +8 | %28 (40) |
| S/R flip · SFP 2 mum | 224 | %38 | %30 | +8 | %31 (91) |
| seviye · SFP 2 mum → 3.+ test | 174 | %37 | %30 | +7 | %35 (66) |
| S/R flip · SFP 2 mum → 30m pivot | 59 | %37 | %30 | +7 | %33 (24) |
| seviye · test (değmeden) → 3.+ test | 43 | %37 | %30 | +7 | %38 (16) |
| seviye · SFP 2 mum → 30m pivot | 108 | %37 | %30 | +7 | %35 (43) |
| S/R flip · SFP fitil → 30m pivot | 35 | %37 | %30 | +7 | %25 (8) |
| S/R flip · SFP 2 mum → 4h pivot | 38 | %37 | %30 | +6 | %18 (11) |
| S/R flip · SFP 2 mum → 1h pivot | 107 | %36 | %30 | +6 | %35 (40) |
| seviye · SFP 2 mum → 2. test | 221 | %36 | %30 | +6 | %31 (89) |
| S/R flip · SFP 2 mum → 2. test | 88 | %36 | %30 | +6 | %30 (37) |
| seviye · SFP 2 mum | 496 | %35 | %30 | +6 | %34 (200) |
| S/R flip · SFP 2 mum → 15m pivot | 69 | %36 | %30 | +6 | %23 (30) |
| seviye · SFP 2 mum → 1h pivot | 283 | %35 | %30 | +5 | %32 (117) |
| seviye · SFP 2 mum → 1. test | 212 | %35 | %30 | +5 | %36 (92) |
| S/R flip · SFP 2 mum → orta (0,3–1 ATR) | 136 | %35 | %30 | +5 | %33 (60) |
| seviye · SFP fitil → 3.+ test | 37 | %35 | %30 | +5 | %21 (14) |
| S/R flip · SFP 2 mum → 3.+ test | 112 | %35 | %30 | +4 | %28 (46) |
| seviye · SFP 2 mum → 4h pivot | 116 | %34 | %30 | +4 | %37 (51) |
| S/R flip · SFP 2 mum → >20 mumda döndü | 150 | %34 | %30 | +4 | %25 (59) |
| seviye · SFP 2 mum → 15m pivot | 186 | %34 | %30 | +4 | %30 (77) |
| seviye · SFP 2 mum → orta (0,3–1 ATR) | 286 | %34 | %30 | +3 | %35 (127) |
| seviye · SFP 2 mum → sığ (<0,3 ATR) | 46 | %33 | %30 | +2 | %27 (15) |
| herhangi olay | 1125 | %32 | %30 | +2 | %25 (416) |
| S/R flip · SFP fitil → güçlü kırılım (≥1 ATR) | 71 | %32 | %30 | +2 | %12 (24) |
| S/R flip · test (değmeden) → 4–20 mumda döndü | 34 | %32 | %30 | +2 | %25 (8) |
| S/R flip · SFP fitil → orta (0,3–1 ATR) | 48 | %31 | %30 | +1 | %21 (19) |
| S/R flip · SFP fitil → 1. test | 74 | %31 | %30 | +1 | %23 (22) |
| seviye · test (değmeden) → 1h salınım | 52 | %31 | %30 | +0 | %24 (17) |
| seviye · SFP fitil → orta (0,3–1 ATR) | 85 | %31 | %30 | +0 | %15 (33) |
| seviye · SFP fitil → 2. test | 50 | %30 | %31 | -1 | %12 (8) |
| S/R flip · test (değmeden) → 30m pivot | 37 | %30 | %31 | -1 | %0 (10) |
| seviye · test (değmeden) → 30m pivot | 64 | %30 | %31 | -1 | %28 (25) |
| seviye · test (değmeden) | 257 | %29 | %31 | -2 | %18 (83) |
| seviye · test (değmeden) → değmeden | 257 | %29 | %31 | -2 | %18 (83) |
| S/R flip · test (değmeden) → 3.+ test | 42 | %29 | %31 | -2 | %0 (11) |
| seviye · SFP fitil → 30m pivot | 42 | %29 | %31 | -2 | %19 (16) |
| S/R flip · SFP fitil → 15m pivot | 53 | %28 | %31 | -2 | %18 (17) |
| seviye · SFP fitil → 1h salınım | 57 | %28 | %31 | -2 | %13 (15) |
| seviye · test (değmeden) → 1. test | 166 | %27 | %31 | -4 | %11 (46) |
| S/R flip · SFP 2 mum → orta kırılım (0,3–1 ATR) | 82 | %27 | %31 | -4 | %22 (36) |
| seviye · SFP fitil | 188 | %27 | %31 | -4 | %14 (64) |
| seviye · test (değmeden) → 1h pivot | 159 | %26 | %31 | -4 | %18 (50) |
| seviye · test (değmeden) → 2. test | 61 | %26 | %31 | -4 | %21 (24) |
| seviye · test (değmeden) → 15m pivot | 80 | %26 | %31 | -4 | %4 (24) |
| S/R flip · test (değmeden) → >20 mumda döndü | 96 | %26 | %31 | -5 | %3 (32) |
| seviye · SFP fitil → 4h pivot | 81 | %26 | %31 | -5 | %11 (28) |
| S/R flip · SFP fitil → >20 mumda döndü | 93 | %26 | %31 | -5 | %10 (31) |
| S/R flip · SFP fitil → orta kırılım (0,3–1 ATR) | 47 | %26 | %31 | -5 | %12 (8) |
| S/R flip · test (değmeden) → güçlü kırılım (≥1 ATR) | 71 | %25 | %31 | -5 | %8 (25) |
| S/R flip · SFP fitil | 138 | %25 | %31 | -5 | %12 (40) |
| S/R flip · SFP fitil → 3.+ test | 36 | %25 | %31 | -6 | %0 (9) |
| S/R flip · test (değmeden) → 1. test | 73 | %25 | %31 | -6 | %8 (24) |
| S/R flip · SFP fitil → 1h pivot | 65 | %25 | %31 | -6 | %31 (13) |
| seviye · test (değmeden) → 45m pivot | 41 | %24 | %31 | -6 | %17 (12) |
| seviye · SFP fitil → 4h salınım | 37 | %24 | %31 | -6 | %7 (15) |
| S/R flip · SFP fitil → hemen döndü (≤3 mum) | 33 | %24 | %31 | -6 | %29 (7) |
| S/R flip · test (değmeden) | 161 | %24 | %31 | -7 | %8 (53) |
| S/R flip · test (değmeden) → değmeden | 161 | %24 | %31 | -7 | %8 (53) |
| S/R flip · test (değmeden) → orta kırılım (0,3–1 ATR) | 71 | %24 | %31 | -7 | %8 (25) |
| seviye · SFP fitil → 1h pivot | 120 | %23 | %31 | -7 | %14 (37) |
| seviye · SFP fitil → 1. test | 134 | %23 | %31 | -8 | %12 (56) |
| S/R flip · test (değmeden) → 15m pivot | 61 | %23 | %31 | -8 | %14 (22) |
| S/R flip · SFP fitil → zayıf kırılım (<0,3 ATR) | 35 | %23 | %31 | -8 | %11 (9) |
| seviye · SFP fitil → sığ (<0,3 ATR) | 100 | %23 | %31 | -8 | %17 (30) |
| S/R flip · SFP fitil → sığ (<0,3 ATR) | 96 | %23 | %31 | -8 | %5 (21) |
| seviye · SFP fitil → 15m pivot | 47 | %21 | %31 | -9 | %14 (14) |
| S/R flip · SFP fitil → 2. test | 38 | %21 | %31 | -10 | %0 (10) |
| seviye · test (değmeden) → 4h pivot | 55 | %20 | %31 | -11 | %14 (21) |
| S/R flip · test (değmeden) → 2. test | 46 | %20 | %31 | -11 | %11 (18) |
| seviye · SFP fitil → 45m pivot | 32 | %19 | %31 | -12 | %0 (10) |
| S/R flip · test (değmeden) → 1h pivot | 83 | %18 | %31 | -13 | %0 (28) |
| S/R flip · test (değmeden) → hemen döndü (≤3 mum) | 31 | %10 | %31 | -21 | %8 (13) |

## 4. SFP'de (olayda) girseydik: hemen mi, motor gibi 5 mum bekleyerek mi

Olayların tepe mumunda uyumsuzluk (RSI veya CVD, 1. kural veya onaylı 2. kural) var mı. 'Hemen' = olayın kapanışında giriş. '5 mum' = tepe mumundan 5 mum sonra, arada tepenin dışında kapanış yoksa (motorun beklemesi); kapanış olduysa işlem yok. 100 olayda kazanılan = başarılı / bütün olaylar (bekleyişte elenen işlem açılmadı sayılır, kayıp değil).

### N.U

| Dilim | olay | uyumsuzluk | hemen: başarılı | 5 mum: açılan | 5 mum: başarılı | 100 olayda kazanılan hemen / 5 mum | uyumsuzluksuz hemen |
|---|---|---|---|---|---|---|---|
| 15m | 6257 | 2855 | %20 | %62 | %26 | 20 / 16 | %20 |
| 30m | 3252 | 1473 | %24 | %63 | %29 | 24 / 18 | %22 |
| 45m | 2089 | 935 | %23 | %64 | %32 | 23 / 20 | %22 |
| 1h | 1517 | 727 | %22 | %65 | %29 | 22 / 19 | %20 |
| **LTF** | 13115 | 5990 | **%22** | %63 | **%28** | 22 / 18 | %21 |
| 2h | 1208 | 605 | %24 | %61 | %32 | 24 / 20 | %21 |
| 4h | 976 | 495 | %27 | %65 | %34 | 27 / 22 | %24 |
| 6h | 831 | 425 | %26 | %61 | %34 | 26 / 21 | %22 |
| 8h | 713 | 421 | %25 | %60 | %34 | 25 / 21 | %23 |
| 12h | 263 | 145 | %20 | %54 | %29 | 20 / 16 | %19 |
| 1d | 188 | 105 | %20 | %59 | %26 | 20 / 15 | %18 |
| **HTF** | 4179 | 2196 | **%25** | %61 | **%33** | 25 / 20 | %22 |

### P.U

| Dilim | olay | uyumsuzluk | hemen: başarılı | 5 mum: açılan | 5 mum: başarılı | 100 olayda kazanılan hemen / 5 mum | uyumsuzluksuz hemen |
|---|---|---|---|---|---|---|---|
| 15m | 6705 | 2900 | %22 | %64 | %28 | 22 / 18 | %22 |
| 30m | 3565 | 1489 | %26 | %65 | %33 | 26 / 21 | %24 |
| 45m | 2321 | 985 | %27 | %67 | %31 | 27 / 21 | %24 |
| 1h | 1667 | 699 | %27 | %67 | %35 | 27 / 23 | %24 |
| **LTF** | 14258 | 6073 | **%24** | %65 | **%30** | 24 / 20 | %23 |
| 2h | 1383 | 557 | %26 | %64 | %35 | 26 / 22 | %25 |
| 4h | 1077 | 434 | %28 | %62 | %40 | 28 / 25 | %26 |
| 6h | 851 | 327 | %27 | %61 | %36 | 27 / 22 | %25 |
| 8h | 803 | 312 | %30 | %66 | %38 | 30 / 25 | %29 |
| 12h | 333 | 98 | %26 | %64 | %32 | 26 / 20 | %31 |
| 1d | 220 | 68 | %34 | %53 | %50 | 34 / 26 | %32 |
| **HTF** | 4667 | 1796 | **%27** | %63 | **%37** | 27 / 23 | %26 |
