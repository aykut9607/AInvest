# Tek tablo: RSI + CVD sinyalleri ve bütün kurallar (Binance BTCUSDT perp)

Two periods: keşif (discovery) = 27.11.2023 - 27.11.2025, kontrol (check) = the last year. Rules are chosen on keşif only; kontrol is only reported. 1. Base: RSI + CVD alone; per side and frame: signals, share of real 1h / 4h tops, net R per trade (TRADE_SPEC v1, plan C). 2. Each tag (rule and branch) on top of the base: R and the real-top share with / without it, in both periods. "tutarlı" = the R difference has the same sign in both periods, with at least 100 signals with it in keşif and 30 in kontrol. 3. Gates (kapılar): starting from the base, add one at a time the condition (a tag required, or a tag excluded = veto) that raises the total net R of keşif the most while keeping at least MIN_TRADES trades; stop when nothing helps. Only tags whose R difference has the same sign in BOTH years of keşif may be used (a required tag: plus in both; a veto: minus in both), so kontrol stays untouched. Each step also shown on kontrol. Break-even share of real 1h tops with plan C (kar-alma.md): about 10 % for N.U, 6 % for P.U.

Hücre: işlem başına ortalama net R · gerçek 1h tepe payı (sinyal sayısı).

## N.U

### 1. Temel: yalnız RSI + CVD

| dilim | keşif (ilk 2 yıl) | kontrol (son 1 yıl) | 4h tepe payı (keşif) |
|---|---|---|---|
| 15m | -0.160R · tepe %1.1 (7008) | -0.038R · tepe %1.1 (3019) | %0.4 |
| 30m | -0.097R · tepe %2.1 (3617) | +0.008R · tepe %2.2 (1468) | %0.9 |
| 45m | -0.081R · tepe %2.5 (2429) | +0.008R · tepe %1.8 (964) | %1.2 |
| 1h | -0.053R · tepe %4.2 (1932) | +0.006R · tepe %3.5 (793) | %1.6 |
| **hepsi** | -0.118R · tepe %2.0 (14986) | -0.015R · tepe %1.8 (6244) | %0.8 |

### 2. Her kural ve dal, temelin üstünde

Fark = varken − yokken, işlem başına R. Tepe farkı = gerçek 1h tepe payı farkı (puan). ✓ = iki dönemde aynı yön.

#### bağlam

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| seviye EXT bandı | -0.007R · tepe %5.2 (1299) | +0.121 | +3.6 | -0.206R · tepe %4.3 (417) | -0.205 |  |
| 1d Smart money | -0.043R · tepe %3.6 (583) | +0.078 | +1.7 | +0.484R · tepe %5.0 (258) | +0.520 | ✓ |
| 1d Elliott | -0.100R · tepe %6.3 (2510) | +0.022 | +5.2 | +0.069R · tepe %6.9 (882) | +0.097 | ✓ |
| 4h Elliott | -0.102R · tepe %7.6 (3678) | +0.021 | +7.4 | +0.023R · tepe %7.3 (1320) | +0.047 | ✓ |
| seviye Hacim profili | -0.116R · tepe %1.8 (10879) | +0.007 | -0.7 | -0.059R · tepe %1.6 (4938) | -0.213 |  |
| seviye Önceki dönem | -0.118R · tepe %1.6 (12652) | +0.003 | -2.3 | -0.042R · tepe %1.3 (5401) | -0.205 |  |
| seviye Key level | -0.141R · tepe %2.2 (1845) | -0.026 | +0.2 | -0.152R · tepe %2.6 (604) | -0.152 | ✓ |
| 4h Price action | -0.144R · tepe %2.9 (1206) | -0.028 | +1.0 | -0.075R · tepe %1.8 (622) | -0.067 | ✓ |
| 4h Fibonacci | -0.145R · tepe %10.1 (1192) | -0.029 | +8.8 | +0.053R · tepe %11.3 (450) | +0.073 |  |
| 1d Harmonik | -0.149R · tepe %3.3 (122) | -0.031 | +1.3 | -1.093R · tepe %0.0 (9) | – |  |
| 1d Fibonacci | -0.195R · tepe %5.6 (821) | -0.081 | +3.8 | -0.037R · tepe %6.8 (265) | -0.024 | ✓ |
| 4h Smart money | -0.198R · tepe %3.0 (1784) | -0.091 | +1.2 | -0.134R · tepe %3.3 (783) | -0.136 | ✓ |
| 1d Price action | -0.256R · tepe %3.2 (654) | -0.144 | +1.3 | -0.165R · tepe %2.6 (192) | -0.155 | ✓ |

#### bağlam kural

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| 4h Elliott|ABCDE üçgen sonu | +0.406R · tepe %6.3 (127) | +0.529 | +4.4 | -0.247R · tepe %4.5 (66) | -0.235 |  |
| seviye Hacim profili|nPOC hafta | +0.250R · tepe %8.9 (135) | +0.371 | +7.0 | +0.080R · tepe %7.5 (40) | +0.095 | ✓ |
| seviye Önceki dönem|önceki hafta HIGH | +0.018R · tepe %1.9 (1902) | +0.156 | -0.0 | +0.143R · tepe %2.0 (734) | +0.178 | ✓ |
| seviye Hacim profili|önceki ay POC | +0.027R · tepe %1.7 (886) | +0.154 | -0.3 | -0.171R · tepe %0.9 (699) | -0.176 |  |
| seviye Hacim profili|önceki gün VWAP | -0.005R · tepe %1.4 (4008) | +0.154 | -0.8 | -0.072R · tepe %0.8 (1814) | -0.081 |  |
| seviye EXT bandı|Pazartesi | +0.010R · tepe %5.8 (808) | +0.136 | +4.1 | -0.357R · tepe %4.0 (276) | -0.358 |  |
| 4h Elliott|4. dalga sonu | +0.010R · tepe %7.1 (686) | +0.134 | +5.4 | +0.247R · tepe %9.3 (302) | +0.275 | ✓ |
| seviye Hacim profili|önceki hafta POC | +0.005R · tepe %1.9 (1183) | +0.133 | -0.0 | +0.367R · tepe %3.5 (570) | +0.420 | ✓ |
| 1d Elliott|ABC sonu | +0.006R · tepe %7.5 (186) | +0.126 | +5.6 | -0.130R · tepe %6.2 (162) | -0.119 |  |
| seviye Önceki dönem|önceki hafta OPEN | -0.003R · tepe %1.3 (1085) | +0.125 | -0.7 | +0.022R · tepe %3.3 (425) | +0.039 | ✓ |
| 1d Elliott|X sonu | +0.000R · tepe %6.6 (731) | +0.124 | +4.8 | -0.198R · tepe %7.7 (287) | -0.193 |  |
| 1d Elliott|B sonu | -0.030R · tepe %5.7 (951) | +0.094 | +4.0 | +0.268R · tepe %8.1 (455) | +0.304 | ✓ |
| 1d Price action|S/R flip | -0.033R · tepe %3.1 (354) | +0.087 | +1.2 | -0.261R · tepe %2.8 (181) | -0.254 |  |
| seviye Önceki dönem|önceki ay OPEN | -0.041R · tepe %1.4 (624) | +0.080 | -0.6 | -0.484R · tepe %0.7 (142) | -0.480 |  |
| seviye EXT bandı|Hafta | -0.052R · tepe %4.7 (488) | +0.068 | +2.8 | +0.113R · tepe %6.0 (166) | +0.131 | ✓ |
| 1d Smart money|FVG | -0.055R · tepe %2.5 (436) | +0.065 | +0.6 | +0.507R · tepe %4.6 (216) | +0.540 | ✓ |
| seviye Önceki dönem|önceki ay HIGH | -0.056R · tepe %2.8 (568) | +0.064 | +0.9 | -0.183R · tepe %0.4 (254) | -0.175 |  |
| seviye Hacim profili|önceki gün VAH | -0.086R · tepe %1.3 (5590) | +0.051 | -1.0 | +0.038R · tepe %1.2 (2487) | +0.088 | ✓ |
| 4h Elliott|B sonu | -0.089R · tepe %9.3 (1516) | +0.032 | +8.2 | +0.142R · tepe %7.9 (456) | +0.169 | ✓ |
| 4h Elliott|12345 sonu | -0.089R · tepe %8.1 (1278) | +0.032 | +6.7 | +0.026R · tepe %8.4 (297) | +0.043 | ✓ |
| 4h Price action|S/R flip | -0.089R · tepe %3.3 (949) | +0.031 | +1.4 | -0.007R · tepe %0.8 (482) | +0.008 | ✓ |
| 1d Elliott|12345 sonu | -0.093R · tepe %8.0 (761) | +0.027 | +6.4 | +0.143R · tepe %4.5 (312) | +0.166 | ✓ |
| seviye Hacim profili|önceki gün VAL | -0.098R · tepe %0.8 (1696) | +0.023 | -1.3 | -0.092R · tepe %1.1 (554) | -0.085 |  |
| seviye Önceki dönem|önceki ay CLOSE | -0.103R · tepe %1.3 (1977) | +0.018 | -0.8 | -0.036R · tepe %1.5 (784) | -0.024 |  |
| 4h Elliott|WXYXZ sonu | -0.104R · tepe %14.7 (170) | +0.014 | +12.9 | -0.186R · tepe %0.0 (16) | – |  |
| seviye Hacim profili|önceki gün POC | -0.110R · tepe %1.6 (3588) | +0.011 | -0.5 | +0.057R · tepe %0.8 (1721) | +0.099 | ✓ |
| 1d Elliott|2. dalga sonu | -0.110R · tepe %6.0 (1843) | +0.009 | +4.6 | -0.013R · tepe %7.8 (616) | +0.001 | ✓ |
| 1d Fibonacci|trend fib hedefi | -0.115R · tepe %4.0 (149) | +0.003 | +2.1 | -0.719R · tepe %0.0 (25) | – |  |
| 4h Elliott|2. dalga sonu | -0.119R · tepe %6.8 (2580) | -0.001 | +5.9 | -0.006R · tepe %7.8 (875) | +0.010 |  |
| 1d Elliott|WXY sonu | -0.121R · tepe %5.9 (340) | -0.002 | +4.0 | +0.048R · tepe %10.4 (106) | +0.064 |  |
| seviye Önceki dönem|önceki gün CLOSE | -0.119R · tepe %0.6 (9484) | -0.003 | -3.8 | -0.039R · tepe %0.3 (4145) | -0.073 | ✓ |
| 4h Price action|range | -0.121R · tepe %0.0 (116) | -0.003 | -2.0 | -0.516R · tepe %0.0 (68) | -0.507 | ✓ |
| 4h Elliott|X sonu | -0.122R · tepe %8.7 (1246) | -0.005 | +7.3 | -0.010R · tepe %10.3 (456) | +0.004 |  |
| seviye Önceki dönem|önceki gün HIGH | -0.125R · tepe %1.9 (6088) | -0.012 | -0.2 | +0.009R · tepe %1.6 (2360) | +0.038 |  |
| 4h Fibonacci|reshort / relong | -0.135R · tepe %8.7 (1067) | -0.018 | +7.3 | +0.052R · tepe %11.2 (420) | +0.071 |  |
| seviye Önceki dönem|önceki gün OPEN | -0.142R · tepe %1.6 (3167) | -0.030 | -0.5 | -0.068R · tepe %1.0 (1342) | -0.068 | ✓ |
| seviye Key level|günlük | -0.145R · tepe %2.1 (1730) | -0.031 | +0.1 | -0.204R · tepe %2.9 (553) | -0.208 | ✓ |
| seviye Hacim profili|önceki ay VAH | -0.154R · tepe %2.6 (800) | -0.038 | +0.7 | -0.158R · tepe %1.3 (697) | -0.162 | ✓ |
| seviye Hacim profili|önceki hafta VAL | -0.173R · tepe %3.6 (505) | -0.057 | +1.6 | -0.131R · tepe %1.7 (294) | -0.122 | ✓ |
| 4h Smart money|FVG | -0.175R · tepe %2.5 (1283) | -0.062 | +0.6 | -0.115R · tepe %3.3 (578) | -0.110 | ✓ |
| 1d Elliott|4. dalga sonu | -0.186R · tepe %7.2 (153) | -0.069 | +5.3 | +0.340R · tepe %8.7 (265) | +0.371 |  |
| seviye Önceki dönem|önceki hafta CLOSE | -0.170R · tepe %0.9 (3754) | -0.069 | -1.5 | -0.047R · tepe %0.9 (1757) | -0.045 | ✓ |
| seviye Hacim profili|nPOC gün | -0.192R · tepe %3.1 (1448) | -0.082 | +1.3 | -0.159R · tepe %3.3 (427) | -0.155 | ✓ |
| 1d Fibonacci|reshort / relong | -0.209R · tepe %6.0 (689) | -0.095 | +4.2 | -0.031R · tepe %6.9 (261) | -0.017 | ✓ |
| 4h Fibonacci|trend fib hedefi | -0.236R · tepe %17.5 (171) | -0.120 | +15.7 | -0.181R · tepe %10.3 (68) | -0.168 | ✓ |
| seviye Hacim profili|önceki ay VWAP | -0.251R · tepe %0.3 (879) | -0.142 | -1.7 | -0.254R · tepe %1.9 (529) | -0.261 | ✓ |
| seviye Hacim profili|önceki hafta VAH | -0.256R · tepe %1.6 (1697) | -0.156 | -0.4 | -0.307R · tepe %1.7 (805) | -0.336 | ✓ |
| seviye Hacim profili|önceki hafta VWAP | -0.266R · tepe %1.8 (1405) | -0.163 | -0.2 | -0.348R · tepe %2.6 (580) | -0.367 | ✓ |
| seviye Key level|haftalık | -0.280R · tepe %2.3 (171) | -0.164 | +0.4 | +0.375R · tepe %3.6 (55) | +0.393 |  |
| 4h Smart money|order block | -0.288R · tepe %3.3 (123) | -0.172 | +1.3 | -0.725R · tepe %4.4 (45) | -0.716 | ✓ |
| 4h Smart money|arz/talep | -0.286R · tepe %4.0 (399) | -0.173 | +2.1 | +0.074R · tepe %3.4 (145) | +0.091 |  |
| 4h Elliott|WXY sonu | -0.295R · tepe %12.6 (341) | -0.181 | +10.9 | -0.146R · tepe %14.9 (114) | -0.134 | ✓ |
| 4h Elliott|ABC sonu | -0.333R · tepe %12.5 (465) | -0.221 | +10.8 | +0.141R · tepe %14.0 (107) | +0.159 |  |
| 4h Price action|symmetric triangle | -0.427R · tepe %3.5 (115) | -0.311 | +1.5 | +0.177R · tepe %11.5 (52) | +0.193 |  |
| 1d Price action|range | -0.547R · tepe %0.0 (215) | -0.435 | -2.0 | +1.695R · tepe %0.0 (6) | – |  |
| seviye Hacim profili|önceki ay VAL | -0.577R · tepe %2.1 (432) | -0.473 | +0.1 | +0.237R · tepe %0.0 (13) | – |  |

