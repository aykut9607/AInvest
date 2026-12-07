# Adım 28: araştırma kuralları N-01 … N-14, tek tek

Each rule is a condition known at the trade's decision (the close of its signal candle: 15m for v1 / M1 / M2, 1h for H / HL). Thresholds from the discovery years only (the first 2 of the last 3); the GOOD side (condition present or absent) also chosen in discovery, then checked in the last year, which is not used for anything else. Screen: discovery z >= 1.5 and the last year at least 5 points better on the same side. Win rate on decisive trades (|r| > 0.1R).

Algoritma: son 3 yıl 315 · %59.3 · +106.0R; keşif 223 · %58.5 · +67.9R; son yıl 92 · %61.3 · +38.1R.

| kural | koşul olan işlem (3 yıl) | keşif: var / yok · z | iyi taraf (keşiften) | son yıl: var / yok | son yılda tutuyor mu | eleme |
|---|---|---|---|---|---|---|
| N01 Akış tükenmesi | 46 · %55.2 · -3.6R | %42.9 / %60.5 · z -1.5 | yok | %87.5 / %58.3 (n 13 / 79) | -29.2 puan | geçmedi |
| N02 Emilim | 0 | %nan / %58.5 · z +nan | yok | %nan / %61.3 (n 0 / 92) | +nan puan | geçmedi |
| N03 Çeyrek saat açılış akışı | 141 · %60.9 · +71.1R | %60.4 / %56.7 · z +0.5 | var | %62.2 / %60.5 (n 39 / 53) | +1.7 puan | geçmedi |
| N04 Funding kalabalığı | 42 · %59.5 · +14.7R | %68.2 / %57.3 · z +1.0 | var | %46.7 / %64.6 (n 17 / 75) | -17.9 puan | geçmedi |
| N05 Sıkışan pozisyon | 59 · %50.0 · -10.9R | %50.0 / %60.6 · z -1.2 | yok | %50.0 / %62.2 (n 10 / 82) | +12.2 puan | geçmedi |
| N06 Tasfiye izi | 59 · %57.8 · +17.5R | %54.3 / %59.5 · z -0.6 | yok | %70.0 / %60.0 (n 14 / 78) | -10.0 puan | geçmedi |
| N07 Oynaklık rejimi (yüksek) | 59 · %64.2 · +28.1R | %63.6 / %57.0 · z +0.8 | var | %66.7 / %60.6 (n 10 / 82) | +6.1 puan | geçmedi |
| N08 Gerilme | 94 · %47.0 · -6.6R | %41.3 / %63.9 · z -2.7 | yok | %60.0 / %61.7 (n 27 / 65) | +1.7 puan | geçmedi |
| N09 ABD açılışı | 48 · %68.4 · +30.1R | %66.7 / %57.4 · z +0.9 | var | %71.4 / %59.1 (n 19 / 73) | +12.3 puan | geçmedi |
| N10 Hafta sonu | 46 · %63.0 · +25.7R | %63.3 / %57.7 · z +0.6 | var | %62.5 / %60.9 (n 16 / 76) | +1.6 puan | geçmedi |
| N11 Perp primi | 24 · %65.0 · +16.1R | %61.1 / %58.3 · z +0.2 | var | %100.0 / %60.3 (n 2 / 90) | +39.7 puan | geçmedi |
| N12 Büyük oyuncu kalabalığı | 65 · %52.5 · +14.4R | %53.1 / %59.6 · z -0.7 | yok | %51.7 / %66.7 (n 32 / 60) | +14.9 puan | geçmedi |
| N13 Önceki gün seviyesi | 153 · %52.3 · +5.7R | %49.4 / %64.9 · z -2.2 | yok | %59.4 / %62.5 (n 44 / 48) | +3.1 puan | geçmedi |
| N14 Funding saati | 125 · %59.5 · +49.0R | %61.7 / %56.2 · z +0.8 | var | %53.3 / %66.0 (n 35 / 57) | -12.7 puan | geçmedi |

Elemeden geçen: yok.
