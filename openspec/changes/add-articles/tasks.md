## conduit-api

- [ ] 1.1 Makale modelini ve migration'ını ekle: benzersiz `slug`, yazar ilişkisi, sıralı `tagList`, `createdAt` ve `updatedAt`.
- [ ] 1.2 Slug üretimini ekle: başlıktan URL'e uygun, benzersiz, boş olmayan ve `feed` olmayan bir değer; güncellemede değişmez.
- [ ] 1.3 `article` nesnesi için oluşturma ve kısmi güncelleme doğrulamasını ekle.
- [ ] 1.4 `POST /api/articles` ve oturum istemeyen `GET /api/articles/:slug` endpoint'lerini ekle.
- [ ] 1.5 `PUT` ve `DELETE /api/articles/:slug` endpoint'lerini ekle: sırasıyla kimlik, varlık, yazarlık ve alan kontrolü.

## conduit-web

- [ ] 2.1 API client'a makale oluşturma, okuma, güncelleme ve silme çağrılarını ekle.
- [ ] 2.2 `/article/:slug` sayfasını ekle: Markdown gövdeyi ham HTML'i ve tehlikeli link'leri etkisizleştirerek göster; olmayan makale için `Article not found` göster.
- [ ] 2.3 Yazara `Edit Article` linkini ve `Delete Article` butonunu ekle.
- [ ] 2.4 `/editor` ve `/editor/:slug` sayfalarını ekle: etiket ekleme ve çıkarma, API hataları, iki adres arasında geçişte formun sıfırlanması.
- [ ] 2.5 Editor erişim kurallarını ekle: oturumsuz ziyaretçi `/login` sayfasına, yazar olmayan kullanıcı makale sayfasına yönlenir.
- [ ] 2.6 Oturumlu navbar'a `New Article` linkini ekle.