#### fib

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| 1h <0,34 | +0.084R · tepe %1.9 (469) | +0.209 | -0.1 | -0.027R · tepe %0.8 (252) | -0.013 |  |
| 1h >1,13 | +0.017R · tepe %4.1 (3102) | +0.170 | +2.7 | +0.218R · tepe %4.4 (702) | +0.262 | ✓ |
| 4h bacak yok | -0.031R · tepe %2.1 (5864) | +0.144 | +0.2 | +0.031R · tepe %1.6 (3156) | +0.091 | ✓ |
| 1d 1–1,13 (uç SFP bölgesi) | +0.009R · tepe %0.7 (562) | +0.132 | -1.3 | +0.276R · tepe %0.0 (257) | +0.303 | ✓ |
| 4h 1–1,13 (uç SFP bölgesi) | +0.005R · tepe %3.8 (471) | +0.127 | +1.9 | +0.564R · tepe %2.4 (208) | +0.598 | ✓ |
| 4h <0,34 | +0.003R · tepe %0.5 (660) | +0.126 | -1.6 | +0.342R · tepe %0.9 (327) | +0.376 | ✓ |
| 1d 0,5–0,618 | -0.020R · tepe %2.5 (839) | +0.104 | +0.6 | -0.519R · tepe %0.0 (366) | -0.536 |  |
| 1d bacak yok | -0.054R · tepe %2.1 (4768) | +0.095 | +0.2 | +0.084R · tepe %2.8 (2024) | +0.146 | ✓ |
| 1d <0,34 | -0.040R · tepe %0.8 (656) | +0.082 | -1.3 | +0.168R · tepe %2.0 (792) | +0.209 | ✓ |
| 4h 0,34–0,5 | -0.068R · tepe %1.9 (909) | +0.053 | -0.1 | -0.250R · tepe %0.0 (246) | -0.245 |  |
| 1h bacak yok | -0.119R · tepe %0.2 (6002) | -0.001 | -3.0 | -0.073R · tepe %0.1 (3376) | -0.128 | ✓ |
| 1h 0,618–0,786 | -0.123R · tepe %3.2 (1437) | -0.006 | +1.4 | -0.098R · tepe %5.0 (482) | -0.091 | ✓ |
| 4h 0,5–0,618 | -0.127R · tepe %0.8 (772) | -0.009 | -1.3 | -0.466R · tepe %1.7 (402) | -0.483 | ✓ |
| 1h 0,34–0,5 | -0.128R · tepe %2.5 (1067) | -0.011 | +0.6 | +0.029R · tepe %2.2 (413) | +0.047 |  |
| 1d 0,618–0,786 | -0.137R · tepe %1.4 (1476) | -0.021 | -0.6 | -0.175R · tepe %0.3 (674) | -0.180 | ✓ |
| 1d 0,886–1 | -0.172R · tepe %0.5 (563) | -0.056 | -1.5 | -0.153R · tepe %0.0 (108) | -0.141 | ✓ |
| 1d 0,786–0,886 | -0.174R · tepe %3.0 (599) | -0.059 | +1.1 | +0.430R · tepe %0.0 (140) | +0.455 |  |
| 1d >1,13 | -0.161R · tepe %2.5 (4193) | -0.059 | +0.7 | -0.120R · tepe %1.7 (1776) | -0.148 | ✓ |
| 4h >1,13 | -0.182R · tepe %2.0 (3710) | -0.084 | +0.1 | -0.010R · tepe %2.7 (775) | +0.005 |  |
| 4h 0,786–0,886 | -0.223R · tepe %2.2 (718) | -0.110 | +0.3 | -0.195R · tepe %1.6 (379) | -0.192 | ✓ |
| 1h 0,5–0,618 | -0.233R · tepe %2.8 (924) | -0.123 | +0.9 | +0.047R · tepe %1.7 (356) | +0.065 |  |
| 1h 0,786–0,886 | -0.250R · tepe %1.4 (735) | -0.139 | -0.6 | +0.080R · tepe %2.9 (276) | +0.099 |  |
| 4h 0,886–1 | -0.267R · tepe %2.6 (717) | -0.157 | +0.7 | +0.016R · tepe %2.2 (271) | +0.032 |  |
| 1d 0,34–0,5 | -0.299R · tepe %1.4 (1324) | -0.199 | -0.7 | +0.124R · tepe %6.5 (107) | +0.141 |  |
| 1h 1–1,13 (uç SFP bölgesi) | -0.321R · tepe %2.4 (622) | -0.212 | +0.5 | +0.099R · tepe %7.4 (188) | +0.117 |  |
| 4h 0,618–0,786 | -0.355R · tepe %1.6 (1161) | -0.257 | -0.4 | -0.188R · tepe %2.5 (480) | -0.188 | ✓ |
| 1h 0,886–1 | -0.378R · tepe %4.0 (628) | -0.271 | +2.1 | -0.060R · tepe %6.0 (199) | -0.047 | ✓ |

#### piyasa

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| 1d trend sinyale karşı | -0.036R · tepe %2.5 (4021) | +0.112 | +0.7 | +0.080R · tepe %4.0 (799) | +0.108 | ✓ |
| 1d trend yukarı | -0.036R · tepe %2.5 (4021) | +0.112 | +0.7 | +0.080R · tepe %4.0 (799) | +0.108 | ✓ |
| OI 24s artış > %2 | -0.050R · tepe %2.5 (3570) | +0.089 | +0.7 | -0.019R · tepe %2.3 (1131) | -0.006 |  |
| funding ≤ %0,01 | -0.104R · tepe %1.7 (11640) | +0.063 | -1.4 | +0.012R · tepe %1.7 (4969) | +0.129 | ✓ |
| 1d trend belirsiz | -0.064R · tepe %1.0 (773) | +0.057 | -1.0 | – | – |  |
| seans Asya (00–08 UTC) | -0.086R · tepe %1.5 (4878) | +0.047 | -0.7 | +0.006R · tepe %1.5 (2013) | +0.030 | ✓ |
| OI 24s ±%2 | -0.098R · tepe %1.6 (8186) | +0.044 | -0.7 | -0.037R · tepe %1.4 (4043) | -0.063 |  |
| seans gece (21–24) | -0.090R · tepe %2.0 (1759) | +0.032 | +0.1 | +0.110R · tepe %1.5 (805) | +0.143 | ✓ |
| 4h trend yatay | -0.099R · tepe %1.9 (4002) | +0.026 | -0.1 | -0.244R · tepe %1.7 (1743) | -0.319 |  |
| oynaklık yüksek | -0.099R · tepe %3.8 (3987) | +0.026 | +2.5 | +0.141R · tepe %3.6 (1453) | +0.202 | ✓ |
| sinyale gelen hareket < %3 | -0.102R · tepe %0.0 (5116) | +0.025 | -2.9 | -0.076R · tepe %0.0 (2801) | -0.111 |  |
| 4h trend aşağı | -0.112R · tepe %2.0 (4975) | +0.009 | +0.1 | +0.184R · tepe %2.0 (2162) | +0.304 | ✓ |
| 4h trend sinyal yönünde | -0.112R · tepe %2.0 (4975) | +0.009 | +0.1 | +0.184R · tepe %2.0 (2162) | +0.304 | ✓ |
| sinyale gelen hareket > %6 | -0.122R · tepe %3.8 (3782) | -0.005 | +2.4 | +0.238R · tepe %3.2 (1079) | +0.305 |  |
| oynaklık normal | -0.121R · tepe %1.7 (6262) | -0.006 | -0.4 | -0.030R · tepe %1.8 (2794) | -0.028 | ✓ |
| seans ABD (13–21) | -0.127R · tepe %2.8 (5011) | -0.014 | +1.3 | -0.043R · tepe %2.6 (2062) | -0.043 | ✓ |
| 1d trend yatay | -0.126R · tepe %1.8 (6042) | -0.014 | -0.3 | +0.265R · tepe %1.6 (2779) | +0.504 |  |
| sinyale gelen hareket %3–6 | -0.127R · tepe %2.5 (6071) | -0.014 | +0.9 | -0.057R · tepe %3.2 (2364) | -0.068 | ✓ |
| 4h trend sinyale karşı | -0.133R · tepe %2.1 (5739) | -0.024 | +0.2 | -0.027R · tepe %1.6 (2339) | -0.020 | ✓ |
| 4h trend yukarı | -0.133R · tepe %2.1 (5739) | -0.024 | +0.2 | -0.027R · tepe %1.6 (2339) | -0.020 | ✓ |
| oynaklık düşük | -0.141R · tepe %0.7 (4144) | -0.031 | -1.7 | -0.106R · tepe %0.5 (1997) | -0.135 | ✓ |
| funding > %0,01 | -0.162R · tepe %3.5 (1871) | -0.050 | +1.8 | – | – |  |
| seans Avrupa (08–13) | -0.166R · tepe %1.4 (3338) | -0.062 | -0.8 | -0.075R · tepe %1.1 (1364) | -0.077 | ✓ |
| funding negatif | -0.174R · tepe %2.4 (1475) | -0.062 | +0.5 | -0.118R · tepe %2.0 (1275) | -0.129 | ✓ |
| hafta sonu | -0.170R · tepe %0.6 (4097) | -0.071 | -1.9 | -0.105R · tepe %0.8 (1790) | -0.126 | ✓ |
| 4h trend belirsiz | -0.194R · tepe %0.0 (270) | -0.077 | -2.0 | – | – |  |
| 1d trend aşağı | -0.196R · tepe %1.9 (4150) | -0.107 | -0.1 | -0.335R · tepe %1.3 (2666) | -0.558 | ✓ |
| 1d trend sinyal yönünde | -0.196R · tepe %1.9 (4150) | -0.107 | -0.1 | -0.335R · tepe %1.3 (2666) | -0.558 | ✓ |
| OI 24s düşüş > %2 | -0.244R · tepe %2.2 (3230) | -0.161 | +0.3 | +0.074R · tepe %2.6 (1070) | +0.107 |  |

