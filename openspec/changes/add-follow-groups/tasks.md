## conduit-api

- [ ] 1.1 Grup ve üyelik modellerini ve migration'ını ekle. Kullanıcı başına ad anahtarı benzersiz olsun (okuma listelerindeki Türkçe harf eşlemesi). Üyelik takip kaydına bağlı olsun ve takip silinince (takip bırakma, engelleme, hesap silme) veritabanında birlikte silinsin; grup silinince ve hesap silinince gruplar ve üyelikler kalmasın
- [ ] 1.2 `GET`/`POST /api/user/groups` ve `PUT`/`DELETE /api/user/groups/:id` endpoint'lerini ad doğrulaması, sahiplik kontrolü ve 10 grup sınırıyla ekle. Aynı anda gelen oluşturma istekleri sınırı aşamasın
- [ ] 1.3 `POST`/`DELETE /api/user/groups/:id/authors/:username` endpoint'lerini ekle (username `/` içerebilir). Ekleme sırasında takip bırakılır ya da grup silinirse cevap sırasıyla 422 ya da 404 olsun, sunucu hatası dönmesin
- [ ] 1.4 `GET /api/user/groups/:id/articles` endpoint'ini kişisel akışın gizleme kurallarıyla ekle; `GET /api/articles/feed` değişmesin
- [ ] 1.5 `GET /api/user/export` cevabına `followGroups` alanını ekle
- [ ] 1.6 Unit test'leri yaz: hesap silinince grup ve üyelik kayıtlarının silinmesi, eşzamanlı oluşturmada 10 sınırı, eşzamanlı takip bırakma ve grup silme, migration

## conduit-web

- [ ] 2.1 Grup API çağrılarını ve hata metinlerinin Türkçelerini ekle (`Grup adı zaten kullanılıyor`, `En fazla 10 grup oluşturabilirsiniz`)
- [ ] 2.2 `/groups` sayfasını ekle ve `Akışım` görünümüne `Gruplarım` linkini koy
- [ ] 2.3 `/groups/:id` sayfasını üye listesi, yazı kartları, sayfalama, ad değiştirme ve onaylı silme ile ekle
- [ ] 2.4 Profil sayfasına takip edilen yazar için `Gruba Ekle: {username}` düğmesini ve panelini ekle
- [ ] 2.5 Yeni ekranları koyu temada ve 360 px genişlikte uyumlu yap; unit test'leri yaz
