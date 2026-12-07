# Ahmet için güncelleme (26 Kasım, öğlen): IQ geri alındı, 4.4 puanlaması değişti

Aykut'tan. Sabah gönderdiğim paketten (`AInvest-Ahmet-paketi-2026-11-26.zip`) sonra iki şey değişti.

## 1. IQ: v2.1 geri alındı, aktif sürüm v2

- **Commit:** `6d6e75a` ("revert: IQ v2.1 and income 0 …"). IQ ve Finance, 25 Kas 20:00 öncesiyle birebir aynı.
- **Testler:** IQ 102, Finance 46, Gateway 44.
- **Neden:** senin IQ v3'ün bu işi zaten çözmüştür diye düşündüm. Senin v3'ün esas olsun.
- **v2.1 migration'larını çalıştırdıysan** (`bfed8c9`'ı çekip `dotnet ef database update` yaptıysan) veritabanını elle indir: paketteki `iq-v2.1-geri-alma/IQ-DEGISIKLIKLERI-VE-GERI-ALMA.md`, bölüm 3.1. `sqlcmd`'ye `-I` ekle. EF bunu kendisi yapmaz, çünkü geri alma commit'inde migration dosyaları yok.
- **v2'nin bilinen açıkları** (v3'ün bunları kapatıyor mu, bak):

  | Profil | v2'de skor |
  |---|---|
  | 9,9 milyon servet | 58 (10 milyon 100) |
  | 999.999 gelir | 33 (1 milyon 100) |
  | 99 milyon borç | **75 HIGH** |
  | 50 bin gelir, 2 milyon borç | 53 MEDIUM |
  | Gelir 0 | kabul edilmiyor |

  Kapatmıyorsa v2.1 yamaları pakette.
- **Kalanlar isteğe bağlı ve zararsız:** şemadaki `adjustment`, AI'ın bunu tanıması, Portfolio'nun tabanları tanıması. IQ göndermedikçe hiçbir şey değişmez.

## 2. 4.4 onay puanlaması değişti (Aykut'un kararı)

Eski yöntemde puan "onay varken çalışma oranı − onay yokken oranı" farkından geliyordu. Bu yöntem yüksek oranlı ama az görülen kuralları ve üst dilimleri öldürüyordu; örneğin Butterfly üst dilimlerde %100 tutup 0 puan alıyordu. Yeni yöntemde **puan yalnız kuralın kendi başarısından** geliyor.

- **"Çalıştı":** fiyat tepeyi (dipte dibi) **hiç geçmeden**, tepeden en az şu kadar döner (o dilimin 40 mumu içinde; 1w 26, 1M 12):

  | | 15m–2h (LTF) | 4h | 6h | 12h | 1d | 3d | 1w | 1M |
  |---|---|---|---|---|---|---|---|---|
  | BTC | %2 | %4 | %5 | %7 | %10 | %20 | %27 | %60 |
  | Altın | %1,5 | %3 | %4 | %5 | %8 | %15 | %18 | %30 |
  | S&P | %1,5 | %3 | %4 | %5,5 | %8 | %14 | %18 | %40 |

  4h'den yukarısı, bir tepenin 4h'deki sınıra ulaştığı sıklıkta ulaştığı hareket. Sabit %4'te BTC'nin günlük tepelerinin %96'sı "çalışıyordu", kurallar ayırt edilemiyordu.
- **Kalite** = Wilson alt sınırı (%80 güven) ile oranın 0,8 katının büyüğü. En az 5 örnek ve en az %51; yoksa 0.
  - Örnek: 5'te 5 → %80; 5'te 4 → %64; 55'te 55 → %97.
- **Puan:** 100'ün **70'i HTF'ye (4h+)**, **30'u LTF'ye (15m–2h)**, kaliteyle orantılı. Her kategorinin iki taraftaki en iyi kuralı aynı anda gelirse toplam 100 eder.
  - Bir tepede her kategori bir tarafta yalnız en iyi dilimiyle sayılır; aynı taraftaki ek dilimler en çok +%10 ekler. Örneğin 15m + 30m uyumsuzluk az ekler, 15m + 4h uyumsuzluk çok ekler.
  - Tek kategori yine işlem açmaz.
  - "Elliott her zaman en yüksek" kuralı kalktı; artık oran belirliyor.
- **Kod:**
  - `signals/scoring/confirm.py`: `need()`, `NEED_LTF`, `NEED_HTF`, `ROOM = 0`.
  - `signals/scoring/confirm_report.py`: `quality()`; puanlar; rapor `signals/rules/confirmations.html`.
  - `signals/live/score.py`: puanlayıcı.
  - `signals/live/fit.py`: `table_of()`.
  - Testler: `tests/test_market.py`; pytest 686/686.
- **`table.json` biçimi değişti:** `quality` yerine `points` (dilim → kural → puan) var. `weights` artık "kategorinin en çok ekleyebileceği" anlamına geliyor. `/api/portfolio/market/view` aynı alanları (`weights`, `limits`, `evidence`, `base`) dönmeye devam ediyor, **ön yüzün etkilenmez.**

**İlk sonuçlar**
- **BTC:**
  - Elliott 1d "4. dalga sonu" 72 kezde 51 tuttu (%71), 5,6 puan. Elliott 4h "5. dalga uzayan" 25'te 20 (%80), 6,0 puan.
  - İşlem eşikleri SCALP 33,5 / SCALP_SWING 37,7 / SWING 41,3.
  - Son %30'da hâlâ kazanç kanıtı yok: SCALP 657 işlem −0,32R, SWING 157 işlem −0,08R. Bu yüzden 4.4 ekranda yine "Hazırlanıyor".
- **Altın ve S&P: hiçbir kural puan almadı.** Tepe hiç geçilmeden %1,5 altın için çok zor; 15m tepelerinin yalnız %3'ü bunu yapıyor. Sınırları oynaklığa göre küçültüp küçültmeyeceğime karar vereceğim. O zamana kadar altın ve S&P'de 4.4 işlem açmaz.

**Henüz yapılmadı (okulda devam edeceğim):**
- Altın ve S&P sınırlarına karar.
- Kasa provası: `replay.json` ve `year.json` hâlâ eski puanlamayla, yani `/market/backtest` eski sonucu gösteriyor.
- Galerinin yeni tanımla üretilmesi.
- Motorun yeni tabloyla yeniden başlatılması.

## 3. Hatırlatma

- **Portföy ekranları:** `apps/web-react/portfolio.html`. Sıra: kayıt → profil → IQ + Koç → portföy → piyasa. Portföy seçimi kaydedilmeden piyasa açılmıyor.
- **Panel ve Asistan sekmelerin hâlâ GitHub'da yok:** son push'un 24 Kas 13:45. Push edersen birleştiririz.
