# Kazanma oranı farkı: araştırma simülasyonu ve kasa provası (son 365 gün, şimdiki algoritma: v1 + H + HL)

Araştırma: 93 işlem, %51.6 kazanan. Prova (kapanmış): 86 işlem, %48.8 kazanan. Ortak: 85.

- Ortak işlemlerde araştırmada kazanıp provada kaybeden: 1 {'STOP': 1}; tersi: 0.

## Araştırmada olup provada açılmayan (ya da hâlâ açık) işlemler

| kurulum | sinyal kapanışı | araştırma R | provada | o sırada yuvadaki işlem |
|---|---|---|---|---|
| v1 | 2026-04-26 13:30 | -1.11 | açılmadı | 2026-04-23 00:15 işlemi (CLOSED, STOP, -1.063R; araştırmada var, R +0.21) |
| HL | 2026-05-15 03:00 | -1.05 | açılmadı | 2026-05-01 18:00 işlemi (CLOSED, ENTRY_STOP, 0.402R; araştırmada var, R +0.94) |
| HL | 2026-05-15 15:00 | -1.05 | açılmadı | 2026-05-01 18:00 işlemi (CLOSED, ENTRY_STOP, 0.402R; araştırmada var, R +0.94) |
| H | 2026-05-29 02:00 | +3.90 | açılmadı | 2026-05-16 07:00 işlemi (CLOSED, TP_8R, 3.906R; araştırmada var, R +2.42) |
| v1 | 2026-05-31 17:15 | +3.84 | açılmadı | 2026-05-27 22:15 işlemi (CLOSED, TP_8R, 3.88R; araştırmada var, R +0.54) |
| H | 2026-10-28 21:00 | +2.69 | açılmadı | 2026-10-14 13:00 işlemi (CLOSED, TP_8R, 3.919R; araştırmada var, R +0.90) |
| v1 | 2026-11-08 18:00 | +1.84 | açılmadı | 2026-11-05 09:45 işlemi (CLOSED, TP_8R, 3.853R; araştırmada var, R +3.31) |
| H | 2026-11-10 14:00 | +3.40 | açılmadı | 2026-10-14 13:00 işlemi (CLOSED, TP_8R, 3.919R; araştırmada var, R +0.90) |

## Ortak işlemlerde sonucu ters olanlar

| kurulum | sinyal kapanışı | araştırma R | prova R | prova çıkışı |
|---|---|---|---|---|
| v1 | 2026-04-23 00:15 | +0.21 | -1.06 | STOP |