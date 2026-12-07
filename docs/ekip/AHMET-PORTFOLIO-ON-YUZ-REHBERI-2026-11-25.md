# Ahmet için: Portfolio 4.1–4.4 (25 Kasım 2026 gecesi)

Aykut. Dal: `faz5/portfolio-service` (`main` ve senin AI dalın içinde). 4.1–4.3 **çalışan ve uçtan uca denenmiş kod**; 4.4 ekranda **"Hazırlanıyor"**.

## 0. Gece yapılan ön yüz (26 Kasım, Aykut + Claude)
Sen uyurken Portfolio ve 4.4 ekranlarını **senin tasarımına bakarak** (25 Kasım ekran kaydın) yazdık. Senin dosyalarına **hiç dokunulmadı**; her şey yeni bir klasörde:
- `apps/web-react/portfolio.html` → `http://localhost:5173/portfolio.html` (kendi girişiyle tek başına çalışır)
- `apps/web-react/src/portfolio/`: `PortfolioPage`, `MarketPage`, `PanelPage` (IQ + koç), `ProfilePage`, `TradeDetail`, `charts`, `api.ts`, `portfolio.css` (hepsi `.pf` altında, senin stilinle çakışmaz)

**Kendi uygulamana takmak için:** `<div className="pf"><PortfolioPage api={api} onOpenMarket={...} onOpenProfile={...} /></div>` ve `MarketPage`; `api`, `PortfolioApi` arayüzü (`api.ts`): `userId`, `email`, `get`, `send`, `raw`. Kendi token/yenileme kodunla 20 satırlık bir sarmalayıcı yeter. İstersen tamamen kendi bileşenlerinle değiştir; uçlar aşağıda.
Gerçek servislerle uçtan uca denendi (kayıt → profil → IQ → portföy 4.1/4.2/4.3 → eski öneri uyarısı → piyasa). `npm run build` ve `npm run lint` temiz.

**Senin videodan gördüğüm:** sende IQ **skor kuralları v3** (nakit rezervi 30, taksit/gelir 25, net borç 10, tasarruf 30, sabır 5). Push etmedin; Portfolio v2 ile çalışıyor. v3'te acil fon ayı gider + taksit üzerinden mi? Öyleyse `services/allocation.py`'deki rezerv tanımını da eşitleyelim. `PanelPage` v2 dışındaki faktörleri yalnız puanla gösteriyor (maksimumu bilmiyor).

## 0b. Önce bunlar
1. **IQ değişikliğin GitHub'da görünmüyor.** 24 Kasım 13:45'ten sonra senden commit yok; IQ klasöründe sana ait tek değişiklik `BatchScorer`. Değiştirdiysen bir dala push et, sonra bir daha deneyelim.
   Portfolio, IQ'dan yalnız şunları okur: `score`, `segment`, `factorBreakdown.appliedRule`, `factorBreakdown.version`, `resultVersion`, `updatedAt` / `createdAt`. Bunlar aynı kalırsa bir şey bozulmaz.
   **Bozulacaklar:** segment sınırları ya da adları değişirse (risk tavanı), `VERY_HIGH_INCOME` / `VERY_HIGH_WEALTH` adları değişirse, rezerv tanımı (nakit + yatırımın %50'si) değişirse (Portfolio'da `services/allocation.py` aynı tanımı kullanıyor). Eşik değiştiyse `scoring_rule_versions`'a yeni sürüm gerekir, yoksa `ScoringRuleDocumentTests` kırmızı olur.
2. **Senden beklenen:** ön yüzün tamamı (4.1–4.4 ekranları), AI'daki 6 değişiklik (bölüm 6; yenisi işlem anlatımı), şema taslağına onay (bölüm 7). Dalı çektikten sonra `alembic upgrade head` (yeni: **0004**).
3. **Görüşme paylaşımı (26 Kasım):** IQ tablosu ve YÖK sende; Portfolio, risk segmentinin kaldırılması ve backtestler Aykut'ta.

