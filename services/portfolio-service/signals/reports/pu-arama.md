# P.U (long) araması

Two bases: RSI + CVD on the same candle (data/work/tablo.pkl) and RSI alone with the CVD divergence as a tag (data/work/tablo-rsi.pkl). Rules are chosen on keşif (27.11.2023 - 27.11.2025) only and only if their R difference has the same sign in both of its years; kontrol (the last year) is only reported. Gates as in table_analysis, with two goals: toplam R      raise the total net R of keşif (at least MIN_TRADES trades) işlem başı R  raise the net R per trade of keşif (at least MIN_TRADES trades) TRADE_SPEC v1 (plan C), the same as for N.U.

Hücre: işlem başına net R · gerçek 1h dip payı (sinyal sayısı).

## Temel: RSI + CVD aynı mumda

| dönem | sonuç |
|---|---|
| keşif 1. yıl | +0.041R · tepe %2.0 (6855) |
| keşif 2. yıl | -0.044R · tepe %2.0 (6632) |
| kontrol | -0.136R · tepe %1.5 (6378) |

- 15m: keşif -0.043R · tepe %1.2 (6437) · kontrol -0.151R · tepe %1.0 (3005)
- 30m: keşif +0.008R · tepe %2.0 (3242) · kontrol -0.146R · tepe %1.6 (1603)
- 45m: keşif +0.039R · tepe %2.4 (2123) · kontrol -0.113R · tepe %2.2 (1021)
- 1h: keşif +0.091R · tepe %4.5 (1685) · kontrol -0.088R · tepe %2.7 (749)

### Keşifin iki yılında da artı olan kurallar (ilk 25)

| kural | keşif 1. yıl fark | 2. yıl fark | keşif: varken | kontrol: varken | kontrol fark |
|---|---|---|---|---|---|
| fib|1d 1–1,13 (uç SFP bölgesi) | +1.017 | +0.226 | +0.625R · tepe %7.3 (316) | +0.181R · tepe %1.4 (146) | +0.325 |
| tetik dilimi kural|Hacim profili|önceki hafta VWAP | +0.482 | +0.451 | +0.455R · tepe %0.6 (165) | -0.378R · tepe %0.0 (88) | -0.245 |
| bağlam kural|seviye Önceki dönem|önceki ay OPEN | +0.535 | +0.163 | +0.408R · tepe %4.7 (359) | +1.408R · tepe %0.0 (64) | +1.560 |
| bağlam kural|4h Elliott|ABCDE üçgen sonu | +0.337 | +0.393 | +0.353R · tepe %6.0 (282) | -0.046R · tepe %6.0 (83) | +0.091 |
| bağlam kural|seviye Önceki dönem|önceki ay LOW | +0.418 | +0.299 | +0.314R · tepe %4.6 (346) | -0.667R · tepe %3.8 (104) | -0.540 |
| tetik dilimi kural|SFP|RSI ve hacim uyumsuz | +0.386 | +0.160 | +0.259R · tepe %17.5 (126) | -0.217R · tepe %8.9 (56) | -0.081 |
| seviye|seviye · SFP 2 mum → 45m pivot | +0.171 | +0.238 | +0.201R · tepe %14.0 (121) | +0.222R · tepe %17.5 (57) | +0.362 |
| bağlam kural|4h Smart money|arz/talep | +0.186 | +0.222 | +0.194R · tepe %8.7 (321) | -0.293R · tepe %8.9 (101) | -0.160 |
| bağlam kural|4h Elliott|ABC sonu | +0.018 | +0.330 | +0.186R · tepe %18.2 (307) | -0.284R · tepe %14.0 (164) | -0.152 |
| bağlam kural|4h Elliott|12345 sonu | +0.148 | +0.204 | +0.161R · tepe %8.9 (742) | -0.303R · tepe %8.4 (333) | -0.176 |
| bağlam kural|1d Elliott|B sonu | +0.148 | +0.192 | +0.160R · tepe %8.0 (324) | -0.135R · tepe %7.6 (556) | +0.001 |
| fib|4h bacak yok | +0.094 | +0.216 | +0.058R · tepe %1.5 (8561) | -0.107R · tepe %1.4 (3306) | +0.060 |
| seviye|S/R flip · test (değmeden) → 15m pivot | +0.052 | +0.289 | +0.158R · tepe %2.1 (189) | -0.055R · tepe %1.3 (79) | +0.083 |
| seviye|S/R flip · test (değmeden) → 30m pivot | +0.178 | +0.111 | +0.154R · tepe %3.7 (109) | -0.365R · tepe %2.2 (46) | -0.231 |
| uyumsuzluk|CVD 1. kural | +0.160 | +0.145 | +0.003R · tepe %2.0 (13080) | -0.134R · tepe %1.5 (6174) | +0.057 |
| seviye|seviye · SFP 2 mum → 1h pivot | +0.162 | +0.126 | +0.140R · tepe %9.5 (411) | +0.029R · tepe %15.4 (162) | +0.169 |
| tetik dilimi kural|Elliott|ABCDE üçgen sonu | +0.141 | +0.133 | +0.129R · tepe %0.5 (852) | -0.233R · tepe %0.6 (354) | -0.103 |
| piyasa|OI 24s düşüş > %2 | +0.236 | +0.034 | +0.106R · tepe %2.4 (2861) | -0.148R · tepe %2.1 (1174) | -0.014 |
| seviye|S/R flip · SFP 2 mum → 2. test | +0.198 | +0.050 | +0.122R · tepe %2.5 (317) | -0.091R · tepe %1.9 (157) | +0.046 |
| seviye|S/R flip · test (değmeden) → hemen döndü (≤3 mum) | +0.046 | +0.213 | +0.119R · tepe %0.0 (157) | -0.203R · tepe %0.0 (59) | -0.067 |
| bağlam kural|seviye Hacim profili|önceki gün VWAP | +0.018 | +0.210 | +0.075R · tepe %0.9 (4263) | -0.060R · tepe %0.2 (2044) | +0.112 |
| uyumsuzluk|dilim 1h | +0.202 | +0.006 | +0.091R · tepe %4.5 (1685) | -0.088R · tepe %2.7 (749) | +0.054 |
| bağlam kural|1d Elliott|X sonu | +0.132 | +0.094 | +0.098R · tepe %7.8 (384) | -0.091R · tepe %9.5 (496) | +0.049 |
| seviye|S/R flip · test (değmeden) → 1. test | +0.069 | +0.132 | +0.097R · tepe %4.4 (251) | -0.089R · tepe %1.0 (102) | +0.048 |
| uyumsuzluk|alt dilim 30m RSI+CVD | +0.143 | +0.053 | +0.083R · tepe %3.4 (2106) | -0.049R · tepe %3.0 (951) | +0.102 |

