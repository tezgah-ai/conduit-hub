## conduit-api

- [ ] 1.1 Makaleye, mevcut kayıtlarda `false` olan boolean yorum kapalı alanını model ve migration ile ekle
- [ ] 1.2 Article döndüren bütün cevaplara (liste öğeleri dahil) `commentsClosed` alanını ekle
- [ ] 1.3 `POST` ve `DELETE /api/articles/:slug/comment-lock` endpoint'lerini kimlik, yayımlanmış makale, yazarlık sırasıyla ekle; `updatedAt` değişmesin
- [ ] 1.4 Kapalı makaleye yorum eklemeyi, `body` doğrulamasından önce 403 `{"errors": {"comments": ["closed"]}}` ile reddet
- [ ] 1.5 Yeni endpoint'ler, kontrol sırası ve migration için unit test yaz

## conduit-web

- [ ] 2.1 Article tipine `commentsClosed` alanını ve kapatma/açma API çağrısını ekle
- [ ] 2.2 Makale sayfasında yazara `Close Comments` / `Open Comments` düğmesini ekle; hata `.error-messages` listesinde görünsün
- [ ] 2.3 Kapalı makalede yorum formu ve giriş linkleri yerine `Comments are closed` göster; yorum listesi ve yorum işlemleri aynı kalsın
- [ ] 2.4 Sayfa açıkken kapatılan makalede reddedilen yorumun hatasını ve yazılan metni koru
- [ ] 2.5 Düğme ve kapalı makale görünümü için unit test yaz
