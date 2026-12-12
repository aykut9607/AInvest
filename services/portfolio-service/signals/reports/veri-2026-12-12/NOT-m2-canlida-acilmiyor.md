# Not: M2 golden canlı motorda (neredeyse) hiç açılamıyor (12 Aralık 2026)

Durum: bulgu, düzeltme yapılmadı ("şimdilik değişiklik yok").

## Ne görüldü
- 10.12.2026'da iki M2 golden LONG yarımı doldu: 08:45–09:00 mumu (giriş 47.866,58) ve 22:30–22:45 mumu (giriş 47.127,95),
  stop 46.309,83, bacak 4h LONG one 46.045,3 → zero 51.104,4 (%9,9), onay 10.12 08:00.
- Bugünkü veriyle geriye dönük `algo.build` ikisini de üretiyor ve yuva boştu (replay açıyor). Canlı motor ikisini de ne açtı ne de
  "kaçırılan" olarak kaydetti.

## Neden
- `signals/divergence/backtest2.windows`: bacak penceresi onaylandığı 4h mumunun kapanışında başlar (doğru, bakış ileri değil).
  Ama **son (hâlâ açık) pencerenin bitişi = verideki son KAPANMIŞ 4h mumunun kapanışı** (`stop = cl[-1]`).
- Canlıda bu, pencerenin her an "son 4h kapanışında" bitmesi demek: iki 4h kapanışı arasındaki 15m mumları hiçbir pencerede değil.
  10.12 10:00 kesitinde pencere 08:00–08:00 (boş), 12:00 kesitinde 08:00–12:00.
- Dolum ancak bir sonraki 4h kapanışında "görünüyor"; o an dolum mumu geçmişte kaldığı için canlı döngü (`run_v1.look`, `since` =
  önceki geçiş) planı hiç görmüyor; `after(close)` onu eliyor, kaçırılan olarak da kaydedilmiyor.
- Prova (tüm veri) etkilenmiyor: geçmişteki pencereler bir sonraki dönüş noktasıyla kapandığı için tam uzunlukta. Yani 3 yıllık
  M2 sonuçları bakış ileri değil; sorun canlı motorun bu işlemleri alamaması.

## Kaç işlem etkileniyor (provadaki M2 işlemleri, dolum zamanına göre)
| Dönem | M2 toplam | Dolum tam 4h kapanışında (canlı açabilir) | Dolum 4h mumunun içinde (canlı kaçırır) |
|---|---|---|---|
| Son 3 yıl | 117 | 2 (2 kazanç, +1,6R) | **115** (57 kazanç, +28,4R) |
| Son 1 yıl | 26 | 0 | **26** (12 kazanç, +2,0R) |

Canlı dönem (7–12 Ara): 2 M2 yarımı, ikisi de kaçtı.

## Sonra bakılacak
1. Düzeltme yeri: canlıda son pencerenin bitişi "verinin sonu" (15m) olmalı, son 4h kapanışı değil (`windows` / `leg_arrays`'e
   son pencere için açık uç). Provayı değiştirmemeli (kontrol: düzeltmeden sonra `year3` sonuçları aynı kalmalı).
2. Düzeltmeden sonra canlı kesitlerle (m2 geçiş testi) 10.12 09:00 ve 22:45 dolumlarının o geçişte "NEWEST" çıktığı doğrulanmalı.
3. Başka kurulumlarda aynı "son pencere" kalıbı var mı (H/HL 4h bacak koşulu, M1) bakılmalı.
4. 09.12 10:00 log'undaki açılmayan "SIGNAL" bugünkü veriyle yeniden üretilemedi; ayrıca bakılmalı.

Veri: `rejects-live.csv`, `rejects-local.csv`, `kurallar-ve-basari.md` (bu klasör). Kesit testleri: geçiş geçiş `algo.build`
(veri o ana kadar kesilip, `since` = önceki geçiş).

## Düzeltme (13 Aralık 2026)
- `signals/divergence/trigger_v2.leg_arrays`: son bacağın (henüz sonraki dönüş noktası yok) penceresi artık 15m verisinin sonuna
  kadar sürüyor. Aynı fonksiyon H ve HL'nin "4h'de aktif bacak yok" koşulunu da besliyor; canlıda onlar da artık provayla aynı okuyor.
- Kontrol: 10.12 geçişlerinde M2 yarımları 09:00 ve 22:45 geçişinde "NEWEST → open" çıkıyor. Provalar işlem işlem aynı:
  3 yıl IQ 100 (299 işlem, 9.273,88 $), 1 yıl IQ 100 (85 işlem, 2.430,33 $), 3 yıl IQ 50 (4.556,56 $). Test: `tests/test_leg_arrays.py`.
- Madde 1 ve 2 tamam; madde 3 H/HL için bu düzeltmeyle kapandı; madde 4 açık.
