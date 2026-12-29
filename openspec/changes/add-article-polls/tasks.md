## conduit-api

- [ ] 1.1 Anket, seçenek ve oy tablolarını migration ile ekle: makale başına tek anket, anket ve kullanıcı başına tek oy, makale ya da kullanıcı silinince cascade; seçenek `id` değerleri yeniden kullanılmaz
- [ ] 1.2 `GET`, `PUT`, `DELETE /api/articles/:slug/poll` adreslerini kontrol sırası, alan doğrulaması ve oy varken `has votes` reddiyle ekle; kayıtlı olamayan metin (NUL, eşleşmemiş surrogate) `is invalid` olur; kilit yalnızca mevcut oy sayısına bağlıdır
- [ ] 1.3 `POST /api/articles/:slug/poll/vote` adresini ekle; yüzdeyi en yakın tam sayıya (yarım yukarı) yuvarla; sonuçları yalnızca oy verene ve yazara döndür
- [ ] 1.4 Aynı anda gelen iki oy (biri 200, öteki 403), ilk oy ile `PUT`/`DELETE`, oy ile makale ya da hesap silme durumlarında sunucu hatası ve tutarsız oy oluşmamasını sağla; unit test yaz
- [ ] 1.5 Dışa aktarmaya `articles[].poll` ve `pollVotes` alanlarını ekle
- [ ] 1.6 Unit test'ler: yazarın engellediği kullanıcı oy verebilir; bütün oy verenler hesabını silerse anket yeniden değiştirilebilir; yazarın hesabı silinince anket ve oylar silinir

## conduit-web

- [ ] 2.1 Makale sayfasında `article-content` dışında, metnin altında `.poll` bölümünü ekle: oy verme, sonuçlar, `Senin oyun`, giriş bağlantısı; taslakta oy butonu yok
- [ ] 2.2 Yazar için `Anket ekle`, `Anketi düzenle`, `Anketi kaldır`, `Anketi kaydet`, `Vazgeç` ve `Seçenek ekle` akışını ekle; ikiden fazla seçenek alanı kaldırılabilir
- [ ] 2.3 Anket hatalarını Türkçeye çevir: `question` → `Soru`, `options` → `Seçenekler`, `has duplicates` → `Seçenekler birbirinden farklı olmalı`, `already voted` → `Bu ankette zaten oy kullandınız`, `has votes` → `Oy verildiği için anket değiştirilemez`; `already voted` ve `has votes` sonrası anketi yeniden oku
- [ ] 2.4 Anket okunamazsa bölümü gösterme, sayfanın kalanı çalışmaya devam etsin; istek sürerken butonları kapat
- [ ] 2.5 Bölümü yazdırmada gizle; koyu temada, kâğıt zeminde ve 360 px genişlikte okunur ve taşmaz yap
