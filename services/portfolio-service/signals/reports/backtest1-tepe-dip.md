# Backtest 1: BTC tepe ve diplerinde RSI, CVD ve fib

Veri: BYBIT:BTCUSD.P, 27.11.2023 – 27.11.2026. Tepe/dip: yüzde zigzag (1h %3, 4h %5, 6h %6, 8h %7, 12h %8, 1d %10, 3d %15, 1w %20). Uyumsuzluk: 1. kural (önceki mum) veya 2. kural (gösterge iki mum önce döndüyse iki önceki mum, bir alt dilimde onaylı; 5m'de onaysız). Her tepe/dip için o dilimden 5m'ye kadar her dilimde, tepenin tam anını içeren mum. Parantez: aynı dilimde tepe olmayan sıradan 'önceki mumdan yüksek tepe' mumlarında aynı oran (referans).

## 1h tepeleri (379) · N.U

Konum: kırılım 150 (%40) · bölge 108 (%28) · sığ 47 (%12) · SFP 40 (%11) · 0,886–1 33 (%9) · yok 1 (%0) · fib (bölge veya SFP) %39

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 1h | %46 (%30) | %44 (%43) | %28 (%19) | %18 | %18 | %11 |
| 30m | %47 (%31) | %42 (%42) | %32 (%19) | %19 | %17 | %14 |
| 15m | %47 (%35) | %40 (%39) | %30 (%21) | %20 | %17 | %13 |
| 5m | %41 (%38) | %35 (%34) | %22 (%20) | %17 | %15 | %10 |

Kendi diliminde (1h) RSI veya CVD: %61 · 1h → 5m herhangi bir dilimde: RSI %78, CVD %64, ikisinden biri %86 (referans %81) · uyumsuz dilim sayısı medyan 2 / 4

- bölge (108): herhangi bir dilimde RSI %79, CVD %69, kendi diliminde RSI veya CVD %62
- SFP (40): herhangi bir dilimde RSI %92, CVD %70, kendi diliminde RSI veya CVD %62
- kırılım (150): herhangi bir dilimde RSI %78, CVD %61, kendi diliminde RSI veya CVD %60

## 1h dipleri (380) · P.U

Konum: kırılım 120 (%32) · bölge 114 (%30) · SFP 61 (%16) · sığ 49 (%13) · 0,886–1 35 (%9) · yok 1 (%0) · fib (bölge veya SFP) %46

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 1h | %43 (%32) | %30 (%38) | %23 (%19) | %19 | %14 | %11 |
| 30m | %42 (%34) | %28 (%35) | %22 (%20) | %18 | %12 | %9 |
| 15m | %51 (%38) | %32 (%33) | %27 (%21) | %21 | %14 | %11 |
| 5m | %47 (%40) | %30 (%29) | %22 (%18) | %19 | %13 | %8 |

Kendi diliminde (1h) RSI veya CVD: %49 · 1h → 5m herhangi bir dilimde: RSI %76, CVD %54, ikisinden biri %79 (referans %78) · uyumsuz dilim sayısı medyan 2 / 4

- bölge (114): herhangi bir dilimde RSI %75, CVD %51, kendi diliminde RSI veya CVD %54
- SFP (61): herhangi bir dilimde RSI %70, CVD %57, kendi diliminde RSI veya CVD %36
- kırılım (120): herhangi bir dilimde RSI %78, CVD %48, kendi diliminde RSI veya CVD %45

## 4h tepeleri (133) · N.U

Konum: kırılım 51 (%38) · bölge 50 (%38) · SFP 15 (%11) · 0,886–1 9 (%7) · sığ 7 (%5) · yok 1 (%1) · fib (bölge veya SFP) %49

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 4h | %49 (%32) | %51 (%51) | %31 (%23) | %25 | %29 | %16 |
| 1h | %51 (%35) | %42 (%42) | %29 (%23) | %26 | %20 | %16 |
| 30m | %53 (%38) | %45 (%40) | %33 (%23) | %26 | %24 | %20 |
| 15m | %52 (%41) | %42 (%39) | %34 (%24) | %24 | %20 | %16 |
| 5m | %44 (%39) | %30 (%35) | %22 (%21) | %20 | %14 | %11 |

Kendi diliminde (4h) RSI veya CVD: %69 · 4h → 5m herhangi bir dilimde: RSI %88, CVD %75, ikisinden biri %92 (referans %90) · uyumsuz dilim sayısı medyan 3 / 5

- bölge (50): herhangi bir dilimde RSI %88, CVD %74, kendi diliminde RSI veya CVD %74
- SFP (15): herhangi bir dilimde RSI %93, CVD %80, kendi diliminde RSI veya CVD %87
- kırılım (51): herhangi bir dilimde RSI %86, CVD %73, kendi diliminde RSI veya CVD %63

## 4h dipleri (133) · P.U

Konum: bölge 56 (%42) · kırılım 42 (%32) · SFP 22 (%17) · 0,886–1 9 (%7) · sığ 3 (%2) · yok 1 (%1) · fib (bölge veya SFP) %59

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 4h | %45 (%30) | %25 (%37) | %21 (%19) | %25 | %15 | %14 |
| 1h | %44 (%36) | %25 (%36) | %22 (%20) | %25 | %17 | %14 |
| 30m | %44 (%40) | %29 (%33) | %25 (%21) | %23 | %20 | %15 |
| 15m | %56 (%43) | %34 (%32) | %29 (%22) | %32 | %23 | %20 |
| 5m | %47 (%42) | %29 (%28) | %22 (%19) | %25 | %19 | %13 |

Kendi diliminde (4h) RSI veya CVD: %49 · 4h → 5m herhangi bir dilimde: RSI %83, CVD %59, ikisinden biri %86 (referans %85) · uyumsuz dilim sayısı medyan 2 / 5

- bölge (56): herhangi bir dilimde RSI %82, CVD %62, kendi diliminde RSI veya CVD %45
- SFP (22): herhangi bir dilimde RSI %77, CVD %59, kendi diliminde RSI veya CVD %45
- kırılım (42): herhangi bir dilimde RSI %86, CVD %55, kendi diliminde RSI veya CVD %57

## 6h tepeleri (87) · N.U

Konum: bölge 37 (%43) · kırılım 29 (%33) · SFP 13 (%15) · 0,886–1 5 (%6) · sığ 2 (%2) · yok 1 (%1) · fib (bölge veya SFP) %57

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 6h | %49 (%30) | %51 (%50) | %37 (%22) | %26 | %36 | %25 |
| 4h | %49 (%35) | %51 (%52) | %32 (%25) | %29 | %33 | %22 |
| 1h | %56 (%38) | %43 (%44) | %32 (%25) | %30 | %24 | %20 |
| 30m | %60 (%39) | %46 (%41) | %37 (%24) | %32 | %26 | %22 |
| 15m | %51 (%41) | %44 (%38) | %34 (%24) | %29 | %25 | %20 |
| 5m | %48 (%39) | %32 (%34) | %23 (%20) | %29 | %23 | %16 |

Kendi diliminde (6h) RSI veya CVD: %63 · 6h → 5m herhangi bir dilimde: RSI %92, CVD %79, ikisinden biri %95 (referans %92) · uyumsuz dilim sayısı medyan 4 / 6

- bölge (37): herhangi bir dilimde RSI %95, CVD %86, kendi diliminde RSI veya CVD %62
- SFP (13): herhangi bir dilimde RSI %100, CVD %85, kendi diliminde RSI veya CVD %69
- kırılım (29): herhangi bir dilimde RSI %90, CVD %69, kendi diliminde RSI veya CVD %59

## 6h dipleri (88) · P.U

Konum: bölge 36 (%41) · kırılım 28 (%32) · SFP 15 (%17) · 0,886–1 5 (%6) · sığ 3 (%3) · yok 1 (%1) · fib (bölge veya SFP) %58

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 6h | %52 (%30) | %22 (%34) | %18 (%16) | %30 | %10 | %7 |
| 4h | %45 (%32) | %26 (%37) | %20 (%19) | %24 | %15 | %12 |
| 1h | %43 (%39) | %19 (%35) | %18 (%22) | %22 | %11 | %10 |
| 30m | %43 (%40) | %25 (%33) | %22 (%21) | %22 | %12 | %10 |
| 15m | %58 (%44) | %34 (%32) | %31 (%22) | %32 | %22 | %18 |
| 5m | %53 (%44) | %31 (%29) | %24 (%21) | %28 | %20 | %16 |

Kendi diliminde (6h) RSI veya CVD: %55 · 6h → 5m herhangi bir dilimde: RSI %86, CVD %58, ikisinden biri %90 (referans %89) · uyumsuz dilim sayısı medyan 3 / 6

- bölge (36): herhangi bir dilimde RSI %86, CVD %58, kendi diliminde RSI veya CVD %67
- SFP (15): herhangi bir dilimde RSI %80, CVD %47, kendi diliminde RSI veya CVD %33
- kırılım (28): herhangi bir dilimde RSI %93, CVD %68, kendi diliminde RSI veya CVD %61

## 8h tepeleri (68) · N.U

Konum: bölge 27 (%40) · kırılım 25 (%37) · SFP 9 (%13) · 0,886–1 5 (%7) · yok 1 (%1) · sığ 1 (%1) · fib (bölge veya SFP) %53

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 8h | %46 (%30) | %53 (%51) | %34 (%22) | %21 | %32 | %19 |
| 6h | %53 (%29) | %51 (%49) | %40 (%21) | %26 | %34 | %25 |
| 4h | %50 (%34) | %50 (%50) | %29 (%24) | %25 | %31 | %18 |
| 1h | %56 (%37) | %38 (%44) | %28 (%25) | %28 | %22 | %18 |
| 30m | %59 (%38) | %41 (%42) | %32 (%24) | %26 | %25 | %19 |
| 15m | %50 (%41) | %43 (%38) | %34 (%24) | %26 | %25 | %21 |
| 5m | %49 (%39) | %31 (%36) | %22 (%22) | %26 | %22 | %16 |

Kendi diliminde (8h) RSI veya CVD: %65 · 8h → 5m herhangi bir dilimde: RSI %93, CVD %82, ikisinden biri %97 (referans %93) · uyumsuz dilim sayısı medyan 5 / 7

- bölge (27): herhangi bir dilimde RSI %93, CVD %89, kendi diliminde RSI veya CVD %59
- SFP (9): herhangi bir dilimde RSI %100, CVD %100, kendi diliminde RSI veya CVD %78
- kırılım (25): herhangi bir dilimde RSI %88, CVD %68, kendi diliminde RSI veya CVD %64

## 8h dipleri (69) · P.U

Konum: bölge 27 (%39) · kırılım 18 (%26) · SFP 14 (%20) · 0,886–1 6 (%9) · sığ 3 (%4) · yok 1 (%1) · fib (bölge veya SFP) %59

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 8h | %29 (%31) | %18 (%35) | %12 (%18) | %10 | %9 | %4 |
| 6h | %51 (%30) | %22 (%33) | %19 (%17) | %29 | %10 | %9 |
| 4h | %46 (%32) | %29 (%36) | %22 (%19) | %22 | %14 | %12 |
| 1h | %46 (%39) | %19 (%36) | %17 (%22) | %26 | %9 | %7 |
| 30m | %42 (%40) | %25 (%33) | %20 (%20) | %23 | %13 | %10 |
| 15m | %57 (%44) | %33 (%32) | %29 (%21) | %35 | %20 | %16 |
| 5m | %54 (%44) | %28 (%28) | %20 (%19) | %29 | %19 | %13 |

Kendi diliminde (8h) RSI veya CVD: %35 · 8h → 5m herhangi bir dilimde: RSI %88, CVD %57, ikisinden biri %91 (referans %91) · uyumsuz dilim sayısı medyan 4 / 7

- bölge (27): herhangi bir dilimde RSI %93, CVD %59, kendi diliminde RSI veya CVD %30
- SFP (14): herhangi bir dilimde RSI %86, CVD %43, kendi diliminde RSI veya CVD %14
- kırılım (18): herhangi bir dilimde RSI %89, CVD %67, kendi diliminde RSI veya CVD %56

## 12h tepeleri (53) · N.U

Konum: kırılım 20 (%38) · bölge 18 (%34) · SFP 10 (%19) · 0,886–1 2 (%4) · sığ 2 (%4) · yok 1 (%2) · fib (bölge veya SFP) %53

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 12h | %45 (%29) | %49 (%51) | %32 (%20) | %23 | %28 | %19 |
| 8h | %47 (%34) | %53 (%53) | %36 (%24) | %23 | %32 | %23 |
| 6h | %49 (%34) | %49 (%49) | %38 (%24) | %25 | %26 | %21 |
| 4h | %47 (%38) | %47 (%49) | %26 (%26) | %21 | %26 | %15 |
| 1h | %60 (%40) | %38 (%42) | %30 (%25) | %28 | %21 | %19 |
| 30m | %62 (%41) | %40 (%40) | %34 (%25) | %30 | %25 | %21 |
| 15m | %53 (%44) | %40 (%37) | %34 (%26) | %26 | %23 | %21 |
| 5m | %51 (%40) | %26 (%34) | %19 (%22) | %26 | %19 | %13 |

Kendi diliminde (12h) RSI veya CVD: %62 · 12h → 5m herhangi bir dilimde: RSI %92, CVD %85, ikisinden biri %100 (referans %94) · uyumsuz dilim sayısı medyan 5 / 8

- bölge (18): herhangi bir dilimde RSI %94, CVD %89, kendi diliminde RSI veya CVD %61
- SFP (10): herhangi bir dilimde RSI %90, CVD %100, kendi diliminde RSI veya CVD %60
- kırılım (20): herhangi bir dilimde RSI %90, CVD %70, kendi diliminde RSI veya CVD %55

## 12h dipleri (54) · P.U

Konum: bölge 16 (%30) · kırılım 16 (%30) · SFP 11 (%20) · 0,886–1 6 (%11) · sığ 4 (%7) · yok 1 (%2) · fib (bölge veya SFP) %50

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 12h | %30 (%30) | %11 (%31) | %8 (%15) | %19 | %9 | %6 |
| 8h | %28 (%35) | %13 (%34) | %9 (%20) | %11 | %6 | %4 |
| 6h | %49 (%34) | %19 (%34) | %15 (%19) | %23 | %8 | %6 |
| 4h | %46 (%37) | %26 (%36) | %19 (%21) | %17 | %9 | %7 |
| 1h | %46 (%42) | %20 (%34) | %19 (%23) | %20 | %7 | %6 |
| 30m | %41 (%42) | %24 (%30) | %20 (%21) | %19 | %11 | %7 |
| 15m | %56 (%46) | %30 (%31) | %26 (%22) | %28 | %17 | %13 |
| 5m | %50 (%44) | %26 (%26) | %22 (%19) | %22 | %15 | %11 |

Kendi diliminde (12h) RSI veya CVD: %34 · 12h → 5m herhangi bir dilimde: RSI %85, CVD %54, ikisinden biri %91 (referans %92) · uyumsuz dilim sayısı medyan 4 / 8

- bölge (16): herhangi bir dilimde RSI %88, CVD %50, kendi diliminde RSI veya CVD %44
- SFP (11): herhangi bir dilimde RSI %82, CVD %64, kendi diliminde RSI veya CVD %45
- kırılım (16): herhangi bir dilimde RSI %88, CVD %62, kendi diliminde RSI veya CVD %31

## 1d tepeleri (38) · N.U

Konum: kırılım 14 (%37) · bölge 13 (%34) · SFP 7 (%18) · sığ 2 (%5) · yok 1 (%3) · 0,886–1 1 (%3) · fib (bölge veya SFP) %53

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 1d | %34 (%30) | %45 (%52) | %24 (%23) | %18 | %26 | %13 |
| 12h | %39 (%32) | %45 (%50) | %26 (%22) | %18 | %24 | %13 |
| 8h | %37 (%36) | %50 (%51) | %26 (%25) | %18 | %32 | %16 |
| 6h | %42 (%34) | %45 (%46) | %32 (%22) | %24 | %26 | %21 |
| 4h | %45 (%39) | %50 (%46) | %26 (%26) | %24 | %29 | %16 |
| 1h | %47 (%42) | %37 (%42) | %24 (%25) | %29 | %24 | %21 |
| 30m | %55 (%45) | %34 (%39) | %29 (%26) | %29 | %24 | %21 |
| 15m | %53 (%45) | %37 (%36) | %32 (%26) | %32 | %24 | %24 |
| 5m | %61 (%39) | %24 (%33) | %18 (%22) | %32 | %13 | %8 |

Kendi diliminde (1d) RSI veya CVD: %55 · 1d → 5m herhangi bir dilimde: RSI %92, CVD %89, ikisinden biri %100 (referans %95) · uyumsuz dilim sayısı medyan 6 / 9

- bölge (13): herhangi bir dilimde RSI %92, CVD %92, kendi diliminde RSI veya CVD %62
- SFP (7): herhangi bir dilimde RSI %100, CVD %86, kendi diliminde RSI veya CVD %57
- kırılım (14): herhangi bir dilimde RSI %86, CVD %86, kendi diliminde RSI veya CVD %50

## 1d dipleri (38) · P.U

Konum: SFP 12 (%32) · bölge 10 (%26) · kırılım 8 (%21) · 0,886–1 5 (%13) · sığ 2 (%5) · yok 1 (%3) · fib (bölge veya SFP) %58

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 1d | %41 (%29) | %8 (%25) | %8 (%13) | %27 | %5 | %5 |
| 12h | %35 (%30) | %8 (%28) | %8 (%15) | %27 | %5 | %5 |
| 8h | %35 (%33) | %16 (%29) | %14 (%16) | %22 | %8 | %8 |
| 6h | %43 (%36) | %22 (%29) | %19 (%17) | %24 | %11 | %11 |
| 4h | %53 (%34) | %29 (%30) | %21 (%17) | %29 | %13 | %11 |
| 1h | %45 (%44) | %24 (%31) | %21 (%23) | %21 | %13 | %11 |
| 30m | %39 (%43) | %26 (%27) | %24 (%20) | %24 | %13 | %11 |
| 15m | %53 (%48) | %29 (%30) | %24 (%23) | %32 | %21 | %16 |
| 5m | %55 (%44) | %26 (%26) | %26 (%18) | %26 | %13 | %13 |

Kendi diliminde (1d) RSI veya CVD: %41 · 1d → 5m herhangi bir dilimde: RSI %84, CVD %58, ikisinden biri %89 (referans %92) · uyumsuz dilim sayısı medyan 5 / 9

- bölge (10): herhangi bir dilimde RSI %80, CVD %60, kendi diliminde RSI veya CVD %40
- SFP (12): herhangi bir dilimde RSI %75, CVD %50, kendi diliminde RSI veya CVD %50
- kırılım (8): herhangi bir dilimde RSI %100, CVD %75, kendi diliminde RSI veya CVD %38

## 3d tepeleri (14) · N.U

Konum: bölge 5 (%36) · kırılım 4 (%29) · 0,886–1 3 (%21) · yok 1 (%7) · SFP 1 (%7) · fib (bölge veya SFP) %43

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 3d | %43 (%35) | %64 (%62) | %43 (%31) | %7 | %29 | %7 |
| 1d | %29 (%41) | %50 (%57) | %21 (%32) | %0 | %21 | %0 |
| 12h | %50 (%40) | %50 (%50) | %29 (%27) | %7 | %14 | %7 |
| 8h | %36 (%37) | %36 (%52) | %21 (%26) | %0 | %14 | %0 |
| 6h | %43 (%40) | %36 (%42) | %21 (%25) | %0 | %14 | %0 |
| 4h | %50 (%43) | %43 (%48) | %29 (%28) | %7 | %21 | %7 |
| 1h | %36 (%48) | %14 (%47) | %7 (%30) | %7 | %14 | %7 |
| 30m | %43 (%51) | %14 (%42) | %14 (%30) | %14 | %7 | %7 |
| 15m | %43 (%46) | %29 (%37) | %21 (%30) | %21 | %21 | %14 |
| 5m | %50 (%46) | %36 (%30) | %29 (%23) | %21 | %21 | %14 |

Kendi diliminde (3d) RSI veya CVD: %64 · 3d → 5m herhangi bir dilimde: RSI %86, CVD %100, ikisinden biri %100 (referans %97) · uyumsuz dilim sayısı medyan 5 / 10

- bölge (5): herhangi bir dilimde RSI %80, CVD %100, kendi diliminde RSI veya CVD %60
- SFP (1): herhangi bir dilimde RSI %100, CVD %100, kendi diliminde RSI veya CVD %100
- kırılım (4): herhangi bir dilimde RSI %75, CVD %100, kendi diliminde RSI veya CVD %75

## 3d dipleri (14) · P.U

Konum: SFP 6 (%43) · bölge 5 (%36) · kırılım 2 (%14) · yok 1 (%7) · fib (bölge veya SFP) %79

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 3d | %31 (%27) | %8 (%13) | %8 (%8) | %23 | %8 | %8 |
| 1d | %62 (%32) | %23 (%17) | %23 (%8) | %46 | %23 | %23 |
| 12h | %46 (%33) | %15 (%24) | %15 (%13) | %38 | %15 | %15 |
| 8h | %43 (%37) | %21 (%25) | %14 (%13) | %29 | %14 | %7 |
| 6h | %57 (%43) | %21 (%31) | %21 (%21) | %43 | %14 | %14 |
| 4h | %71 (%39) | %36 (%28) | %29 (%18) | %57 | %29 | %21 |
| 1h | %43 (%44) | %14 (%35) | %14 (%26) | %36 | %14 | %14 |
| 30m | %43 (%42) | %29 (%28) | %29 (%22) | %36 | %21 | %21 |
| 15m | %57 (%55) | %21 (%32) | %21 (%26) | %43 | %14 | %14 |
| 5m | %64 (%49) | %14 (%25) | %14 (%19) | %50 | %7 | %7 |

Kendi diliminde (3d) RSI veya CVD: %31 · 3d → 5m herhangi bir dilimde: RSI %86, CVD %57, ikisinden biri %93 (referans %94) · uyumsuz dilim sayısı medyan 6 / 10

- bölge (5): herhangi bir dilimde RSI %100, CVD %60, kendi diliminde RSI veya CVD %20
- SFP (6): herhangi bir dilimde RSI %67, CVD %67, kendi diliminde RSI veya CVD %33
- kırılım (2): herhangi bir dilimde RSI %100, CVD %50, kendi diliminde RSI veya CVD %50

## 1w tepeleri (10) · N.U

Konum: kırılım 4 (%40) · bölge 3 (%30) · 0,886–1 2 (%20) · yok 1 (%10) · fib (bölge veya SFP) %30

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 1w | %40 (%30) | %80 (%64) | %40 (%28) | %0 | %20 | %0 |
| 3d | %50 (%36) | %70 (%58) | %50 (%33) | %0 | %20 | %0 |
| 1d | %40 (%32) | %60 (%45) | %30 (%23) | %0 | %10 | %0 |
| 12h | %40 (%41) | %60 (%38) | %30 (%25) | %0 | %10 | %0 |
| 8h | %40 (%42) | %40 (%45) | %30 (%28) | %0 | %10 | %0 |
| 6h | %50 (%45) | %30 (%36) | %20 (%25) | %0 | %10 | %0 |
| 4h | %50 (%49) | %40 (%46) | %30 (%32) | %10 | %20 | %10 |
| 1h | %30 (%46) | %10 (%30) | %0 (%20) | %0 | %10 | %0 |
| 30m | %40 (%54) | %10 (%30) | %10 (%22) | %10 | %0 | %0 |
| 15m | %30 (%46) | %20 (%35) | %10 (%28) | %0 | %10 | %0 |
| 5m | %70 (%41) | %40 (%28) | %40 (%17) | %20 | %10 | %10 |

Kendi diliminde (1w) RSI veya CVD: %80 · 1w → 5m herhangi bir dilimde: RSI %80, CVD %100, ikisinden biri %100 (referans %99) · uyumsuz dilim sayısı medyan 7 / 11

- bölge (3): herhangi bir dilimde RSI %67, CVD %100, kendi diliminde RSI veya CVD %67
- kırılım (4): herhangi bir dilimde RSI %75, CVD %100, kendi diliminde RSI veya CVD %75

## 1w dipleri (10) · P.U

Konum: bölge 4 (%40) · SFP 4 (%40) · yok 1 (%10) · kırılım 1 (%10) · fib (bölge veya SFP) %80

| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |
|---|---|---|---|---|---|---|
| 1w | %44 (%26) | %0 (%16) | %0 (%7) | %44 | %0 | %0 |
| 3d | %22 (%35) | %0 (%18) | %0 (%14) | %11 | %0 | %0 |
| 1d | %56 (%32) | %11 (%16) | %11 (%9) | %44 | %11 | %11 |
| 12h | %33 (%33) | %11 (%16) | %11 (%9) | %22 | %11 | %11 |
| 8h | %44 (%35) | %22 (%14) | %11 (%12) | %33 | %22 | %11 |
| 6h | %56 (%47) | %22 (%23) | %22 (%21) | %44 | %22 | %22 |
| 4h | %60 (%42) | %50 (%21) | %30 (%16) | %50 | %40 | %30 |
| 1h | %50 (%39) | %20 (%25) | %20 (%21) | %30 | %10 | %10 |
| 30m | %30 (%47) | %30 (%23) | %30 (%21) | %20 | %20 | %20 |
| 15m | %50 (%53) | %30 (%26) | %30 (%21) | %30 | %20 | %20 |
| 5m | %50 (%58) | %30 (%23) | %30 (%19) | %40 | %20 | %20 |

Kendi diliminde (1w) RSI veya CVD: %44 · 1w → 5m herhangi bir dilimde: RSI %90, CVD %60, ikisinden biri %100 (referans %93) · uyumsuz dilim sayısı medyan 6 / 11

- bölge (4): herhangi bir dilimde RSI %100, CVD %75, kendi diliminde RSI veya CVD %25
- SFP (4): herhangi bir dilimde RSI %75, CVD %50, kendi diliminde RSI veya CVD %75
- kırılım (1): herhangi bir dilimde RSI %100, CVD %0, kendi diliminde RSI veya CVD %0
