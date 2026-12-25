## conduit-api

- [ ] 1.1 `GET /api/articles` endpoint'ini ekle: en yeniden eskiye sıralama, `tag` ve `author` süzgeçleri, `limit`/`offset`, `articlesCount` ve `body` içermeyen liste cevabı.
- [ ] 1.2 `limit` ve `offset` doğrulamasını mevcut `{"errors": {...}}` biçiminde ekle.
- [ ] 1.3 `GET /api/tags` endpoint'ini ekle: kullanılan etiketler, kullanım sayısına göre ve eşitlikte alfabetik.

## conduit-web

- [ ] 2.1 API istemcisine makale listesi ve etiket listesi çağrılarını ekle.
- [ ] 2.2 `/` sayfasını ekle: `Global Feed` sekmesi, makale kartları, etiket kenar çubuğu, boş liste ve hata durumu.
- [ ] 2.3 `page` parametresiyle çalışan sayfalamayı ekle (sayfa başına 20 makale).
- [ ] 2.4 `/tag/:tag` sayfasını ve etiket sekmesini ekle.
