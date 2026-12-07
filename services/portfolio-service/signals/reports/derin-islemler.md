# Derin inceleme: algoritmanın işlemleri, yolları ve girişteki bağlam

Why this data: exit changes trade profit for win rate (steps 3 and 6 showed a monotone frontier), so a higher win rate at the same profit can only come from WHICH trades are taken. Two kinds of data are built for every trade of the algorithm (v1 and H with the far plan, the profit-first plan; M2 golden plan B; M1 Monday V2; HL): 1. The path after the entry, in R (v1 / H): the most it went our way before the stop (MFE), whether it touched 1R, came back to entry and still reached 3R. -> why exit tweaks cost profit, measured. 2. Context known at the entry (only closed candles before it): stop size, volatility regime (1h ATR as a percentile of the last 90 days), daily and 4h trend, last 24 h return, 1h / 4h RSI, hour, weekday, funding, 4 h OI change, distance to the week's / day's open, the previous trade of the same setup (won / lost, finished before this entry). -> which conditions hold the losers. Test design against luck: a feature split counts only if it works in BOTH the first two years (discovery) and the last year (control), in win rate AND R; the same search on randomly shuffled outcomes (100 times) says how many such splits luck alone produces.
.\venv\Scripts\python.exe -m signals.sources.deep_trades -> signals/reports/derin-islemler.md (+ derin-islemler.pkl)

Temel (kâr öncelikli: v1 / H uzak plan, M2 golden B, M1 V2, HL): son 3 yıl 414 · %60.9 · +121.7R · 3,191 $ · düşüş %7.8; son yıl 124 · %59.7 · +43.2R · 1,507 $.

## 1. Yol: çıkış ayarı neden kâr götürüyor (v1 + H, uzak plan, son 3 yıl)

- İşlem 245; kaybeden 112.
- Kaybedenlerin stoptan önce lehine gittiği en çok mesafe (MFE): medyan 0.33R; ≥ 0,5R %34, ≥ 0,75R %20, ≥ 1R %14.
- 1R'ye dokunanlar 149; bunların %70'i sonra girişe döndü; girişe dönenlerin %27'i yine de 3R'ye gitti (erken kâr + stop girişe bunları keser).
- Kazananların R'si: medyan +1.84R, ortalama +1.57R; en iyi %20'si toplam kârın %42'ini getiriyor.

## 2. Girişteki bağlam: kaybedenler nerede toplanıyor?

Her özellik keşif yıllarının (ilk 2 yıl) üçte birlik dilimlerine bölündü; bir dilimi atmak keşifte VE son yılda hem kazanma oranını hem işlem başı R'yi artırıyorsa listede. Bütün işlemler ve kurulum kurulum.

### bütün işlemler (414 işlem)

