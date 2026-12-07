# Yolda dokunulmamış günlük POC varsa işlem yok

Found in deep_trades / step_filters: v1 shorts with a naked daily POC within 1.86 % BELOW the entry won 31 % (29 trades, -4.7R in 3 years; 27 % last year), with one above 61 %. Reading: the short's target is below; an untested daily POC on the way acts as support and the move stalls there before 1.5R. Stated without a fitted threshold: NO TRADE when a naked daily POC (a closed day's volume POC not traded through since) lies between the entry and the first far-plan target (1.5R), on v1, H and HL. Naked = known by the entry. Far plan (profit first) and S2; also with the big-accounts filter (lstop) of step_filters.

| plan | süzgeç | son 3 yıl: işlem · kazanma · R · kasa · düşüş | son 1 yıl |
|---|---|---|---|
| uzak plan | yok | 414 · %60.9 · +121.7R · 3,191 $ · %7.8 | 124 · %59.7 · +43.2R · 1,507 $ · %7.8 |
| uzak plan | yolda nPOC (v1, H, HL) | 322 · %64.6 · +98.4R · 2,575 $ · %9.4 | 94 · %62.8 · +26.9R · 1,294 $ · %9.4 |
| uzak plan | yolda nPOC yalnız v1 | 378 · %63.5 · +127.6R · 3,403 $ · %7.3 | 112 · %61.6 · +39.6R · 1,459 $ · %7.3 |
| uzak plan | yolda nPOC + büyük hesap | 272 · %68.0 · +92.6R · 2,444 $ · %5.9 | 79 · %68.4 · +31.1R · 1,350 $ · %5.5 |
| | (elenen işlemler, uzak plan: 3 yıl 92 · %48 · +23.3R; kaynak: v1 36, H 53, HL 3) | | |
| S2 (%20 1R'de) | yok | 426 · %64.3 · +86.8R · 2,285 $ · %7.9 | 129 · %65.1 · +35.2R · 1,397 $ · %7.6 |
| S2 (%20 1R'de) | yolda nPOC (v1, H, HL) | 332 · %67.2 · +70.5R · 1,967 $ · %7.2 | 99 · %66.7 · +20.8R · 1,220 $ · %7.2 |
| S2 (%20 1R'de) | yolda nPOC yalnız v1 | 390 · %66.7 · +95.9R · 2,515 $ · %7.0 | 117 · %66.7 · +31.8R · 1,353 $ · %6.0 |
| S2 (%20 1R'de) | yolda nPOC + büyük hesap | 279 · %69.5 · +72.4R · 2,011 $ · %5.8 | 84 · %69.0 · +22.0R · 1,235 $ · %5.8 |
