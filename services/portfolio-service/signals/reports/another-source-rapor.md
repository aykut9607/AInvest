# Another source: M1, M2, M3 kuralları, backtest raporu (1 Aralık 2026)

Veri: Binance BTCUSDT perp 5m / 15m (27.11.2023 – 27.11.2026), 5m OI (Binance arşivi, canlı API ile birebir doğrulandı), funding, S&P (ES) ve
BTC günlük / haftalık. Dönemler: **son 3 yıl** ve **son 1 yıl**. Başarı oranı ve R **ayrı**. "Zararsız" = net R > −0,25 (kademeli kâr
alındıktan sonra stop girişe çekilip kapananlar dahil). "+%1 başarısı" = girişten +%1, −%1'den önce.

İşaretler: ✅ başarılı (iki dönemde de kuralın yönünde, belirgin) · ➖ kuralın yönünde ama küçük ya da az örnek · ❌ desteklemiyor ·
⚠️ bizim tanımımız zayıf, sonuç kural hakkında hüküm değil · — backtestle ölçülemez. Başarısızlar sonradan bakmak için duruyor.

Kural tanımları: `signals/rules/another_source/M1.md`, `M2.md`, `M3.md`; kod `signals/sources/`.

## Önce başarılılar

| kaynak · kural | işlem / olay (3 yıl) | başarı | zararsız | R (toplam, R/işlem) | son 1 yıl |
|---|---|---|---|---|---|
| ✅ **M2 golden + 0,786 iki kademe** (4h yapı, bacak ≥ %8,7, stop ortalama +%2,5) | 83 | net **%76** | **%88** | **+5,9R (+0,07)** | 20 · %75 · −0,8R |
| ✅ **M2 golden + M3 kutu konfirmesi 2+** (girişte 2+ seviye çakışıyor) | 23 | net **%83** | **%96** | **+3,9R (+0,17)** | (az örnek) |
| ✅ **M1 Pazartesi aralığı** (aralık ≥ %3, 1,114–1,214 sapması, Salı–Perşembe, stop ≥ %1,5) | 74 | net %35 | **%85** | **+9,5R (+0,13)** | 19 · zararsız **%95** · **+3,3R** |
| ✅ **M1 seans likiditesi** (Asya dibi / tepesi Londra–NY'de alınır) | 1.096 gün | **%59,0 / %62,1** (kontrol %42,7 / %48,9) | – | (işlem değil) | – |
| ✅ **M1 hafta sonuna girerken VWAP'ta kâr** (fiyat hafta sonu Cuma VWAP'ına döner) | 156 hafta | **%69,9** | – | – | – |
| ✅ **M3 kutu konfirmeleri** (golden girişinde çakışan seviye: 0 / 1 / 2+) | 32 / 28 / 23 | %69 / %79 / **%83** | %81 / %89 / **%96** | −1,1R / +3,0R / **+3,9R** | – |

## M1

| kural | tanım (kısa) | 3 yıl | son 1 yıl | durum |
|---|---|---|---|---|
| M1-32 Pazartesi aralığı, aralık ≥ %3 | yukarıda | 74 · zararsız %85 · +9,5R | 19 · %95 · +3,3R | ✅ |
| M1-02 seans likiditesi | yukarıda | %59–62 vs %43–49 | – | ✅ |
| M1-20 hafta sonu VWAP | yukarıda | %69,9 | – | ✅ |
| M1-10 S&P risk-off bağlamı | S&P −%1 ve kötüsünden sonraki gün BTC destek tepkisi | %45,0 (533) vs diğer %49,1 | – | ➖ |
| M1-35 OI | yükselişe OI eşlik etmiyorsa dirençte short | %50,8 vs OI artan %47,6 | %54,2 vs %48,1 | ➖ |
| M1-07 / O-1 haftalık açılış ilk temas | WO'ya 1. temas daha güvenli | 1. temas %53,7 (95) vs 2.+ %47,7 | %54,1 | ➖ |
| M1-36 PDEQ ilk temas | önceki gün EQ'su | 1. temas %53,4 vs 2.+ %50,7 | %52,0 | ➖ |
| M1-09 iki kademeli destek | 4h yükselen yapıda 1. kademe son yükselen dip | 13 olay · %69,2 | – | ➖ (az örnek) |
| M1-28 200 haftalık ilk temas | ilk temas destek | 2 olay; 12 hafta sonra +%6,1 / +%22,7 | – | ➖ (2 olay) |
| M1-30 SFP | önceki gün tepesine %0,3–1 iğne + içeri kapanış → short | %53,8 (106) | %56,7 (30) | ➖ |
| M1-32 Pazartesi, aralık filtresiz (stop ≥ %1,5) | | 119 · zararsız %82 · −0,5R | 36 · +2,0R | ❌ (ölçek şart) |
| M1-32 Pazartesi, stop iğne altı | | 119 · TP1 %24 · −26,0R | −9,5R | ❌ |
| M1-32 Monday High / Low SFP'si | iğne doğrudan H / L ötesi | 126 · TP1 %20 · −4,5R | −0,6R | ❌ |
| M1-37 Pazartesi dibi üstünde 3 × 15m kapanış | | 106 · TP1 %23 · −8,8R | −2,7R | ❌ |
| M1-32 derin bölge 1,618 | | 86 · %36 · −21,1R | −2,3R | ❌ |
| Pazartesi kontrolü: Salı aralığı | aynı kural Salı'ya | 135 · −3,0R | −1,5R | (Pazartesi'ye özgü değil) |
| Pazartesi süzgeçleri: kesişim / OI / CVD-RSI | | tutarlı iyileştirme yok (az örnek) | | ❌ |
| M1-26 / M1-34 ilk test (bütün seviyeler) | 1. temas daha iyi | %48,3 vs %48,5 / %46,7 / %50,2 | | ❌ |
| M1-33 / M1-19 gün seçimi | Salı–Perşembe iyi, Cuma–Pazartesi ve hafta sonu kötü | %47,7 / %49,6 / %50,8 | | ❌ |
| M1-03 günlük açılış eğilimi | açılışın üstünde long, altında short | fark yok | | ❌ |
| M1-14 WO'da tekrar + düşen hacim | zayıflık | fark yok | | ❌ |
| M1-27 200 günlük hacimli kırılım, ilk geri test | geçilemez | S&P 13 olay %38, BTC 7 olay %43 | | ❌ |
| M1-07b ikinci tepki zayıfsa destek kırılır | | 3. temasta tutunma %71,3 vs %72,8 | | ❌ |
| M1 R sistemi (R-1 … R-11) | 1R sabit, kademe, KMS, hedge, kasa dağılımı | — | | — (pozisyon kuralı) |
| M1-06, M1-29 / M1-40, M1-31, M1-25, M1-11 | çok borsalı CVD, CME gap, VIX, makro, kademeli short | — | | — (veri yok / bağlam) |

