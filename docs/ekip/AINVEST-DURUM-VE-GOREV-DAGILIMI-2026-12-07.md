# AInvest: 7 Aralık durumu ve görev dağılımı

**Kimden:** Aykut · **Kime:** Ahmet · **Tarih:** 7 Aralık 2026 (8 Aralık'ta güncellendi) · **Teslim:** 26 Aralık 2026

Bu belge üç şeyi anlatıyor:
- 14 Ekim planına göre neredeyiz,
- son iki haftada neler eklendi,
- teslime kadar kim neyi yapacak.

Dağılımın tek amacı **aynı klasörde iki kişinin çalışmaması**. Her klasörün bir sahibi var; sahibi olmayan o klasöre yazmaz (Bölüm 4).

---

## 1. Tek bakışta

- **Bitti:**
  - Faz 2: gateway, T-SQL, IQ v3.
  - Faz 3'ün çekirdeği: Koç, Asistan, tool-calling, istem güvenliği, React login + gateway.
  - Notification Service.
  - Portföy 4.1–4.4 (planda yoktu, eklendi; 4.4 motoru canlı çalışıyor).
  - Identity'de cihaz başına oturum.
  - Faz 7'nin çoğu (7 Ara): her serviste Dockerfile, `docker-compose.apps.yml`, GitHub Actions CI, `main`'de dal koruması. Eksik: compose smoke testi.
- **Hiç başlamadı:**
  - Faz 4: Kafka, outbox, saga, idempotency, Redis.
  - Faz 6: OpenTelemetry, Grafana.

  Repoda Kafka, Redis, Couchbase ve OpenTelemetry kodu yok; `contracts/events/` boş.
- **Kalan süre:** 19 gün, ikimiz için toplam ~125 saat. Kalan iş bu süreye ancak sığıyor. Bu yüzden **Faz 8 (Django Ops, MMR, LoRA) yapılmıyor**: planın kırpma sırası bu üçünü zaten ilk sıraya koyuyor.
- **Dağılım:**
  - **Ahmet:** Kafka (Faz 4) ve ön yüzlerin tamamı (web + mobil). Kafka'nın en çok dokunduğu iki servis olan Finance Profile ve Financial IQ de bu sürede senin. AI servisi zaten senin.
  - **Aykut:** Notification, GitHub (CI, Docker, dal düzeni), gözlemlenebilirlik, Market Data, Portfolio/4.4, Identity, Gateway.

---

## 2. Son iki haftada eklenenler (hepsi `main`'de)

7 Aralık'ta üç PR ile `main`'e girdi: #5 (`faz5/portfolio-service`, aşağıdakilerin hepsi), #6 (Docker + CI, Bölüm 4) ve #7 (4.4 ekranı sadeleşti). Yeni bir şey yapmadan önce `main`'i çek ve Bölüm 7'deki adımları uygula.

| Ne | Nerede | Not |
|---|---|---|
| **Notification Service** (Spring Boot, :8083) | `services/notification-service/` | Uyarıları üretiyor: yaklaşan ödeme, limit aşımı, büyük harcama, açık oluşması. "Böyle giderse X tarihinde kredi taksitini ödeyemeyebilirsin" uyarısı nakdin 3 ay ileriye gün gün tahmininden çıkıyor. Ayrıca gelen kutusu ve her sabah 08:00'de çalışan iş var. 40 test. |
| Finance'te aylık ödemeler + maaş günü | `finance-profile-service` (`MonthlyPayment`, migration `AddMonthlyPayments`) | Kategoriler: kira, ev, araba, fatura, kredi, diğer. Her kalemin tutarı ve ödeme günü var. Kalem girilirse gider ve taksit toplamları kalemlerden hesaplanır. **PUT bütün profili değiştirir:** istemci düzenlemediği alanları geri göndermezse kayıtlı kalemler silinir. |
| Web: bildirim ekranları | `apps/web-react` (Profil'deki ödeme kartı, "Ekstra harcama yaptın mı?", `/bildirimler`, menüde okunmamış sayacı) | Senin klasörün; ekranları Aykut yazdı, artık senin. e2e: `e2e/notifications.spec.ts`. |
| Web: 4.4 ekranı | `/piyasa` (sanal hesap, işlem tablosu, IQ'ya göre risk) | Algoritmanın iç kurulum adları (v1, H, M2…) ekranda yok; kullanıcı yalnız bir işlemin riskini (1R, kasanın %'si ve $) görüyor. Kaçırılan işlemler de pozisyon büyüklüğü ve "açılsaydı" $ sonucuyla saklanıyor. Eski ayrı uygulama `portfolio.html` güncellenmedi (Bölüm 3, Ahmet D). |
| AI değişiklikleri | `services/ai-rag-service` | Yapılanlar:<br>• Portföy açıklaması artık kullanıcının gerçek önerisini okuyor (`PORTFOLIO_SOURCE=gateway`).<br>• Varlık ve gerekçe kodları Türkçeye çevriliyor.<br>• Önerinin eski olup olmadığına Portfolio'nun kendi `stale` alanıyla karar veriliyor.<br>• v3 rezervinde 2.000 TL tabanı kullanılıyor.<br>• Aylık açık uyarısı tarihini Notification'ın tahmininden alıyor.<br>• `test_iq_rule_sync.py`, AI'daki eşikler IQ'nunkilerden ayrılırsa kırmızı olur.<br>177 test. |
| Identity: cihaz başına oturum | `identity-service` (`refresh_sessions`) | Telefonda giriş yapınca web oturumu artık düşmüyor. Kullanıcı başına en çok 10 oturum açık kalıyor. |
| IQ: tarihler UTC ve `Z` ile | `financial-iq-service` (`UtcDateTimeConverter`) | Tarayıcı hesaplama saatini 3 saat erken gösteriyordu; düzeldi. |

Testler (8 Ara, `main`; CI'da da hepsi yeşil):

| Proje | Sonuç |
|---|---|
| .NET | 417 (IQ 299, Finance 70, Gateway 48) |
| Identity | 31 |
| Notification | 40 |
| AI | 189 |
| Portfolio | 782 |
| Web | vitest 163, build ve lint temiz |

Ayrıntı: CLAUDE.md 5.6, 5.7, 5.8c. Yeni hali ayrıca gönderiyorum.

---

## 3. Görev dağılımı

Saatler kaba tahmin. **Ahmet ≈ %60, Aykut ≈ %40.**

### Ahmet (~95 sa)

**A. Kafka: Faz 4, en önemli iş, kırpılmaz (~45 sa)**

1. **Event şemaları v1**, `contracts/events/` (2 sa, Aykut'la birlikte, çift onay).
   - Her olayda şu alanlar bulunur: `event_id` (UUID, idempotency anahtarı), `event_type`, `occurred_at`, `user_id`, `correlation_id`.
   - Olaylar:

     | Olay | Üreten → Tüketen |
     |---|---|
     | `finance.profile.updated.v1` | Finance → IQ, Notification |
     | `financial-iq.calculated.v1` | IQ → AI |
     | `ai.insight.generated.v1` / `ai.insight.failed.v1` | AI → IQ |
     | `financial-iq.invalidated.v1` | IQ |
     | `market.snapshot.received.v1` | Market Data → AI (Faz 5; şema şimdi yazılsın, kod sonra) |

   - **Notification için şart:** `finance.profile.updated.v1` profilin tamamını taşımalı (`monthlyPayments`, `incomeDay` dahil). Böylece Notification Finance'e senkron istek atmadan uyarı üretebilir.
2. **Outbox (Finance):** profil kaydı ve outbox satırı aynı transaction'da yazılır. Arka planda çalışan bir publisher (`BackgroundService`) Kafka'ya yollar, başarısız olursa yeniden dener; o da olmazsa DLQ'ya gönderir.
3. **IQ consumer + `processed_events`:** aynı `event_id` ikinci kez gelirse tek kez işlenir; bunun testi olsun. Bugün Finance → IQ'daki REST çağrısı (`calculate-iq`) kalabilir; event yolu bunun yanına eklenir.
4. **Saga (IQ):** sonuç durumu `PENDING_AI` → `COMPLETE`; AI hata verirse telafi adımı olarak `INVALIDATED` (M3'ün çıkış kriteri).
5. **AI ↔ Kafka:** `financial-iq.calculated.v1` tüket → açıklama üret → `ai.insight.generated.v1` / `ai.insight.failed.v1` yayınla.
6. **Testcontainers:** Finance outbox'ı ve IQ consumer'ı için entegrasyon testleri.
7. **Redis (asgari):** IQ `/latest` için cache-aside. `finance.profile.updated` gelince cache silinir. Gateway'deki rate limit bellekte kalır.
8. `docker-compose.yml`: Kafka ve Redis ayarları (topic'lerin oluşturulması dahil).

**B. LLM'in diğer servislere bağlanması (~12 sa)**

1. **Notification uyarılarının anlatılması.** Her uyarıda `facts` (rakamlar) ve hazır Türkçe cümle var: `GET /api/notifications/{userId}/alerts`. AI bu rakamları kendi cümlesiyle anlatır, yeni rakam üretmez (bugünkü sayı kontrolüyle). Uç önerisi: `GET /ai/explain-alerts`.
2. **AI'daki uyarı kuralları:** `GET /ai/insights/warnings` ile Notification'ın uyarıları kısmen aynı şeyi söylüyor. Aylık açık uyarısı artık Notification'ın tahminini kullanıyor; kalanların hangisinin AI'da kalacağına sen karar ver. Amaç kullanıcıya iki farklı rakam gitmemesi.
3. **Kur:** Asistan "dolar kaç?" sorusunu `GET /api/market/fx` ile cevaplasın (uç gateway'de 22 Kas'tan beri açık).
4. **4.4 işlem anlatımı:** `services/portfolio-service/services/trade_story.py`'deki trader ve standart anlatımı istersen LLM'le cümleye çevir. Rakamlar oradan gelir.

**C. AI'da review'dan kalanlar (~5 sa)**
1. Çıktı kontrolü rakamsız tavsiyeyi yakalamıyor ("hemen al, kesin yükselir" geçiyor).
2. `mode=tools`'u istemci seçebiliyor; bu 8B modeli yükler.
3. Enjeksiyon filtresi "şifremi nasıl değiştiririm", "token nedir" gibi soruları da engelliyor.

**D. Ön yüz: web (~10 sa)**
1. `portfolio.html` + `src/portfolio/` (eski ayrı uygulama): ana uygulamada karşılığı var. Kaldır ya da bırak, karar senin.
2. Notification için AI anlatımı geldiğinde ekranda gösterilmesi.
3. Demo öncesi bütün sayfalarda e2e.

(4.4 ekranı `/market/view`'in yeni hâline 7 Ara'da uyarlandı; orada senden beklenen bir iş yok.)

**E. Ön yüz: mobil (~12 sa)**
1. Profilde ödeme kalemleri + maaş günü (bugün mobil bu alanları yalnız geri gönderiyor, `financeApi.ts` `keptFields`).
2. Bildirimler ekranı: gelen kutusu, uyarılar, harcama ekleme. API hazır (Bölüm 5).
3. İstek süresi 10 sn; LLM uçları için daha uzun olmalı.
4. Play Store kararı: gerçek cihaz için backend'in internette olması gerekiyor (Aykut H).

**F. Gözlemlenebilirlik, kendi servislerinde (~4 sa)**
- Finance, IQ ve AI'a OpenTelemetry kaydı. Aykut ayar parçasını ve Collector adresini verir; `Program.cs` / `main.py` senin olduğu için kaydı sen eklersin.

**G. Dokümanlar (~6 sa)**
- ADR-0007 (Kafka + outbox), ADR-0008 (saga ve telafi), ADR-0009 (Redis cache-aside), ADR-0012 (istem güvenliği, "riski sıfıra indiremez").
- OpenAPI: kendi servislerin (Finance, IQ, AI) için `contracts/openapi/<servis>.yaml`'ı Swagger'dan üret.
- İstersen RAG (pgvector + HNSW, SSS için), ancak A–F bittiyse. Takvim sıkışırsa ilk kırpılan bu.

### Aykut (~65 sa; ~20 saati 7 Ara'da bitti)

**A. GitHub: ✅ bitti (7 Ara)**
- PR #5 merge edildi; `main`'de dal koruması; `.github/CODEOWNERS` ve PR şablonu.

**B. Faz 7: Docker + CI: ✅ büyük kısmı bitti (7 Ara, PR #6), kalan ~5 sa**
- ✅ Her servise `Dockerfile` + `.dockerignore` (senin servislerinde de, yalnız bu iki dosya; kod ve ayar dosyasına dokunulmadı).
- ✅ Uygulama servisleri ayrı compose dosyasında: `docker-compose.apps.yml`.
- ✅ GitHub Actions (`.github/workflows/ci.yml`): yalnız değişen servisin job'ı; `dotnet test`, `mvnw test`, `pytest`, `npm run test/lint/build`, mobil typecheck, sözleşme şemalarının doğrulanması, image etiketi = git SHA.
- ☐ Compose smoke testi (CI'da uygulamaları ayağa kaldırıp uçtan uca deneme).

**C. Notification'ın kalanı (~10 sa)**
1. `finance.profile.updated.v1` consumer'ı. Profil değişince uyarılar hemen yeniden hesaplanır; Finance kapalıyken son bilinen profille çalışılır.
2. Yaklaşan ödemeler için min-heap zamanlayıcı (planda vardı): en yakın vade önce.
3. README'ye "problem → çözüm → ölçüm".

**D. Faz 6: gözlemlenebilirlik (~15 sa)**
- OpenTelemetry Collector, Tempo/Prometheus, Grafana: `docker-compose.observability.yml`.
- Gateway, Identity, Notification, Market Data ve Portfolio'ya OTel.
- Hedef: Gateway → Finance → IQ → AI tek trace + 2 dashboard.

**E. Market Data, asgari (~10 sa)**
- Zamanlı kur/fiyat toplama → Couchbase'e snapshot → `market.snapshot.received.v1`.
- Takvim sıkışırsa ilk kırpılan bu.

**F. Kendi servislerinin OpenAPI'si, ADR-0010 (gözlemlenebilirlik), ADR-0011 (Docker + CI)** (~3 sa)

**G. Portfolio/4.4 (~6 sa)**
- 4.4 motoru bir sunucuda (Hetzner) 7/24 çalışacak; bugün bilgisayar kapalıyken işlemler "kaçırılan" diye ayrı tutuluyor. Taşıma 8 Ara'da başlıyor; motor sürekli çalışınca kaçırılanlar da kasaya katılacak.
- Yanıt biçimi değişirse önce sana yazarım.

**H. Entegrasyon (birlikte, 14–19 Ara)**
- Uçtan uca smoke senaryosu, kontrol listesi, kök README, demo videosu.
- Play Store için backend'in internete açılması: aynı Hetzner sunucusu aday.

### Yapılmayanlar (öneri; itirazın varsa söyle)
| İş | Neden |
|---|---|
| Django Ops paneli, MMR rerank, LoRA-QLoRA | Faz 8, kırpma sırasının başı. LoRA için ölçülmüş gerekçe zaten var (CLAUDE.md 8.5). |
| Gateway'de Redis token bucket | Bugünkü rate limit (bellek içi) çalışıyor. |
| Canlı duygu analizi (Kafka hattı) | Market Data'ya bağlı; Market Data kırpılırsa bu da düşer. Örnek metinlerle kodlayıcı yeterli. |

---

## 4. Çakışma haritası: kim hangi klasöre yazar

| Yol | Yazan | Diğeri |
|---|---|---|
| `services/finance-profile-service/**` | **Ahmet** (Faz 4 boyunca) | Aykut yalnız `Dockerfile`, `.dockerignore` ekler |
| `services/financial-iq-service/**` | **Ahmet** (Faz 4 boyunca) | Aynı |
| `services/ai-rag-service/**`, `evaluation/**` | **Ahmet** | Aynı |
| `apps/web-react/**`, `apps/mobile/**` | **Ahmet** | Dokunmaz |
| `services/notification-service/**` | **Aykut** | Dokunmaz; Kafka consumer'ını da Aykut yazar |
| `services/edge-gateway/**`, `identity-service/**`, `market-data-service/**`, `portfolio-service/**` | **Aykut** | Dokunmaz |
| `.github/**`, `docker-compose.apps.yml`, `docker-compose.observability.yml` | **Aykut** | Dokunmaz |
| `docker-compose.yml` (Kafka/Redis bölümleri) | **Ahmet** | Aykut yalnız haber vererek |
| `contracts/events/**`, `contracts/schemas/**` | **İkisi** | Çift onaylı PR |
| `contracts/openapi/<servis>.yaml` | Servisin sahibi | |
| `AInvest.slnx`, `infra/**`, kök `README.md`, `docs/adr/**` | Ortak | Önce mesaj, küçük PR, aynı gün merge |
| `CLAUDE.md` | Git'e girmez | Aykut günceller, elden gönderir |

**Asıl çakışma riskleri ve kuralları**

| Risk | Kural |
|---|---|
| Gateway'e route | Route'u Aykut ekler. Sen yolu, metodu ve yetki türünü (`sameUser` mı, token yeter mi) yazarsın. Yeni AI uçları `/ai/**` altındaysa gerek yok, zaten açık. |
| Notification'ın `facts` ve uyarı alanları | AI ve web bunları okuyor. Aykut mevcut alanları değiştirmez, yalnız isteğe bağlı alan ekler. |
| Finance PUT'u bütün profili değiştiriyor | Web ve mobil formları düzenlemedikleri alanları geri göndermeli; yoksa ödeme kalemleri silinir. Yeni form yazarken unutma. |
| Portfolio ve 4.4 yanıtları | Aykut biçimi değiştirmeden önce sana yazar; ekranlar senin. |
| `Program.cs` (Finance/IQ) | Yalnız sen. OTel kaydını da sen eklersin. |
| ADR numaraları | 0007–0009 ve 0012 Ahmet, 0010–0011 Aykut. |
| Portlar | Kafka 9092, Redis 6379, Notification 8083, Portfolio 8084. OTel Collector 4317/4318, Grafana 3000. |
| Bellek (16 GB) | Kafka + Redis + Postgres açıkken Ollama'yı kapat; ya da Kafka işini Ollama'sız yap (AI sahte modelle çalışır). |

**Çalışma düzeni**
- Dal adı `faz<N>/<konu>`. Örnekler: `faz4/kafka-outbox`, `faz4/iq-consumer-saga`, `faz7/docker-ci`, `faz5/notification-kafka`.
- `main`'e doğrudan push yok; her iş PR ile girer. Dal koruması: PR zorunlu, **CI yeşil olmadan merge yok** (zorunlu kontrolün adı "CI passed"), force-push ve `main`'i silme kapalı.
- Onay sistemde zorunlu değil (iki kişiyle biri yokken iş kilitlenmesin diye), ama kural aynı: diğerimizin klasörüne dokunan PR'ı o kişi onaylamadan merge etmiyoruz.
- `.github/CODEOWNERS`: başkasının klasörüne dokunan PR otomatik olarak o kişiden review ister.
- CI yalnız değişen klasörün testlerini koşar (ör. yalnız `apps/web-react` değiştiyse yalnız web job'ı). Kırmızıysa PR'ın "Checks" sekmesinden hangi adımın düştüğünü görürsün; aynı komutlar CLAUDE.md 6.8'de, yerelde de çalışır.
- Web'de `package-lock.json`'u yeniden üretirsen (`npm install`) Linux'ta da çalıştığından emin ol: CI `npm ci` kullanıyor, Windows'ta üretilen kilit dosyası Linux'a özgü paketleri atlayabiliyor (7 Ara'da `@emnapi/*` yüzünden oldu; çözüm `npm install --package-lock-only`).
- Başkasının klasörüne dokunman gerekirse **önce mesaj**.
- PR'ları küçük tut ve aynı gün merge et. Uzun yaşayan dal çakışma demek.

---

## 5. Notification API'si (ekranlar ve AI için)

Gateway'den, kullanıcının token'ıyla. Hepsi `/api/notifications/{userId}/…`, `sameUser`. Hata biçimi `{ "message": "…" }`.

| Uç | Ne yapar |
|---|---|
| `GET alerts` | Şu anki uyarılar (`type`, `severity`, `title`, `message`, `facts`). Yeni olanlar gelen kutusuna da yazılır. Tekrar çağırmak bir şeyi değiştirmez. |
| `GET forecast` | 3 aylık nakit tahmini, PLAN ve PACE ("böyle giderse") senaryoları, ilk karşılanamayan ödeme (`firstShortfall`). |
| `GET/POST spending`, `DELETE spending/{id}` | Değişken harcama kaydı. POST, o harcamanın doğurduğu yeni uyarıları da döner. |
| `GET/PUT settings` | Aylık limit, kaç gün önce hatırlatılacağı (0–7). |
| `GET inbox?unreadOnly&limit`, `POST inbox/{id}/read`, `POST inbox/read-all` | Gelen kutusu. |

Uyarı türleri:

| Tür | Ne zaman |
|---|---|
| `PAYMENT_DUE` | Ödeme yaklaşıyor |
| `SHORTFALL_RISK` | İleride bir ödeme karşılanamıyor |
| `MONTHLY_DEFICIT` | Aylık açık var |
| `BUDGET_EXCEEDED` / `BUDGET_NEAR` | Limit aşıldı / %80'e geldi |
| `LARGE_SPENDING` | Son günlerde büyük harcama |
| `SETUP` | Ödeme günü ya da maaş günü eksik |

Bütün rakamlar ve cümleler kodda üretiliyor. AI'ın işi yalnız anlatmak.

Deneme: `services/notification-service/src/main/resources/requests.http`. Web'deki kullanım: `apps/web-react/src/api/notificationApi.ts`.

---

## 6. Takvim

| Tarih | Ahmet | Aykut |
|---|---|---|
| **Pzt 8 Ara** | `git pull`, migration'lar (Bölüm 7); bu belgeyi oku, itirazın varsa yaz | ✅ PR'lar, dal koruması, CODEOWNERS, Dockerfile'lar, CI (7 Ara); 4.4 motoru sunucuya |
| **Salı 9 Ara** | **Event şemaları v1** (birlikte, 1–2 sa), sonra outbox | **Event şemaları v1**, sonra compose smoke testi |
| 10–13 Ara | Outbox → IQ consumer + `processed_events` → Testcontainers | Notification consumer + min-heap, compose smoke |
| 14–17 Ara | Saga + AI ↔ Kafka, Redis; LLM'in Notification'a bağlanması | OTel + Grafana, Market Data |
| 18–19 Ara | Mobil bildirimler, web düzeltmeleri, OTel kaydın | Uçtan uca smoke senaryosu, README |
| 21–23 Ara | ADR'ler, OpenAPI, e2e | ADR'ler, OpenAPI, demo videosu |
| **24 Ara** | **Kod dondurma**, yalnız hata düzeltmesi | Aynı |
| 26 Ara | Teslim | Teslim |

Haftalık senkron: Cumartesi akşamı 30 dk. Bir iş gecikecekse en geç bir gün önce haber ver; o gün "Yapılmayanlar" tablosuna bakılır.

---

## 7. Senin makinede (PR'lar merge edildi, bir kez yap)

```powershell
git checkout main
git pull
cd apps\web-react;  npm install;  cd ..\..                                                # package-lock değişti
cd services\finance-profile-service\src\FinanceProfile.Api;  dotnet ef database update   # AddMonthlyPayments
cd ..\..\..\financial-iq-service\src\FinancialIQ.Api;         dotnet ef database update
cd ..\..\..\portfolio-service;  .\venv\Scripts\python.exe -m alembic upgrade head        # 0006
docker exec ainvest-postgres psql -U ainvest -d postgres -c "CREATE DATABASE notification_db;"   # yoksa
cd ..\notification-service;  .\mvnw.cmd spring-boot:run      # Flyway şemayı kurar, :8083
```

- Identity ilk açılışta `refresh_sessions` tablosunu kendisi kurar. Açık oturumlar bir kez yeniden giriş ister.
- Demo hesaplar: `python infra/seed/seed_demo_users.py`. `demo.iq50` değişti.
