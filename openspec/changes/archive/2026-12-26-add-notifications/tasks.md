## conduit-api

- [ ] 1.1 Bildirim modelini ve migration'ını ekle (alıcı, eylemi yapan, tür, makale, yorum, oluşturma zamanı, okundu); takip ve favori için tekrar kaydı engelle, makale ya da yorum silinince bildirimin silinmesini sağla
- [ ] 1.2 Takip, favori ve yorum işlemlerinde yalnızca yeni bir eylem gerçekleştiğinde ve alıcı eylemi yapandan farklıysa bildirim oluştur
- [ ] 1.3 Takibi bırakma, favoriden çıkarma, yorum silme ve makale silmede ilgili bildirimi sil
- [ ] 1.4 `GET /api/notifications` (kimlik kontrolü, `limit`/`offset`, sayılar) ve `POST /api/notifications/read` endpoint'lerini ekle

## conduit-web

- [ ] 2.1 Navbar'a `Notifications` linkini ve okunmamış sayısını ekle; sayıyı sayfa yüklenince ve route değişince yenile
- [ ] 2.2 `/notifications` sayfasını ekle: liste, linkler, sayfalama, boş ve hata durumu, oturumsuz yönlendirme
- [ ] 2.3 Sayfa açılınca bildirimleri okunmuş yap ve navbar'daki sayıyı kaldır
