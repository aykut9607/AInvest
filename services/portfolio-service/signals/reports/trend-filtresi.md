# Tetik v2 + trend filtresi (tetik dilimleri 15m, 30m, 45m, 1h)

Başarılı = girişten X % (15m %1,5, 30m %2, 45m %2,5, 1h %3), sinyalin tepesi dışında kapanıştan önce. Trend girişte bilinen veriyle: yapı = son iki onaylanmış tepe ve dip (HH+HL yükseliş, LH+LL düşüş, diğer yatay); EMA200 = son kapanmış mum EMA200'ün üstünde / altında. 'Trend yönünde': N.U yalnız düşüşte, P.U yalnız yükselişte. Yakalama: gerçek tepe/dipin tam anını içeren tetik mumunda işlem alındı mı.

| Filtre | N.U 3 yıl | N.U son 1 yıl | P.U 3 yıl | P.U son 1 yıl | yakalanan 1h / 4h / 1d tepe | yakalanan 1h / 4h / 1d dip |
|---|---|---|---|---|---|---|
| filtre yok | %29 (3866) | %29 (1164) | %30 (3082) | %26 (1153) | %49 / %50 / %50 | %41 / %50 / %39 |
| yapı 4h: trend yönünde | %29 (1275) | %33 (401) | %31 (1044) | %27 (388) | %17 / %14 / %11 | %17 / %20 / %5 |
| yapı 4h: trende karşı değil | %28 (2416) | %28 (772) | %31 (2010) | %26 (691) | %31 / %32 / %32 | %28 / %38 / %16 |
| yapı 4h: TRENDE KARŞI (filtrenin attığı) | %30 (1508) | %33 (397) | %30 (1114) | %26 (466) | %18 / %20 / %18 | %14 / %14 / %24 |
| yapı 1d: trend yönünde | %27 (1177) | %22 (446) | %30 (931) | %31 (315) | %11 / %12 / %11 | %12 / %16 / %13 |
| yapı 1d: trende karşı değil | %29 (2826) | %30 (877) | %30 (2285) | %25 (809) | %34 / %38 / %42 | %32 / %41 / %32 |
| yapı 1d: TRENDE KARŞI (filtrenin attığı) | %29 (1070) | %29 (294) | %33 (827) | %27 (348) | %16 / %14 / %11 | %10 / %10 / %8 |
| EMA200 4h: trend yönünde | %32 (1798) | %32 (683) | %31 (1089) | %24 (332) | %25 / %22 / %18 | %15 / %20 / %5 |
| EMA200 4h: TRENDE KARŞI (filtrenin attığı) | %27 (2080) | %26 (526) | %30 (2078) | %26 (893) | %23 / %28 / %29 | %27 / %31 / %37 |
| EMA200 1d: trend yönünde | %29 (1481) | %29 (983) | %26 (1299) | %22 (209) | %19 / %17 / %13 | %15 / %18 / %8 |
| EMA200 1d: TRENDE KARŞI (filtrenin attığı) | %29 (1677) | %32 (185) | %31 (1326) | %27 (944) | %18 / %17 / %18 | %18 / %21 / %26 |