#### seviye

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| S/R flip · SFP fitil → 15m pivot | +0.102R · tepe %0.8 (123) | +0.222 | -1.2 | +0.230R · tepe %0.0 (68) | +0.248 | ✓ |
| S/R flip · SFP fitil → zayıf kırılım (<0,3 ATR) | +0.040R · tepe %0.7 (139) | +0.159 | -1.3 | +0.152R · tepe %2.7 (73) | +0.168 | ✓ |
| seviye · SFP 2 mum → 30m pivot | +0.009R · tepe %8.6 (209) | +0.128 | +6.7 | +0.143R · tepe %13.0 (77) | +0.160 | ✓ |
| seviye · test (değmeden) → 30m pivot | -0.008R · tepe %1.8 (110) | +0.111 | -0.2 | -0.217R · tepe %7.1 (56) | -0.205 |  |
| S/R flip · SFP fitil → 1. test | -0.028R · tepe %4.2 (214) | +0.091 | +2.3 | +0.002R · tepe %0.0 (125) | +0.017 | ✓ |
| S/R flip · SFP fitil → hemen döndü (≤3 mum) | -0.029R · tepe %0.5 (183) | +0.091 | -1.4 | +0.072R · tepe %0.0 (109) | +0.088 | ✓ |
| seviye · SFP fitil → 1. test | -0.040R · tepe %21.7 (120) | +0.079 | +19.9 | +0.007R · tepe %40.0 (35) | +0.022 | ✓ |
| S/R flip · SFP 2 mum → >20 mumda döndü | -0.066R · tepe %4.4 (295) | +0.053 | +2.5 | -0.043R · tepe %5.6 (124) | -0.029 |  |
| S/R flip · SFP fitil | -0.073R · tepe %5.1 (273) | +0.045 | +3.2 | +0.012R · tepe %6.6 (151) | +0.027 | ✓ |
| seviye · test (değmeden) → 2. test | -0.075R · tepe %3.7 (107) | +0.044 | +1.8 | -0.077R · tepe %3.2 (31) | -0.063 |  |
| seviye · SFP 2 mum → derin (≥1 ATR) | -0.081R · tepe %15.5 (219) | +0.038 | +13.8 | -0.029R · tepe %18.1 (72) | -0.014 |  |
| seviye · test (değmeden) → 1. test | -0.086R · tepe %4.9 (327) | +0.033 | +3.0 | +0.001R · tepe %8.5 (153) | +0.016 | ✓ |
| S/R flip · test (değmeden) → orta kırılım (0,3–1 ATR) | -0.096R · tepe %2.3 (214) | +0.022 | +0.4 | +0.089R · tepe %3.4 (88) | +0.105 | ✓ |
| S/R flip · test (değmeden) → hemen döndü (≤3 mum) | -0.103R · tepe %1.2 (164) | +0.016 | -0.8 | +0.114R · tepe %0.0 (63) | +0.130 | ✓ |
| S/R flip · SFP fitil → sığ (<0,3 ATR) | -0.105R · tepe %4.9 (204) | +0.014 | +3.0 | +0.081R · tepe %5.9 (102) | +0.097 | ✓ |
| seviye · test (değmeden) → 15m pivot | -0.106R · tepe %1.5 (199) | +0.012 | -0.5 | -0.044R · tepe %1.4 (71) | -0.030 |  |
| seviye · test (değmeden) | -0.118R · tepe %3.9 (485) | +0.000 | +2.0 | -0.052R · tepe %7.8 (193) | -0.039 |  |
| seviye · test (değmeden) → değmeden | -0.118R · tepe %3.9 (485) | +0.000 | +2.0 | -0.052R · tepe %7.8 (193) | -0.039 |  |
| S/R flip · SFP 2 mum → orta kırılım (0,3–1 ATR) | -0.119R · tepe %3.0 (363) | -0.001 | +1.1 | +0.190R · tepe %2.5 (157) | +0.210 |  |
| S/R flip · SFP fitil → 1h pivot | -0.120R · tepe %9.2 (130) | -0.002 | +7.3 | -0.068R · tepe %12.9 (70) | -0.054 | ✓ |
| S/R flip · SFP 2 mum → 1. test | -0.124R · tepe %5.0 (181) | -0.006 | +3.0 | +0.063R · tepe %0.0 (78) | +0.079 |  |
| seviye · SFP 2 mum → orta (0,3–1 ATR) | -0.125R · tepe %6.3 (599) | -0.007 | +4.6 | +0.066R · tepe %7.1 (212) | +0.084 |  |
| S/R flip · test (değmeden) → 3.+ test | -0.131R · tepe %6.1 (115) | -0.013 | +4.1 | +0.135R · tepe %7.9 (38) | +0.150 |  |
| S/R flip · test (değmeden) → >20 mumda döndü | -0.131R · tepe %10.6 (217) | -0.013 | +8.8 | -0.022R · tepe %7.1 (84) | -0.007 | ✓ |
| S/R flip · SFP 2 mum → sığ (<0,3 ATR) | -0.131R · tepe %0.4 (226) | -0.014 | -1.6 | -0.002R · tepe %2.2 (91) | +0.013 |  |
| S/R flip · test (değmeden) → 30m pivot | -0.135R · tepe %4.8 (105) | -0.017 | +2.8 | -0.265R · tepe %7.5 (40) | -0.252 | ✓ |
| seviye · SFP 2 mum | -0.135R · tepe %7.4 (900) | -0.018 | +5.8 | +0.072R · tepe %8.8 (320) | +0.091 |  |
| herhangi olay | -0.135R · tepe %5.0 (2709) | -0.021 | +3.7 | +0.017R · tepe %5.1 (1061) | +0.038 |  |
| S/R flip · SFP 2 mum → 15m pivot | -0.138R · tepe %1.4 (367) | -0.021 | -0.6 | -0.032R · tepe %0.0 (144) | -0.018 | ✓ |
| seviye · SFP fitil | -0.139R · tepe %19.0 (168) | -0.021 | +17.3 | +0.103R · tepe %36.0 (50) | +0.118 |  |
| seviye · SFP 2 mum → 1. test | -0.140R · tepe %9.3 (440) | -0.023 | +7.6 | +0.180R · tepe %7.6 (158) | +0.200 |  |
| seviye · SFP 2 mum → 4h pivot | -0.142R · tepe %22.8 (101) | -0.024 | +20.9 | -0.355R · tepe %16.7 (30) | -0.342 | ✓ |
| seviye · test (değmeden) → 1h pivot | -0.148R · tepe %3.8 (238) | -0.030 | +1.8 | +0.137R · tepe %13.0 (108) | +0.154 |  |
| S/R flip · SFP 2 mum → 30m pivot | -0.150R · tepe %2.3 (173) | -0.032 | +0.3 | -0.048R · tepe %4.0 (75) | -0.034 | ✓ |
| seviye · SFP 2 mum → 2. test | -0.150R · tepe %9.9 (345) | -0.032 | +8.1 | +0.007R · tepe %17.4 (115) | +0.022 |  |
| seviye · SFP 2 mum → 3.+ test | -0.163R · tepe %9.7 (278) | -0.046 | +7.9 | -0.019R · tepe %6.9 (102) | -0.005 | ✓ |
| seviye · SFP 2 mum → 15m pivot | -0.172R · tepe %5.6 (411) | -0.055 | +3.7 | -0.018R · tepe %3.5 (142) | -0.003 | ✓ |
| seviye · SFP fitil → sığ (<0,3 ATR) | -0.178R · tepe %14.8 (108) | -0.060 | +12.9 | +0.185R · tepe %35.5 (31) | +0.201 |  |
| S/R flip · SFP 2 mum | -0.180R · tepe %2.4 (805) | -0.065 | +0.4 | +0.072R · tepe %2.0 (345) | +0.092 |  |
| S/R flip · test (değmeden) → 1. test | -0.183R · tepe %5.5 (290) | -0.067 | +3.6 | -0.096R · tepe %2.3 (128) | -0.083 | ✓ |
| S/R flip · test (değmeden) → 15m pivot | -0.184R · tepe %1.9 (208) | -0.067 | -0.1 | +0.096R · tepe %1.2 (81) | +0.112 |  |
| S/R flip · SFP 2 mum → 2. test | -0.189R · tepe %1.7 (356) | -0.073 | -0.3 | +0.096R · tepe %2.2 (138) | +0.114 |  |
| S/R flip · test (değmeden) | -0.189R · tepe %5.1 (527) | -0.074 | +3.3 | -0.003R · tepe %2.9 (208) | +0.012 |  |
| S/R flip · test (değmeden) → değmeden | -0.189R · tepe %5.1 (527) | -0.074 | +3.3 | -0.003R · tepe %2.9 (208) | +0.012 |  |
| seviye · SFP 2 mum → 1h pivot | -0.193R · tepe %9.7 (411) | -0.077 | +8.0 | +0.103R · tepe %9.9 (161) | +0.121 |  |
| S/R flip · SFP 2 mum → güçlü kırılım (≥1 ATR) | -0.196R · tepe %2.5 (282) | -0.080 | +0.5 | +0.050R · tepe %1.5 (134) | +0.066 |  |
| S/R flip · SFP 2 mum → orta (0,3–1 ATR) | -0.195R · tepe %2.7 (523) | -0.080 | +0.7 | +0.149R · tepe %0.5 (215) | +0.169 |  |
| S/R flip · SFP 2 mum → hemen döndü (≤3 mum) | -0.208R · tepe %0.9 (226) | -0.091 | -1.1 | +0.128R · tepe %0.0 (101) | +0.145 |  |
| S/R flip · SFP 2 mum → 3.+ test | -0.225R · tepe %1.3 (302) | -0.109 | -0.7 | +0.025R · tepe %4.9 (143) | +0.040 |  |
| seviye · SFP 2 mum → sığ (<0,3 ATR) | -0.241R · tepe %2.2 (135) | -0.124 | +0.2 | +0.048R · tepe %3.6 (55) | +0.063 |  |
| S/R flip · test (değmeden) → 1h pivot | -0.246R · tepe %7.3 (274) | -0.130 | +5.4 | -0.236R · tepe %0.0 (112) | -0.226 | ✓ |
| S/R flip · test (değmeden) → güçlü kırılım (≥1 ATR) | -0.248R · tepe %8.1 (258) | -0.133 | +6.3 | -0.089R · tepe %3.1 (97) | -0.075 | ✓ |
| seviye · SFP 2 mum → 45m pivot | -0.257R · tepe %7.9 (139) | -0.140 | +6.0 | +0.106R · tepe %6.7 (45) | +0.121 |  |
| S/R flip · SFP 2 mum → 4–20 mumda döndü | -0.261R · tepe %1.4 (287) | -0.146 | -0.6 | +0.164R · tepe %0.0 (123) | +0.182 |  |
| S/R flip · SFP 2 mum → 1h pivot | -0.262R · tepe %2.8 (354) | -0.148 | +0.9 | +0.103R · tepe %3.3 (181) | +0.121 |  |
| S/R flip · test (değmeden) → 4h pivot | -0.286R · tepe %12.8 (109) | -0.169 | +10.9 | +0.409R · tepe %3.7 (27) | – |  |
| S/R flip · SFP 2 mum → zayıf kırılım (<0,3 ATR) | -0.293R · tepe %1.0 (197) | -0.177 | -1.0 | -0.100R · tepe %5.1 (79) | -0.087 | ✓ |
| S/R flip · test (değmeden) → 2. test | -0.303R · tepe %5.3 (133) | -0.186 | +3.3 | +0.099R · tepe %0.0 (44) | +0.115 |  |
| S/R flip · test (değmeden) → 4–20 mumda döndü | -0.373R · tepe %1.4 (146) | -0.257 | -0.6 | -0.099R · tepe %0.0 (61) | -0.086 | ✓ |
| S/R flip · SFP 2 mum → 4h pivot | -0.424R · tepe %6.7 (105) | -0.308 | +4.7 | +0.572R · tepe %6.9 (58) | +0.592 |  |

