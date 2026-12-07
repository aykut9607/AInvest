# Tetik v2: fib 1h / 4h / 1d bacakları + uçlarda SFP, yeniden giriş

Uyumsuzluk (RSI veya CVD, 1. veya onaylı 2. kural) + sinyal mumunun tepesi (dibi) 1h bacağının 0,5 – 0,886'sında VEYA 4h / 1d bacağının 0,34 – 0,886'sında VEYA bir bacağın ucunda SFP (fib 1'in ötesi, girişte tekrar içeride) + 5 mum sıkı bekleme. Aynı anda tek işlem; işlem sonuçlanınca (sonuç mumu dahil) yeni sinyal alınır. Başarılı = girişten X % (5m %1 … 1h %3), tepenin dışında kapanıştan önce. v1 (fib 1h + bacakta ilk + 5 mum, 3 yıl): N.U %27 (678), P.U %35 (685); son 1 yıl N.U %30 (202), P.U %23 (185).

## N.U: sinyal başarısı

| Dilim | 3 yıl: başarılı (n) | son 1 yıl: başarılı (n) | 1h bölge | 4h bölge | 1d bölge | SFP |
|---|---|---|---|---|---|---|
| 5m | %23 (4454) | %21 (1370) | %35 | %43 | %46 | %8 |
| 15m | %28 (1723) | %28 (513) | %34 | %40 | %44 | %13 |
| 30m | %29 (935) | %29 (280) | %36 | %36 | %40 | %19 |
| 45m | %30 (694) | %29 (213) | %33 | %36 | %42 | %20 |
| 1h | %31 (514) | %34 (158) | %34 | %35 | %38 | %26 |
| **toplam** | **%26** (8320) | **%25** (2534) | | | | |

## P.U: sinyal başarısı

| Dilim | 3 yıl: başarılı (n) | son 1 yıl: başarılı (n) | 1h bölge | 4h bölge | 1d bölge | SFP |
|---|---|---|---|---|---|---|
| 5m | %24 (3530) | %22 (1351) | %34 | %43 | %37 | %9 |
| 15m | %29 (1342) | %26 (512) | %34 | %40 | %34 | %14 |
| 30m | %31 (779) | %25 (294) | %35 | %37 | %32 | %21 |
| 45m | %32 (535) | %28 (193) | %37 | %36 | %29 | %26 |
| 1h | %32 (426) | %25 (154) | %38 | %37 | %25 | %28 |
| **toplam** | **%27** (6612) | **%24** (2504) | | | | |

## Gerçek tepe ve dipleri yakalama

Tepenin tam anını içeren LTF mumunda tetik çalıştı mı (o mum alınan bir sinyal mi), herhangi bir LTF dilimde. Parantez: v1.

| Tepe/dip | sayı | v2 yakaladı | v1 |
|---|---|---|---|
| 1h tepe | 379 | **%54** (203) | %12 |
| 1h dip | 380 | **%48** (181) | %13 |
| 4h tepe | 133 | **%53** (70) | %5 |
| 4h dip | 133 | **%55** (73) | %5 |
| 6h tepe | 87 | **%52** (45) | %2 |
| 6h dip | 88 | **%55** (48) | %2 |
| 8h tepe | 68 | **%51** (35) | %1 |
| 8h dip | 69 | **%54** (37) | %1 |
| 12h tepe | 53 | **%49** (26) | %2 |
| 12h dip | 54 | **%44** (24) | %0 |
| 1d tepe | 38 | **%53** (20) | %0 |
| 1d dip | 38 | **%47** (18) | %3 |
| 3d tepe | 14 | **%43** (6) | %0 |
| 3d dip | 14 | **%36** (5) | %0 |
| 1w tepe | 10 | **%30** (3) | %0 |
| 1w dip | 10 | **%20** (2) | %0 |