Bulunan: 12; karıştırılmış sonuçlarla ortalama 7.7 (%95'i ≤ 11). **Şanstan fazla.**

| özellik | atılan dilim | keşif: kazanma farkı · R farkı · kalan / hepsi | son yıl |
|---|---|---|---|
| vol_pct | alt üçte bir | +2.4 puan · +0.04R · 196/290 | +2.7 puan · +0.02R · 77/124 |
| trend_1d | üst üçte bir | +0.3 puan · +0.07R · 193/290 | +0.7 puan · +0.13R · 101/124 |
| ret_24h | üst üçte bir | +1.3 puan · +0.08R · 193/290 | +0.8 puan · +0.08R · 81/124 |
| rsi_4h | orta | +4.1 puan · +0.08R · 194/290 | +3.7 puan · +0.17R · 90/124 |
| funding | alt üçte bir | +1.3 puan · +0.00R · 193/290 | +0.3 puan · +0.16R · 45/124 |
| oi_4h | alt üçte bir | +0.3 puan · +0.00R · 193/290 | +1.9 puan · +0.17R · 78/124 |
| to_week_open | orta | +1.0 puan · +0.02R · 194/290 | +1.0 puan · +0.13R · 84/124 |
| ls_top | alt üçte bir | +0.8 puan · +0.05R · 193/290 | +2.0 puan · +0.14R · 73/124 |
| ls_acc | alt üçte bir | +1.8 puan · +0.08R · 193/290 | +1.4 puan · +0.08R · 90/124 |
| basis | alt üçte bir | +3.9 puan · +0.12R · 193/290 | +3.0 puan · +0.09R · 59/124 |
| bybit_delta | üst üçte bir | +1.3 puan · +0.01R · 193/290 | +4.3 puan · +0.13R · 75/124 |
| npoc_dist | alt üçte bir | +3.1 puan · +0.11R · 194/290 | +1.9 puan · +0.10R · 78/124 |

### v1 (138 işlem)

Bulunan: 11; karıştırılmış sonuçlarla ortalama 8.1 (%95'i ≤ 13). **Şanstan fazla değil.**

| özellik | atılan dilim | keşif: kazanma farkı · R farkı · kalan / hepsi | son yıl |
|---|---|---|---|
| vol_pct | orta | +1.5 puan · +0.08R · 62/91 | +1.1 puan · +0.06R · 35/47 |
| ret_24h | alt üçte bir | +0.1 puan · +0.02R · 60/91 | +2.7 puan · +0.06R · 34/47 |
| ret_24h | üst üçte bir | +2.4 puan · +0.10R · 61/91 | +4.9 puan · +0.18R · 31/47 |
| rsi_4h | orta | +2.4 puan · +0.02R · 61/91 | +1.4 puan · +0.11R · 33/47 |
| weekday | üst üçte bir | +0.4 puan · +0.02R · 65/91 | +7.5 puan · +0.14R · 28/47 |
| funding | alt üçte bir | +1.7 puan · +0.02R · 60/91 | +1.4 puan · +0.14R · 22/47 |
| to_week_open | orta | +4.1 puan · +0.06R · 61/91 | +2.1 puan · +0.23R · 38/47 |
| ls_top | alt üçte bir | +4.1 puan · +0.12R · 61/91 | +3.1 puan · +0.14R · 32/47 |
| basis | alt üçte bir | +6.7 puan · +0.21R · 60/91 | +2.4 puan · +0.25R · 27/47 |
| bybit_delta | üst üçte bir | +2.4 puan · +0.03R · 61/91 | +1.0 puan · +0.22R · 24/47 |
| npoc_dist | alt üçte bir | +5.1 puan · +0.18R · 60/91 | +10.1 puan · +0.27R · 30/47 |

### H (107 işlem)

Bulunan: 5; karıştırılmış sonuçlarla ortalama 8.5 (%95'i ≤ 13). **Şanstan fazla değil.**

| özellik | atılan dilim | keşif: kazanma farkı · R farkı · kalan / hepsi | son yıl |
|---|---|---|---|
| vol_pct | üst üçte bir | +2.4 puan · +0.05R · 52/76 | +0.4 puan · +0.06R · 25/31 |
| funding | alt üçte bir | +0.7 puan · +0.05R · 50/76 | +5.5 puan · +0.49R · 14/31 |
| to_week_open | üst üçte bir | +3.6 puan · +0.13R · 51/76 | +4.9 puan · +0.02R · 23/31 |
| ls_top | alt üçte bir | +4.7 puan · +0.13R · 50/76 | +5.5 puan · +0.20R · 21/31 |
| npoc_dist | üst üçte bir | +1.6 puan · +0.01R · 51/76 | +0.8 puan · +0.07R · 21/31 |

### M2 golden (83 işlem)

Bulunan: 10; karıştırılmış sonuçlarla ortalama 6.8 (%95'i ≤ 11). **Şanstan fazla değil.**

| özellik | atılan dilim | keşif: kazanma farkı · R farkı · kalan / hepsi | son yıl |
|---|---|---|---|
| vol_pct | alt üçte bir | +4.8 puan · +0.13R · 42/63 | +7.5 puan · +0.17R · 16/20 |
| trend_4h | üst üçte bir | +4.8 puan · +0.07R · 42/63 | +9.7 puan · +0.19R · 17/20 |
| rsi_4h | orta | +4.8 puan · +0.08R · 42/63 | +6.5 puan · +0.13R · 13/20 |
| rsi_4h | üst üçte bir | +2.4 puan · +0.04R · 42/63 | +2.1 puan · +0.03R · 14/20 |
| weekday | üst üçte bir | +0.6 puan · +0.04R · 48/63 | +3.3 puan · +0.07R · 12/20 |
| funding | orta | +5.8 puan · +0.13R · 31/63 | +3.8 puan · +0.10R · 17/20 |
| to_week_open | üst üçte bir | +7.1 puan · +0.10R · 42/63 | +16.4 puan · +0.35R · 14/20 |
| ls_top | üst üçte bir | +2.4 puan · +0.01R · 42/63 | +5.0 puan · +0.13R · 15/20 |
| ls_acc | alt üçte bir | +4.8 puan · +0.10R · 42/63 | +11.7 puan · +0.25R · 15/20 |
| npoc_dist | alt üçte bir | +2.4 puan · +0.11R · 42/63 | +7.5 puan · +0.15R · 16/20 |

### M1 Pazartesi (74 işlem)

Bulunan: 4; karıştırılmış sonuçlarla ortalama 4.9 (%95'i ≤ 9). **Şanstan fazla değil.**

| özellik | atılan dilim | keşif: kazanma farkı · R farkı · kalan / hepsi | son yıl |
|---|---|---|---|
| vol_pct | üst üçte bir | +8.3 puan · +0.07R · 37/55 | +5.3 puan · +0.13R · 13/19 |
| hour | üst üçte bir | +1.8 puan · +0.06R · 40/55 | +5.3 puan · +0.10R · 15/19 |
| ls_top | üst üçte bir | +0.2 puan · +0.01R · 37/55 | +5.3 puan · +0.07R · 11/19 |
| bybit_delta | orta | +5.6 puan · +0.11R · 37/55 | +5.3 puan · +0.09R · 14/19 |

