# Adım 26 zaman denetimi

Look-ahead check of step 26's group: for a random sample of the algorithm's trades, the 4h and 1h spot data are cut at the trade's time (only candles CLOSED by then), the scenarios rebuilt from scratch, and the tag ("the 4h main path is against the trade") recomputed. It must equal the tag computed from the full history, trade by trade.

**Aynı: 30 / 30** (grupta 15, dışında 15).

| işlem zamanı | tam veri | kesilmiş veri |
|---|---|---|
| 2023-12-26 11:45:00+00:00 | True | True |
| 2024-01-14 20:15:00+00:00 | True | True |
| 2024-05-15 12:30:00+00:00 | True | True |
| 2024-07-03 02:30:00+00:00 | True | True |
| 2024-07-03 06:00:00+00:00 | True | True |
| 2024-07-16 23:15:00+00:00 | False | False |
| 2024-09-08 23:45:00+00:00 | False | False |
| 2024-11-27 15:45:00+00:00 | False | False |
| 2025-02-23 05:30:00+00:00 | False | False |
| 2025-03-03 15:45:00+00:00 | False | False |
| 2025-03-04 19:45:00+00:00 | False | False |
| 2025-03-11 00:45:00+00:00 | True | True |
| 2025-03-24 09:00:00+00:00 | True | True |
| 2025-04-01 09:00:00+00:00 | True | True |
| 2025-04-09 14:00:00+00:00 | False | False |
| 2025-05-21 04:30:00+00:00 | True | True |
| 2025-06-13 03:45:00+00:00 | False | False |
| 2025-08-26 01:00:00+00:00 | True | True |
| 2025-09-01 05:00:00+00:00 | False | False |
| 2025-11-18 02:15:00+00:00 | False | False |
| 2026-01-24 12:30:00+00:00 | False | False |
| 2026-02-01 21:30:00+00:00 | False | False |
| 2026-02-24 01:15:00+00:00 | True | True |
| 2026-02-28 19:45:00+00:00 | True | True |
| 2026-03-09 15:45:00+00:00 | True | True |
| 2026-04-07 02:00:00+00:00 | False | False |
| 2026-06-17 23:45:00+00:00 | True | True |
| 2026-07-29 14:00:00+00:00 | True | True |
| 2026-10-21 15:45:00+00:00 | False | False |
| 2026-11-10 13:00:00+00:00 | False | False |
