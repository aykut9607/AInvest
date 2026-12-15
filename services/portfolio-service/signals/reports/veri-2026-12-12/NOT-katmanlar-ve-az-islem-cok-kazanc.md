# Not: katmanlar (scalp / scalp-to-swing / swing) ve az işlemle çok kazandıranlar (13 Aralık 2026)

## Aykut'un fikri (sonraya, bitirmeden sonra)
Motor üç ayrı katmanda çalışsın, her katmanın kendi hesabı ve ölçütü olsun:

| Katman | İşlem sayısı | Kazanma oranı | İşlem başı kâr |
|---|---|---|---|
| Scalp | çok | düşük | küçük |
| Scalp-to-swing (bugünkü motor buna yakın: birleşik kuralla ~5 günde 1 işlem) | orta | orta-yüksek | orta |
| Swing | az | — | yüksek |

Mantık: yukarıdan aşağıya (scalp → swing) işlem sayısı azalır; işlem başı kâr artar. Hangi katmanın kazanma oranının yüksek olacağı
ölçülerek görülecek.

## Az işlemle çok kazandıranlar (BTC, son 3 yıl, IQ 100 provası; bugünkü kod)
İşlem başı R'ye göre (yüksekten düşüğe):

| Kurulum / grup | İşlem (3 yıl) | Kazanma | Toplam R | İşlem başı R | Not |
|---|---|---|---|---|---|
| **v1** (15m short) | 48 | %71 | +39,6 | **0,83** | yılda ~16 işlem |
| **M2, uyumsuzluklu** (birleşik kuralın tuttuğu) | 63 | %68 | +44,6 | **0,71** | yarısı elenince |
| M2, kendi 15m x2'si olan ama 1h tepe uyumsuzluğu olmayan | 15 | %73 | +17,0 | **1,13** | W96'nın yanlışlıkla elediği grup; birleşik kural geri alıyor |
| Elenen adaylar, uyumsuzluk 4h+ tepe/dipte | 13 | %69 | +10,4 | 0,80 | tepe/dip sonradan bilindiği için canlıda doğrudan kullanılamaz |
| **HL** (1h long) | 14 | %57 | +7,4 | 0,53 | yılda ~5 işlem |
| H (1h short) | 66 | %61 | +32,9 | 0,50 | |
| H, ikinci yuva (aynı anda 2. H) | 49 | %59 | +19,0 | 0,39 | |
| L4 (4h long) | 55 | %45 | +7,8 | 0,14 | az kazanır ama long tarafını dengeler, ETH'de de pozitif |
| M1 (Pazartesi) | 54 | %72 | +4,9 | 0,09 | kazanma yüksek, kâr küçük |

Kaynak: `uyumsuzluk-*.json`, `yuva-2.json`, `long-genisletme.json`, `elenenler-uyumsuzluk.json` (bu klasör).

## Çok işlem katmanı adayı (16 Aralık 2026)
- H'nin 30m hali (H30m, stop payı %1,747): BTC'de tek başına 3 yılda 720 sinyal (yılda ~240), kazanma %51, toplam +227R (1. yıl +96,7R, 2. yıl +37,7R, 3. yıl +92,5R). 45m hali: 407 sinyal, %50, +111R.
- Ana sisteme eklenince kazanma oranını %61'e indiriyor ve düşüşü artırıyor; bu yüzden ayrı bir katman (kendi kasası/riskiyle) olarak düşünülmeli. ETH'de kaybettiriyor (BTC'ye özgü).
