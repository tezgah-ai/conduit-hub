## conduit-api

- [ ] 1.1 Yorum şikâyeti modelini ve migration'ı ekle: kullanıcı ve yorum çifti tekil, neden, kapatılma durumu; kullanıcı ya da yorum silinince kayıt veritabanınca silinsin
- [ ] 1.2 `POST /api/articles/:slug/comments/:id/reports` endpoint'ini kontrol sırası, neden doğrulaması ve tekrar reddiyle ekle; aynı anda gelen ikinci istek 422, yazma sırasında silinen yorum 404 alsın (sunucu hatası yok), unit test'le doğrula
- [ ] 1.3 `GET /api/articles/:slug/comment-reports` ve `DELETE /api/articles/:slug/comments/:id/reports` endpoint'lerini ekle; kapatılan şikâyet silinmeden kapalı işaretlensin
- [ ] 1.4 Comment döndüren bütün cevaplara `reported` alanını ekle; sorgu sayısı yorum sayısıyla artmasın
- [ ] 1.5 `GET /api/user/export` cevabına `commentReports` alanını ekle; çöpteki makalelerin şikâyetleri girmesin
- [ ] 1.6 Unit test: çöpe atılan makalede şikâyet ve listeleme 404 döner, geri alınan makalede açık şikâyetler yeniden listelenir

## conduit-web

- [ ] 2.1 API istemcisine şikâyet etme, listeleme ve kapatma çağrılarını, `reported` alanını ve `report already exists` hatasının Türkçesini (`Bu yorumu zaten şikâyet ettiniz`) ekle
- [ ] 2.2 Yorum kartına `Şikâyet Et` düğmesini, neden seçimini ve `Şikâyet edildi` durumunu ekle
- [ ] 2.3 Makale yazarı için şikâyet listesini yükle; kartta nedenleri, sayıları ve `Şikâyeti Kapat` düğmesini göster
- [ ] 2.4 Yeni öğeleri koyu temada okunur ve 360 px genişlikte taşmayacak biçimde stillendir
- [ ] 2.5 Unit test: şikâyet listesi alınamazsa yorumlar yine görünür; yazdırma görünümünde şikâyet düğmeleri ve satırı görünmez
