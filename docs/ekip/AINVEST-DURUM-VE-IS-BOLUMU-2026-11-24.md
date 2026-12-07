# AInvest: durum, iş bölümü ve çakışma haritası

**Tarih:** 24 Kasım 2026 · **Hazırlayan:** Aykut · **Kime:** Ahmet
**Amaç:** Şu ana kadar ne yapıldı, kim neyin sahibi, hangi dosyalara kim dokunmuyor, ön yüzde (React) ne yapılacak.

> Bu belge `CLAUDE.md`'nin iş bölümü kısmını **günceller**. İkisi çelişirse bu belge geçerli.
> Bölüm 6'daki API taslakları **henüz kodlanmadı** ve senin onayın olmadan kesinleşmez (`contracts/` çift onay kuralı).

## İçindekiler
1. [Tek sayfada özet](#1-tek-sayfada-özet)
2. [Kim neyin sahibi](#2-kim-neyin-sahibi)
3. [Şu ana kadar yapılanlar](#3-şu-ana-kadar-yapılanlar)
4. [4.4 nedir, nerede, ne söyleyebilir](#4-44-nedir-nerede-ne-söyleyebilir)
5. [Ön yüz: ekran ekran ne yapılacak](#5-ön-yüz-ekran-ekran-ne-yapılacak)
6. [Portfolio ve 4.4 API taslağı](#6-portfolio-ve-44-api-taslağı)
7. [AI servisinin Portfolio ve 4.4 ile ilişkisi](#7-ai-servisinin-portfolio-ve-44-ile-ilişkisi)
8. [Çakışma haritası](#8-çakışma-haritası)
9. [Senin iş listen](#9-senin-iş-listen)
10. [Kurulum ve geçiş adımları](#10-kurulum-ve-geçiş-adımları)
11. [Birlikte karar vereceklerimiz](#11-birlikte-karar-vereceklerimiz)

---

## 1. Tek sayfada özet

- **Portfolio Service (4.1, 4.2, 4.3) Aykut'un. 4.4 modülü (AInvest'in kendi piyasa görüşü ve onay-algo sistemi) Aykut'un.** İkisi de `services/portfolio-service` içinde.
- **AI servisi ve React web ön yüzünün tamamı Ahmet'in.** Önceden Aykut'ta görünen "web'de skor dökümü + trend grafiği" de sana geçti.
- **Ön yüzde görünmesi zorunlu akış:**

```
Giriş → Profil → IQ skoru → AI açıklaması (Koç) → PORTFOLIO (seçenek, risk, dağılım) → 4.4 AInvest görüşü (plan ve sanal işlemler)
                 └── Aykut ─┘   └──── Ahmet ────┘   └──────────────── servis Aykut, ekran Ahmet ───────────────────────┘
```

- Portfolio Service bugün **iskelet** (health, veritabanı bağlantısı, gateway route'ları). Dağılım endpoint'leri yok. Ekranlara **sahte veriyle** başlayabilirsin (Bölüm 6).
- 4.4'te kural toplama sürüyor. Gerçek emir **gönderilmeyecek**: sistem, elimizdeki verinin üstünde **sanal işlem** açıp kapatacak, ekranda bunlar gösterilecek.
- Danışman görüşmesi: **26 Kasım Perşembe öğlen.**

---

## 2. Kim neyin sahibi

| Parça | Sahibi | Not |
|---|---|---|
| Edge Gateway | Aykut | Yeni route gerekirse bana yaz, ben eklerim |
| Identity, Finance Profile, Financial IQ | Aykut | |
| Market Data | Aykut | |
| **Portfolio Service: 4.1 kurum tarzı, 4.2 kendi seçimi, 4.3 standart sepet** | **Aykut** | Bütün sayılar burada, kodda hesaplanır |
| **4.4 AInvest görüşü: kurallar, backtest, onay puanı, plan, sanal işlem defteri** | **Aykut** | `services/portfolio-service/signals/` |
| Mobil (React Native) | Aykut | Değişirse ayrıca konuşuruz |
| **AI servisi (Koç, Asistan, tool-calling, RAG, istem güvenliği, duygu analizi)** | **Ahmet** | |
| **React web ön yüzünün tamamı** | **Ahmet** | Login, profil, IQ, döküm, trend, Koç, **Portfolio ekranları, 4.4 ekranları** |
| Notification, Django Ops, Docker + CI | Ahmet | |
| Kafka event şemaları (`contracts/events/`) | **İkimiz** | Klasör hâlâ boş |
| API sözleşmeleri (`contracts/`) | **İkimiz** | Çift onay |

**Eski plandan değişenler**

| Konu | Eskiden | Şimdi |
|---|---|---|
| Web'de skor dökümü + trend grafiği | Aykut | **Ahmet** |
| Portföy dağılımı hesabı | Ahmet'in AI fazındaydı ("3 çıktı modu") | **Aykut**, Portfolio Service. AI sadece açıklar |
| 4.4 sinyal / öneri mantığı | Net değildi | **Aykut**. AI piyasa tahmini ya da sinyal **üretmez** |
| Portfolio ve 4.4 ekranları | Net değildi | **Ahmet** |

---

## 3. Şu ana kadar yapılanlar

### 3.1 `main` dalında olanlar (`35de448`, 23 Kasım)

| Servis | Durum |
|---|---|
| **Identity** (Spring, 8081) | Kayıt, giriş, refresh token rotation, girdi doğrulama, güvenlik olay logu |
| **Edge Gateway** (YARP, 5000) | JWT, BOLA (başkasının `userId`'si → 403), login ve `/ai` istek sınırı, CORS (`http://localhost:5173`), correlation id |
| **Finance Profile** (.NET, 5293) | Profil CRUD, IQ çağrısı (Polly), borç ödeme planı |
| **Financial IQ** (.NET + SQL Server, 5109) | **Scoring v2:** 5 faktör (25/25/25/15/10), 3 özel kural, geçmiş ve trend, stored procedure'ler, filtered index, rowversion, recursive CTE, `scoring_rule_versions` |
| **Market Data** (Spring, 8082) | Sadece kur endpoint'i + Resilience4j |
| **AI Explanation** (FastAPI, 8001) | **Şablon metin** (LLM yok). Faz 3'te tamamen senin |
| **React web** (5173) | Tek sayfalık form + skor + açıklama. Login yok, gateway'e gitmiyor |
| **Mobil** (Expo) | Giriş, profil, skor, kural kartı, döküm, AI açıklaması; sadece gateway üzerinden |

Senin için hazır olanlar: `contracts/schemas/factor-breakdown.v2.schema.json`, `contracts/schemas/portfolio-proposal.draft.schema.json`, 8 demo hesap (`infra/seed/seed_demo_users.py`, şifre script'te).

### 3.2 `faz5/portfolio-service` dalında olanlar (push'lu, `main`'e **merge edilmedi**)

| Parça | Durum |
|---|---|
| Portfolio Service iskeleti | FastAPI, `GET /health`, `GET /health/db-check`, `portfolio_db` (Alembic), `X-User-Id` kontrolü, ortak yanıt zarfı |
| Gateway route'ları | `/api/portfolio/{userId}/**` (kendi verisi), `GET /api/portfolio/market/**` (giriş yapmış herkese aynı) |
| 4.4 veri katmanı | BTC (Binance, 15 dk – 1 gün, 2017'den), altın ve S&P vadelileri (Yahoo), BTC açık pozisyon ve funding; kirli mumlar ayıklanıyor |
| 4.4 kural listeleri | Elliott, harmonik, Fibonacci, price action, smart money, profesyonel, portal bakışı, risk, kitaplar: hepsi **numaralı** |
| 4.4 tespit kodu ve görseller | Kuralların bir kısmı kodda (henüz ortak tarayıcıya bağlı değil); risk dışındaki aileler için çizim + gerçek grafik örnekleri (`signals/rules/*-visuals.html`) |
| 4.4 backtest motoru v0 | Ücret dahil, rastgele giriş ve al-tut ile karşılaştırmalı, kalibrasyon / dokunulmamış test ayrımı |
| Testler | 174 geçiyor (24 Kasım) |

> Bu dalın geçmişi 24 Kasım'da **yeniden yazıldı** (force push). Daha önce çektiysen Bölüm 10'daki adımı uygula.

### 3.3 Henüz olmayanlar
- Portfolio'nun dağılım, tercih ve risk endpoint'leri; 4.4'ün API'si, onay puanı ve sanal işlem defteri
- React login, gateway'e geçiş, skor dökümü, trend, Portfolio ve 4.4 ekranları
- LLM, tool-calling, RAG
- Kafka, Redis, Couchbase kullanan kod; event şemaları; Dockerfile'lar; CI
- Uzak depoda senin commit'in görünmüyor. BatchScorer, `InternalsVisibleTo` ve AI istek/yanıt biçimi sende duruyorsa PR açman lazım

---

## 4. 4.4 nedir, nerede, ne söyleyebilir

**Ne:** Kullanıcının "AInvest ne düşünüyor?" seçeneği. Kural tabanlı bir **onay algoritması**. LLM ya da makine öğrenmesi yok.

**Boru hattı**

```
Mum verisi → Kural tespiti → Onay puanı (backtest'ten) → Koşullu plan → Sanal işlem → Sonuç defteri
            (numaralı kural)                               (giriş bölgesi, stop, hedef, geçersizlik)
```

- **HTF** = 1W, 1D, 4h (yön ve bölge). **LTF** = 1h ve altı (giriş onayı).
- **Varlıklar:** BTC, altın, S&P 500. Bütün fiyatlar USD, zamanlar UTC.
- **Çıktı:** "al/sat" değil **koşullu plan**. Örnek cümle: *"Altın 4.300 bölgesine gelirse ve 1 saatlikte dönüş onayı oluşursa short aranır; 4.360 üstünde plan geçersiz."* (rakamlar örnek)

**Şu ana kadarki ölçüm (abartmıyoruz)**
- v0 backtest: **802 benzersiz kurulum**; mekanik kurallar rastgele girişten anlamlı biçimde iyi **değil**.
- Ölçtüğümüz kuralların hiçbiri **tek başına** yazı-turadan net ayrılmıyor.
- Tek belirgin aday: BTC'de haftalık aralık 4 saatlik kapanışla kırılınca devam etme (%62 / yazı-tura %50, n = 168). **Yalnız kalibrasyon döneminde; test döneminde doğrulanmadı.** Altın ve S&P'de yok.
- Kitap kurallarının (BK-…) backtest'i yapılmadı. 11 kitabın bir kısmı da henüz yarım okundu; eksikler tamamlanıyor.

**Ekrana etkisi:** Başarı oranı gösterilen her yerde **örnek sayısı**, **%95 aralık** ve **rastgele karşılığı** da görünür. Kanıt yetersizse ekranda "yeterli kanıt yok" yazar. "Kazandırır" gibi ifade kullanılmaz.

---

## 5. Ön yüz: ekran ekran ne yapılacak

Hepsi **tek adrese** gider: `http://localhost:5000` (gateway). Token mantığı için örnek: `apps/mobile/src/api/authorizedRequest.ts` (401 gelince bir kez refresh, aynı anda tek refresh).

| # | Ekran | Veri | Bugün hazır mı |
|---|---|---|---|
| 1 | Kayıt / giriş | `POST /auth/register`, `/auth/login`, `/auth/refresh` | ✅ |
| 2 | Profil formu | `GET/PUT /api/Profiles/{userId}` | ✅ |
| 3 | IQ skoru + 5 faktör dökümü + uyarılar + uygulanan kural | `POST /api/Profiles/{userId}/calculate-iq`, `GET /api/financial-iq/{userId}/latest` | ✅ |
| 4 | Skor geçmişi grafiği | `GET /api/financial-iq/{userId}/history?take=12` | ✅ |
| 5 | Borç ödeme planı (isteğe bağlı) | `GET /api/Profiles/{userId}/debt-payoff` | ✅ |
| 6 | **Koç açıklaması / Asistan** | `POST /ai/explain-financial-iq` + senin yeni uçların | Şablon metin |
| 7 | **Portfolio: seçenek ve risk seçimi** | Bölüm 6.1 | ❌ sahte veri |
| 8 | **Portfolio: öneri (dağılım, gerekçe)** | Bölüm 6.2 | ❌ sahte veri |
| 9 | **4.4 AInvest görüşü: plan kartları + grafik** | Bölüm 6.3 | ❌ sahte veri |
| 10 | **4.4 sanal işlemler ve performans** | Bölüm 6.4 | ❌ sahte veri |

### 5.1 Ekran 7: seçenek ve risk
- Dört kart: **4.1** Kurum tarzı, **4.2** Kendi seçimim, **4.3** Standart sepet, **4.4** AInvest görüşü.
- Risk seçici LOW / MEDIUM / HIGH. **IQ tavanının üstü kilitli** (LOW segment → en fazla LOW, MEDIUM → MEDIUM, HIGH → HIGH). Kilidin nedeni kısa metinle yazılır. "Sen HIGH diyorsun ama…" tarzı mesaj **yok**.
- 4.1'de yalnız metin kullanılır ("… tarzı"); **banka logosu ve markası kullanılmaz**.
- 4.2: odak varlıklar. 4.3: istenmeyen varlık çıkarılınca yerine alternatif gelir.
- Yatırılabilir pay **ekranda hesaplanmaz**, API'den gelir.

### 5.2 Ekran 8: öneri
- Dağılım tablosu + grafik (yüzde ve tutar API'den; toplam 100).
- `reasons` kodları okunur etikete çevrilir; uzun açıklama AI'dan (`/ai/explain-portfolio`, senin uç).
- `basedOn` son IQ'dan eskiyse **"Bu öneri eski, yeniden hesapla"** uyarısı.
- `disclaimer` her zaman görünür.

### 5.3 Ekran 9: 4.4 görüşü
- Varlık başına kart: yön, durum, onay puanı, giriş bölgesi, stop, hedefler, geçersizlik.
- Durumlar: `WAITING` (bölge bekleniyor), `IN_ZONE` (bölgede, onay aranıyor), `CONFIRMED` (onaylandı), `INVALIDATED` (iptal), `NO_VIEW` (görüş yok).
- Mum grafiği: giriş bölgesi kutu, stop ve hedef çizgi, kural işaretleri. Kütüphane seçimi senin (açık kaynak ve ücretsiz olsun).
- "Hangi kurallar sağlandı?" listesi: kural numarası + kısa adı + sağlandı / sağlanmadı.
- `NO_VIEW` bir hata **değildir**; normal ve sık görülecek durumdur.

### 5.4 Ekran 10: sanal işlemler
- Tablo: varlık, yön, açılış, kapanış, giriş, stop, çıkış, sonuç (R), kullanılan kurallar, sonuç nedeni.
- Özet: işlem sayısı, başarı, ortalama R, en büyük düşüş, en uzun kayıp serisi, **rastgele giriş ve al-tut karşılığı**.
- Üstte sabit etiket: **"Sanal işlem. Gerçek emir gönderilmez. Yatırım tavsiyesi değildir."**
- Backtest, replay ve ileri test sonuçları **ayrı sekmelerde**; karıştırılmaz.

### 5.5 Bütün ekranlar için kurallar
- Zamanlar API'den UTC gelir, ekranda Türkiye saati (UTC+3).
- Ekran **sayı hesaplamaz** (yuvarlama ve biçimlendirme hariç). Sayı eksikse "veri yok" yazar.
- Durumlar: yükleniyor, boş, hata, eski veri. Her ekranda dördü de olacak.

| Kod | Anlamı | Ekran |
|---|---|---|
| 401 | token bitti | refresh, olmazsa girişe dön |
| 403 | başkasının verisi | "Bu veriye erişimin yok" |
| 404 | kayıt yok | boş durum (hata değil) |
| 429 | istek sınırı | `Retry-After` kadar bekle |
| 502 / 503 | arkadaki servis kapalı | "Servise ulaşılamıyor, tekrar dene" |

---

## 6. Portfolio ve 4.4 API taslağı

**Durum: TASLAK, hiçbiri kodlanmadı.** Yalnız 6.2'nin şeması `contracts/schemas/portfolio-proposal.draft.schema.json` olarak var. Ekranlara bunlarla sahte veri kurabilirsin; alan adları **ikimizin onayıyla** kesinleşir.
Bütün yanıtlar ortak zarfta: `{ "data": …, "success": true, "message": "…" }`. **Aşağıdaki bütün rakamlar örnektir.**

### 6.1 Seçenekler ve tercih
`GET /api/portfolio/{userId}/options`
```json
{ "iqScore": 88, "segment": "HIGH", "maxRisk": "HIGH",
  "investable": { "sharePercent": 58, "monthlyAmount": 5800, "oneTimeAmount": 3480 },
  "options": ["INSTITUTION", "CUSTOM", "STANDARD", "AINVEST"],
  "institutionStyles": ["ZIRAAT", "ISBANK", "YAPIKREDI"],
  "assets": ["GOLD", "SPX", "BTC", "EUR", "TRY_DEPOSIT", "NVDA"] }
```
`PUT /api/portfolio/{userId}/preferences` → gövde: `option`, `riskLevel`, `institutionStyle?`, `focusAssets?`, `excludedAssets?`. Tavanın üstünde risk → **400**. IQ sonucu yok → **404**.

### 6.2 Öneri
`POST /api/portfolio/{userId}/proposal` (hesapla) ve `GET /api/portfolio/{userId}/latest` (son öneri, yoksa 404).
Yanıt: `portfolio-proposal.draft.schema.json` (örnek dosyanın içinde).

### 6.3 4.4 görüşü (herkese aynı, giriş yeter)
`GET /api/portfolio/market/view`
```json
{ "generatedAt": "2026-11-26T09:00:00Z", "dataUntil": "2026-11-26T08:00:00Z",
  "items": [
    { "asset": "GOLD", "timeframe": "4h", "direction": "SHORT", "status": "WAITING",
      "plan": { "zoneLow": 4290, "zoneHigh": 4310, "stop": 4360, "targets": [4230, 4170], "invalidation": "4h close above 4360" },
      "confirmation": { "score": 41, "threshold": 70, "enoughEvidence": false },
      "evidence": { "n": 24, "winRate": 0.46, "ci95": [0.28, 0.65], "randomWinRate": 0.42 },
      "rules": [ { "id": "FR-02", "name": "0.618-0.66 zone", "met": true }, { "id": "SM-30", "name": "LTF SFP", "met": false } ] },
    { "asset": "BTC", "timeframe": "4h", "direction": null, "status": "NO_VIEW",
      "plan": null, "confirmation": null, "evidence": null, "rules": [] } ],
  "disclaimer": "This is not investment advice." }
```
`GET /api/portfolio/market/{asset}/candles?timeframe=4h&limit=300` → `[ { "time", "open", "high", "low", "close", "volume" } ]` (grafik için)

### 6.4 Sanal işlemler
`GET /api/portfolio/market/trades?asset=&source=BACKTEST|REPLAY|FORWARD`
```json
{ "items": [
    { "id": "…", "source": "REPLAY", "asset": "BTC", "direction": "LONG",
      "openedAt": "2026-05-04T12:00:00Z", "entry": 61200, "stop": 59900, "target": 63800,
      "closedAt": "2026-05-06T04:00:00Z", "exit": 63800, "resultR": 1.9, "exitReason": "TARGET",
      "rules": ["PR-60", "SM-30"] } ] }
```
`GET /api/portfolio/market/performance?source=…`
```json
{ "source": "REPLAY", "n": 24, "winRate": 0.46, "ci95": [0.28, 0.65], "averageR": 0.05,
  "maxDrawdownR": 6.2, "longestLosingStreak": 5, "randomWinRate": 0.42, "randomAverageR": -0.04, "buyAndHoldPercent": 12.0 }
```
`exitReason`: `TARGET`, `STOP`, `TIME`, `INVALIDATED`.

---

## 7. AI servisinin Portfolio ve 4.4 ile ilişkisi

```
Portfolio Service  ──(gateway üzerinden okunur)──►  AI servisi  ──►  kullanıcıya cümle
  sayıları üretir                                    sayıları açıklar
```

- **Yön tek taraflı:** AI, Portfolio'yu okur. **Portfolio AI'ı hiç çağırmaz.**
- Tool önerileri: `get_portfolio_proposal` → `/api/portfolio/{userId}/latest`; `get_market_view` → `/api/portfolio/market/view`. İkisi de kullanıcının token'ıyla, gateway üzerinden.
- Açıklama ucu senin: `POST /ai/explain-portfolio`. 4.4 için `POST /ai/explain-market-view` (isteğe bağlı).

**AI'ın yapmayacakları**
1. Dağılım, yüzde, tutar, giriş, stop, hedef ya da onay puanı **üretmez ve değiştirmez**.
2. "Al", "sat", "kesin yükselir" demez; koşullu planı aktarır.
3. `NO_VIEW` ya da `enoughEvidence: false` ise **"görüş yok / kanıt yetersiz"** der, boşluğu doldurmaz.
4. `signals/` kodunu import etmez, `portfolio_db`'ye bağlanmaz.
5. Duygu analizi (senin) bir işlem sinyali değildir. 4.4 ileride filtre olarak isterse `market.sentiment.calculated.v1` event'iyle alırız; puanı nasıl kullanacağına 4.4 karar verir.

---

## 8. Çakışma haritası

### 8.1 Klasör sahipliği

| Yol | Yazan | Diğeri |
|---|---|---|
| `services/portfolio-service/**` | **Aykut** | Okur, dokunmaz |
| `services/edge-gateway/**`, `finance-profile-service/**`, `financial-iq-service/**`, `identity-service/**`, `market-data-service/**` | **Aykut** | Değişiklik gerekirse yazar |
| `services/ai-explanation-service/**`, `services/ai-rag-service/**` (yeni) | **Ahmet** | Okur, dokunmaz |
| `apps/web-react/**` | **Ahmet** | Dokunmaz |
| `apps/mobile/**` | **Aykut** | Dokunmaz |
| Notification, Django Ops, `.github/**`, Dockerfile'lar | **Ahmet** | |
| `contracts/**` | **İkisi** | Çift onaylı PR |
| `docker-compose.yml`, `infra/**`, kök `README.md`, `AInvest.slnx`, `docs/adr/**` | Ortak | Önce haber ver, küçük PR, aynı gün merge |
| `CLAUDE.md` | Git'e girmez | Aykut günceller, elden gönderir |

### 8.2 Asıl çakışma riskleri

| Risk | Kural |
|---|---|
| İki yerde portföy hesabı | Yalnız Portfolio Service. AI'da ve React'te hesap yok |
| İki yerde piyasa görüşü (LLM'in yorumu / 4.4) | Yalnız 4.4. LLM kendi görüşünü söylemez |
| Duygu skoru ile 4.4 onay puanı | İkisi ayrı alan, ayrı isim, ayrı servis |
| React'i ikimizin düzenlemesi | `apps/web-react` yalnız Ahmet |
| AI istek gövdesi | `{ score, segment, factorBreakdown? }`. Mobil de kullanıyor; kırma, yeni alan isteğe bağlı |
| Gateway'e iki kişinin route eklemesi | Route'u Aykut ekler; sen yol, metot ve yetki türünü yaz |
| ADR numarası | 0007'den başlıyor. Almadan önce söyle; **0012** istem güvenliği (Ahmet) |
| Port | AI 8001, Portfolio 8084, Notification 8083, React 5173 |
| Python ortamı | Her servisin kendi `venv` ve `requirements.txt`'i; ortak paket yok |
| Veritabanı | `ai_db` yalnız AI, `portfolio_db` yalnız Portfolio |
| Bellek (16 GB) | Ollama çalışırken Docker'da yalnız `postgres` |

### 8.3 Çalışma düzeni
- Dal adı `faz<N>/<konu>`; `main`'e doğrudan push yok.
- Gün içinde başkasının klasörüne dokunman gerekirse **önce mesaj**.
- Sözleşme değişikliği: mesaj → taslak → iki onay → kod.
- PR'ı olmayan iş "var" sayılmaz.

---

## 9. Senin iş listen

**A. Hemen**
1. `git pull` (`main`), migration'lar, demo hesaplar (Bölüm 10).
2. Yerelindeki işleri (BatchScorer, `InternalsVisibleTo`, AI istek/yanıt biçimi) dala koy, PR aç.
3. Bu belgeyi oku; Bölüm 6 alan adlarına ve Bölüm 11'e cevap yaz.

**B. Ön yüz (sıra önemli)**
1. React login + gateway'e geçiş (`.env` → `http://localhost:5000`, `userId` token'daki `sub`).
2. IQ dökümü, uyarılar, uygulanan kural, trend grafiği.
3. Koç açıklaması ekranı.
4. **Portfolio ekranları (7, 8)** sahte veriyle.
5. **4.4 ekranları (9, 10)** sahte veriyle.
6. Endpoint'ler geldikçe sahte veriyi değiştir. Bunun için veri katmanını ekrandan ayır (`src/api/portfolioApi.ts`, tek bir `USE_MOCK` ayarı).

**C. AI servisi**
1. `ai-rag-service` yapısı + Ollama adapter'ı.
2. Tool-calling: profil, son IQ, geçmiş; sonra portföy önerisi ve 4.4 görüşü.
3. Koç (IQ v2'ye göre), Asistan, istem güvenliği, pytest. RAG ve duygu analizi sonra.

**D. 26 Kasım görüşmesi için**
- Rapor Tablo 3.1 (v2 puanları), sabırsızlık ölçeği **1–5**, değerlendirmenin yeniden çalıştırılması.
- Yetişirse B1 + B2. Portfolio ve 4.4 ekranları görüşmeye yetişmeyebilir; yetişmezse taslak olarak anlatırız.

**Bitti ölçütleri (ön yüz)**
- ☐ Giriş → profil → IQ → Koç → Portfolio → 4.4 tıklanarak gezilebiliyor
- ☐ Kilitli risk seviyesi seçilemiyor, nedeni yazıyor
- ☐ Portfolio ve 4.4 ekranlarında React'in hesapladığı sayı yok
- ☐ `NO_VIEW`, eski öneri, 401, 403, 404, 429 ve 503 durumları gösteriliyor
- ☐ "Sanal işlem / yatırım tavsiyesi değildir" etiketi görünüyor
- ☐ `npm run build` ve `npm run lint` temiz

**Benim (Aykut) borcum sana**
- Portfolio endpoint'leri (6.1, 6.2) ve 4.4 endpoint'leri (6.3, 6.4); tarihlerini ayrıca yazacağım.
- `faz5/portfolio-service` dalını `main`'e getirmek (iskelet + gateway route'ları).
- Alan adları kesinleşince `contracts/` altına şemalar ve örnek JSON dosyaları.

---

## 10. Kurulum ve geçiş adımları

**`main`'i güncelle (PowerShell, repo kökü)**
```powershell
git switch main
git pull
cd services\financial-iq-service\src\FinancialIQ.Api;   dotnet ef database update;  cd ..\..\..\..
cd services\finance-profile-service\src\FinanceProfile.Api; dotnet ef database update; cd ..\..\..\..
```
Servisler açıkken demo hesaplar: `python infra/seed/seed_demo_users.py`

**Portfolio dalına bakmak istersen**
```powershell
git fetch origin
git switch -c faz5/portfolio-service --track origin/faz5/portfolio-service
```
Daha önce çektiysen (geçmiş yeniden yazıldı) ve o dalda **kendi değişikliğin yoksa**:
```powershell
git fetch origin
git switch -C faz5/portfolio-service origin/faz5/portfolio-service
```
Kendi değişikliğin varsa bu komutu çalıştırma, önce bana yaz.

**Portfolio Service'i çalıştırmak (isteğe bağlı):** dalda `services/portfolio-service`; kurulum `CLAUDE.md` Bölüm 6.4.5b. 4.4 verisini indirmene gerek yok; ekranlar için sahte veri yeter.

---

## 11. Birlikte karar vereceklerimiz

| # | Soru | Benim önerim |
|---|---|---|
| 1 | Bölüm 6'daki alan adları uygun mu? | Senin onayınla `contracts/schemas/`'a taslak olarak girsin |
| 2 | 4.1'de banka adları API kodunda kalsın mı? | Kodda kalabilir; ekranda "koruyucu / dengeli / agresif tarz" yazsın |
| 3 | Mobil de Portfolio ve 4.4'ü gösterecek mi? | Önce web; mobil zaman kalırsa |
| 4 | Grafik kütüphanesi | Senin seçimin; açık kaynak, ücretsiz, lisansı uygun |
| 5 | AI servisinin adı ne zaman `ai-rag-service` olacak? | İlk PR'ında; gateway adresi (8001) değişmesin |
| 6 | Event şemaları oturumu | Görüşmeden hemen sonra 1–2 saat |
| 7 | 26 Aralık için kırpma | Görüşmeden sonra birlikte; ön yüzde Portfolio ve 4.4 **kırpılmaz** |
