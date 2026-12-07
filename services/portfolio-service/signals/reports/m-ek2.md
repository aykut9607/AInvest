# Kaynak kurallarının son turu

1. M1-20 "take profit at the VWAP before the weekend": does price come back to Friday's (UTC) closing VWAP during Saturday–Sunday, and how big is the weekend move. 2. M1-07b "a second reaction weaker than the first = the support is weakening, the next target is the liquidity below": period levels (m1_levels) with 3+ touches; reaction size = the largest favourable move (%) after the touch before the next one (24 h max). Weaker second reaction (r2 < r1) vs stronger: does the third touch still hold (a reaction entry) and succeed (+1 % before -1 %)? 3. M1-09 two-tier support: 4h uptrend (last two confirmed 4h swing lows and highs rising, ATR zigzag 5 %). Tier 1 = the latest swing low ("son yükselen dip likiditesi"), tier 2 = the one before ("en dip likidite"). A 15m touch with a close back above within 30 min -> long, +1 % before -1 %. Tier 2 counted only after tier 1 broke (a 15m close 0.3 % under it). 4. M2-16 weekend session VWAP scalps: rejections at the day's own VWAP (a 15m bar touching it, previous and own close on the same side), +1 % before -1 %: Saturday–Sunday vs weekdays. 5. M3-01 continuation fractal, second definition: 4h uptrend as in 3; on 1h, a swing low ABOVE the latest 4h swing low (a fake dip that keeps the structure) is swept (1h low under it, close back above) -> long at that 1h close; stop the sweep's low - 0.2 % (at least 0.8 % away); target the highest 1h high since that dip (the range top). Win = target before stop; R on a win = reward / risk. 6. M3-13 "box confirmations": M2's golden + 0.786 setups (4h legs >= 8.7 %), counted by how many other levels sit within 1 ATR(15m) of the golden entry when it fills (the rule tree's shared levels, as in m1_monday_filters).

## 1. Hafta sonuna girerken VWAP'ta kâr (M1-20)

- Cuma kapanışındaki günlük VWAP'a hafta sonu (Cmt–Paz) dönüş: 156 hafta · %69.9
- hafta sonu hareketi (Cuma kapanışı → Pazar kapanışı, mutlak): ortanca %1.31, ortalama %1.73

## 2. İkinci tepki zayıfsa destek kırılır (M1-07b)

| ikinci tepki | seviye | 3. temasta tutundu (tepki girişi) | 3. temas +%1 başarısı |
|---|---|---|---|
| birinciden zayıf | 178 | %71.3 | 121 · %50.4 |
| birinciden güçlü | 162 | %72.8 | 113 · %38.9 |

## 3. İki kademeli destek (M1-09), 4h yükselen yapı

| kademe | olay | +%1, −%1'den önce |
|---|---|---|
| 1 (son yükselen dip) | 13 · %69.2 | |
| 2 (en dip, 1. kırıldıktan sonra) | 4 · %50.0 | |

## 4. Hafta sonu seans VWAP scalp'leri (M2-16)

| gün | VWAP reddi | +%1, −%1'den önce |
|---|---|---|
| Cumartesi–Pazar | 905 · %52.7 | |
| hafta içi | 2419 · %49.4 | |

## 5. Devam fraktalı, ikinci tanım (M3-01)

- olay 40 · hedefe stopsuz %17.5 · ortalama ödül/risk 3.41 · toplam -12.2R (-0.31/olay)
- son 1 yıl: 12 · %8.3 · -8.9R

## 6. Kutu konfirmeleri (M3-13): golden girişinde kaç seviye çakışıyor (M2 kurulumları, 4h, bacak ≥ %8,7)

| konfirme | kurulum | net kazanan | zararsız | R |
|---|---|---|---|---|
| 0 | 32 | %69 | %81 | -1.1R |
| 1 | 28 | %79 | %89 | +3.0R |
| 2+ | 23 | %83 | %96 | +3.9R |