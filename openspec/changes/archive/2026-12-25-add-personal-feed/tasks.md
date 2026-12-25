## conduit-api

- [ ] 1.1 Takip edilen yazarların makalelerini en yeniden eskiye, `limit` ve `offset` ile ve toplam sayıyla getiren sorguyu ekle.
- [ ] 1.2 `GET /api/articles/feed` endpoint'ini `GET /api/articles/{slug}` route'undan önce eşleşecek şekilde ekle: önce kimlik kontrolü, sonra parametre doğrulaması, listeyle aynı cevap biçimi.

## conduit-web

- [ ] 2.1 API istemcisine token ile `GET /api/articles/feed` çağrısını ekle.
- [ ] 2.2 Ana sayfaya oturum bilgisini ver; oturumlu kullanıcıya ana sayfada ve etiket sayfasında `Your Feed` sekmesini göster.
- [ ] 2.3 `/?feed=following` adresinde oturumlu kullanıcıya kişisel akışı göster (boş ve hata durumu dahil); ziyaretçiye `Global Feed` göster. Oturum durumu belli olmadan yanlış listeyi gösterme.
- [ ] 2.4 Sayfalama linklerinin kişisel akışta `/?feed=following&page=N` adresini üretmesini sağla.
