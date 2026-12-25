## conduit-api

- [ ] 1.1 Yorum modelini ve migration'ını ekle: makale ve yazar ilişkisi, `createdAt`, `updatedAt`; makale silinince yorumlar da silinir.
- [ ] 1.2 `comment` nesnesi için `body` doğrulamasını ekle.
- [ ] 1.3 `POST /api/articles/:slug/comments` endpoint'ini ekle: sırasıyla kimlik, makale ve alan kontrolü.
- [ ] 1.4 Oturum istemeyen `GET /api/articles/:slug/comments` endpoint'ini ekle: en yeniden eskiye sıralı.
- [ ] 1.5 `DELETE /api/articles/:slug/comments/:id` endpoint'ini ekle: sırasıyla kimlik, makale, yorum ve sahiplik kontrolü; sayı olmayan ya da aralık dışı `id` 404 alır.

## conduit-web

- [ ] 2.1 API client'a yorum listeleme, ekleme ve silme çağrılarını ekle.
- [ ] 2.2 Makale sayfasına yorum listesini ekle: düz metin, username ve avatar.
- [ ] 2.3 Oturumlu kullanıcıya yorum formunu ekle: eklenen yorum sayfa yenilenmeden görünür, API hataları gösterilir.
- [ ] 2.4 Yorum sahibine silme simgesini ekle.
- [ ] 2.5 Oturumsuz ziyaretçiye form yerine giriş ve kayıt linklerini göster.