#### tetik dilimi

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| Key level | -0.014R · tepe %1.5 (268) | +0.106 | -0.5 | -0.160R · tepe %3.3 (60) | -0.147 |  |
| Hacim profili | -0.037R · tepe %1.8 (2780) | +0.100 | -0.2 | -0.004R · tepe %1.2 (1336) | +0.014 | ✓ |
| Önceki dönem | -0.049R · tepe %1.8 (3313) | +0.089 | -0.2 | -0.003R · tepe %1.2 (1251) | +0.015 | ✓ |
| Smart money | -0.105R · tepe %1.4 (4366) | +0.018 | -0.8 | -0.011R · tepe %1.2 (2006) | +0.005 | ✓ |
| Fibonacci | -0.118R · tepe %4.1 (4334) | +0.001 | +3.0 | +0.045R · tepe %4.6 (1634) | +0.080 | ✓ |
| Price action | -0.119R · tepe %1.9 (7743) | -0.001 | -0.1 | -0.029R · tepe %1.7 (3372) | -0.031 | ✓ |
| Harmonik | -0.126R · tepe %10.4 (201) | -0.008 | +8.6 | +0.392R · tepe %7.0 (71) | +0.411 |  |
| Elliott | -0.129R · tepe %2.9 (9797) | -0.032 | +2.7 | -0.023R · tepe %2.7 (3781) | -0.020 | ✓ |
| SFP | -0.175R · tepe %12.1 (970) | -0.061 | +10.8 | +0.027R · tepe %11.0 (309) | +0.044 |  |
| EXT bandı | -0.265R · tepe %7.4 (163) | -0.149 | +5.4 | -0.548R · tepe %2.0 (51) | -0.538 | ✓ |

#### tetik dilimi kural

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| Hacim profili|önceki ay VAH | +0.398R · tepe %2.0 (100) | +0.519 | +0.0 | -0.115R · tepe %1.2 (84) | -0.102 |  |
| Hacim profili|önceki hafta POC | +0.333R · tepe %1.4 (138) | +0.455 | -0.5 | +0.786R · tepe %3.7 (81) | +0.811 | ✓ |
| Önceki dönem|önceki hafta HIGH | +0.330R · tepe %2.1 (195) | +0.454 | +0.1 | +0.094R · tepe %3.6 (84) | +0.110 | ✓ |
| Hacim profili|önceki gün POC | +0.105R · tepe %2.1 (528) | +0.231 | +0.1 | +0.199R · tepe %0.3 (288) | +0.224 | ✓ |
| Price action|range | +0.101R · tepe %0.8 (239) | +0.223 | -1.2 | +0.227R · tepe %1.7 (120) | +0.246 | ✓ |
| Hacim profili|önceki gün VWAP | +0.049R · tepe %2.7 (598) | +0.174 | +0.7 | -0.218R · tepe %0.4 (225) | -0.211 |  |
| Önceki dönem|önceki gün HIGH | +0.045R · tepe %4.4 (666) | +0.171 | +2.5 | -0.206R · tepe %1.4 (207) | -0.198 |  |
| Önceki dönem|önceki hafta OPEN | +0.050R · tepe %1.2 (173) | +0.171 | -0.8 | -0.131R · tepe %7.5 (53) | -0.117 |  |
| Key level|günlük | +0.026R · tepe %1.6 (244) | +0.146 | -0.3 | -0.138R · tepe %3.8 (53) | -0.124 |  |
| Elliott|ABCDE üçgen sonu | -0.015R · tepe %1.4 (864) | +0.109 | -0.6 | -0.061R · tepe %0.3 (389) | -0.049 |  |
| Elliott|ABC sonu | -0.031R · tepe %7.4 (1294) | +0.096 | +6.0 | -0.067R · tepe %6.8 (457) | -0.056 |  |
| Hacim profili|önceki gün VAH | -0.036R · tepe %0.5 (759) | +0.087 | -1.5 | +0.068R · tepe %1.6 (316) | +0.087 | ✓ |
| Önceki dönem|önceki gün OPEN | -0.046R · tepe %1.1 (440) | +0.074 | -0.9 | -0.037R · tepe %0.0 (121) | -0.023 |  |
| SFP|RSI uyumsuz | -0.053R · tepe %21.8 (179) | +0.066 | +20.1 | -0.019R · tepe %12.0 (50) | -0.004 |  |
| Harmonik|AB=CD | -0.056R · tepe %10.6 (142) | +0.062 | +8.7 | +0.387R · tepe %9.4 (53) | +0.405 | ✓ |
| Önceki dönem|önceki hafta CLOSE | -0.060R · tepe %1.3 (476) | +0.060 | -0.7 | +0.056R · tepe %0.5 (189) | +0.073 | ✓ |
| Elliott|4. dalga sonu | -0.078R · tepe %2.5 (1481) | +0.045 | +0.6 | +0.037R · tepe %2.8 (570) | +0.057 | ✓ |
| Smart money|FVG | -0.085R · tepe %1.0 (3305) | +0.042 | -1.3 | -0.011R · tepe %0.7 (1548) | +0.004 | ✓ |
| Smart money|order block | -0.083R · tepe %3.4 (503) | +0.036 | +1.5 | +0.095R · tepe %4.6 (217) | +0.114 | ✓ |
| Hacim profili|önceki hafta VWAP | -0.085R · tepe %1.8 (112) | +0.033 | -0.2 | -0.542R · tepe %2.5 (79) | -0.534 |  |
| Elliott|B sonu | -0.097R · tepe %4.2 (3628) | +0.027 | +3.0 | -0.029R · tepe %4.2 (1090) | -0.018 |  |
| Price action|mum | -0.101R · tepe %2.2 (5740) | +0.027 | +0.3 | -0.002R · tepe %1.9 (2482) | +0.021 | ✓ |
| Smart money|breaker | -0.104R · tepe %2.7 (182) | +0.014 | +0.8 | -0.127R · tepe %0.0 (85) | -0.114 |  |
| Fibonacci|reshort / relong | -0.118R · tepe %3.5 (4073) | +0.000 | +2.1 | +0.043R · tepe %4.0 (1531) | +0.076 | ✓ |
| Price action|symmetric triangle | -0.120R · tepe %0.2 (524) | -0.002 | -1.8 | -0.014R · tepe %0.9 (232) | +0.001 |  |
| Hacim profili|önceki gün VAL | -0.122R · tepe %0.4 (266) | -0.004 | -1.6 | +0.001R · tepe %2.9 (102) | +0.016 |  |
| Elliott|WXY sonu | -0.128R · tepe %8.0 (1048) | -0.011 | +6.5 | -0.125R · tepe %6.3 (364) | -0.117 | ✓ |
| Fibonacci|trend fib hedefi | -0.130R · tepe %10.8 (493) | -0.012 | +9.1 | +0.067R · tepe %12.9 (209) | +0.085 |  |
| Elliott|X sonu | -0.130R · tepe %3.9 (2945) | -0.015 | +2.4 | +0.070R · tepe %4.6 (862) | +0.099 |  |
| Önceki dönem|önceki gün CLOSE | -0.142R · tepe %0.1 (1546) | -0.027 | -2.1 | -0.011R · tepe %0.5 (653) | +0.004 |  |
| Elliott|12345 sonu | -0.157R · tepe %3.2 (3123) | -0.049 | +1.5 | -0.114R · tepe %2.6 (978) | -0.118 | ✓ |
| SFP|RSI ve hacim uyumsuz | -0.172R · tepe %11.4 (201) | -0.054 | +9.6 | -0.110R · tepe %13.5 (52) | -0.096 | ✓ |
| Elliott|2. dalga sonu | -0.146R · tepe %1.5 (7364) | -0.054 | -0.9 | -0.046R · tepe %1.2 (2856) | -0.058 | ✓ |
| Price action|S/R flip | -0.167R · tepe %1.3 (2341) | -0.059 | -0.8 | -0.060R · tepe %1.6 (1073) | -0.055 | ✓ |
| Elliott|WXYXZ sonu | -0.175R · tepe %8.5 (457) | -0.059 | +6.8 | -0.102R · tepe %5.7 (158) | -0.090 | ✓ |
| SFP|uyumsuzluk yok | -0.194R · tepe %9.8 (376) | -0.078 | +8.1 | +0.065R · tepe %12.0 (133) | +0.081 |  |
| Smart money|arz/talep | -0.199R · tepe %1.4 (796) | -0.086 | -0.6 | +0.009R · tepe %1.3 (374) | +0.025 |  |
| Hacim profili|önceki hafta VAH | -0.235R · tepe %2.5 (202) | -0.119 | +0.5 | -0.155R · tepe %0.0 (94) | -0.143 | ✓ |
| SFP|hacim uyumsuz | -0.238R · tepe %8.4 (215) | -0.122 | +6.5 | +0.086R · tepe %6.8 (74) | +0.101 |  |
| Önceki dönem|önceki ay CLOSE | -0.268R · tepe %4.2 (213) | -0.152 | +2.3 | +0.166R · tepe %2.9 (105) | +0.183 |  |
| Hacim profili|nPOC gün | -0.386R · tepe %5.5 (146) | -0.271 | +3.5 | -0.200R · tepe %0.0 (66) | -0.188 | ✓ |

#### uyumsuzluk

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| alt dilim 45m RSI+CVD | -0.022R · tepe %4.1 (773) | +0.101 | +2.3 | -0.031R · tepe %2.2 (325) | -0.017 |  |
| dilim 1h | -0.053R · tepe %4.2 (1932) | +0.075 | +2.5 | +0.006R · tepe %3.5 (793) | +0.024 | ✓ |
| alt dilim 30m RSI+CVD | -0.058R · tepe %3.3 (2418) | +0.072 | +1.6 | +0.063R · tepe %2.4 (939) | +0.091 | ✓ |
| RSI 1. kural | -0.116R · tepe %2.0 (14513) | +0.066 | -0.1 | -0.015R · tepe %1.8 (6056) | -0.029 |  |
| alt dilimde RSI+CVD 2+ | -0.074R · tepe %2.8 (4429) | +0.063 | +1.2 | +0.063R · tepe %2.6 (1647) | +0.105 | ✓ |
| dilim 45m | -0.081R · tepe %2.5 (2429) | +0.045 | +0.6 | +0.008R · tepe %1.8 (964) | +0.027 | ✓ |
| alt dilim 5m RSI+CVD | -0.105R · tepe %2.1 (8927) | +0.032 | +0.3 | +0.012R · tepe %1.7 (3628) | +0.065 | ✓ |
| CVD 1. kural | -0.117R · tepe %2.0 (14545) | +0.028 | -0.5 | -0.017R · tepe %1.7 (6044) | -0.062 |  |
| dilim 30m | -0.097R · tepe %2.1 (3617) | +0.027 | +0.2 | +0.008R · tepe %2.2 (1468) | +0.029 | ✓ |
| alt dilim 15m RSI+CVD | -0.108R · tepe %2.7 (4818) | +0.014 | +1.1 | +0.046R · tepe %2.7 (1687) | +0.083 | ✓ |
| alt dilimde RSI+CVD 1 | -0.123R · tepe %1.8 (6178) | -0.009 | -0.3 | -0.036R · tepe %1.3 (2631) | -0.037 | ✓ |
| CVD 2. kural | -0.145R · tepe %2.5 (441) | -0.028 | +0.5 | +0.045R · tepe %3.5 (200) | +0.062 |  |
| alt dilimde RSI+CVD 0 | -0.155R · tepe %1.4 (4379) | -0.053 | -0.9 | -0.050R · tepe %1.7 (1966) | -0.052 | ✓ |
| RSI 2. kural | -0.182R · tepe %2.1 (473) | -0.066 | +0.1 | +0.013R · tepe %2.7 (188) | +0.029 |  |
| dilim 15m | -0.160R · tepe %1.1 (7008) | -0.078 | -1.6 | -0.038R · tepe %1.1 (3019) | -0.046 | ✓ |

#### üçgen

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| kırılım sinyal yönünde | -0.041R · tepe %0.0 (153) | +0.078 | -2.0 | +0.303R · tepe %0.0 (96) | +0.323 | ✓ |
| kırılım tepeye doğru (fake adayı) | -0.198R · tepe %4.1 (197) | -0.081 | +2.1 | -0.123R · tepe %2.5 (80) | -0.110 | ✓ |

### 3. Kapılar (keşifte seçildi, kontrolde ölçüldü)

Her adımda keşifte toplam net R'yi en çok artıran şart eklenir: bir kural ŞART ya da VETO (varsa girme). En az 150 işlem kalmalı.

