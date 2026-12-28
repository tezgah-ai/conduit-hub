## conduit-api

- [ ] 1.1 Makale sürümleri için model ve migration ekle (`title`, `description`, `body`, `tagList`, `savedAt`); makale silinince veritabanı sürümleri de silsin (`ON DELETE CASCADE`)
- [ ] 1.2 Güncellemede içerik değiştiyse önceki hâli aynı transaction içinde, makale satırı kilitliyken sürüm olarak sakla; aynı anda gelen iki güncellemede ara hâlin kaybolmadığını unit test ile doğrula
- [ ] 1.3 Sürüm listesi ve sürüm okuma endpoint'lerini yazar kontrolüyle ekle; sayı olmayan ya da çok büyük `id` 404 dönsün
- [ ] 1.4 `restore` endpoint'ini güncelleme akışını kullanarak ekle; aynı içerikte hiçbir şeyi değiştirmesin, aynı anda silinen makalede 404 dönsün
- [ ] 1.5 Dışa aktarmadaki her makaleye `versions` alanını ekle
- [ ] 1.6 Kalıcı silmede (elle, saklama süresi dolunca ve hesap silinince) sürümlerin silindiğini unit test ile doğrula

## conduit-web

- [ ] 2.1 `Diğer işlemler` menüsüne yayımlanmış yazı ve taslak için `Eski Sürümler` öğesini ekle
- [ ] 2.2 `/article/:slug/versions` sayfasını ekle: liste, boş durum, sürüm görünümü; yazar olmayanı makaleye, oturumsuzu `/login` sayfasına yönlendir
- [ ] 2.3 `Bu Sürüme Dön` butonunu, başarı yönlendirmesini ve hata mesajını ekle
- [ ] 2.4 Sayfanın telefonda, koyu temada ve kâğıt zeminde okunur olduğunu sağla