### Kapılar, amaç: toplam R

| adım | şart | keşif | kontrol |
|---|---|---|---|
| 0 | temel | -0.001R · tepe %2.0 (13487) | -0.136R · tepe %1.5 (6378) |
| 1 | ŞART: fib|4h bacak yok | +0.058R · tepe %1.5 (8561) · toplam +498R | -0.107R · tepe %1.4 (3306) · toplam -355R |
| 2 | VETO: piyasa|funding > %0,01 | +0.097R · tepe %1.3 (7413) · toplam +719R | -0.107R · tepe %1.4 (3306) · toplam -355R |
| 3 | VETO: bağlam|1d Smart money | +0.115R · tepe %1.3 (7086) · toplam +812R | -0.123R · tepe %1.3 (3121) · toplam -383R |
| 4 | VETO: bağlam kural|seviye Hacim profili|önceki ay VAL | +0.134R · tepe %1.2 (6606) · toplam +885R | -0.133R · tepe %1.3 (3101) · toplam -414R |
| 5 | VETO: bağlam kural|seviye EXT bandı|Pazartesi | +0.146R · tepe %1.0 (6346) · toplam +927R | -0.124R · tepe %1.3 (2959) · toplam -366R |
| 6 | VETO: fib|1d 0,886–1 | +0.155R · tepe %1.1 (6184) · toplam +961R | -0.131R · tepe %1.3 (2939) · toplam -385R |

### Kapılar, amaç: işlem başı R

| adım | şart | keşif | kontrol |
|---|---|---|---|
| 0 | temel | -0.001R · tepe %2.0 (13487) | -0.136R · tepe %1.5 (6378) |
| 1 | ŞART: fib|1d 1–1,13 (uç SFP bölgesi) | +0.625R · tepe %7.3 (316) · toplam +197R | +0.181R · tepe %1.4 (146) · toplam +26R |
| 2 | ŞART: fib|1h bacak yok | +0.931R · tepe %0.5 (196) · toplam +182R | +0.074R · tepe %0.0 (116) · toplam +9R |
| 3 | VETO: bağlam kural|4h Smart money|FVG | +1.085R · tepe %0.6 (181) · toplam +195R | +0.125R · tepe %0.0 (104) · toplam +13R |
| 4 | VETO: bağlam kural|1d Fibonacci|reshort / relong | +1.152R · tepe %0.6 (164) · toplam +189R | +0.148R · tepe %0.0 (102) · toplam +15R |
| 5 | VETO: bağlam kural|seviye Hacim profili|önceki hafta POC | +1.194R · tepe %0.6 (161) · toplam +192R | +0.148R · tepe %0.0 (102) · toplam +15R |
| 6 | VETO: fib|4h 0,34–0,5 | +1.237R · tepe %0.7 (153) · toplam +189R | +0.148R · tepe %0.0 (102) · toplam +15R |

