# Ahmet için: risk segmenti, IQ v2.1 (geri alındı) ve AI'da yaptığım değişiklik (26 Kasım)

Aykut'tan. Sen IQ'da kendi v3'ünü (30/25/10/30/5) yaptın. Ben de bu gece IQ'yu ve AI'ı değiştirdim. Birleştirmeden önce bunları bilmen lazım. Bütün kurallar tek sayfada: `docs/ekip/IQ-KURAL-SABLONU-v2-2026-11-26.html` (PDF'i elden gelecek).

> **Güncelleme (26 Kas sabah): v2.1'i geri aldım.** Senin IQ v3'ün bu sorunları zaten çözmüştür diye düşündüm. IQ ve Finance yeniden 25 Kas 20:00 öncesiyle birebir aynı; aktif sürüm **v2**. Bölüm 2, v3'te çözmen gereken açıkları anlatmak için duruyor.
>
> - **v2.1 migration'larını çalıştırdıysan** (`bfed8c9`'ı çekip `dotnet ef database update` yaptıysan) veritabanını geri indir. Adımlar: `iq-v2.1-geri-alma/IQ-DEGISIKLIKLERI-VE-GERI-ALMA.md` bölüm 3.1. Geri alma commit'inde migration dosyaları olmadığı için EF bunu kendisi yapmaz. `sqlcmd`'ye `-I` ekle (filtered index yüzünden şart).
> - **Kalanlar isteğe bağlı ve zararsız:** şemadaki `adjustment`, AI'ın bunu tanıması (bölüm 3–4), Portfolio'nun tabanları tanıması. IQ göndermedikçe hiçbir şey değişmez. v3'ünde aynı yolu kullanırsan işine yarar, kullanmazsan söyle, kaldırırım.

## 1. Risk segmenti kalktı, yerine ne geldi

- **Kalkanlar (v2, 22 Kas):** `RiskAlignment` faktörü, `riskProfile` nesnesi ve "Stated risk preference exceeds financial capacity" uyarısı. Kullanıcının beyan ettiği risk artık skora girmiyor. Finance'teki `riskPreference` isteğe bağlı ve IQ'ya gönderilmiyor.
- **Neden:** danışman notu 2. Risk kullanıcıya sorulmayacak, uygulama verileri çaprazlayarak hesaplayacak.
- **Yerine gelen: portföyde kapılı risk tavanı.** Kod: `services/portfolio-service/services/allocation.py` → `risk_ceiling`. Başlangıç IQ segmentidir; en zayıf halka tavanı düşürür. Eşiklerin hepsi IQ'nun kendi eşikleri.

  | Kapı | Koşul | Tavan |
  |---|---|---|
  | Rezerv | rezerv < 3 aylık gider | LOW |
  | Aylık artı | gelir − gider − taksit ≤ 0 | LOW |
  | Borç | taksit > gelirin %36'sı veya net borç > 3 yıllık gelir | MEDIUM |
  | Sabırsızlık | ≥ 4 | bir basamak aşağı |

  `GET /api/portfolio/{userId}/options` yanıtındaki `reasons` alanı tavanın neden düştüğünü taşır: `CEILING_RESERVE`, `CEILING_NO_SURPLUS`, `CEILING_DEBT`, `CEILING_IMPATIENCE`. Kullanıcı riskini yalnız bu tavana kadar seçebilir.
- **Yatırılabilir pay** = IQ − 30, en az 0, en çok %70. Rezerv 3 ayın altındaysa 0.

## 2. IQ v2.1 (GERİ ALINDI): v2'nin açıkları ve önerdiğim çözüm

