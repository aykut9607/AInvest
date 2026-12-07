# Trap kuralları (T-01), 6 Aralık 2026

Aykut: "fiyat 40 k'de iken 100 m short açıldı gibi düşün; fiyat onu trap edip kalkar. Destekte short, dirençte long açanların tersine
girmek istiyoruz. Açılan pozisyon büyüklüğüne göre tepki ve başarı oranı: küçükse scalp bear/bull trap, daha büyükse standart, daha da
büyükse whale. Bölge olarak kategorileştirmeyi iyi yap."

Tanımlar **sonuçlara bakılmadan** yazıldı; değişiklik olursa burada tarihiyle yazılır.

## Veri

- Binance BTCUSDT perp 5m mumları (alıcı / satıcı agresör hacmi) ve 5m OI (Binance metrics), 2020-09'dan.
- Bybit BTCUSDT 5m OI (Bybit API), 2023-11'den: yalnız araştırma yıllarında ek ölçüm. Bybit linear'ın agresör akışı elimizde yok; Bybit'in
  OI değişiminin yönü Binance'in o mumdaki akışından alınır (yaklaşım).
- Hiçbir borsa "şu fiyatta şu kadar short açıldı" demiyor (Hyperliquid hariç); aşağıdaki **tahmindir**.

## 1. Açılan / kapanan pozisyon (her 5m mum)

- OI değişimi = mumun kapanışındaki OI − açılışındaki OI (BTC) × mumun ortalama fiyatı (VWAP) = USD.
- **OI arttı, agresör satıcı** (satış hacmi > alış): **yeni short** açıldı, tutar = OI artışı, fiyat = mumun VWAP'ı.
- **OI arttı, agresör alıcı**: **yeni long**.
- **OI azaldı, agresör alıcı**: short kapanıyor (short cover); **agresör satıcı**: long kapanıyor. Kapanan tutar o taraftaki bütün açık
  stoktan orantılı düşülür.
- Açık stok zamanla söner: ortalama ömür 14 gün (her 5 dakikada exp(−5 dk / 14 gün)). Eski pozisyonların çoğu bir şekilde kapanır.
- Stok fiyat ekseninde %0,25'lik ince dilimlerde tutulur.

## 2. Bölgeler

- Fiyat ekseni (logaritmik) **%2,5 genişliğinde** bölgelere bölünür. Sınırların keyfî olmaması için **iki ızgara**: ikincisi %1,25 kaydırılmış.
- Bölgenin stoku = içindeki ince dilimlerin short / long stoku (USD).

## 3. Trap anı (karar: 15m kapanışı, yalnız o ana kadar bilinenle)

- **Short trap → long:** 15m kapanışı bir bölgenin **üst sınırını yukarı geçti** (önceki 15m kapanışı ≤ üst sınır < bu kapanış). O bölgede
  short açanlar zarara girdi. Büyüklük = bölgenin short stoku.
- **Long trap → short:** 15m kapanışı bir bölgenin **alt sınırını aşağı geçti**; büyüklük = bölgenin long stoku.
- Aynı bölge (aynı ızgara, aynı yön) 24 saat içinde bir kez. İki ızgaradan aynı yönde 1 saat içinde gelenlerden büyüğü alınır.
- **Büyüklük ölçüsü:** stok / o anki toplam Binance OI (USD), yani "OI'nin yüzde kaçı o bölgede sıkıştı". Yıllar içinde piyasa büyüdüğü
  için USD yerine pay kullanılır; USD ortalaması ayrıca yazılır.

## 4. Kategoriler (eşikler yalnız keşiften: araştırma yıllarının ilk 2'si)

| kategori | stok payı (keşifteki trap anlarının yüzdeliği) |
|---|---|
| küçük (önemsiz) | < %50 |
| **scalp trap** | %50 – %80 |
| **standart trap** | %80 – %95 |
| **whale trap** | ≥ %95 |

## 5. Ölçüm

- Giriş: trap anındaki 15m kapanışı. **Stop: bölgenin ortası** (fiyat sıkışan pozisyonların ortalama fiyatına geri döndüyse trap bozuldu).
  Risk = giriş − bölge ortası (long).
- **Başarı:** stoptan önce 1R / 1,5R / 2R (5m mumlarla; aynı mumda ikisi birden → stop önce), en çok 3 gün.
- **Tepki:** stop gelmeden önceki en büyük lehte hareket (%), 3 gün içinde. Ortalama ve ortanca.
- **Karşılaştırma (her mum):** her trap anı için aynı yön ve aynı risk yüzdesiyle rastgele 20 an (aynı dönemden); trap'in başarısı bunun
  üstünde mi (fark ve z).
- Dönemler: keşif (araştırmanın ilk 2 yılı), son yıl, eski veri (2020-09 – 2023-11, yalnız Binance). Kabul için iki sınav: son yıl VE eski veri.
- Duyarlılık: bölge genişliği %2 ve %3, sönme 7 ve 30 gün.

## Sonuçlar ve Hyperliquid (6 Ara 2026)

- Adım 36 (Binance, 2020–2026) ve Adım 37 (Bybit BTCUSD.P, 2023–2026): bu tanımla trap anı rastgele andan ayırt edilmiyor; büyüklükle
  (scalp / standart / whale) tutarlı artış yok. Ayrıntı `reports/ADIMLAR.md`.
- Hyperliquid: gerçek pozisyonlar `signals/data/hl_collect.py` ile bugünden toplanıyor. Orada "sıkışan" tahmin değil, ölçüm olacak:
  hesabın giriş fiyatı ve tasfiye fiyatı belli.
- Henüz denenmeyen tanım (önceden yazıldı, sonuca bakılmadı): **önce kırılım, sonra geri alma** (short trap: short bölgesinin altına
  15m kapanış, sonra 24 saat içinde üstüne kapanış).
- **Adım 38 (6 Ara 2026):** "önce kırılım, sonra geri alma" denendi (`trap_events(mode="reclaim")`): Binance 2.827, Bybit 987 olay; bu da
  rastgele andan ayrılmıyor (fark −5 … +4 puan). Tahmini pozisyonla iki tanım da sonuç vermedi; sıradaki ölçüm Hyperliquid'in gerçek pozisyonlarıyla.