| adım | şart | keşif | kontrol |
|---|---|---|---|
| 0 | temel | -0.118R · tepe %2.0 (14986) | -0.015R · tepe %1.8 (6244) |
| 1 | ŞART: tetik dilimi kural|Önceki dönem|önceki hafta HIGH | +0.330R · tepe %2.1 (195) · toplam +64R | +0.094R · tepe %3.6 (84) · toplam +8R |
| 2 | VETO: bağlam kural|seviye Hacim profili|önceki ay VWAP | +0.407R · tepe %2.2 (185) · toplam +75R | +0.071R · tepe %3.7 (81) · toplam +6R |
| 3 | VETO: seviye|seviye · SFP 2 mum | +0.509R · tepe %1.2 (169) · toplam +86R | +0.087R · tepe %2.6 (76) · toplam +7R |
| 4 | VETO: fib|1h 0,886–1 | +0.587R · tepe %1.3 (155) · toplam +91R | +0.127R · tepe %3.0 (67) · toplam +8R |
| 5 | VETO: tetik dilimi|SFP | +0.632R · tepe %1.3 (151) · toplam +95R | +0.094R · tepe %0.0 (64) · toplam +6R |
| 6 | VETO: seviye|S/R flip · SFP 2 mum → 2. test | +0.643R · tepe %1.3 (150) · toplam +96R | +0.113R · tepe %0.0 (63) · toplam +7R |

## P.U

### 1. Temel: yalnız RSI + CVD

| dilim | keşif (ilk 2 yıl) | kontrol (son 1 yıl) | 4h tepe payı (keşif) |
|---|---|---|---|
| 15m | -0.043R · tepe %1.2 (6437) | -0.151R · tepe %1.0 (3005) | %0.4 |
| 30m | +0.008R · tepe %2.0 (3242) | -0.146R · tepe %1.6 (1603) | %0.6 |
| 45m | +0.039R · tepe %2.4 (2123) | -0.113R · tepe %2.2 (1021) | %0.9 |
| 1h | +0.091R · tepe %4.5 (1685) | -0.088R · tepe %2.7 (749) | %1.3 |
| **hepsi** | -0.001R · tepe %2.0 (13487) | -0.136R · tepe %1.5 (6378) | %0.6 |

### 2. Her kural ve dal, temelin üstünde

Fark = varken − yokken, işlem başına R. Tepe farkı = gerçek 1h tepe payı farkı (puan). ✓ = iki dönemde aynı yön.

#### bağlam

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| seviye Key level | +0.084R · tepe %3.7 (1702) | +0.098 | +1.9 | -0.073R · tepe %4.4 (682) | +0.070 | ✓ |
| 4h Price action | +0.049R · tepe %2.5 (1262) | +0.055 | +0.5 | -0.271R · tepe %1.3 (524) | -0.147 |  |
| 4h Fibonacci | +0.010R · tepe %11.9 (905) | +0.012 | +10.6 | -0.021R · tepe %11.5 (382) | +0.122 | ✓ |
| 4h Elliott | +0.007R · tepe %8.9 (2739) | +0.010 | +8.7 | -0.142R · tepe %7.6 (1232) | -0.007 |  |
| seviye Hacim profili | -0.003R · tepe %2.0 (10189) | -0.007 | -0.2 | -0.131R · tepe %1.1 (4793) | +0.019 |  |
| 1d Elliott | -0.013R · tepe %9.7 (1681) | -0.013 | +8.8 | -0.145R · tepe %7.5 (907) | -0.011 | ✓ |
| seviye Önceki dönem | -0.013R · tepe %2.3 (7243) | -0.025 | +0.6 | -0.123R · tepe %1.5 (3523) | +0.028 |  |
| 4h Smart money | -0.025R · tepe %3.5 (1498) | -0.027 | +1.7 | -0.282R · tepe %2.4 (744) | -0.165 | ✓ |
| 1d Fibonacci | -0.031R · tepe %11.9 (636) | -0.032 | +10.4 | -0.036R · tepe %9.7 (371) | +0.106 |  |
| 1d Smart money | -0.149R · tepe %3.8 (609) | -0.155 | +1.9 | -0.156R · tepe %2.3 (299) | -0.021 | ✓ |
| seviye EXT bandı | -0.149R · tepe %7.1 (955) | -0.159 | +5.5 | -0.226R · tepe %3.6 (555) | -0.099 | ✓ |
| 1d Price action | -0.316R · tepe %2.4 (536) | -0.328 | +0.4 | -0.074R · tepe %3.5 (230) | +0.065 |  |

#### bağlam kural

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| 4h Price action|range | +0.904R · tepe %3.1 (129) | +0.914 | +1.1 | -1.086R · tepe %0.0 (15) | – |  |
| seviye Önceki dönem|önceki ay OPEN | +0.408R · tepe %4.7 (359) | +0.421 | +2.8 | +1.408R · tepe %0.0 (64) | +1.560 | ✓ |
| 4h Elliott|ABCDE üçgen sonu | +0.353R · tepe %6.0 (282) | +0.362 | +4.1 | -0.046R · tepe %6.0 (83) | +0.091 | ✓ |
| seviye Önceki dönem|önceki ay LOW | +0.314R · tepe %4.6 (346) | +0.323 | +2.7 | -0.667R · tepe %3.8 (104) | -0.540 |  |
| 4h Smart money|arz/talep | +0.194R · tepe %8.7 (321) | +0.200 | +6.9 | -0.293R · tepe %8.9 (101) | -0.160 |  |
| 4h Elliott|ABC sonu | +0.186R · tepe %18.2 (307) | +0.192 | +16.6 | -0.284R · tepe %14.0 (164) | -0.152 |  |
| 4h Elliott|12345 sonu | +0.161R · tepe %8.9 (742) | +0.172 | +7.3 | -0.303R · tepe %8.4 (333) | -0.176 |  |
| 1d Elliott|B sonu | +0.160R · tepe %8.0 (324) | +0.166 | +6.2 | -0.135R · tepe %7.6 (556) | +0.001 | ✓ |
| seviye Hacim profili|önceki ay POC | +0.156R · tepe %5.2 (521) | +0.164 | +3.3 | +0.139R · tepe %0.0 (29) | – |  |
| seviye Hacim profili|önceki gün VWAP | +0.075R · tepe %0.9 (4263) | +0.112 | -1.6 | -0.060R · tepe %0.2 (2044) | +0.112 | ✓ |
| 1d Elliott|X sonu | +0.098R · tepe %7.8 (384) | +0.102 | +6.0 | -0.091R · tepe %9.5 (496) | +0.049 | ✓ |
| seviye EXT bandı|Hafta | +0.097R · tepe %14.2 (253) | +0.100 | +12.5 | -0.207R · tepe %6.0 (150) | -0.073 |  |
| seviye Hacim profili|önceki hafta VWAP | +0.079R · tepe %2.6 (1157) | +0.087 | +0.6 | -0.394R · tepe %0.9 (682) | -0.289 |  |
| seviye Key level|günlük | +0.072R · tepe %3.7 (1637) | +0.084 | +2.0 | -0.054R · tepe %4.1 (657) | +0.092 | ✓ |
| 4h Elliott|B sonu | +0.063R · tepe %9.6 (1002) | +0.069 | +8.2 | -0.290R · tepe %9.8 (325) | -0.162 |  |
| 4h Elliott|WXY sonu | +0.053R · tepe %19.0 (315) | +0.056 | +17.5 | +0.060R · tepe %10.7 (187) | +0.202 | ✓ |
| 1d Elliott|4. dalga sonu | +0.039R · tepe %8.4 (332) | +0.041 | +6.6 | -0.109R · tepe %8.2 (147) | +0.027 | ✓ |
| 1d Elliott|ABC sonu | +0.030R · tepe %18.5 (200) | +0.031 | +16.7 | -0.134R · tepe %14.7 (34) | +0.003 | ✓ |
| 4h Fibonacci|reshort / relong | +0.028R · tepe %11.7 (853) | +0.031 | +10.4 | +0.018R · tepe %9.9 (344) | +0.163 | ✓ |
| seviye Önceki dönem|önceki gün LOW | +0.008R · tepe %2.5 (4671) | +0.015 | +0.8 | -0.169R · tepe %1.5 (2301) | -0.052 |  |
| 4h Elliott|4. dalga sonu | +0.008R · tepe %5.3 (736) | +0.010 | +3.5 | -0.140R · tepe %4.5 (202) | -0.004 |  |
| 4h Elliott|2. dalga sonu | +0.002R · tepe %8.4 (1782) | +0.004 | +7.4 | -0.120R · tepe %5.7 (899) | +0.019 | ✓ |
| 1d Elliott|12345 sonu | -0.005R · tepe %8.1 (247) | -0.004 | +6.2 | -0.161R · tepe %8.7 (630) | -0.028 | ✓ |
| seviye Önceki dönem|önceki gün OPEN | -0.006R · tepe %0.9 (2913) | -0.006 | -1.4 | +0.002R · tepe %0.7 (1343) | +0.176 |  |
| 4h Price action|S/R flip | -0.010R · tepe %1.5 (965) | -0.010 | -0.6 | -0.268R · tepe %1.3 (460) | -0.142 | ✓ |
| seviye Hacim profili|önceki gün POC | -0.015R · tepe %0.7 (3977) | -0.020 | -1.9 | -0.072R · tepe %0.2 (1877) | +0.091 |  |
| seviye Önceki dönem|önceki hafta OPEN | -0.026R · tepe %1.9 (874) | -0.027 | -0.1 | -0.198R · tepe %1.0 (482) | -0.067 | ✓ |
| 4h Elliott|X sonu | -0.029R · tepe %9.7 (773) | -0.029 | +8.2 | -0.150R · tepe %9.8 (295) | -0.015 | ✓ |
| seviye Hacim profili|önceki gün VAL | -0.020R · tepe %1.0 (4936) | -0.029 | -1.6 | -0.128R · tepe %0.6 (2695) | +0.014 |  |
| seviye Hacim profili|önceki hafta VAH | -0.031R · tepe %1.0 (674) | -0.032 | -1.0 | +0.012R · tepe %3.1 (258) | +0.155 |  |
| seviye Hacim profili|önceki hafta VAL | -0.035R · tepe %2.9 (1438) | -0.038 | +1.0 | -0.010R · tepe %1.7 (876) | +0.147 |  |
| 1d Fibonacci|reshort / relong | -0.045R · tepe %12.1 (613) | -0.046 | +10.5 | -0.006R · tepe %9.0 (354) | +0.138 |  |
| seviye Hacim profili|önceki gün VAH | -0.048R · tepe %0.6 (1868) | -0.054 | -1.6 | +0.045R · tepe %0.5 (749) | +0.206 |  |
| 1d Elliott|2. dalga sonu | -0.070R · tepe %9.7 (1104) | -0.074 | +8.4 | -0.138R · tepe %6.6 (683) | -0.003 | ✓ |
| seviye Önceki dönem|önceki hafta LOW | -0.071R · tepe %5.2 (1072) | -0.076 | +3.5 | -0.012R · tepe %2.1 (858) | +0.143 |  |
| 4h Smart money|FVG | -0.079R · tepe %1.6 (1083) | -0.084 | -0.5 | -0.278R · tepe %0.9 (557) | -0.155 | ✓ |
| 4h Fibonacci|trend fib hedefi | -0.097R · tepe %16.4 (122) | -0.097 | +14.5 | -0.259R · tepe %17.6 (68) | -0.124 | ✓ |
| seviye Hacim profili|nPOC gün | -0.089R · tepe %4.3 (1539) | -0.099 | +2.6 | -0.180R · tepe %2.3 (521) | -0.048 | ✓ |
| seviye Hacim profili|önceki hafta POC | -0.100R · tepe %0.9 (1488) | -0.111 | -1.3 | -0.024R · tepe %0.9 (760) | +0.127 |  |
| 1d Elliott|WXY sonu | -0.115R · tepe %13.4 (187) | -0.116 | +11.5 | -0.120R · tepe %11.9 (59) | +0.016 |  |
| 1d Smart money|FVG | -0.114R · tepe %1.9 (469) | -0.117 | -0.1 | -0.082R · tepe %2.4 (252) | +0.056 |  |
| seviye Hacim profili|önceki ay VWAP | -0.132R · tepe %1.2 (588) | -0.136 | -0.8 | -0.666R · tepe %0.7 (151) | -0.543 | ✓ |
| seviye Key level|haftalık | -0.149R · tepe %2.7 (110) | -0.149 | +0.7 | -0.496R · tepe %5.4 (92) | -0.366 | ✓ |
| seviye Hacim profili|önceki ay VAH | -0.156R · tepe %0.0 (132) | -0.156 | -2.0 | -0.410R · tepe %1.1 (186) | -0.282 | ✓ |
| 4h Price action|symmetric triangle | -0.192R · tepe %8.2 (147) | -0.193 | +6.2 | -0.143R · tepe %2.2 (45) | -0.007 | ✓ |
| seviye EXT bandı|Pazartesi | -0.219R · tepe %5.4 (724) | -0.230 | +3.6 | -0.177R · tepe %3.4 (406) | -0.043 | ✓ |
| 1d Price action|S/R flip | -0.330R · tepe %1.9 (476) | -0.341 | -0.1 | -0.178R · tepe %4.0 (199) | -0.044 | ✓ |
| seviye Hacim profili|önceki ay VAL | -0.343R · tepe %2.9 (1085) | -0.372 | +0.9 | +1.524R · tepe %1.0 (97) | +1.685 |  |
| 4h Elliott|WXYXZ sonu | -0.426R · tepe %12.6 (159) | -0.430 | +10.7 | +0.194R · tepe %16.5 (109) | +0.336 |  |

