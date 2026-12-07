# Adım 39: araştırma kuralları N-29 … N-40, tek tek (üç sınav)

Kurallar `signals/rules/RESEARCH_RULES.md` (üçüncü tur, sonuçlardan önce yazıldı). İşlemler: bugünkü araştırma algoritması (C, N-25 dahil), 2020'den bugüne. Eşik ve iyi taraf yalnız keşiften (son 3 yılın ilk 2'si). Geçmek için üçü birden: keşifte |z| ≥ 1,5; son yılda aynı tarafta ≥ 5 puan; eski veride (01.09.2020 – 26.11.2023) aynı tarafta ≥ 3 puan. Kazanma = sonuçlanan işlemler (|R| > 0,1).

Algoritma (C): eski veri 273 · %50.4 · +24.6R; keşif 179 · %62.7 · +64.1R; son yıl 74 · %63.6 · +38.8R.

| kural | keşif: var / yok · z | iyi taraf | son yıl: var / yok | fark | eski veri: var / yok | fark | eleme |
|---|---|---|---|---|---|---|---|
| N29 Kapanış yeri (işlem yönündeki üçte bir) | %62.9 / %62.5 (n 79 / 100) · z +0.0 | var | %66.7 / %60.6 (n 37 / 37) | +6.1 | %42.5 / %54.8 (n 94 / 179) | -12.2 | geçmedi |
| N30 Büyük sinyal mumu | %53.7 / %65.8 (n 54 / 125) · z -1.4 | yok | %78.3 / %55.8 (n 29 / 45) | -22.4 | %55.0 / %48.9 (n 80 / 193) | -6.1 | geçmedi |
| N31 Küçük sinyal mumu | %68.5 / %59.6 (n 54 / 125) · z +1.1 | var | %57.9 / %66.0 (n 19 / 55) | -8.1 | %55.6 / %48.3 (n 72 / 201) | +7.3 | geçmedi |
| N32 Geç uç | %57.6 / %64.0 (n 37 / 142) · z -0.7 | yok | %57.1 / %64.4 (n 9 / 65) | +7.3 | %51.7 / %50.0 (n 66 / 207) | -1.7 | geçmedi |
| N33 Uzun bacak (24 saat) | %50.0 / %66.9 (n 54 / 125) · z -1.9 | yok | %63.2 / %63.8 (n 22 / 52) | +0.7 | %54.3 / %48.9 (n 89 / 184) | -5.4 | geçmedi |
| N34 Hızlı bacak (4 saat) | %43.9 / %69.2 (n 54 / 125) · z -2.9 | yok | %68.2 / %61.4 (n 27 / 47) | -6.8 | %51.2 / %50.0 (n 103 / 170) | -1.2 | geçmedi |
| N35 Aynı yönde önceki sinyal (24 saat) | %60.0 / %63.0 (n 26 / 153) · z -0.3 | yok | %66.7 / %63.3 (n 7 / 67) | -3.3 | %51.3 / %50.2 (n 42 / 231) | -1.0 | geçmedi |
| N36 Ters yönde yakın sinyal (24 saat) | %81.5 / %58.8 (n 29 / 150) · z +2.2 | var | %85.7 / %61.0 (n 8 / 66) | +24.7 | %63.6 / %48.3 (n 34 / 239) | +15.3 | **geçti** |
| N37 Haftalık trend lehte | %63.2 / %62.4 (n 72 / 107) · z +0.1 | var | %60.6 / %66.7 (n 36 / 38) | -6.1 | %52.2 / %48.1 (n 152 / 121) | +4.1 | geçmedi |
| N38 Yüksek 30 günlük oynaklık | %68.8 / %60.0 (n 54 / 125) · z +1.0 | var | %62.5 / %63.8 (n 9 / 65) | -1.3 | %50.8 / %49.2 (n 205 / 68) | +1.7 | geçmedi |
| N39 Düşük 30 günlük oynaklık | %62.0 / %63.0 (n 54 / 125) · z -0.1 | yok | %66.7 / %61.5 (n 32 / 42) | -5.1 | %47.4 / %50.7 (n 24 / 249) | +3.3 | geçmedi |
| N40 Hacim patlaması | %46.2 / %68.1 (n 54 / 125) · z -2.5 | yok | %80.0 / %56.5 (n 25 / 49) | -23.5 | %54.7 / %49.2 (n 74 / 199) | -5.5 | geçmedi |

Elemeden geçen: N36.

## N-25 yalnız v1 ve M1 Pazartesi'ye mi? (B işlemleri, fitil ≥ %50 / değil)

| kurulum | eski veri: fitilli | fitilsiz | keşif: fitilli / fitilsiz | son yıl: fitilli / fitilsiz |
|---|---|---|---|---|
| v1 | 13 · %38.5 · -0.8R | 30 · %36.7 · -2.5R | 16 · %31.2 · -1.2R / 31 · %74.2 · +22.8R | 9 · %66.7 · +6.0R / 13 · %69.2 · +15.4R |
| M1 Pazartesi | 44 · %41.2 · -3.9R | 68 · %56.4 · +12.0R | 15 · %16.7 · -2.8R / 40 · %52.6 · +5.3R | 5 · %0.0 · -0.3R / 14 · %85.7 · +2.5R |
| H | 9 · %11.1 · -5.5R | 33 · %51.5 · +4.6R | 9 · %66.7 · +9.2R / 41 · %58.5 · +15.2R | 2 · %50.0 · -0.7R / 19 · %61.1 · +14.3R |
| HL | 3 · %66.7 · +4.7R | 16 · %43.8 · +7.8R | 2 · %50.0 · -0.6R / 6 · %66.7 · +4.4R | 2 · %0.0 · -2.1R / 8 · %62.5 · +4.3R |
| M2 golden | 37 · %45.9 · -3.4R | 118 · %54.2 · +4.2R | 7 · %71.4 · +3.3R / 56 · %60.7 · +12.3R | 4 · %50.0 · -2.5R / 16 · %56.2 · +1.2R |