- **Sorun:** 9.999.999 servet 58 alırken 10.000.000 servet 100 alıyordu. 999.999 gelir 33, 1.000.000 gelir 100 alıyordu. 99 milyon borç 50 alıyordu.
- **Çözüm:** faktörler aynen kalıyor. Hesaplandıktan sonra, yalnız özel kural uygulanmadıysa, iki taban ve bir tavan devreye giriyor:
  - `WEALTH_FLOOR` = 100 × net servet / (25 × yıllık gider + taksit). Dayanağı %4 kuralı.
  - `INCOME_FLOOR` = 100 × aylık gelir / 1.000.000. Yalnız net borç ≤ 1 yıllık gelirken uygulanır.
  - `DEBT_CAP`: net borç 3 yıllık geliri aşarsa skor en çok 40 − 2 × (yıl − 3) olur. Gelir yokken borç varsa skor 0.
- **Gelir 0 artık kabul.** IQ ve Finance yalnız eksi tutarı reddediyor (Finance migration `AllowZeroIncome`).
- **Örnek sonuçlar:**

  | Profil | Skor |
  |---|---|
  | 9,9 milyon servet | 100 |
  | 999.999 gelir | 99 |
  | 50 bin gelir, 2 milyon borç | 39 LOW |
  | Yalnız borç | 0 |
  | Emekli: gelir 0, 6 milyon | 100 |

- **Kodda:**
  - `ScoringRules.cs`: `ScoringVersion = "v2.1"`.
  - `FinancialIqCommandManager.Adjust`.
  - `ScoringRuleSnapshots.V2_1`.
  - Migration `AddScoringRulesV21`: v2.1'i aktif yapar.
  - Testler: `CliffFreeTests` (IQ 112 test).
- **Senin v3'ünle birleştirme:**
  - Ayarlar faktör toplamının üstüne uygulanıyor, ağırlıklardan bağımsız. v3'ün ağırlıkları gelince ayarlar aynen çalışır.
  - Yeni sürüm için yeni snapshot ve migration gerekir: `v3`, `ScoringRuleDocumentTests`'in istediği şekilde. Eski snapshot'lar asla düzenlenmez.
  - Hangi ağırlıkları kullanacağımıza birlikte karar verelim.

## 3. Sözleşme: `factorBreakdown.adjustment` (isteğe bağlı yeni alan, senin onayın lazım)

```json
"adjustment": { "rule": "WEALTH_FLOOR", "fromFactors": 58, "score": 100 }
```

- Ayar yoksa `null` olur.
- Ayar varsa faktörlerin toplamı skora **eşit değildir**: `fromFactors` faktör toplamını, `score` sonucu verir.
- `appliedRule` ile aynı anda dolu olmaz.
- Şema: `contracts/schemas/factor-breakdown.v2.schema.json`.
- `version` alanı artık `"v2.1"`.

## 4. AI'da yaptığım değişiklik (`services/ai-rag-service`, seni beklemedim, lütfen bak)

Senin `ExplainRequest.breakdown_matches_score` kontrolün faktör toplamı skora eşit değilse 422 dönüyordu. Bu yüzden v2.1'de servetli, emekli ve çok borçlu kullanıcılarda Koç çalışmazdı.

- `schemas/explain.py`: yeni `Adjustment` modeli, `FactorBreakdown.adjustment`. Kontrol:
  - ayar varsa faktör toplamı `fromFactors`'a, skor `adjustment.score`'a eşit olmalı;
  - kural ile ayar aynı anda gelirse 422.
- `core/domain.py`: `ADJUSTMENTS` tablosu (Türkçe anlamlar, rakamsız).
- `services/prompts.py` → `iq_lines`:
  - ayar varsa faktör etiketleri kalıyor, çünkü kullanıcıyı gerçekten anlatıyorlar;
  - üstüne "Skor ayarı: …" satırı ekleniyor;
  - Koç'a yeni rakam gitmiyor.
- `services/explainer.py` → şablon: "Faktörlerin toplamı X; … nedeniyle" cümlesi.
- `tests/test_scoring_v21.py`: 7 yeni test. pytest **114/114**.
- Asistan'ın `IQ_SCORE` yolu da aynı modeli kullandığı için ayarlı sonuçları okuyabiliyor.