#### fib

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| 1d 1–1,13 (uç SFP bölgesi) | +0.625R · tepe %7.3 (316) | +0.642 | +5.4 | +0.181R · tepe %1.4 (146) | +0.325 | ✓ |
| 1d 0,5–0,618 | +0.421R · tepe %1.1 (528) | +0.439 | -0.9 | -0.090R · tepe %0.6 (345) | +0.049 | ✓ |
| 1d >1,13 | +0.166R · tepe %5.6 (449) | +0.173 | +3.7 | -0.091R · tepe %6.7 (240) | +0.047 | ✓ |
| 4h bacak yok | +0.058R · tepe %1.5 (8561) | +0.163 | -1.3 | -0.107R · tepe %1.4 (3306) | +0.060 | ✓ |
| 1d <0,34 | +0.131R · tepe %1.3 (699) | +0.140 | -0.8 | -0.063R · tepe %0.0 (186) | +0.076 | ✓ |
| 1h bacak yok | +0.034R · tepe %0.2 (8138) | +0.089 | -4.6 | -0.188R · tepe %0.1 (3095) | -0.102 |  |
| 4h 0,618–0,786 | +0.071R · tepe %2.3 (794) | +0.077 | +0.3 | -0.402R · tepe %1.4 (436) | -0.285 |  |
| 1h 1–1,13 (uç SFP bölgesi) | +0.064R · tepe %5.2 (388) | +0.067 | +3.2 | -0.134R · tepe %2.1 (240) | +0.002 | ✓ |
| 1h 0,34–0,5 | +0.045R · tepe %3.6 (713) | +0.049 | +1.7 | -0.151R · tepe %1.7 (528) | -0.016 |  |
| 1h 0,618–0,786 | +0.001R · tepe %3.5 (822) | +0.002 | +1.6 | +0.292R · tepe %2.8 (602) | +0.473 | ✓ |
| 1h 0,5–0,618 | -0.003R · tepe %2.9 (762) | -0.002 | +0.9 | -0.052R · tepe %1.4 (362) | +0.090 |  |
| 4h 0,5–0,618 | -0.012R · tepe %1.3 (784) | -0.011 | -0.8 | -0.059R · tepe %0.3 (288) | +0.081 |  |
| 1h <0,34 | -0.045R · tepe %2.3 (610) | -0.046 | +0.3 | -0.712R · tepe %1.2 (333) | -0.608 | ✓ |
| 1d 0,34–0,5 | -0.073R · tepe %2.0 (709) | -0.076 | -0.0 | -0.228R · tepe %1.9 (476) | -0.100 | ✓ |
| 4h 0,786–0,886 | -0.076R · tepe %2.4 (424) | -0.077 | +0.4 | -0.373R · tepe %1.3 (233) | -0.246 | ✓ |
| 1d bacak yok | -0.028R · tepe %1.7 (9447) | -0.088 | -0.9 | -0.155R · tepe %1.2 (4257) | -0.057 | ✓ |
| 1d 0,618–0,786 | -0.098R · tepe %1.5 (684) | -0.102 | -0.6 | -0.119R · tepe %1.3 (371) | +0.018 |  |
| 4h 0,34–0,5 | -0.100R · tepe %1.0 (765) | -0.105 | -1.0 | +0.080R · tepe %1.1 (368) | +0.229 |  |
| 1h >1,13 | -0.111R · tepe %10.0 (1083) | -0.120 | +8.7 | -0.123R · tepe %5.5 (620) | +0.014 |  |
| 4h >1,13 | -0.130R · tepe %6.5 (892) | -0.138 | +4.8 | -0.258R · tepe %3.6 (769) | -0.139 | ✓ |
| 1h 0,886–1 | -0.151R · tepe %5.8 (469) | -0.155 | +3.9 | -0.080R · tepe %3.6 (308) | +0.059 |  |
| 4h 0,886–1 | -0.201R · tepe %4.9 (346) | -0.205 | +3.0 | -0.221R · tepe %1.1 (261) | -0.089 | ✓ |
| 1h 0,786–0,886 | -0.258R · tepe %2.2 (502) | -0.266 | +0.2 | +0.028R · tepe %2.8 (290) | +0.172 |  |
| 4h 1–1,13 (uç SFP bölgesi) | -0.286R · tepe %6.4 (220) | -0.289 | +4.4 | -0.226R · tepe %1.8 (280) | -0.094 | ✓ |
| 4h <0,34 | -0.288R · tepe %0.7 (698) | -0.302 | -1.4 | +0.129R · tepe %0.0 (437) | +0.285 |  |
| 1d 0,886–1 | -0.320R · tepe %3.0 (362) | -0.328 | +1.1 | -0.093R · tepe %1.7 (180) | +0.045 |  |
| 1d 0,786–0,886 | -0.364R · tepe %2.7 (292) | -0.371 | +0.8 | -0.003R · tepe %5.6 (177) | +0.137 |  |

#### piyasa

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| 4h trend belirsiz | +0.498R · tepe %0.0 (263) | +0.509 | -2.0 | – | – |  |
| OI 24s düşüş > %2 | +0.106R · tepe %2.4 (2861) | +0.136 | +0.5 | -0.148R · tepe %2.1 (1174) | -0.014 |  |
| 1d trend belirsiz | +0.105R · tepe %1.0 (631) | +0.112 | -1.1 | – | – |  |
| 1d trend yatay | +0.054R · tepe %1.8 (5463) | +0.093 | -0.3 | -0.285R · tepe %1.4 (2837) | -0.268 |  |
| sinyale gelen hareket < %3 | +0.035R · tepe %0.0 (6727) | +0.073 | -3.9 | -0.192R · tepe %0.0 (2903) | -0.102 |  |
| funding negatif | +0.059R · tepe %1.5 (1374) | +0.067 | -0.5 | -0.034R · tepe %1.7 (1448) | +0.132 | ✓ |
| hafta sonu | +0.037R · tepe %1.0 (3682) | +0.053 | -1.3 | -0.115R · tepe %0.7 (1689) | +0.028 | ✓ |
| oynaklık yüksek | +0.033R · tepe %4.4 (3547) | +0.047 | +3.3 | -0.186R · tepe %3.0 (1572) | -0.066 |  |
| sinyale gelen hareket > %6 | +0.039R · tepe %5.0 (1657) | +0.046 | +3.4 | -0.392R · tepe %3.5 (857) | -0.296 |  |
| 4h trend aşağı | +0.020R · tepe %2.6 (4578) | +0.033 | +1.0 | -0.181R · tepe %2.3 (2220) | -0.069 |  |
| 4h trend sinyale karşı | +0.020R · tepe %2.6 (4578) | +0.033 | +1.0 | -0.181R · tepe %2.3 (2220) | -0.069 |  |
| seans gece (21–24) | +0.023R · tepe %2.7 (1567) | +0.027 | +0.8 | -0.110R · tepe %0.4 (751) | +0.029 | ✓ |
| oynaklık düşük | +0.016R · tepe %0.4 (3782) | +0.024 | -2.2 | -0.101R · tepe %0.5 (1882) | +0.050 | ✓ |
| seans ABD (13–21) | +0.010R · tepe %2.8 (4576) | +0.016 | +1.2 | -0.126R · tepe %2.6 (2207) | +0.015 | ✓ |
| seans Asya (00–08 UTC) | +0.007R · tepe %1.5 (4445) | +0.012 | -0.7 | -0.144R · tepe %1.3 (2117) | -0.012 |  |
| OI 24s artış > %2 | +0.000R · tepe %1.8 (3156) | +0.002 | -0.3 | -0.251R · tepe %1.3 (1208) | -0.142 |  |
| 1d trend aşağı | -0.001R · tepe %1.9 (3766) | +0.000 | -0.2 | +0.026R · tepe %1.3 (2656) | +0.277 | ✓ |
| 1d trend sinyale karşı | -0.001R · tepe %1.9 (3766) | +0.000 | -0.2 | +0.026R · tepe %1.3 (2656) | +0.277 | ✓ |
| 4h trend sinyal yönünde | -0.003R · tepe %1.9 (5053) | -0.002 | -0.1 | -0.139R · tepe %1.4 (2271) | -0.005 | ✓ |
| 4h trend yukarı | -0.003R · tepe %1.9 (5053) | -0.002 | -0.1 | -0.139R · tepe %1.4 (2271) | -0.005 | ✓ |
| funding ≤ %0,01 | -0.003R · tepe %1.9 (10559) | -0.010 | -0.3 | -0.166R · tepe %1.5 (4930) | -0.132 | ✓ |
| funding > %0,01 | -0.039R · tepe %2.8 (1554) | -0.043 | +0.9 | – | – |  |
| seans Avrupa (08–13) | -0.044R · tepe %1.1 (2899) | -0.054 | -1.1 | -0.155R · tepe %0.6 (1303) | -0.023 | ✓ |
| oynaklık normal | -0.047R · tepe %1.6 (5647) | -0.078 | -0.6 | -0.132R · tepe %1.4 (2924) | +0.008 |  |
| 4h trend yatay | -0.063R · tepe %1.4 (3593) | -0.085 | -0.8 | -0.080R · tepe %0.7 (1887) | +0.080 |  |
| OI 24s ±%2 | -0.043R · tepe %2.0 (7470) | -0.094 | -0.1 | -0.098R · tepe %1.4 (3996) | +0.102 |  |
| 1d trend sinyal yönünde | -0.103R · tepe %2.5 (3627) | -0.139 | +0.7 | -0.144R · tepe %2.5 (885) | -0.010 | ✓ |
| 1d trend yukarı | -0.103R · tepe %2.5 (3627) | -0.139 | +0.7 | -0.144R · tepe %2.5 (885) | -0.010 | ✓ |
| sinyale gelen hareket %3–6 | -0.097R · tepe %3.7 (4919) | -0.150 | +2.7 | +0.010R · tepe %2.5 (2618) | +0.247 |  |