## Temel: yalnız RSI (CVD bir kural)

| dönem | sonuç |
|---|---|
| keşif 1. yıl | +0.019R · tepe %2.3 (10439) |
| keşif 2. yıl | -0.055R · tepe %2.0 (10547) |
| kontrol | -0.142R · tepe %1.7 (10220) |

- 15m: keşif -0.058R · tepe %1.3 (10183) · kontrol -0.144R · tepe %1.1 (4934)
- 30m: keşif -0.008R · tepe %2.2 (5023) · kontrol -0.148R · tepe %1.8 (2514)
- 45m: keşif +0.014R · tepe %2.7 (3269) · kontrol -0.133R · tepe %2.3 (1583)
- 1h: keşif +0.078R · tepe %4.7 (2511) · kontrol -0.133R · tepe %3.3 (1189)

### Keşifin iki yılında da artı olan kurallar (ilk 25)

| kural | keşif 1. yıl fark | 2. yıl fark | keşif: varken | kontrol: varken | kontrol fark |
|---|---|---|---|---|---|
| fib|1d 1–1,13 (uç SFP bölgesi) | +0.792 | +0.242 | +0.478R · tepe %5.7 (471) | +0.010R · tepe %4.2 (236) | +0.155 |
| bağlam kural|seviye Önceki dönem|önceki ay OPEN | +0.529 | +0.220 | +0.400R · tepe %5.0 (542) | +1.348R · tepe %0.0 (107) | +1.506 |
| bağlam kural|4h Elliott|ABCDE üçgen sonu | +0.395 | +0.464 | +0.401R · tepe %7.7 (444) | -0.192R · tepe %3.5 (141) | -0.051 |
| tetik dilimi kural|Hacim profili|önceki hafta VWAP | +0.505 | +0.254 | +0.343R · tepe %1.7 (235) | -0.208R · tepe %0.0 (143) | -0.067 |
| bağlam kural|seviye Önceki dönem|önceki ay LOW | +0.323 | +0.339 | +0.293R · tepe %3.9 (532) | -0.632R · tepe %5.2 (173) | -0.498 |
| tetik dilimi kural|Price action|falling wedge | +0.464 | +0.145 | +0.246R · tepe %17.9 (112) | -0.464R · tepe %12.8 (39) | -0.323 |
| seviye|S/R flip · SFP 2 mum → 4h pivot | +0.352 | +0.154 | +0.245R · tepe %11.0 (118) | -0.420R · tepe %3.0 (67) | -0.279 |
| tetik dilimi kural|SFP|RSI ve hacim uyumsuz | +0.337 | +0.174 | +0.233R · tepe %16.3 (295) | -0.245R · tepe %9.5 (158) | -0.104 |
| bağlam kural|seviye Hacim profili|önceki ay POC | +0.069 | +0.342 | +0.189R · tepe %4.8 (790) | +0.010R · tepe %0.0 (56) | +0.153 |
| tetik dilimi kural|Hacim profili|önceki hafta VAH | +0.137 | +0.274 | +0.180R · tepe %0.0 (118) | +0.561R · tepe %2.7 (37) | +0.705 |
| seviye|seviye · SFP 2 mum → 45m pivot | +0.247 | +0.151 | +0.172R · tepe %13.8 (167) | +0.095R · tepe %13.9 (79) | +0.239 |
| seviye|S/R flip · test (değmeden) → zayıf kırılım (<0,3 ATR) | +0.373 | +0.058 | +0.160R · tepe %4.0 (101) | -0.594R · tepe %0.0 (39) | -0.454 |
| bağlam kural|4h Elliott|ABC sonu | +0.084 | +0.261 | +0.152R · tepe %19.7 (574) | -0.204R · tepe %16.0 (318) | -0.064 |
| tetik dilimi kural|Elliott|ABCDE üçgen sonu | +0.157 | +0.178 | +0.139R · tepe %0.5 (1408) | -0.191R · tepe %0.4 (541) | -0.052 |
| bağlam kural|4h Elliott|12345 sonu | +0.131 | +0.201 | +0.138R · tepe %10.4 (1149) | -0.329R · tepe %9.6 (584) | -0.199 |
| fib|4h bacak yok | +0.121 | +0.191 | +0.043R · tepe %1.5 (13108) | -0.105R · tepe %1.3 (5127) | +0.073 |
| bağlam kural|4h Smart money|arz/talep | +0.105 | +0.209 | +0.138R · tepe %10.0 (478) | -0.362R · tepe %6.7 (179) | -0.224 |
| bağlam kural|1d Elliott|4. dalga sonu | +0.046 | +0.315 | +0.133R · tepe %11.1 (549) | -0.104R · tepe %8.1 (271) | +0.038 |
| piyasa|OI 24s düşüş > %2 | +0.222 | +0.046 | +0.088R · tepe %2.9 (4403) | -0.189R · tepe %2.0 (1825) | -0.058 |
| seviye|seviye · SFP 2 mum → 1h pivot | +0.231 | +0.035 | +0.112R · tepe %9.6 (543) | -0.059R · tepe %14.6 (240) | +0.084 |
| fib|1h 1–1,13 (uç SFP bölgesi) | +0.291 | +0.055 | +0.105R · tepe %6.4 (613) | -0.057R · tepe %2.6 (382) | +0.088 |
| seviye|S/R flip · test (değmeden) → 30m pivot | +0.173 | +0.072 | +0.105R · tepe %3.4 (178) | -0.234R · tepe %2.5 (81) | -0.093 |
| seviye|S/R flip · test (değmeden) → 4–20 mumda döndü | +0.099 | +0.146 | +0.103R · tepe %1.0 (192) | -0.101R · tepe %0.0 (77) | +0.041 |
| uyumsuzluk|dilim 1h | +0.171 | +0.048 | +0.078R · tepe %4.7 (2511) | -0.133R · tepe %3.3 (1189) | +0.010 |
| seviye|S/R flip · test (değmeden) → 1. test | +0.078 | +0.140 | +0.088R · tepe %3.7 (459) | -0.135R · tepe %1.6 (189) | +0.007 |