## 1. Ne denendi
- 668 pytest geçti.
- Gerçek Postgres + SQL Server + Identity + Finance + IQ + Gateway ile, 8 demo hesapla **1.286 kontrol, 0 hata**: bütün seçenek × risk birleşimleri, toplam %100, tutarlar kuruşu kuruşuna, kilitli risk 400, başkasının verisi 403, token yok 401, profilsiz hesap 404, IQ yeniden hesaplanınca `stale: true`, `AINVEST` önerisi 409.
- IQ kapalıyken 502 (4–6 sn). `options` ~0,7 sn, `latest` ~0,4 sn.
- **Denenmeyen:** React ve mobil ekranlar (henüz yok), `explain-portfolio` gerçek Portfolio verisiyle (bölüm 6'daki değişikliklerden sonra denenmeli).

## 2. Çalıştırma
```powershell
git fetch
git switch faz5/portfolio-service
cd services\portfolio-service
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\venv\Scripts\python.exe -m alembic upgrade head
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8084
```
Identity, IQ (5109), Finance (5293) ve Gateway (5000) açık olmalı. `portfolio_db` yoksa: CLAUDE.md 6.4.5b. Demo hesaplar: `python infra/seed/seed_demo_users.py` (8 hesap, login sınırı yüzünden ikinci çalıştırmada ~1 dk bekler). Hazır istekler: `services/portfolio-service/requests.http`.

Her istek gateway'den, kullanıcının token'ıyla; `{userId}` = token'daki `sub`. Bütün yanıtlar, **hatalar dahil**: `{ "data": …, "success": true|false, "message": "…" }`. `message` İngilizce; Türkçe ekranda durum kodundan (bölüm 4) metin göster.

## 3. Akış ve alanlar
1. `GET /api/portfolio/{userId}/options` → ekranı kur
2. `PUT /api/portfolio/{userId}/preferences` → seçimi kaydet
3. `POST /api/portfolio/{userId}/proposal` → öneriyi hesapla
4. `GET /api/portfolio/{userId}/latest` → sonraki girişlerde son öneri (`stale: true` ise "Bu öneri eski, yeniden hesapla")
5. `GET /api/portfolio/{userId}/preferences` → kayıtlı seçim (yoksa 404)

### options (data)
| Alan | Ekranda |
|---|---|
| `iqScore`, `segment`, `maxRisk` | `maxRisk` üstündeki risk seviyeleri **kilitli** |
| `investable.sharePercent / monthlyAmount / oneTimeAmount` | Yatırılabilir pay ve tutarlar. Ekranda **hesaplanmaz** |
| `options`, `unavailableOptions` | Dört kart; `unavailableOptions`'takiler (şimdilik `AINVEST`) tıklanmaz, "Hazırlanıyor" |
| `institutionStyleInfo[]` | 4.1 kartları: `label`, `description`, `source.name`, `source.period` |
| `assetInfo[]` | 4.2 ve 4.3 varlık listesi: `code`, `label` |
| `reasons[]` | Uyarılar (bölüm 5) |

4.1 kartlarının adları: `YAPIKREDI` "Mevduat temelli paket", `ISBANK` "Çok varlıklı fon sepeti", `ZIRAAT` "Aktif yönetilen değişken fon". Kurum adı yalnız **kaynak** satırında; logo yok.

### preferences (gövde)
```json
{ "option": "INSTITUTION", "riskLevel": "MEDIUM", "institutionStyle": "ISBANK" }
{ "option": "CUSTOM", "riskLevel": "MEDIUM", "focusAssets": ["GOLD", "NVDA"], "excludedAssets": ["BTC"] }
{ "option": "STANDARD", "riskLevel": "LOW", "excludedAssets": ["BTC"] }
```
Seçeneğe ait olmayan alan (ör. `INSTITUTION` ile `excludedAssets`) **400**. Boş alanı hiç gönderme.

### proposal / latest (data)
`allocations[]`: `asset`, `label` (ekran adı), `percent` (toplam 100), `amount` (aylık TL), `oneTimeAmount` (tek sefer TL). `source` yalnız 4.1'de dolu. `disclaimer` **her zaman** görünür. Tam şema: `contracts/schemas/portfolio-proposal.draft.schema.json`.

**Gerçek yanıttan örnek** (demo.high, `STANDARD`, `MEDIUM`): S&P 500 30,35 · Euro 16,67 · Altın 16,67 · TL mevduat 16,67 · Nvidia 11,06 · Bitcoin 8,58; aylık 5.800 TL, tek sefer 3.480 TL. Nvidia bugün eklendi; 4.3'te artık S&P, Nvidia ve Bitcoin var.

Pay 0 olabilir (ör. demo.medium: `RESERVE_FIRST`). O zaman yüzdeler yine gelir, tutarlar 0'dır: "Önce acil fon" mesajını göster, dağılımı bilgi olarak.

## 4. Durum kodları
| Kod | Ne zaman | Ekran |
|---|---|---|
| 400 | imkânsız seçim, kilitli risk, hatalı gövde | "Bu seçim yapılamıyor" (+ `message`) |
| 401 / 403 | token yok / başkasının verisi | giriş / "erişimin yok" |
| 404 | profil, IQ, seçim ya da öneri yok | boş durum: önce profil / IQ / seçim |
| 409 | `AINVEST` seçiliyken öneri istendi | "Hazırlanıyor" |
| 502 | IQ ya da Finance kapalı | "Servise ulaşılamıyor, tekrar dene" |

## 5. `reasons` kodları
| Kod | Metin önerisi |
|---|---|
| `RESERVE_FIRST` | Önce 3 aylık acil fonunu tamamla; şimdilik yatırılabilir pay 0 |
| `NO_MONTHLY_SURPLUS` | Aylık artan paran yok |
| `DEBT_FIRST` | Borcun nakit ve yatırımından fazla; önce borcu düşünmek daha mantıklı olabilir (yalnız uyarı) |
| `EXCLUDED_ASSET_REPLACED:BTC->SPX` | BTC'nin payı S&P 500'e geçti (aynı varlık için **birden çok satır** gelebilir: `BTC->SPX`, `BTC->NVDA`) |
| `FOCUS:GOLD` | Seçtiğin varlık |
| `RISK_CEILING_REACHED` | Riskli varlıkların toplamı seçtiğin risk seviyesinin sınırında |
| `PUBLISHED_ALLOCATION:ISBANK:2026-11` | Kurumun yayımladığı dağılım |

Bilmediğin kodu gösterme.

## 6. AI servisinde değişmesi gerekenler (senin kodun)
1. `services/portfolio.py` → `STYLE_TR`: "koruyucu / dengeli / agresif" **yanlış** (veri desteklemiyor). Yeni adlar yukarıda. **Kodlar aynı.**
2. `ASSETS_TR`'ye: `TRY_EQUITY` TL hisse, `FOREIGN_EQUITY` yabancı hisse, `EUROBOND` eurobond, `EQUITY` hisse, `CASH_REPO` nakit ve ters repo, `OTHER_FUNDS` diğer fon payları, `CONSERVATIVE_FUND` temkinli değişken fon. Ya da öneriden gelen `label`'ı kullan.
3. `_REASONS`'a yeni kodlar (bölüm 5).
4. Eski öneri kontrolü: `createdAt` yerine önerideki `stale` (IQ `resultVersion`'ına bakar).
5. Servis açıkken `.env`: `PORTFOLIO_SOURCE=gateway`.
6. **Yeni: sanal işlem anlatımı.** `GET /api/portfolio/market/trades/{id}` yanıtındaki `analysis` alanı: `facts` (sayıların tek kaynağı), `trader` (teknik metin), `standard` (herkes için sade metin). Öneri: `GET /ai/explain-trade/{id}?style=trader|standard`. Model yalnız bu metni yeniden cümleler; **sayı üretmez** (mevcut sayı kontrolü `facts` ile), geçemezse Portfolio'nun hazır metni gösterilir. Portfolio AI'ı çağırmaz. `evidence.proven` false iken "yeterli kanıt yok" cümlesi kalmalı.

## 7. Sözleşme onayı
`contracts/schemas/portfolio-proposal.draft.schema.json` değişti; yeni alanların hepsi isteğe bağlı. PR'da onayın gerekiyor.

## 8. 4.4 (menüde şimdilik "Hazırlanıyor")
Motor, defter ve API hazır; ama kazandırdığına dair **kanıt yok** (geçmiş prova, BTC sınav dönemi: 1.000 $ → 784 $, karıştırılmış fiyatta 779 $). Ekranı yaz, ama kullanıcıya öneri diye açma; **"Sanal işlem defteri"** olarak gösterilebilir.

| Uç (GET) | Ne verir |
|---|---|
| `/api/portfolio/market/view` | varlık başına son tarama, açık işlemler, sınırlar |
| `/api/portfolio/market/trades?asset=BTC&status=OPEN\|CLOSED` | defter (yeniden eskiye) |
| `/api/portfolio/market/trades/{id}` | tek işlem: `events[]`, `confirmations`, `analysis` |
| `/api/portfolio/market/account` | sanal kasa (IQ 50, 1.000 $): `balance`, `openPnlUsd`, `equity`, `percent`, `won`, `lost`, `openTrades` |
| `/api/portfolio/market/missed` | motor kapalıyken oluşan, açılmamış işlemler ve "açılsaydı ne olurdu" |
| `/api/portfolio/market/backtest` ve `/market/backtest/{id}` | son 1 yılın provası: varlık başına ve üçü tek kasada, işlemler |
| `/api/portfolio/market/performance` | istatistik: `winRate`, `averageR`, `profitFactor`, seriler, `byKind`, `byDirection`, `byExit`, `byCategory`, `byRule` |
| `/api/portfolio/{userId}/market-plan` | açık işlemler + **bu kullanıcının** büyüklüğü (`marginPercent`, `leverage`, `notionalPercent`, `riskPercent`) |

**Bir işlemin alanları:** `asset`, `direction`, `kind` (SCALP / SCALP_SWING / SWING), `status` (OPEN / PARTIAL / CLOSED), `openedAtTsi`, `closedAtTsi`, `durationHours`, `entry`, `leverage`, `stop`, `stopPercent`, `stopNow`, `stopAtEntry`, `steps[]` (plan: `zone`, `price`, `units`), `fib`, `unitsLeft`, `marginUsd`, `marginPercent`, `notionalUsd`, `balanceBefore`, `balanceAfter`, `takeProfits[]` (`zone`, `price`, `units`, `atTsi`, `pnlUsd`), `stopped` (`zone` = STOP ya da ENTRY_STOP, `price`, `pnlUsd`), `exitReason`, `pnlUsd`, `roiPercent` (teminata göre), `resultR`, `openPnlUsd`, `maxProfit`, `maxLoss`, `score`, `triggerFrame`, `trigger`, `categories`, `evidence`. `confirmations` ve `events` yalnız tek işlem ucunda.

**Bölge adları:** `HALF` ve `HALF_AT_…` = yarı kâr (stop girişe çekilir), `SCALP_TP`, `TP1`–`TP3`, `MARKET_SELL`, `TREND_1.272` … `TREND_5.618`, `STOP`, `ENTRY_STOP` (girişteki stop: yarı kâr alındıktan sonra; işlem zararda sayılmaz). Tek işlem ucunda `events[].name` Türkçe adı verir.

**Kurallar:** "Sanal işlem" etiketi ve `disclaimer` sabit; `evidence.proven` false ise "yeterli kanıt yok"; `status: NO_VIEW` hata değildir. Canlı defter şu an boş (kasa 1.000 $). Dolması için canlı döngü açık olmalı: `.\venv\Scripts\python.exe -m signals.live.run` (ayrı terminal, internet ve Postgres ister).

**Backtest paketi:** `AInvest-4.4-guncelleme-2026-11-25.zip` (29 MB). Önceki paketteki `2-backtest`, `3-galeri`, `4-ham-adaylar` klasörlerinin yerine geçer; öncekinde "RSI gösterge etiketi" geleceğe bakıyordu, o oranları kullanma.

## 9. Ayrıntılı belgeler (PDF)
`AInvest-1-Portfolio-4.1-4.2-4.3.pdf` (hesap ve kaynaklar) · `AInvest-2-Onay-motoru-4.4.pdf` · `AInvest-3-Puanlama-4.4.pdf`

Tarayıcıda: `TRADE-MEKANIZMASI-4.4-2026-11-25.html` (adım adım), `SANAL-ISLEM-DEFTERI-2026-11-25.html` (geçmiş provanın 301 işlemi; 4.4 ekranı için örnek veri olarak da kullanılabilir), `AInvest-sanal-islemler-BTC.csv`.