#### seviye

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| seviye · SFP 2 mum → 45m pivot | +0.201R · tepe %14.0 (121) | +0.204 | +12.2 | +0.222R · tepe %17.5 (57) | +0.362 | ✓ |
| S/R flip · test (değmeden) → 15m pivot | +0.158R · tepe %2.1 (189) | +0.162 | +0.1 | -0.055R · tepe %1.3 (79) | +0.083 | ✓ |
| S/R flip · test (değmeden) → 30m pivot | +0.154R · tepe %3.7 (109) | +0.157 | +1.7 | -0.365R · tepe %2.2 (46) | -0.231 |  |
| seviye · SFP 2 mum → 1h pivot | +0.140R · tepe %9.5 (411) | +0.145 | +7.7 | +0.029R · tepe %15.4 (162) | +0.169 | ✓ |
| S/R flip · SFP 2 mum → 2. test | +0.122R · tepe %2.5 (317) | +0.126 | +0.5 | -0.091R · tepe %1.9 (157) | +0.046 | ✓ |
| S/R flip · test (değmeden) → hemen döndü (≤3 mum) | +0.119R · tepe %0.0 (157) | +0.122 | -2.0 | -0.203R · tepe %0.0 (59) | -0.067 |  |
| S/R flip · SFP 2 mum → zayıf kırılım (<0,3 ATR) | +0.116R · tepe %1.8 (163) | +0.118 | -0.2 | +0.148R · tepe %3.4 (88) | +0.288 | ✓ |
| S/R flip · test (değmeden) → 1. test | +0.097R · tepe %4.4 (251) | +0.101 | +2.4 | -0.089R · tepe %1.0 (102) | +0.048 | ✓ |
| S/R flip · SFP 2 mum → sığ (<0,3 ATR) | +0.095R · tepe %0.7 (148) | +0.097 | -1.3 | -0.103R · tepe %3.6 (84) | +0.033 | ✓ |
| seviye · SFP 2 mum → sığ (<0,3 ATR) | +0.088R · tepe %1.7 (121) | +0.090 | -0.4 | -0.180R · tepe %7.0 (43) | -0.044 |  |
| seviye · SFP 2 mum → 2. test | +0.086R · tepe %9.7 (350) | +0.089 | +7.9 | +0.056R · tepe %11.0 (154) | +0.197 | ✓ |
| S/R flip · SFP 2 mum → hemen döndü (≤3 mum) | +0.081R · tepe %0.5 (205) | +0.083 | -1.5 | +0.025R · tepe %1.0 (101) | +0.163 | ✓ |
| seviye · SFP 2 mum → 4h pivot | +0.073R · tepe %22.1 (104) | +0.075 | +20.3 | +0.282R · tepe %22.7 (44) | +0.421 | ✓ |
| S/R flip · test (değmeden) → 4–20 mumda döndü | +0.070R · tepe %0.0 (117) | +0.072 | -2.0 | -0.003R · tepe %0.0 (41) | +0.134 | ✓ |
| S/R flip · SFP 2 mum → 4–20 mumda döndü | +0.069R · tepe %1.1 (262) | +0.071 | -0.9 | -0.132R · tepe %0.0 (134) | +0.004 | ✓ |
| seviye · SFP 2 mum → orta (0,3–1 ATR) | +0.063R · tepe %6.2 (576) | +0.067 | +4.4 | +0.078R · tepe %8.8 (251) | +0.223 | ✓ |
| seviye · SFP 2 mum → 1. test | +0.060R · tepe %6.3 (378) | +0.063 | +4.5 | +0.047R · tepe %12.7 (142) | +0.187 | ✓ |
| seviye · SFP fitil | +0.058R · tepe %15.2 (171) | +0.060 | +13.4 | +0.075R · tepe %19.3 (57) | +0.213 | ✓ |
| S/R flip · SFP 2 mum → 30m pivot | +0.053R · tepe %2.4 (169) | +0.055 | +0.4 | +0.066R · tepe %1.4 (70) | +0.204 | ✓ |
| S/R flip · SFP 2 mum → 45m pivot | +0.053R · tepe %4.0 (101) | +0.055 | +2.0 | +0.131R · tepe %7.0 (57) | +0.270 | ✓ |
| seviye · SFP 2 mum | +0.048R · tepe %8.1 (857) | +0.053 | +6.5 | +0.051R · tepe %10.1 (347) | +0.198 | ✓ |
| S/R flip · test (değmeden) → orta kırılım (0,3–1 ATR) | +0.046R · tepe %0.9 (212) | +0.048 | -1.1 | -0.084R · tepe %0.0 (97) | +0.053 | ✓ |
| S/R flip · SFP 2 mum → orta kırılım (0,3–1 ATR) | +0.042R · tepe %1.8 (336) | +0.044 | -0.2 | -0.103R · tepe %2.5 (159) | +0.034 | ✓ |
| S/R flip · SFP 2 mum → 1. test | +0.041R · tepe %4.8 (165) | +0.043 | +2.9 | +0.019R · tepe %2.3 (86) | +0.157 | ✓ |
| S/R flip · test (değmeden) | +0.039R · tepe %3.3 (480) | +0.041 | +1.4 | -0.229R · tepe %1.1 (187) | -0.096 |  |
| S/R flip · test (değmeden) → değmeden | +0.039R · tepe %3.3 (480) | +0.041 | +1.4 | -0.229R · tepe %1.1 (187) | -0.096 |  |
| S/R flip · test (değmeden) → 3.+ test | +0.037R · tepe %1.8 (112) | +0.038 | -0.2 | -0.710R · tepe %0.0 (39) | -0.577 |  |
| S/R flip · SFP 2 mum → orta (0,3–1 ATR) | +0.030R · tepe %3.7 (491) | +0.032 | +1.7 | -0.054R · tepe %2.7 (225) | +0.085 | ✓ |
| S/R flip · SFP 2 mum | +0.029R · tepe %3.4 (731) | +0.032 | +1.5 | -0.049R · tepe %3.2 (346) | +0.092 | ✓ |
| S/R flip · SFP 2 mum → 1h pivot | +0.028R · tepe %4.2 (331) | +0.030 | +2.3 | -0.154R · tepe %3.7 (164) | -0.018 |  |
| seviye · SFP 2 mum → 3.+ test | +0.022R · tepe %10.2 (283) | +0.024 | +8.4 | +0.093R · tepe %10.9 (110) | +0.233 | ✓ |
| herhangi olay | +0.014R · tepe %5.8 (2581) | +0.019 | +4.7 | -0.115R · tepe %4.8 (1084) | +0.026 | ✓ |
| seviye · SFP fitil → sığ (<0,3 ATR) | +0.013R · tepe %13.6 (118) | +0.015 | +11.7 | +0.125R · tepe %8.1 (37) | +0.263 | ✓ |
| S/R flip · test (değmeden) → güçlü kırılım (≥1 ATR) | +0.012R · tepe %6.1 (214) | +0.013 | +4.1 | -0.210R · tepe %2.9 (68) | -0.075 |  |
| seviye · test (değmeden) → 1. test | +0.008R · tepe %8.5 (330) | +0.009 | +6.6 | -0.279R · tepe %6.5 (124) | -0.145 |  |
| seviye · SFP 2 mum → 30m pivot | -0.001R · tepe %8.4 (202) | +0.000 | +6.5 | +0.095R · tepe %11.3 (71) | +0.234 | ✓ |
| seviye · test (değmeden) → 30m pivot | -0.019R · tepe %8.7 (103) | -0.018 | +6.8 | -0.216R · tepe %4.7 (43) | -0.081 | ✓ |
| S/R flip · SFP fitil → hemen döndü (≤3 mum) | -0.026R · tepe %0.0 (191) | -0.025 | -2.0 | -0.407R · tepe %0.0 (95) | -0.275 | ✓ |
| seviye · SFP 2 mum → derin (≥1 ATR) | -0.027R · tepe %17.0 (224) | -0.026 | +15.2 | +0.233R · tepe %19.2 (78) | +0.373 |  |
| S/R flip · SFP 2 mum → 15m pivot | -0.035R · tepe %0.6 (330) | -0.035 | -1.4 | -0.105R · tepe %2.0 (153) | +0.032 |  |
| S/R flip · SFP fitil → 1. test | -0.036R · tepe %1.8 (224) | -0.035 | -0.2 | -0.392R · tepe %0.9 (116) | -0.261 | ✓ |
| seviye · SFP 2 mum → 15m pivot | -0.041R · tepe %3.3 (394) | -0.041 | +1.3 | -0.009R · tepe %3.6 (165) | +0.131 |  |
| S/R flip · SFP fitil → 1h pivot | -0.044R · tepe %5.0 (140) | -0.043 | +3.0 | -0.284R · tepe %1.4 (72) | -0.149 | ✓ |
| S/R flip · test (değmeden) → >20 mumda döndü | -0.046R · tepe %7.7 (207) | -0.045 | +5.8 | -0.354R · tepe %2.3 (87) | -0.221 | ✓ |
| S/R flip · SFP 2 mum → >20 mumda döndü | -0.047R · tepe %7.9 (266) | -0.047 | +6.0 | -0.045R · tepe %8.8 (114) | +0.093 |  |
| S/R flip · SFP 2 mum → güçlü kırılım (≥1 ATR) | -0.048R · tepe %6.0 (265) | -0.047 | +4.1 | -0.021R · tepe %5.0 (120) | +0.117 |  |
| S/R flip · SFP fitil → sığ (<0,3 ATR) | -0.049R · tepe %3.5 (229) | -0.048 | +1.5 | -0.196R · tepe %1.9 (104) | -0.061 | ✓ |
| seviye · test (değmeden) → 1h pivot | -0.061R · tepe %9.2 (292) | -0.061 | +7.4 | -0.379R · tepe %8.3 (96) | -0.246 | ✓ |
| S/R flip · SFP fitil | -0.075R · tepe %4.0 (302) | -0.076 | +2.0 | -0.251R · tepe %1.3 (149) | -0.117 | ✓ |
| S/R flip · SFP 2 mum → 3.+ test | -0.080R · tepe %3.3 (276) | -0.081 | +1.3 | +0.052R · tepe %5.6 (124) | +0.192 |  |
| S/R flip · SFP fitil → zayıf kırılım (<0,3 ATR) | -0.093R · tepe %0.0 (142) | -0.093 | -2.0 | -0.430R · tepe %0.0 (69) | -0.297 | ✓ |
| S/R flip · SFP 2 mum → derin (≥1 ATR) | -0.094R · tepe %7.0 (129) | -0.094 | +5.0 | +0.105R · tepe %7.3 (55) | +0.243 |  |
| S/R flip · test (değmeden) → 2. test | -0.095R · tepe %2.5 (118) | -0.095 | +0.5 | -0.153R · tepe %2.1 (47) | -0.017 | ✓ |
| seviye · test (değmeden) | -0.098R · tepe %7.4 (525) | -0.101 | +5.6 | -0.230R · tepe %6.5 (186) | -0.097 | ✓ |
| seviye · test (değmeden) → değmeden | -0.098R · tepe %7.4 (525) | -0.101 | +5.6 | -0.230R · tepe %6.5 (186) | -0.097 | ✓ |
| S/R flip · SFP fitil → orta kırılım (0,3–1 ATR) | -0.120R · tepe %5.4 (112) | -0.120 | +3.4 | -0.173R · tepe %1.9 (52) | -0.037 | ✓ |
| seviye · test (değmeden) → 15m pivot | -0.158R · tepe %3.0 (237) | -0.159 | +1.0 | -0.321R · tepe %1.3 (76) | -0.188 | ✓ |
| S/R flip · SFP fitil → 15m pivot | -0.164R · tepe %0.8 (124) | -0.165 | -1.2 | -0.276R · tepe %0.0 (68) | -0.142 | ✓ |
| S/R flip · test (değmeden) → 1h pivot | -0.193R · tepe %3.8 (236) | -0.195 | +1.8 | -0.204R · tepe %0.0 (88) | -0.069 | ✓ |
| seviye · test (değmeden) → 3.+ test | -0.253R · tepe %8.8 (125) | -0.255 | +6.9 | -0.235R · tepe %4.9 (41) | -0.099 | ✓ |
| seviye · test (değmeden) → 2. test | -0.337R · tepe %1.6 (124) | -0.339 | -0.4 | -0.231R · tepe %7.9 (38) | -0.095 | ✓ |

#### tetik dilimi

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| SFP | +0.040R · tepe %12.3 (815) | +0.044 | +10.9 | -0.019R · tepe %14.5 (352) | +0.123 | ✓ |
| Smart money | +0.026R · tepe %1.2 (4095) | +0.039 | -1.1 | -0.152R · tepe %1.3 (2090) | -0.024 |  |
| Önceki dönem | +0.007R · tepe %3.2 (1201) | +0.009 | +1.3 | -0.333R · tepe %1.1 (551) | -0.216 |  |
| Hacim profili | -0.009R · tepe %2.4 (2784) | -0.010 | +0.5 | -0.088R · tepe %1.1 (1316) | +0.061 |  |
| Fibonacci | -0.011R · tepe %4.4 (3623) | -0.013 | +3.3 | -0.070R · tepe %3.6 (1630) | +0.089 |  |
| Price action | -0.008R · tepe %1.5 (7151) | -0.014 | -1.1 | -0.159R · tepe %1.3 (3485) | -0.049 | ✓ |
| Harmonik | -0.024R · tepe %12.9 (210) | -0.024 | +11.0 | -0.047R · tepe %4.3 (70) | +0.090 |  |
| Key level | -0.028R · tepe %7.0 (199) | -0.027 | +5.1 | -0.210R · tepe %8.5 (71) | -0.075 | ✓ |
| Elliott | -0.027R · tepe %3.1 (8568) | -0.070 | +3.0 | -0.111R · tepe %2.2 (3882) | +0.063 |  |
| EXT bandı | -0.095R · tepe %12.6 (167) | -0.095 | +10.7 | -0.293R · tepe %9.0 (67) | -0.159 | ✓ |