### Kapılar, amaç: toplam R

| adım | şart | keşif | kontrol |
|---|---|---|---|
| 0 | temel | -0.018R · tepe %2.2 (20986) | -0.142R · tepe %1.7 (10220) |
| 1 | ŞART: fib|4h bacak yok | +0.043R · tepe %1.5 (13108) · toplam +560R | -0.105R · tepe %1.3 (5127) · toplam -540R |
| 2 | VETO: piyasa|funding > %0,01 | +0.080R · tepe %1.3 (11335) · toplam +910R | -0.105R · tepe %1.3 (5127) · toplam -540R |
| 3 | VETO: bağlam|1d Smart money | +0.101R · tepe %1.3 (10819) · toplam +1092R | -0.112R · tepe %1.3 (4837) · toplam -541R |
| 4 | VETO: bağlam kural|seviye Hacim profili|önceki ay VAL | +0.123R · tepe %1.2 (10106) · toplam +1239R | -0.124R · tepe %1.3 (4798) · toplam -597R |
| 5 | VETO: bağlam kural|seviye EXT bandı|Pazartesi | +0.136R · tepe %1.1 (9708) · toplam +1316R | -0.118R · tepe %1.2 (4575) · toplam -541R |
| 6 | VETO: fib|1d 0,786–0,886 | +0.143R · tepe %1.1 (9554) · toplam +1362R | -0.119R · tepe %1.2 (4548) · toplam -540R |

### Kapılar, amaç: işlem başı R

| adım | şart | keşif | kontrol |
|---|---|---|---|
| 0 | temel | -0.018R · tepe %2.2 (20986) | -0.142R · tepe %1.7 (10220) |
| 1 | ŞART: fib|1d 1–1,13 (uç SFP bölgesi) | +0.478R · tepe %5.7 (471) · toplam +225R | +0.010R · tepe %4.2 (236) · toplam +2R |
| 2 | ŞART: fib|1h bacak yok | +0.822R · tepe %0.4 (269) · toplam +220R | -0.058R · tepe %0.0 (171) · toplam -10R |
| 3 | VETO: piyasa|seans Avrupa (08–13) | +1.004R · tepe %0.5 (205) · toplam +205R | -0.043R · tepe %0.0 (137) · toplam -6R |
| 4 | VETO: tetik dilimi kural|Elliott|12345 sonu | +1.135R · tepe %0.6 (166) · toplam +188R | -0.025R · tepe %0.0 (127) · toplam -3R |
| 5 | VETO: bağlam kural|1d Fibonacci|reshort / relong | +1.164R · tepe %0.6 (155) · toplam +180R | -0.009R · tepe %0.0 (125) · toplam -1R |
| 6 | VETO: bağlam|seviye EXT bandı | +1.179R · tepe %0.6 (154) · toplam +182R | +0.000R · tepe %0.0 (124) · toplam +0R |
