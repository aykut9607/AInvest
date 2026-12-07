# kaynak grup sözlüğü

Kaynak: M1'ın "rehber konusu/Sözlük" mesajı (16.01.2024, 06.05.2024'te yeniden paylaşıldı) ve VWAP açıklaması (12.07.2024).
Terimler kendi cümlelerimizle. Portaldaki daha geniş sözlük (159 terim): `../PORTAL_VIEW.md` bölüm 1.

## Terimler

| terim | anlamı (kaynak grup kullanımı) | bizdeki karşılığı |
|---|---|---|
| **KMS** | Pozisyonun bir kısmını kârla kapatıp kalanın stopunu girişe çekmek; pozisyonun **tamamı asla kapatılmaz** | Uzak plan: ilk hedefte %30 kapanır, stop girişe (`v1.FAR`, `manage.Position` `stop_to`) — aynı mantık |
| **R** | Bir pozisyonda göze alınan kayıp miktarı | Bizdeki R ile aynı (giriş → stop mesafesi = 1R) |
| **HTF** | Yüksek zaman dilimi: **1 gün ve üstü** | ⚠️ Bizde 24 Kas kararıyla **4h = HTF** (CLAUDE.md 5.8b); kaynak grup'ta 4h LTF sayılıyor |
| **LTF** | Küçük zaman dilimi: **4 saat ve altı** | ⚠️ yukarıdakiyle aynı fark |
| **Kırılım** | Trendin döndüğü tarafta işleme giriş | Bizde kırılım = seviyenin kapanışla geçilmesi (iki kapanış); anlam farkı var |
| **%1 stop** | Kaldıraçsız fiyatın %1 hareketi (stop mesafesi fiyat yüzdesiyle) | `stopPercent` |
| **Swing işlem** | Görece uzun süreli işlem | Bizde `SWING` türü |
| **Kamikaze** | Kumar gibi, riski önemsemeden, keyfine açılan işlem | — (kaçınılacak) |
| **Hedge** | Sigorta: ters yönde ikinci pozisyon (çift taraflı) | — |
| **Golden pocket** | Fibonacci 0,618–0,66 arası | Bizim golden bölgesi (0,618–0,66) — aynı |
| **Range** | Fiyatın gidip geldiği aralık | aynı |
| **VAH / POC / VAL** | Hacim profilinde değer alanının üst sınırı / hacmin en yoğun olduğu fiyat / alt sınır | Kural ağacındaki hacim profili seviyeleri (`confirm.shared_levels`, Adım 1 vetosu) — aynı |
| **VWAP** | O günün başından beri hacim ağırlıklı ortalama fiyat, her gün sıfırlanır; fiyat üstünde mi altında mı diye bakılır | Kural ağacında VWAP seviyeleri var |
| **Anchored VWAP** | Kullanıcının seçtiği bir andan (haber, tepe, dip) başlatılan VWAP; o olaydan beri ortalama maliyeti gösterir | Bizde yok (aday: tepe/dipten AVWAP) |

## İlkeler (aynı mesajlardan)

- **Önce risk yönetimi**, sonra teknik analiz; risk yönetimi olmadan hiçbir teknik başarı getirmez.
- M1–M3 kendi bireysel işlemlerini "işlem/plan konusu" konusunda paylaşır; risk yönetimini anlamadan ve kendi kaydını tutmadan taklit edilmemeli.
- Paylaşılan her şey eğitim amaçlıdır, yatırım tavsiyesi değildir.

## Bizim için çıkan iki not

1. **Zaman dilimi tanımı farkı:** kaynak grup'ta HTF = 1 gün ve üstü, LTF = 4 saat ve altı. M1–M3ın "HTF / LTF" dediği kuralları test ederken bu tanımla
   kurulmalı (bizim 4h = HTF kararıyla karıştırılmamalı).
2. **KMS = bizim uzak planın ilk adımı** (kısmi kâr + stop girişe, tamamı kapanmaz): M1–M3ın yönetimiyle bizim algoritmamız bu noktada aynı.
