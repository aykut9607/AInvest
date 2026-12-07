# Adım 43: araştırma kuralları N-53 … N-64, tek tek (üç sınav)

Kurallar `signals/rules/RESEARCH_RULES.md` (beşinci tur, sonuçlardan önce yazıldı): mumun şekli ve kurulumların birbirine etkisi. İşlemler: bugünkü araştırma algoritması (E; işlemler C ile aynı), 2020'den bugüne. Eşik ve iyi taraf yalnız keşiften (son 3 yılın ilk 2'si). Geçmek için üçü birden: keşifte |z| ≥ 1,5; son yılda aynı tarafta ≥ 5 puan; eski veride (01.09.2020 – 26.11.2023) aynı tarafta ≥ 3 puan. Kazanma = sonuçlanan işlemler (|R| > 0,1).

Algoritma: eski veri 273 · %50.4 · +24.6R; keşif 179 · %62.7 · +64.1R; son yıl 74 · %63.6 · +38.8R.

| kural | keşif: var / yok · z | iyi taraf | son yıl: var / yok | fark | eski veri: var / yok | fark | eleme |
|---|---|---|---|---|---|---|---|
| N53 Çift ret | %46.2 / %64.1 (n 14 / 165) · z -1.3 | yok | %88.9 / %59.6 (n 9 / 65) | -29.2 | %51.9 / %50.2 (n 32 / 241) | -1.6 | geçmedi |
| N54 Küçük gövde (≤ %25) | %78.1 / %58.7 (n 33 / 146) · z +2.0 | var | %71.4 / %61.5 (n 14 / 60) | +9.9 | %56.9 / %48.7 (n 51 / 222) | +8.2 | **geçti** |
| N55 Renk lehte | %65.5 / %56.2 (n 122 / 57) · z +1.1 | var | %63.6 / %63.6 (n 59 / 15) | +0.0 | %47.1 / %56.0 (n 162 / 111) | -9.0 | geçmedi |
| N56 Yutan mum | %62.1 / %62.8 (n 33 / 146) · z -0.1 | yok | %53.3 / %66.7 (n 17 / 57) | +13.3 | %45.2 / %51.5 (n 45 / 228) | +6.2 | geçmedi |
| N57 Son 5m lehte | %64.1 / %61.3 (n 92 / 87) · z +0.4 | var | %65.8 / %60.7 (n 44 / 30) | +5.1 | %48.6 / %51.9 (n 123 / 150) | -3.2 | geçmedi |
| N58 Uzun fitil (ATR) | %50.0 / %66.9 (n 54 / 125) · z -1.9 | yok | %88.9 / %54.2 (n 23 / 51) | -34.7 | %47.7 / %51.4 (n 88 / 185) | +3.7 | geçmedi |
| N59 Fitil kümesi (5 mumda ≥ 3) | %42.9 / %63.6 (n 7 / 172) · z -1.1 | yok | %87.5 / %60.3 (n 9 / 65) | -27.2 | %36.0 / %52.1 (n 30 / 243) | +16.1 | geçmedi |
| N60 Önceki mumun SFP'si | %64.6 / %59.7 (n 105 / 74) · z +0.6 | var | %60.4 / %72.2 (n 52 / 22) | -11.8 | %48.7 / %52.0 (n 123 / 150) | -3.3 | geçmedi |
| N61 Aynı yönde açık işlem | %55.9 / %64.5 (n 40 / 139) · z -0.9 | yok | %68.8 / %62.0 (n 17 / 57) | -6.8 | %57.1 / %49.5 (n 29 / 244) | -7.6 | geçmedi |
| N62 Ters yönde açık işlem | %72.4 / %60.5 (n 35 / 144) · z +1.2 | var | %88.9 / %59.6 (n 11 / 63) | +29.2 | %65.2 / %48.9 (n 24 / 249) | +16.3 | geçmedi |
| N63 Yakın teyit (4 saat, başka kurulum) | %0.0 / %63.5 (n 4 / 175) · z +nan | yok | %0.0 / %64.6 (n 1 / 73) | +64.6 | %40.0 / %50.9 (n 10 / 263) | +10.9 | geçmedi |
| N64 Ters sinyal kaybetti (24 saat) | %85.7 / %61.6 (n 7 / 172) · z +1.3 | var | %100.0 / %63.1 (n 1 / 73) | +36.9 | %77.8 / %49.4 (n 9 / 264) | +28.4 | geçmedi |

Elemeden geçen: N54.

### N54 kurulum kurulum (2020'den bugüne, var / yok)

| kurulum | var | yok |
|---|---|---|
| H | 25 · %56.0 · +2.2R | 80 · %54.4 · +31.7R |
| HL | 8 · %87.5 · +12.7R | 22 · %40.9 · +3.9R |
| M1 Pazartesi | 4 · %100.0 · +8.9R | 118 · %56.5 · +10.9R |
| M2 golden | 46 · %58.7 · +4.9R | 144 · %55.6 · +12.7R |
| v1 | 15 · %86.7 · +17.8R | 64 · %51.6 · +21.8R |