#### tetik dilimi kural

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| Hacim profili|önceki hafta VWAP | +0.455R · tepe %0.6 (165) | +0.462 | -1.4 | -0.378R · tepe %0.0 (88) | -0.245 |  |
| SFP|RSI ve hacim uyumsuz | +0.259R · tepe %17.5 (126) | +0.263 | +15.6 | -0.217R · tepe %8.9 (56) | -0.081 |  |
| Elliott|ABCDE üçgen sonu | +0.129R · tepe %0.5 (852) | +0.139 | -1.6 | -0.233R · tepe %0.6 (354) | -0.103 |  |
| Önceki dönem|önceki hafta OPEN | +0.087R · tepe %0.0 (105) | +0.089 | -2.0 | -0.396R · tepe %2.2 (46) | -0.262 |  |
| Hacim profili|önceki gün VAH | +0.076R · tepe %1.5 (332) | +0.079 | -0.5 | +0.031R · tepe %0.0 (143) | +0.170 | ✓ |
| SFP|RSI uyumsuz | +0.051R · tepe %13.0 (138) | +0.053 | +11.2 | -0.019R · tepe %20.8 (72) | +0.118 | ✓ |
| Smart money|FVG | +0.031R · tepe %0.7 (3128) | +0.042 | -1.7 | -0.131R · tepe %0.4 (1556) | +0.006 | ✓ |
| Önceki dönem|önceki hafta LOW | +0.020R · tepe %16.2 (160) | +0.021 | +14.4 | -0.318R · tepe %0.0 (111) | -0.185 |  |
| Hacim profili|önceki gün VWAP | +0.014R · tepe %2.1 (609) | +0.016 | +0.1 | +0.144R · tepe %0.4 (259) | +0.292 | ✓ |
| Smart money|arz/talep | +0.014R · tepe %2.3 (658) | +0.016 | +0.3 | -0.274R · tepe %2.3 (354) | -0.146 |  |
| Önceki dönem|önceki gün LOW | +0.013R · tepe %2.6 (509) | +0.015 | +0.6 | -0.323R · tepe %2.2 (227) | -0.194 |  |
| Price action|mum | -0.001R · tepe %1.6 (5372) | +0.001 | -0.6 | -0.151R · tepe %1.6 (2581) | -0.024 |  |
| Önceki dönem|önceki gün OPEN | -0.003R · tepe %1.3 (378) | -0.002 | -0.7 | -0.330R · tepe %0.0 (181) | -0.199 | ✓ |
| Fibonacci|reshort / relong | -0.006R · tepe %3.5 (3397) | -0.006 | +2.0 | -0.070R · tepe %2.5 (1537) | +0.087 |  |
| Fibonacci|trend fib hedefi | -0.011R · tepe %13.7 (453) | -0.010 | +12.1 | +0.036R · tepe %14.5 (173) | +0.177 |  |
| Key level|günlük | -0.012R · tepe %7.1 (196) | -0.011 | +5.2 | -0.145R · tepe %9.1 (66) | -0.009 | ✓ |
| SFP|uyumsuzluk yok | -0.014R · tepe %9.1 (384) | -0.014 | +7.3 | +0.125R · tepe %14.2 (148) | +0.267 |  |
| Smart money|breaker | -0.023R · tepe %1.7 (181) | -0.022 | -0.3 | -0.287R · tepe %0.0 (110) | -0.154 | ✓ |
| Price action|symmetric triangle | -0.023R · tepe %0.7 (442) | -0.022 | -1.4 | -0.240R · tepe %0.0 (218) | -0.108 | ✓ |
| Price action|range | -0.024R · tepe %0.0 (207) | -0.023 | -2.0 | -0.083R · tepe %0.0 (124) | +0.054 |  |
| Smart money|order block | -0.023R · tepe %3.5 (515) | -0.023 | +1.6 | -0.094R · tepe %5.1 (276) | +0.044 |  |
| Hacim profili|önceki hafta VAL | -0.024R · tepe %3.0 (164) | -0.023 | +1.1 | +0.223R · tepe %3.6 (110) | +0.365 |  |
| SFP|hacim uyumsuz | -0.029R · tepe %15.2 (171) | -0.028 | +13.4 | -0.156R · tepe %12.7 (79) | -0.020 | ✓ |
| Elliott|2. dalga sonu | -0.019R · tepe %1.4 (6222) | -0.034 | -1.2 | -0.103R · tepe %0.9 (2897) | +0.061 |  |
| Price action|S/R flip | -0.038R · tepe %1.0 (2275) | -0.044 | -1.2 | -0.154R · tepe %0.7 (1129) | -0.021 | ✓ |
| Elliott|WXYXZ sonu | -0.044R · tepe %8.8 (445) | -0.044 | +7.0 | -0.205R · tepe %3.8 (157) | -0.071 | ✓ |
| Elliott|4. dalga sonu | -0.041R · tepe %1.6 (1431) | -0.045 | -0.4 | -0.093R · tepe %0.9 (571) | +0.047 |  |
| Elliott|ABC sonu | -0.050R · tepe %7.0 (1197) | -0.054 | +5.5 | -0.128R · tepe %5.2 (426) | +0.008 |  |
| Hacim profili|önceki gün VAL | -0.061R · tepe %1.7 (631) | -0.062 | -0.3 | -0.271R · tepe %0.3 (337) | -0.142 | ✓ |
| Elliott|WXY sonu | -0.060R · tepe %7.5 (1014) | -0.064 | +5.9 | -0.075R · tepe %6.6 (381) | +0.065 |  |
| Harmonik|AB=CD | -0.071R · tepe %13.5 (171) | -0.071 | +11.6 | +0.125R · tepe %6.2 (48) | +0.263 |  |
| Elliott|X sonu | -0.063R · tepe %5.2 (2244) | -0.074 | +3.9 | -0.097R · tepe %3.6 (911) | +0.046 |  |
| Hacim profili|nPOC gün | -0.099R · tepe %5.7 (192) | -0.099 | +3.8 | -0.310R · tepe %6.3 (79) | -0.176 | ✓ |
| Elliott|B sonu | -0.098R · tepe %5.2 (2968) | -0.124 | +4.1 | -0.098R · tepe %4.5 (1277) | +0.047 |  |
| Elliott|12345 sonu | -0.104R · tepe %5.1 (2420) | -0.125 | +3.8 | -0.103R · tepe %4.3 (1134) | +0.041 |  |
| Hacim profili|önceki gün POC | -0.150R · tepe %0.4 (555) | -0.155 | -1.7 | -0.049R · tepe %0.8 (249) | +0.090 |  |
| Hacim profili|önceki hafta POC | -0.155R · tepe %0.6 (173) | -0.156 | -1.4 | -0.085R · tepe %0.0 (88) | +0.052 |  |
| EXT bandı|Pazartesi | -0.165R · tepe %10.2 (108) | -0.165 | +8.2 | -0.328R · tepe %5.0 (40) | -0.194 | ✓ |
| Price action|trend çizgisi | -0.284R · tepe %1.8 (112) | -0.285 | -0.2 | -0.248R · tepe %1.7 (59) | -0.113 | ✓ |
| Hacim profili|önceki ay VAL | -0.393R · tepe %5.9 (136) | -0.396 | +3.9 | +1.729R · tepe %0.0 (20) | – |  |

#### uyumsuzluk

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| CVD 1. kural | +0.003R · tepe %2.0 (13080) | +0.152 | -1.0 | -0.134R · tepe %1.5 (6174) | +0.057 | ✓ |
| dilim 1h | +0.091R · tepe %4.5 (1685) | +0.105 | +2.8 | -0.088R · tepe %2.7 (749) | +0.054 | ✓ |
| alt dilim 30m RSI+CVD | +0.083R · tepe %3.4 (2106) | +0.099 | +1.6 | -0.049R · tepe %3.0 (951) | +0.102 | ✓ |
| RSI 1. kural | +0.001R · tepe %2.0 (13155) | +0.097 | -0.4 | -0.135R · tepe %1.5 (6178) | +0.032 | ✓ |
| alt dilimde RSI+CVD 2+ | +0.058R · tepe %3.0 (3900) | +0.083 | +1.4 | -0.126R · tepe %2.5 (1719) | +0.014 | ✓ |
| alt dilim 15m RSI+CVD | +0.049R · tepe %3.1 (4263) | +0.073 | +1.6 | -0.145R · tepe %2.2 (1873) | -0.012 |  |
| alt dilim 45m RSI+CVD | +0.050R · tepe %4.6 (648) | +0.054 | +2.8 | -0.004R · tepe %3.3 (305) | +0.139 | ✓ |
| dilim 45m | +0.039R · tepe %2.4 (2123) | +0.048 | +0.5 | -0.113R · tepe %2.2 (1021) | +0.028 | ✓ |
| alt dilim 5m RSI+CVD | +0.014R · tepe %2.1 (7965) | +0.038 | +0.3 | -0.123R · tepe %1.7 (3636) | +0.031 | ✓ |
| dilim 30m | +0.008R · tepe %2.0 (3242) | +0.012 | +0.0 | -0.146R · tepe %1.6 (1603) | -0.013 |  |
| alt dilimde RSI+CVD 1 | -0.001R · tepe %1.8 (5539) | +0.000 | -0.4 | -0.118R · tepe %1.1 (2645) | +0.031 | ✓ |
| dilim 15m | -0.043R · tepe %1.2 (6437) | -0.081 | -1.5 | -0.151R · tepe %1.0 (3005) | -0.028 | ✓ |
| alt dilimde RSI+CVD 0 | -0.059R · tepe %1.4 (4048) | -0.082 | -0.9 | -0.168R · tepe %1.1 (2014) | -0.047 | ✓ |
| RSI 2. kural | -0.095R · tepe %2.4 (332) | -0.097 | +0.4 | -0.167R · tepe %1.5 (200) | -0.032 | ✓ |
| CVD 2. kural | -0.149R · tepe %2.9 (407) | -0.152 | +1.0 | -0.192R · tepe %1.5 (204) | -0.057 | ✓ |

#### üçgen

| kural / dal | keşif: varken | fark R | tepe farkı | kontrol: varken | fark R | |
|---|---|---|---|---|---|---|
| kırılım tepeye doğru (fake adayı) | -0.088R · tepe %0.7 (139) | -0.087 | -1.3 | -0.318R · tepe %1.2 (80) | -0.185 | ✓ |
| kırılım sinyal yönünde | -0.114R · tepe %0.0 (148) | -0.114 | -2.0 | -0.099R · tepe %0.0 (81) | +0.037 |  |

### 3. Kapılar (keşifte seçildi, kontrolde ölçüldü)

Her adımda keşifte toplam net R'yi en çok artıran şart eklenir: bir kural ŞART ya da VETO (varsa girme). En az 150 işlem kalmalı.

| adım | şart | keşif | kontrol |
|---|---|---|---|
| 0 | temel | -0.001R · tepe %2.0 (13487) | -0.136R · tepe %1.5 (6378) |
| 1 | ŞART: fib|4h bacak yok | +0.058R · tepe %1.5 (8561) · toplam +498R | -0.107R · tepe %1.4 (3306) · toplam -355R |
| 2 | VETO: piyasa|funding > %0,01 | +0.097R · tepe %1.3 (7413) · toplam +719R | -0.107R · tepe %1.4 (3306) · toplam -355R |
| 3 | VETO: bağlam|1d Smart money | +0.115R · tepe %1.3 (7086) · toplam +812R | -0.123R · tepe %1.3 (3121) · toplam -383R |
| 4 | VETO: bağlam kural|seviye Hacim profili|önceki ay VAL | +0.134R · tepe %1.2 (6606) · toplam +885R | -0.133R · tepe %1.3 (3101) · toplam -414R |
| 5 | VETO: bağlam kural|seviye EXT bandı|Pazartesi | +0.146R · tepe %1.0 (6346) · toplam +927R | -0.124R · tepe %1.3 (2959) · toplam -366R |
| 6 | VETO: fib|1d 0,886–1 | +0.155R · tepe %1.1 (6184) · toplam +961R | -0.131R · tepe %1.3 (2939) · toplam -385R |
