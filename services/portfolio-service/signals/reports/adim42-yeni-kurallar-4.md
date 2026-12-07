# Adım 42: araştırma kuralları N-41 … N-52, tek tek (üç sınav)

Kurallar `signals/rules/RESEARCH_RULES.md` (dördüncü tur, sonuçlardan önce yazıldı). İşlemler: bugünkü araştırma algoritması (E; işlemler C ile aynı, N-36 yalnız büyüklüğü değiştiriyor), 2020'den bugüne. Eşik ve iyi taraf yalnız keşiften (son 3 yılın ilk 2'si). Geçmek için üçü birden: keşifte |z| ≥ 1,5; son yılda aynı tarafta ≥ 5 puan; eski veride (01.09.2020 – 26.11.2023) aynı tarafta ≥ 3 puan. Kazanma = sonuçlanan işlemler (|R| > 0,1).

Algoritma: eski veri 273 · %50.4 · +24.6R; keşif 179 · %62.7 · +64.1R; son yıl 74 · %63.6 · +38.8R.

| kural | keşif: var / yok · z | iyi taraf | son yıl: var / yok | fark | eski veri: var / yok | fark | eleme |
|---|---|---|---|---|---|---|---|
| N41 4h RSI uçta | %65.1 / %61.7 (n 54 / 125) · z +0.4 | var | %64.7 / %63.3 (n 21 / 53) | +1.4 | %52.3 / %49.4 (n 99 / 174) | +3.0 | geçmedi |
| N42 1d RSI uçta | %69.6 / %59.8 (n 54 / 125) · z +1.2 | var | %63.2 / %63.8 (n 22 / 52) | -0.7 | %45.4 / %53.7 (n 110 / 163) | -8.4 | geçmedi |
| N43 Yuvarlak sayı | %63.9 / %61.6 (n 81 / 98) · z +0.3 | var | %60.7 / %65.8 (n 32 / 42) | -5.1 | %57.1 / %48.4 (n 60 / 213) | +8.7 | geçmedi |
| N44 Ay dönümü | %61.5 / %62.8 (n 16 / 163) · z -0.1 | yok | %60.0 / %64.3 (n 11 / 63) | +4.3 | %51.6 / %50.2 (n 34 / 239) | -1.4 | geçmedi |
| N45 OI'siz ters hareket (4 saat) | %53.4 / %68.0 (n 69 / 110) · z -1.8 | yok | %73.9 / %58.1 (n 26 / 48) | -15.8 | %52.4 / %48.9 (n 117 / 156) | -3.5 | geçmedi |
| N46 Sönen hacim (4 saat) | %61.4 / %63.2 (n 50 / 129) · z -0.2 | yok | %50.0 / %66.1 (n 10 / 64) | +16.1 | %53.7 / %49.2 (n 75 / 198) | -4.6 | geçmedi |
| N47 Sinyal mumunda akış lehte | %65.5 / %55.6 (n 122 / 57) · z +1.2 | var | %66.0 / %56.2 (n 53 / 21) | +9.8 | %46.5 / %57.5 (n 165 / 108) | -11.0 | geçmedi |
| N48 İkinci test (72 saat) | %58.8 / %63.1 (n 22 / 157) · z -0.3 | yok | %60.0 / %63.9 (n 6 / 68) | +3.9 | %80.0 / %49.8 (n 6 / 267) | -30.2 | geçmedi |
| N49 Gün kapanışı (21–24 UTC) | %70.0 / %62.2 (n 13 / 166) · z +0.5 | var | %40.0 / %65.6 (n 5 / 69) | -25.6 | %40.0 / %50.9 (n 12 / 261) | -10.9 | geçmedi |
| N50 Kurulum sıcak (son 5'te ≥ 3) | %60.5 / %69.2 (n 138 / 41) · z -1.0 | yok | %61.7 / %68.4 (n 52 / 22) | +6.7 | %48.7 / %52.0 (n 138 / 135) | +3.3 | geçmedi |
| N51 OI birikimi (24 saat) | %62.5 / %62.7 (n 54 / 125) · z -0.0 | yok | %76.5 / %59.2 (n 20 / 54) | -17.3 | %59.2 / %46.4 (n 83 / 190) | -12.8 | geçmedi |
| N52 200 günlük ortalamadan uzak | %68.8 / %60.0 (n 54 / 125) · z +1.0 | var | %100.0 / %61.9 (n 3 / 71) | +38.1 | %51.7 / %49.7 (n 96 / 177) | +2.0 | geçmedi |

Elemeden geçen: yok.