## 5. Senden istenenler

1. `git pull` yap. Portfolio'da `alembic upgrade head` (0005) çalıştır. IQ ve Finance'te yeni migration yok; v2.1'i uyguladıysan yukarıdaki güncellemeye bak.
1b. v3'ün v2'nin şu açıklarını kapatıyor mu, bak: 9,9 milyon servet 58, 999.999 gelir 33, 99 milyon borç 75 (HIGH), 50 bin gelir + 2 milyon borç 53 (MEDIUM), gelir 0 kabul edilmiyor. Kapatıyorsa harika; kapatmıyorsa v2.1 yamalarını kullanabilirsin.
2. Şemadaki `adjustment` alanını ve AI değişikliğini onayla ya da düzelt.
3. **Web'deki Panel ve Asistan sekmelerin hâlâ push edilmedi.**
   - 25 Kas videonda var, ama GitHub'daki son commit'in 24 Kas 13:45.
   - `main`'deki `apps/web-react`'te Panel/Asistan yok.
   - Push edersen birleştiririm.
   - Benim portföy ekranlarım ayrı sayfada: `apps/web-react/portfolio.html` + `src/portfolio/`. Senin dosyalarına dokunmadım.
4. Web'de sıra: kayıt → profil → IQ (Koç) → portföy → piyasa (4.4).
   - IQ yokken sonraki sekmeler kilitli.
   - Piyasa, portföy seçimi kaydedilmeden açılmıyor.
   - Adresi elle yazmak da (`#piyasa`) sırayı atlatmıyor.
   - Senin ekranlarında da aynı sıra olsun.

## 6. Portföy tarafını kendi makinende çalıştırma

Ollama, modeller ve AI'ın venv'i sende kurulu olduğu için hepsini senin makinende çalıştırmak en kolayı. Benim portföy ekranlarım ayrı sayfada, senin dosyalarınla çakışmıyor.

**Bir kez:**
```powershell
git fetch
git checkout faz5/portfolio-service      # ya da kendi dalına: git merge origin/faz5/portfolio-service
docker compose up -d postgres sqlserver
# portfolio_db yoksa:
docker exec ainvest-postgres psql -U ainvest -d postgres -c "CREATE DATABASE portfolio_db;"

cd services\financial-iq-service\src\FinancialIQ.Api;      dotnet ef database update   # v2 (değişiklik yok)
cd ..\..\..\finance-profile-service\src\FinanceProfile.Api; dotnet ef database update   # değişiklik yok

cd ..\..\..\portfolio-service
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\venv\Scripts\python.exe -m alembic upgrade head
```

**Her seferinde** (her biri ayrı terminalde, bu sırayla):
1. Identity
2. IQ
3. Finance
4. AI (Ollama açık)
5. Portfolio: `cd services\portfolio-service; .\venv\Scripts\python.exe -m uvicorn main:app --port 8084`
6. Gateway
7. Web: `npm run dev`

**Adresler:**
- Senin ekranların: `http://localhost:5173`.
- Portföy ekranları: `http://localhost:5173/portfolio.html` (kayıt → profil → IQ + Koç → portföy → piyasa).
- Panel'deki "Skorumu açıkla" senin AI servisinle çalışır.

**Bil:**
- **4.4 Piyasa sayfası sende boş görünecek.** Sanal işlem defteri benim veritabanımda ve motor bende çalışıyor. Portföy önerisi (4.1–4.3) tam çalışır, ek veri indirmen gerekmez.
- **Testler:**
  - Portfolio: `.\venv\Scripts\python.exe -m pytest` (684).
  - .NET: `dotnet test AInvest.slnx` (IQ 102 + Finance 46 + Gateway 44).
  - AI: pytest 114.
- **Danışman görüşmesinde:** her şey senin makinende açık olsun; 4.4 defterini ben kendi ekranımdan gösteririm.
