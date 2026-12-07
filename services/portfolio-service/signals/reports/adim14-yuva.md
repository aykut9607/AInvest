# Adım 14: risksiz işlem yuvayı tutmasın

Today a setup has one open trade at a time: while the last 20 % runs to 8 R the slot stays busy for days and the setup's next signals are not opened (win_gap.py: last year 8 such signals, 5 of them winners). Change: a trade whose stop is at the entry or in profit (after the first take-profit) no longer blocks its slot; the next signal of the same setup opens beside it (the running one keeps its own steps). Measured with the account rehearsal (signals/live/replay.play, copied here with that one change; the live code is not touched): the algorithm as accepted now (v1, H, HL), 1000 USD. Criterion (Aykut): BOTH the total R AND the win rate rise over the last three years AND over the last year.

| dönem | yuva | işlem | kazanan | ort. kazanan | ort. kaybeden | toplam R | kasa | en büyük düşüş | aynı anda en çok açık |
|---|---|---|---|---|---|---|---|---|---|
| son 1 yıl | bugün: işlem bitene kadar dolu | 86 | %48.8 | 1.87R | -1.06R | +31.8 | 1,288 $ (+28.8 %) | %6.3 | 2 |
| son 1 yıl | risksizken boşalır | 119 | %51.3 | 1.91R | -1.06R | +54.8 | 1,526 $ (+52.6 %) | %9.2 | 5 |
| son 3 yıl | bugün: işlem bitene kadar dolu | 273 | %52.7 | 1.56R | -1.06R | +87.7 | 2,049 $ (+104.9 %) | %6.3 | 3 |
| son 3 yıl | risksizken boşalır | 353 | %52.1 | 1.56R | -1.06R | +108.3 | 2,358 $ (+135.8 %) | %9.2 | 5 |

Ölçüt (son 3 yıl VE son 1 yıl, hem R hem kazanma): **geçmedi**.