## M2

| kural | tanım (kısa) | 3 yıl | son 1 yıl | durum |
|---|---|---|---|---|
| M2-10 / M2-11 golden + 0,786, 4h, bacak ≥ %8,7 | yukarıda | 83 · net %76 · zararsız %88 · +5,9R | 20 · %75 · −0,8R | ✅ |
| aynı, 1h, bacak ≥ %8,7 | | 37 · net %76 · %84 · +1,7R | 10 · %80 · −0,9R | ✅ (az örnek) |
| aynı, long, 4h | | 38 · net %82 · %89 · +3,8R | 8 · %88 · 0,0R | ✅ |
| M2-15 VWAP'ı 30 dk kapanışla geri alma → long | | %52,7 (850) vs kontrol %49,8 | %53,2 | ➖ |
| M2-12 negatif funding → yükseliş | | 72 sa yükselen %56 (çok negatif %59) vs genel %52 | – | ➖ |
| M2-16 hafta sonu seans profili | önceki gün VA tepkisi / gün VWAP reddi | %49,9 vs %47,3; %52,7 vs %49,4 | – | ➖ |
| M2-13 SFP girişi | önceki gün tepe SFP'si short | %53,8 | %56,7 | ➖ |
| golden, küçük bacaklar | | 1h −76,5R, 4h −34,6R | | ❌ (ölçek şart) |
| golden, stop bacak başında | | −43,9R | | ❌ |
| golden, günlük bacaklar | | 58 · %33 · −19,2R | | ❌ (M2 yöntemi LTF için) |
| M2-12 çok yüksek funding → short | | 72 sa yükselen %58 | | ❌ |
| M2-14 temas sayısı | | ilk test genel sonucuyla aynı | | ❌ |
| M2-R, hedge, M2-08 USDT dominans | | — | | — |

## M3

| kural | tanım (kısa) | 3 yıl | son 1 yıl | durum |
|---|---|---|---|---|
| M3-13 kutu konfirmeleri | yukarıda | 2+ konfirme %83 · zararsız %96 · +3,9R | – | ✅ |
| M3-11 hacim bandına girdi → POC | | %56,7 (1.010) vs kontrol %53,8 | %57,1 | ➖ |
| M3-11 hacim bandına girdi → karşı kenar | | %28,6 | %27,6 | ❌ |
| M3-11 banda giremedi → tersine | | %48–52 | | ❌ |
| M3-04 aşırı satımda short yok | günlük RSI < 30 | shortlar **%58,9** (tersi) | %58,7 | ❌ |
| M3-14 short yalnız SFP sonrası | | çoğu %35–50 | | ❌ |
| M3-01 devam fraktalı | iki ayrı tanım | 32 olay %0–17; 40 olay %17,5 · −12,2R | | ⚠️ |
| M3-R, M3-10 USDT dominans, M3-06 altcoin short tuzağı, M3-02 kademeli emir | | — | | — |

## Ortak bulgular

- **Ölçek:** başarılı iki yöntem (M2 golden + 0,786, M1 Pazartesi) ancak kaynağın kullandığı ölçekte (büyük bacak, geniş aralık) artı;
  küçük hareketlere uygulanınca eksi. İlk hesaplarda bu yüzden R kötü çıkmıştı; başarı yüksek / R kötü kuralıyla yeniden kontrol edildi.
- **Kazanma oranı söylemi:** kademeli kâr + stop girişe çekildiğinde zararsız kapanma %70–96; "%70–80+" söylemi bu tanımla doğru.
- **Konfirme:** girişte çakışan seviye arttıkça başarı ve R düzenli artıyor (M3-13).
- **Sınırlar:** örnekler küçük (en iyi kurulumların son yılı ~20 işlem); mekanik test kaynakların takdirini (bölge seçimi, canlı OI okuması) içermiyor.

Ayrıntı raporları: `m1-pazartesi.md`, `m1-pazartesi-kontrol.md`, `m1-pazartesi-suzgec*.md`, `m1-seviyeler.md`, `m1-baglam.md`, `m2.md`, `m3.md`,
`m-ek.md`, `m-ek2.md`; örnek grafikler `m1-pazartesi-ornekler.html`.
