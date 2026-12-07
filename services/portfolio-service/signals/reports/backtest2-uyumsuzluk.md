# Backtest 2: fib bölgesinde ve SFP'de her uyumsuzluk, sonrası

Veri BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026. Yalnız sinyal anında bilinen veri: fib bacağı ancak son ucu onaylandıktan sonra, SFP ancak içeri dönen mum kapanınca. Giriş = sinyal mumunun kapanışı. Ölçüm sinyalin diliminde, sonraki 100 mumda; çapa = sinyalin tepesi (dibi). Stop = çapanın % kadar ötesi (tabloda dilime göre bir pay; JSON'da 0 – %5 hepsi). 'stoptan önce en çok %' = stop olmadan önce girişten gidilen en uzak nokta. Referans satırları: aynı bölgede, uyumsuzluğu olmayan mumlar / SFP'ler.

## Bölge · 5m N.U (stop payı %0.5)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%0.5) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 3477 | 0.09 | 0.13 / 0.79 | 0.66 | %54 | 0.48 | %10 | %4 | %1 | %24 | %5 / %2 |
| N.U|CVD | 5449 | 0.03 | 0.20 / 0.87 | 0.66 | %58 | 0.46 | %8 | %3 | %0 | %24 | %3 / %2 |
| N.U|RSI+CVD | 4926 | 0.10 | 0.12 / 0.80 | 0.66 | %54 | 0.47 | %10 | %4 | %1 | %24 | %4 / %3 |
| N.U|uyumsuzluk yok (referans) | 14572 | 0.02 | 0.19 / 0.90 | 0.67 | %59 | 0.44 | %8 | %3 | %1 | %23 | %4 / %2 |
| N.U|1. kural (RSI veya CVD) | 12791 | 0.07 | 0.15 / 0.82 | 0.66 | %55 | 0.47 | %9 | %4 | %1 | %24 | %4 / %3 |
| N.U|yalnız 2. kural | 1061 | 0.03 | 0.18 / 0.85 | 0.63 | %59 | 0.44 | %7 | %3 | %0 | %25 | %4 / %1 |

## Bölge · 5m P.U (stop payı %0.5)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%0.5) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 3005 | 0.10 | 0.12 / 0.78 | 0.67 | %53 | 0.46 | %8 | %4 | %1 | %20 | %4 / %3 |
| P.U|CVD | 4679 | 0.02 | 0.21 / 0.88 | 0.67 | %57 | 0.43 | %7 | %3 | %1 | %22 | %4 / %2 |
| P.U|RSI+CVD | 4009 | 0.10 | 0.12 / 0.75 | 0.63 | %55 | 0.45 | %8 | %4 | %1 | %21 | %5 / %2 |
| P.U|uyumsuzluk yok (referans) | 11928 | 0.03 | 0.20 / 0.92 | 0.66 | %59 | 0.41 | %7 | %3 | %1 | %20 | %4 / %2 |
| P.U|1. kural (RSI veya CVD) | 10795 | 0.07 | 0.15 / 0.81 | 0.65 | %56 | 0.44 | %7 | %4 | %1 | %21 | %4 / %2 |
| P.U|yalnız 2. kural | 898 | 0.03 | 0.20 / 0.91 | 0.71 | %53 | 0.47 | %9 | %4 | %1 | %24 | %4 / %3 |

## Bölge · 15m N.U (stop payı %0.5)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%0.5) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 1145 | 0.16 | 0.23 / 1.25 | 1.24 | %71 | 0.62 | %19 | %12 | %5 | %25 | %12 / %12 |
| N.U|CVD | 1858 | 0.06 | 0.37 / 1.45 | 1.29 | %74 | 0.50 | %17 | %10 | %3 | %29 | %9 / %12 |
| N.U|RSI+CVD | 1797 | 0.20 | 0.24 / 1.29 | 1.26 | %73 | 0.60 | %20 | %12 | %4 | %28 | %11 / %15 |
| N.U|uyumsuzluk yok (referans) | 4791 | 0.05 | 0.36 / 1.52 | 1.23 | %76 | 0.50 | %17 | %10 | %4 | %27 | %10 / %11 |
| N.U|1. kural (RSI veya CVD) | 4485 | 0.14 | 0.28 / 1.34 | 1.27 | %72 | 0.57 | %19 | %12 | %4 | %28 | %11 / %14 |
| N.U|yalnız 2. kural | 315 | 0.06 | 0.35 / 1.48 | 1.32 | %82 | 0.46 | %11 | %9 | %5 | %24 | %9 / %8 |

## Bölge · 15m P.U (stop payı %0.5)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%0.5) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 1071 | 0.19 | 0.23 / 1.50 | 1.13 | %71 | 0.61 | %18 | %9 | %4 | %23 | %11 / %6 |
| P.U|CVD | 1553 | 0.06 | 0.35 / 1.61 | 1.12 | %74 | 0.54 | %16 | %10 | %3 | %25 | %12 / %7 |
| P.U|RSI+CVD | 1392 | 0.20 | 0.22 / 1.40 | 1.15 | %70 | 0.59 | %19 | %11 | %5 | %25 | %13 / %7 |
| P.U|uyumsuzluk yok (referans) | 3859 | 0.06 | 0.39 / 1.67 | 1.23 | %74 | 0.53 | %17 | %10 | %4 | %26 | %11 / %8 |
| P.U|1. kural (RSI veya CVD) | 3792 | 0.14 | 0.27 / 1.50 | 1.12 | %71 | 0.59 | %17 | %10 | %4 | %25 | %12 / %7 |
| P.U|yalnız 2. kural | 224 | 0.06 | 0.43 / 1.57 | 1.29 | %75 | 0.54 | %16 | %8 | %2 | %23 | %10 / %4 |

## Bölge · 30m N.U (stop payı %1.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%1.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 538 | 0.24 | 0.34 / 2.34 | 1.70 | %71 | 1.06 | %31 | %20 | %8 | %26 | %19 / %24 |
| N.U|CVD | 1029 | 0.09 | 0.49 / 2.06 | 1.89 | %70 | 1.06 | %32 | %21 | %9 | %31 | %18 / %28 |
| N.U|RSI+CVD | 898 | 0.28 | 0.31 / 2.02 | 2.01 | %66 | 1.19 | %37 | %25 | %11 | %30 | %22 / %34 |
| N.U|uyumsuzluk yok (referans) | 2344 | 0.09 | 0.53 / 2.39 | 1.95 | %71 | 1.01 | %32 | %21 | %10 | %27 | %19 / %27 |
| N.U|1. kural (RSI veya CVD) | 2281 | 0.19 | 0.40 / 2.06 | 1.90 | %67 | 1.14 | %34 | %23 | %10 | %29 | %20 / %30 |
| N.U|yalnız 2. kural | 184 | 0.10 | 0.56 / 2.42 | 1.56 | %82 | 0.72 | %24 | %17 | %5 | %31 | %18 / %14 |

## Bölge · 30m P.U (stop payı %1.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%1.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 544 | 0.27 | 0.34 / 2.02 | 1.91 | %60 | 1.28 | %38 | %24 | %10 | %23 | %25 / %22 |
| P.U|CVD | 778 | 0.08 | 0.52 / 2.17 | 1.92 | %66 | 1.10 | %33 | %20 | %8 | %24 | %21 / %19 |
| P.U|RSI+CVD | 713 | 0.30 | 0.34 / 2.18 | 1.97 | %59 | 1.29 | %37 | %23 | %9 | %22 | %25 / %18 |
| P.U|uyumsuzluk yok (referans) | 1949 | 0.10 | 0.58 / 2.52 | 2.10 | %65 | 1.15 | %35 | %22 | %9 | %23 | %23 / %21 |
| P.U|1. kural (RSI veya CVD) | 1897 | 0.20 | 0.42 / 2.13 | 1.91 | %62 | 1.19 | %35 | %22 | %9 | %23 | %24 / %19 |
| P.U|yalnız 2. kural | 138 | 0.10 | 0.39 / 2.30 | 2.25 | %64 | 1.59 | %42 | %24 | %9 | %30 | %23 / %25 |

## Bölge · 1h N.U (stop payı %1.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%1.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 262 | 0.34 | 0.69 / 3.21 | 2.98 | %74 | 1.13 | %37 | %30 | %16 | %28 | %33 / %26 |
| N.U|CVD | 585 | 0.14 | 0.81 / 3.77 | 2.89 | %76 | 1.15 | %37 | %29 | %17 | %33 | %26 / %35 |
| N.U|RSI+CVD | 460 | 0.43 | 0.54 / 3.56 | 2.66 | %73 | 1.29 | %38 | %30 | %16 | %33 | %27 / %38 |
| N.U|uyumsuzluk yok (referans) | 1141 | 0.14 | 0.80 / 3.77 | 2.75 | %79 | 1.09 | %35 | %26 | %14 | %31 | %24 / %32 |
| N.U|1. kural (RSI veya CVD) | 1221 | 0.27 | 0.67 / 3.48 | 2.82 | %74 | 1.20 | %38 | %30 | %17 | %32 | %28 / %33 |
| N.U|yalnız 2. kural | 86 | 0.15 | 1.00 / 3.82 | 2.78 | %80 | 1.11 | %33 | %24 | %13 | %30 | %18 / %42 |

## Bölge · 1h P.U (stop payı %1.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%1.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 284 | 0.38 | 0.54 / 2.80 | 3.09 | %64 | 1.73 | %45 | %36 | %25 | %28 | %35 / %37 |
| P.U|CVD | 373 | 0.13 | 0.67 / 3.23 | 2.72 | %72 | 1.28 | %39 | %28 | %17 | %22 | %28 / %30 |
| P.U|RSI+CVD | 351 | 0.41 | 0.36 / 2.72 | 3.11 | %67 | 1.88 | %47 | %36 | %20 | %19 | %37 / %36 |
| P.U|uyumsuzluk yok (referans) | 988 | 0.15 | 0.75 / 3.23 | 3.11 | %72 | 1.36 | %43 | %32 | %21 | %24 | %32 / %33 |
| P.U|1. kural (RSI veya CVD) | 948 | 0.30 | 0.55 / 2.94 | 2.97 | %68 | 1.62 | %44 | %33 | %20 | %22 | %33 / %33 |
| P.U|yalnız 2. kural | 60 | 0.17 | 0.48 / 2.47 | 2.00 | %70 | 0.96 | %35 | %32 | %23 | %21 | %26 / %40 |

## Bölge · 4h N.U (stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 65 | 0.92 | 1.14 / 8.16 | 5.68 | %88 | 1.84 | %48 | %42 | %29 | %32 | %36 / %56 |
| N.U|CVD | 227 | 0.37 | 2.08 / 8.72 | 5.78 | %86 | 1.98 | %50 | %37 | %26 | %39 | %35 / %44 |
| N.U|RSI+CVD | 169 | 0.98 | 1.49 / 7.50 | 5.96 | %78 | 2.48 | %55 | %44 | %30 | %37 | %41 / %54 |
| N.U|uyumsuzluk yok (referans) | 286 | 0.29 | 2.14 / 7.73 | 6.12 | %87 | 1.73 | %48 | %38 | %24 | %32 | %37 / %39 |
| N.U|1. kural (RSI veya CVD) | 429 | 0.63 | 1.89 / 8.21 | 5.90 | %83 | 2.09 | %52 | %40 | %28 | %37 | %37 / %50 |
| N.U|yalnız 2. kural | 32 | 0.44 | 1.65 / 8.68 | 5.29 | %84 | 1.18 | %41 | %38 | %19 | %44 | %39 / %25 |

## Bölge · 4h P.U (stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 101 | 0.99 | 1.39 / 4.62 | 7.33 | %84 | 3.87 | %63 | %57 | %42 | %19 | %59 / %52 |
| P.U|CVD | 111 | 0.31 | 1.60 / 5.66 | 5.67 | %89 | 1.83 | %48 | %43 | %30 | %24 | %45 / %41 |
| P.U|RSI+CVD | 108 | 1.05 | 0.91 / 6.15 | 7.04 | %82 | 2.94 | %56 | %49 | %40 | %29 | %51 / %46 |
| P.U|uyumsuzluk yok (referans) | 330 | 0.42 | 1.93 / 7.51 | 7.29 | %83 | 2.91 | %58 | %48 | %36 | %19 | %49 / %46 |
| P.U|1. kural (RSI veya CVD) | 302 | 0.72 | 1.27 / 5.79 | 6.83 | %85 | 2.94 | %56 | %50 | %37 | %25 | %52 / %45 |
| P.U|yalnız 2. kural | 18 | 0.54 | 1.89 / 6.94 | 7.33 | %83 | 2.95 | %56 | %50 | %33 | %13 | %50 / %50 |

## Bölge · 6h N.U (stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 46 | 1.05 | 0.99 / 9.12 | 5.46 | %89 | 2.24 | %56 | %37 | %30 | %37 | %39 / %30 |
| N.U|CVD | 174 | 0.45 | 2.35 / 9.08 | 8.01 | %84 | 3.29 | %62 | %52 | %35 | %39 | %52 / %53 |
| N.U|RSI+CVD | 115 | 1.20 | 1.55 / 8.58 | 8.39 | %78 | 3.41 | %69 | %56 | %41 | %32 | %56 / %53 |
| N.U|uyumsuzluk yok (referans) | 222 | 0.42 | 2.17 / 9.56 | 6.40 | %91 | 2.12 | %51 | %41 | %28 | %36 | %39 / %48 |
| N.U|1. kural (RSI veya CVD) | 319 | 0.70 | 1.99 / 8.93 | 7.89 | %82 | 3.18 | %64 | %51 | %37 | %37 | %52 / %49 |
| N.U|yalnız 2. kural | 16 | 0.47 | 3.45 / 7.18 | 8.36 | %94 | 2.98 | %56 | %50 | %25 | %27 | %50 / %50 |

## Bölge · 6h P.U (stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 56 | 1.32 | 1.31 / 8.58 | 10.15 | %82 | 4.09 | %66 | %61 | %43 | %20 | %67 / %38 |
| P.U|CVD | 62 | 0.35 | 1.34 / 8.32 | 5.66 | %86 | 2.92 | %58 | %48 | %27 | %23 | %50 / %47 |
| P.U|RSI+CVD | 56 | 1.38 | 0.83 / 8.33 | 7.23 | %84 | 3.38 | %70 | %54 | %32 | %21 | %64 / %35 |
| P.U|uyumsuzluk yok (referans) | 221 | 0.52 | 2.11 / 9.10 | 8.03 | %87 | 2.49 | %53 | %46 | %32 | %19 | %47 / %43 |
| P.U|1. kural (RSI veya CVD) | 156 | 0.97 | 1.27 / 8.51 | 7.66 | %85 | 3.19 | %64 | %53 | %33 | %22 | %59 / %41 |
| P.U|yalnız 2. kural | 18 | 0.83 | 0.98 / 6.32 | 9.90 | %78 | 4.53 | %72 | %67 | %39 | %14 | %89 / %44 |

## Bölge · 8h N.U (stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 34 | 1.18 | 3.32 / 11.29 | 8.27 | %94 | 2.21 | %59 | %35 | %26 | %22 | %32 / %42 |
| N.U|CVD | 142 | 0.50 | 3.01 / 10.16 | 9.91 | %87 | 3.35 | %58 | %52 | %35 | %32 | %57 / %31 |
| N.U|RSI+CVD | 92 | 1.41 | 3.55 / 9.10 | 9.65 | %87 | 2.90 | %64 | %49 | %34 | %26 | %50 / %43 |
| N.U|uyumsuzluk yok (referans) | 173 | 0.47 | 3.21 / 10.12 | 8.02 | %94 | 1.99 | %50 | %39 | %22 | %32 | %39 / %39 |
| N.U|1. kural (RSI veya CVD) | 247 | 0.79 | 2.78 / 9.92 | 9.35 | %87 | 2.91 | %61 | %50 | %34 | %27 | %53 / %36 |
| N.U|yalnız 2. kural | 21 | 0.46 | 5.85 / 10.81 | 12.29 | %90 | 2.06 | %52 | %38 | %24 | %47 | %37 / %50 |

## Bölge · 8h P.U (stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 52 | 1.38 | 1.13 / 9.16 | 8.36 | %83 | 3.44 | %65 | %56 | %35 | %2 | %56 / %56 |
| P.U|CVD | 54 | 0.41 | 2.68 / 9.00 | 7.58 | %94 | 1.62 | %46 | %35 | %20 | %12 | %44 / %28 |
| P.U|RSI+CVD | 47 | 1.27 | 1.54 / 8.25 | 10.55 | %81 | 3.65 | %68 | %62 | %38 | %26 | %74 / %45 |
| P.U|uyumsuzluk yok (referans) | 168 | 0.59 | 2.11 / 8.42 | 11.04 | %83 | 3.05 | %60 | %50 | %34 | %13 | %56 / %40 |
| P.U|1. kural (RSI veya CVD) | 145 | 1.03 | 1.70 / 8.81 | 8.90 | %86 | 3.01 | %59 | %50 | %30 | %13 | %57 / %42 |
| P.U|yalnız 2. kural | 8 | 0.52 | 1.03 / 3.59 | 7.20 | %88 | 3.09 | %62 | %50 | %38 | %14 | %80 / %0 |

## Bölge · 12h N.U (stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 31 | 1.11 | 1.14 / 8.64 | 3.94 | %94 | 3.10 | %68 | %55 | %29 | %38 | %59 / %50 |
| N.U|CVD | 97 | 0.56 | 3.17 / 12.20 | 11.07 | %92 | 3.68 | %63 | %57 | %35 | %36 | %57 / %55 |
| N.U|RSI+CVD | 62 | 1.73 | 2.06 / 11.64 | 10.65 | %84 | 4.59 | %68 | %61 | %48 | %27 | %62 / %58 |
| N.U|uyumsuzluk yok (referans) | 110 | 0.61 | 3.33 / 13.33 | 9.42 | %96 | 2.34 | %59 | %43 | %26 | %16 | %46 / %33 |
| N.U|1. kural (RSI veya CVD) | 175 | 0.99 | 2.58 / 11.46 | 10.33 | %90 | 3.85 | %66 | %59 | %41 | %32 | %61 / %52 |
| N.U|yalnız 2. kural | 15 | 0.74 | 1.92 / 12.36 | 8.04 | %87 | 2.31 | %60 | %47 | %13 | %54 | %33 / %67 |

## Bölge · 12h P.U (stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 30 | 1.65 | 0.82 / 8.57 | 7.78 | %90 | 2.05 | %50 | %47 | %40 | %0 | %56 / %0 |
| P.U|CVD | 19 | 0.97 | 1.15 / 9.44 | 8.50 | %100 | 3.59 | %53 | %53 | %47 | %0 | %71 / %0 |
| P.U|RSI+CVD | 28 | 1.83 | 2.60 / 9.20 | 11.43 | %89 | 7.35 | %75 | %68 | %64 | %12 | %71 / %50 |
| P.U|uyumsuzluk yok (referans) | 99 | 0.93 | 3.40 / 9.39 | 11.59 | %94 | 3.55 | %62 | %52 | %39 | %5 | %57 / %42 |
| P.U|1. kural (RSI veya CVD) | 69 | 1.46 | 1.28 / 8.86 | 9.85 | %94 | 5.41 | %61 | %56 | %51 | %5 | %67 / %14 |
| P.U|yalnız 2. kural | 8 | 1.05 | 2.18 / 9.82 | 10.71 | %75 | 3.51 | %50 | %50 | %50 | %0 | – |

## Bölge · 1d N.U (stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 14 | 2.14 | 4.11 / 13.53 | 14.82 | %100 | 1.66 | %43 | %36 | %29 | %36 | %62 / %0 |
| N.U|CVD | 38 | 0.77 | 3.64 / 12.71 | 14.41 | %92 | 3.36 | %68 | %53 | %32 | %31 | %54 / %50 |
| N.U|RSI+CVD | 36 | 3.30 | 3.31 / 11.92 | 13.51 | %94 | 4.16 | %67 | %58 | %42 | %18 | %61 / %40 |
| N.U|uyumsuzluk yok (referans) | 51 | 0.70 | 3.21 / 13.80 | 14.32 | %94 | 3.43 | %67 | %57 | %33 | %23 | %54 / %70 |
| N.U|1. kural (RSI veya CVD) | 81 | 1.46 | 3.49 / 12.18 | 13.90 | %94 | 3.66 | %64 | %56 | %38 | %26 | %60 / %39 |
| N.U|yalnız 2. kural | 7 | 0.77 | 5.16 / 22.07 | 14.18 | %100 | 2.03 | %57 | %14 | %0 | %29 | %0 / %20 |

## Bölge · 1d P.U (stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 14 | 2.09 | 2.82 / 10.53 | 15.80 | %93 | 7.58 | %71 | %71 | %64 | %23 | %77 / %0 |
| P.U|CVD | 10 | 0.94 | 3.86 / 17.58 | 14.29 | %100 | 0.22 | %40 | %40 | %40 | %20 | %44 / %0 |
| P.U|RSI+CVD | 13 | 2.36 | 5.01 / 11.53 | 11.76 | %100 | 7.36 | %92 | %77 | %62 | %31 | %82 / %50 |
| P.U|uyumsuzluk yok (referans) | 36 | 1.22 | 6.71 / 22.39 | 15.92 | %89 | 3.42 | %58 | %53 | %39 | %22 | %52 / %55 |
| P.U|1. kural (RSI veya CVD) | 32 | 1.78 | 3.51 / 17.14 | 13.35 | %97 | 8.08 | %72 | %66 | %59 | %26 | %69 / %33 |
| P.U|yalnız 2. kural | 5 | 0.76 | 4.68 / 10.31 | 16.21 | %100 | 4.34 | %60 | %60 | %40 | %20 | %75 / %0 |

## Bölge · 3d N.U (stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|RSI | 1 | 4.11 | 5.89 / 5.89 | 11.05 | %100 | 0.00 | %0 | %0 | %0 | %0 | – |
| N.U|CVD | 11 | 2.18 | 2.48 / 46.00 | 26.19 | %91 | 9.79 | %64 | %64 | %64 | %20 | %60 / %100 |
| N.U|RSI+CVD | 6 | 3.43 | 2.10 / 8.00 | 26.58 | %100 | 26.58 | %83 | %83 | %67 | %0 | – |
| N.U|uyumsuzluk yok (referans) | 8 | 1.20 | 3.60 / 8.19 | 21.29 | %100 | 16.50 | %75 | %75 | %62 | %0 | – |
| N.U|1. kural (RSI veya CVD) | 16 | 2.62 | 2.40 / 28.01 | 25.10 | %94 | 11.70 | %69 | %69 | %62 | %13 | %67 / %100 |
| N.U|yalnız 2. kural | 2 | 2.31 | 3.64 / 5.85 | 27.08 | %100 | 13.99 | %50 | %50 | %50 | %0 | – |

## Bölge · 3d P.U (stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 5 | 3.45 | 18.39 / 20.97 | 30.63 | %100 | 2.13 | %60 | %20 | %20 | %0 | – |
| P.U|uyumsuzluk yok (referans) | 16 | 2.74 | 5.98 / 21.21 | 45.21 | %81 | 4.81 | %62 | %62 | %50 | %0 | – |
| P.U|1. kural (RSI veya CVD) | 5 | 3.45 | 18.39 / 20.97 | 30.63 | %100 | 2.13 | %60 | %20 | %20 | %0 | – |

## Bölge · 1w N.U (stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|CVD | 2 | 2.21 | 3.31 / 5.26 | 15.60 | %100 | 14.19 | %50 | %50 | %50 | %0 | – |
| N.U|RSI+CVD | 1 | 14.23 | 9.86 / 9.86 | 12.46 | %100 | 2.87 | %100 | %0 | %0 | %0 | – |
| N.U|uyumsuzluk yok (referans) | 5 | 1.26 | 6.40 / 93.95 | 18.30 | %100 | 10.32 | %80 | %80 | %80 | %20 | – |
| N.U|1. kural (RSI veya CVD) | 3 | 2.62 | 5.75 / 9.04 | 12.46 | %100 | 2.87 | %67 | %33 | %33 | %0 | – |

## Bölge · 1w P.U (stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|RSI | 1 | 11.86 | 13.32 / 13.32 | 97.17 | %100 | 12.63 | %100 | %100 | %100 | %0 | – |
| P.U|uyumsuzluk yok (referans) | 1 | 8.37 | 0.00 / 0.00 | 200.37 | %0 | 200.37 | %100 | %100 | %100 | %0 | – |
| P.U|1. kural (RSI veya CVD) | 1 | 11.86 | 13.32 / 13.32 | 97.17 | %100 | 12.63 | %100 | %100 | %100 | %0 | – |

## SFP · 1h N.U (SFP 116, iptal 74; stop payı %1.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%1.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|1h'de uyumsuzluk | 59 | 0.84 | 0.15 / 2.94 | 2.54 | %76 | 1.49 | %41 | %24 | %14 | %27 | %16 / %50 |
| N.U|yalnız alt dilimde | 34 | 0.78 | 0.73 / 4.21 | 4.91 | %68 | 1.49 | %44 | %35 | %29 | %13 | %35 / %38 |
| N.U|hiç uyumsuzluk yok (referans) | 23 | 0.63 | 0.24 / 2.42 | 2.12 | %91 | 1.03 | %35 | %22 | %22 | %24 | %24 / %17 |
| N.U|fitil SFP (hepsi) | 91 | 0.70 | 0.55 / 3.04 | 2.54 | %78 | 1.09 | %35 | %25 | %20 | %22 | %20 / %41 |
| N.U|kapanışlı SFP (hepsi) | 25 | 1.39 | 0.00 / 2.69 | 3.06 | %72 | 2.48 | %60 | %32 | %20 | %22 | %32 / %33 |

## SFP · 1h P.U (SFP 128, iptal 53; stop payı %1.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%1.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|1h'de uyumsuzluk | 45 | 1.18 | 0.00 / 3.81 | 3.31 | %76 | 1.80 | %49 | %36 | %16 | %6 | %37 / %30 |
| P.U|yalnız alt dilimde | 45 | 0.99 | 0.29 / 4.46 | 4.15 | %56 | 2.12 | %53 | %44 | %29 | %8 | %48 / %36 |
| P.U|hiç uyumsuzluk yok (referans) | 37 | 0.96 | 0.67 / 3.79 | 2.93 | %81 | 1.37 | %46 | %27 | %11 | %27 | %32 / %17 |
| P.U|fitil SFP (hepsi) | 99 | 1.06 | 0.29 / 4.13 | 3.31 | %69 | 1.79 | %48 | %36 | %18 | %9 | %39 / %29 |
| P.U|kapanışlı SFP (hepsi) | 28 | 1.07 | 0.30 / 3.26 | 3.30 | %75 | 2.48 | %54 | %36 | %21 | %29 | %40 / %25 |

## SFP · 4h N.U (SFP 40, iptal 26; stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|4h'de uyumsuzluk | 25 | 1.10 | 0.66 / 5.37 | 7.41 | %64 | 4.09 | %72 | %64 | %44 | %25 | %56 / %86 |
| N.U|yalnız alt dilimde | 11 | 1.06 | 2.21 / 7.78 | 7.04 | %82 | 1.36 | %46 | %27 | %27 | %22 | %30 / %0 |
| N.U|hiç uyumsuzluk yok (referans) | 4 | 0.68 | 0.39 / 0.94 | 12.34 | %50 | 12.34 | %75 | %75 | %50 | %0 | %100 / %50 |
| N.U|fitil SFP (hepsi) | 31 | 0.99 | 1.34 / 5.72 | 8.28 | %68 | 3.72 | %68 | %55 | %39 | %24 | %50 / %67 |
| N.U|kapanışlı SFP (hepsi) | 9 | 1.27 | 0.00 / 0.74 | 4.09 | %67 | 4.09 | %56 | %56 | %44 | %17 | %50 / %100 |

## SFP · 4h P.U (SFP 46, iptal 18; stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|4h'de uyumsuzluk | 16 | 2.24 | 1.83 / 8.60 | 6.85 | %69 | 2.50 | %50 | %50 | %31 | %27 | %54 / %33 |
| P.U|yalnız alt dilimde | 19 | 1.88 | 0.00 / 4.60 | 4.41 | %84 | 2.75 | %68 | %42 | %26 | %25 | %46 / %33 |
| P.U|hiç uyumsuzluk yok (referans) | 10 | 2.02 | 1.28 / 5.11 | 11.46 | %80 | 1.23 | %40 | %40 | %30 | %12 | %57 / %0 |
| P.U|fitil SFP (hepsi) | 31 | 1.73 | 2.28 / 6.74 | 5.06 | %87 | 1.92 | %48 | %36 | %23 | %18 | %43 / %20 |
| P.U|kapanışlı SFP (hepsi) | 14 | 2.52 | 0.00 / 5.65 | 8.46 | %57 | 3.78 | %71 | %64 | %43 | %38 | %67 / %50 |

## SFP · 6h N.U (SFP 23, iptal 19; stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|6h'de uyumsuzluk | 14 | 1.37 | 0.33 / 6.42 | 10.77 | %64 | 5.70 | %64 | %57 | %50 | %44 | %58 / %50 |
| N.U|yalnız alt dilimde | 9 | 1.32 | 0.87 / 7.91 | 7.85 | %67 | 4.49 | %78 | %56 | %44 | %0 | %50 / %67 |
| N.U|fitil SFP (hepsi) | 15 | 1.32 | 0.89 / 8.17 | 10.13 | %80 | 3.25 | %73 | %53 | %40 | %8 | %46 / %75 |
| N.U|kapanışlı SFP (hepsi) | 8 | 1.42 | 0.33 / 1.24 | 11.64 | %38 | 10.41 | %62 | %62 | %62 | %100 | %71 / %0 |

## SFP · 6h P.U (SFP 35, iptal 8; stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|6h'de uyumsuzluk | 14 | 1.95 | 1.34 / 5.07 | 8.38 | %79 | 1.15 | %43 | %36 | %29 | %18 | %36 / %33 |
| P.U|yalnız alt dilimde | 15 | 2.52 | 0.12 / 5.10 | 9.98 | %93 | 4.12 | %80 | %60 | %40 | %36 | %62 / %50 |
| P.U|hiç uyumsuzluk yok (referans) | 5 | 2.91 | 0.41 / 4.38 | 11.68 | %80 | 4.42 | %80 | %80 | %20 | %0 | %100 / %0 |
| P.U|fitil SFP (hepsi) | 25 | 1.92 | 0.12 / 5.06 | 10.96 | %84 | 3.65 | %72 | %56 | %36 | %29 | %57 / %50 |
| P.U|kapanışlı SFP (hepsi) | 9 | 2.91 | 2.53 / 5.45 | 5.80 | %89 | 0.67 | %44 | %44 | %22 | %12 | %57 / %0 |

## SFP · 8h N.U (SFP 19, iptal 15; stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|8h'de uyumsuzluk | 12 | 1.37 | 2.67 / 8.15 | 11.80 | %67 | 6.56 | %67 | %67 | %50 | %12 | %67 / %67 |
| N.U|yalnız alt dilimde | 7 | 2.35 | 0.00 / 10.12 | 15.21 | %71 | 2.74 | %86 | %43 | %43 | %0 | %50 / %0 |
| N.U|fitil SFP (hepsi) | 16 | 1.37 | 1.37 / 7.04 | 11.30 | %75 | 4.47 | %69 | %56 | %44 | %8 | %58 / %50 |
| N.U|kapanışlı SFP (hepsi) | 3 | 2.35 | 0.87 / 14.46 | 15.21 | %33 | 11.98 | %100 | %67 | %67 | %0 | – |

## SFP · 8h P.U (SFP 27, iptal 5; stop payı %2.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%2.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|8h'de uyumsuzluk | 9 | 2.66 | 2.28 / 6.30 | 17.66 | %78 | 3.65 | %67 | %67 | %44 | %14 | %71 / %50 |
| P.U|yalnız alt dilimde | 12 | 2.45 | 1.62 / 5.21 | 13.23 | %92 | 4.14 | %58 | %50 | %50 | %0 | %55 / %0 |
| P.U|hiç uyumsuzluk yok (referans) | 5 | 2.55 | 2.85 / 5.55 | 11.68 | %80 | 4.29 | %80 | %80 | %40 | %25 | %100 / %0 |
| P.U|fitil SFP (hepsi) | 20 | 2.45 | 2.27 / 5.63 | 13.71 | %85 | 3.21 | %60 | %55 | %40 | %12 | %62 / %25 |
| P.U|kapanışlı SFP (hepsi) | 6 | 3.11 | 1.21 / 5.75 | 8.16 | %83 | 5.20 | %83 | %83 | %67 | %0 | – |

## SFP · 12h N.U (SFP 16, iptal 14; stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|12h'de uyumsuzluk | 9 | 1.92 | 0.27 / 8.01 | 23.26 | %44 | 11.74 | %78 | %78 | %67 | %50 | %83 / %67 |
| N.U|yalnız alt dilimde | 5 | 1.88 | 3.64 / 7.05 | 9.27 | %100 | 3.96 | %80 | %80 | %40 | %20 | %75 / %100 |
| N.U|hiç uyumsuzluk yok (referans) | 2 | 0.84 | 2.46 / 2.84 | 8.42 | %100 | 8.42 | %100 | %50 | %50 | %0 | – |
| N.U|fitil SFP (hepsi) | 12 | 1.15 | 2.02 / 8.09 | 14.26 | %75 | 10.50 | %83 | %75 | %58 | %22 | %75 / %75 |
| N.U|kapanışlı SFP (hepsi) | 4 | 2.45 | 1.82 / 6.54 | 16.35 | %50 | 7.25 | %75 | %75 | %50 | %50 | – |

## SFP · 12h P.U (SFP 21, iptal 6; stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|12h'de uyumsuzluk | 5 | 2.54 | 3.98 / 14.91 | 13.15 | %60 | 4.04 | %60 | %60 | %40 | %0 | %50 / %100 |
| P.U|yalnız alt dilimde | 11 | 2.53 | 2.41 / 5.38 | 14.74 | %73 | 2.98 | %55 | %46 | %46 | %0 | %44 / %50 |
| P.U|hiç uyumsuzluk yok (referans) | 4 | 2.41 | 2.80 / 4.63 | 17.97 | %50 | 15.21 | %100 | %100 | %75 | %0 | %100 / %100 |
| P.U|fitil SFP (hepsi) | 18 | 2.25 | 2.79 / 6.24 | 15.21 | %67 | 6.88 | %67 | %61 | %50 | %0 | %57 / %75 |
| P.U|kapanışlı SFP (hepsi) | 2 | 6.91 | 3.44 / 6.20 | 17.58 | %50 | 10.21 | %50 | %50 | %50 | %0 | – |

## SFP · 1d N.U (SFP 13, iptal 8; stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|1d'de uyumsuzluk | 6 | 1.96 | 6.06 / 13.55 | 28.54 | %67 | 8.58 | %83 | %83 | %50 | %25 | %100 / %75 |
| N.U|yalnız alt dilimde | 5 | 1.67 | 6.62 / 7.07 | 25.76 | %80 | 8.35 | %60 | %60 | %60 | %50 | – |
| N.U|hiç uyumsuzluk yok (referans) | 2 | 0.84 | 3.13 / 4.07 | 14.42 | %100 | 8.42 | %100 | %50 | %50 | %50 | – |
| N.U|fitil SFP (hepsi) | 10 | 1.34 | 3.78 / 9.79 | 26.28 | %70 | 9.89 | %80 | %70 | %50 | %29 | %71 / %67 |
| N.U|kapanışlı SFP (hepsi) | 3 | 2.85 | 6.62 / 8.49 | 21.55 | %100 | 8.35 | %67 | %67 | %67 | %67 | %50 / %100 |

## SFP · 1d P.U (SFP 16, iptal 4; stop payı %3.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%3.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|1d'de uyumsuzluk | 3 | 5.72 | 3.35 / 4.99 | 55.84 | %67 | 5.16 | %67 | %67 | %67 | %50 | – |
| P.U|yalnız alt dilimde | 10 | 2.70 | 1.58 / 4.64 | 18.83 | %80 | 14.28 | %80 | %70 | %60 | %0 | %71 / %67 |
| P.U|hiç uyumsuzluk yok (referans) | 2 | 9.23 | 2.83 / 5.09 | 41.45 | %50 | 37.77 | %100 | %50 | %50 | %0 | – |
| P.U|fitil SFP (hepsi) | 13 | 3.23 | 2.27 / 5.22 | 23.38 | %69 | 18.78 | %77 | %69 | %69 | %11 | %70 / %67 |
| P.U|kapanışlı SFP (hepsi) | 2 | 6.90 | 2.83 / 5.09 | 6.61 | %100 | 2.92 | %100 | %50 | %0 | %0 | – |

## SFP · 3d N.U (SFP 2, iptal 3; stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|3d'de uyumsuzluk | 1 | 7.53 | 0.00 / 0.00 | 27.20 | %100 | 27.20 | %100 | %100 | %100 | %100 | – |
| N.U|yalnız alt dilimde | 1 | 9.43 | 0.00 / 0.00 | 3.21 | %100 | 3.21 | %100 | %100 | %0 | %0 | – |
| N.U|fitil SFP (hepsi) | 1 | 7.53 | 0.00 / 0.00 | 27.20 | %100 | 27.20 | %100 | %100 | %100 | %100 | – |
| N.U|kapanışlı SFP (hepsi) | 1 | 9.43 | 0.00 / 0.00 | 3.21 | %100 | 3.21 | %100 | %100 | %0 | %0 | – |

## SFP · 3d P.U (SFP 7, iptal 2; stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|3d'de uyumsuzluk | 1 | 8.50 | 2.78 / 2.78 | 50.92 | %0 | 50.92 | %100 | %100 | %100 | %0 | – |
| P.U|yalnız alt dilimde | 2 | 9.66 | 4.05 / 7.30 | 70.10 | %100 | 35.92 | %100 | %100 | %100 | %0 | – |
| P.U|hiç uyumsuzluk yok (referans) | 2 | 7.99 | 9.11 / 16.41 | 89.61 | %50 | 56.29 | %100 | %100 | %100 | %0 | – |
| P.U|fitil SFP (hepsi) | 4 | 8.54 | 5.45 / 15.19 | 80.27 | %50 | 35.68 | %100 | %100 | %100 | %0 | – |
| P.U|kapanışlı SFP (hepsi) | 1 | 10.75 | 0.00 / 0.00 | 51.42 | %100 | 51.42 | %100 | %100 | %100 | %0 | – |

## SFP · 1w N.U (SFP 2, iptal 2; stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N.U|yalnız alt dilimde | 1 | 7.16 | 71.31 / 71.31 | 16.14 | %100 | 0.00 | %0 | %0 | %0 | %0 | – |
| N.U|fitil SFP (hepsi) | 1 | 7.16 | 71.31 / 71.31 | 16.14 | %100 | 0.00 | %0 | %0 | %0 | %0 | – |

## SFP · 1w P.U (SFP 4, iptal 1; stop payı %5.0)

| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%5.0) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P.U|1w'de uyumsuzluk | 1 | 16.70 | 0.00 / 0.00 | 114.97 | %0 | 114.97 | %100 | %100 | %100 | %0 | – |
| P.U|yalnız alt dilimde | 1 | 12.43 | 8.11 / 8.11 | 107.67 | %100 | 15.35 | %100 | %100 | %100 | %100 | – |
| P.U|fitil SFP (hepsi) | 1 | 16.70 | 0.00 / 0.00 | 114.97 | %0 | 114.97 | %100 | %100 | %100 | %0 | – |
| P.U|kapanışlı SFP (hepsi) | 1 | 12.43 | 8.11 / 8.11 | 107.67 | %100 | 15.35 | %100 | %100 | %100 | %100 | – |
