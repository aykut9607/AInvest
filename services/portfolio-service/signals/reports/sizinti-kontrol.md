# Sızıntı kontrolü: canlı algoritma, veri kesilerek

Look-ahead check of the live algorithm (Aykut, 7 Dec 2026: "diğer kuralları da kontrol et, eksik-yanlış var mı"). `algo.build` is run on all the stored data and again on the data cut at several moments (5m bars, funding, OI and the big accounts' ratio known by the cut). Every plan decided by the cut must be the same in both: time, side, entry, stop, steps and size. A plan that differs, or exists on one side only, means a rule read something that was not known yet. (The research's variant G is the same trades as this code: algo_check G.)

| kesim | kesime kadar plan (tüm veri) | aynı | yalnız tüm veride | yalnız kesik veride |
|---|---|---|---|---|
| 2025-09-04 06:55 | 305 | 305 | 0 | 0 |
| 2025-10-24 01:55 | 321 | 321 | 0 | 0 |
| 2025-12-25 22:55 | 353 | 353 | 0 | 0 |
| 2026-04-02 06:55 | 399 | 399 | 0 | 0 |
| 2026-08-09 14:55 | 430 | 430 | 0 | 0 |
| 2026-09-29 08:55 | 450 | 450 | 0 | 0 |

## Farklı planlar

Yok: bütün planlar aynı.
