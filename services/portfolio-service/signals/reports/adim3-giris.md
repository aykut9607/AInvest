# Adım 3: daha iyi giriş (limit emir)

Short, for v1 (15m, with the volume-profile veto) and H (1h): stop as today (the signal's high + the frame's SFP room). Limit price = close + f x (stop - close), f in {0.25, 0.5}; it must fill within N candles (N in {1, 3, 5}): a candle whose high reaches it. If not, no trade. On the fill candle the stop counts too (a candle that reaches the stop has passed the limit: filled, then stopped = -1 R). 1 R = limit -> stop (smaller than today: the same move is worth more R); the far plan; one trade at a time (the slot is busy from the signal until the trade ends or the order expires). A variant must raise BOTH the total R and the win rate in BOTH years of keşif (chosen there); shown: the last year and the last three years.

## v1 (15m, vetolu)

| giriş | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl | ölçüt (keşif) |
|---|---|---|---|---|---|
| bugün: kapanışta | 50 işlem · %46 kazanan · -0.6R | 43 işlem · %56 kazanan · +20.2R | **50 işlem · %48 kazanan · +22.2R** | 143 işlem · %50 kazanan · +41.7R | – |
| limit: kapanış + %25 stop mesafesi, 1 mum | 23 işlem · %39 kazanan · -6.8R | 11 işlem · %36 kazanan · -0.0R | **13 işlem · %77 kazanan · +14.7R** | 47 işlem · %49 kazanan · +7.9R | – |
| limit: kapanış + %25 stop mesafesi, 3 mum | 36 işlem · %44 kazanan · -6.0R | 19 işlem · %37 kazanan · -4.8R | **25 işlem · %52 kazanan · +10.3R** | 80 işlem · %45 kazanan · -0.6R | – |
| limit: kapanış + %25 stop mesafesi, 5 mum | 39 işlem · %46 kazanan · -3.1R | 25 işlem · %36 kazanan · -5.3R | **33 işlem · %45 kazanan · +7.5R** | 97 işlem · %43 kazanan · -0.9R | – |
| limit: kapanış + %50 stop mesafesi, 1 mum | 5 işlem · %40 kazanan · +0.1R | 1 işlem · %100 kazanan · +0.3R | **1 işlem · %100 kazanan · +1.8R** | 7 işlem · %57 kazanan · +2.2R | – |
| limit: kapanış + %50 stop mesafesi, 3 mum | 14 işlem · %29 kazanan · -6.4R | 7 işlem · %29 kazanan · -4.0R | **6 işlem · %17 kazanan · -4.3R** | 27 işlem · %26 kazanan · -14.7R | – |
| limit: kapanış + %50 stop mesafesi, 5 mum | 17 işlem · %35 kazanan · -5.6R | 9 işlem · %22 kazanan · -6.4R | **8 işlem · %25 kazanan · -5.3R** | 34 işlem · %29 kazanan · -17.2R | – |

Ölçütü geçen giriş yok.

## H (1h)

| giriş | keşif 1. yıl | keşif 2. yıl | **son 1 yıl** | son 3 yıl | ölçüt (keşif) |
|---|---|---|---|---|---|
| bugün: kapanışta | 40 işlem · %52 kazanan · +14.2R | 37 işlem · %57 kazanan · +10.3R | **31 işlem · %52 kazanan · +11.5R** | 108 işlem · %54 kazanan · +35.9R | – |
| limit: kapanış + %25 stop mesafesi, 1 mum | 24 işlem · %25 kazanan · -12.3R | 25 işlem · %52 kazanan · -0.2R | **14 işlem · %50 kazanan · +8.7R** | 63 işlem · %41 kazanan · -3.8R | – |
| limit: kapanış + %25 stop mesafesi, 3 mum | 31 işlem · %26 kazanan · -12.6R | 29 işlem · %52 kazanan · +9.3R | **25 işlem · %48 kazanan · +8.2R** | 85 işlem · %41 kazanan · +4.9R | – |
| limit: kapanış + %25 stop mesafesi, 5 mum | 37 işlem · %35 kazanan · -5.3R | 33 işlem · %55 kazanan · +12.4R | **29 işlem · %52 kazanan · +9.8R** | 99 işlem · %46 kazanan · +16.9R | – |
| limit: kapanış + %50 stop mesafesi, 1 mum | 7 işlem · %29 kazanan · -4.7R | 5 işlem · %20 kazanan · -2.5R | **3 işlem · %33 kazanan · -1.8R** | 15 işlem · %27 kazanan · -9.0R | – |
| limit: kapanış + %50 stop mesafesi, 3 mum | 17 işlem · %18 kazanan · -11.7R | 16 işlem · %38 kazanan · -3.4R | **15 işlem · %40 kazanan · -3.2R** | 48 işlem · %31 kazanan · -18.2R | – |
| limit: kapanış + %50 stop mesafesi, 5 mum | 24 işlem · %21 kazanan · -16.4R | 21 işlem · %48 kazanan · -0.9R | **19 işlem · %37 kazanan · -3.6R** | 64 işlem · %34 kazanan · -21.0R | – |

Ölçütü geçen giriş yok.
