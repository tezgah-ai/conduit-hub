## conduit-api

- [ ] 1.1 Liste ve liste-yazı modellerini ve migration'ı ekle: kullanıcı ya da yazı kalıcı silinince kayıtlar veritabanında silinsin, kullanıcı başına küçük harfe çevrilmiş ad (Türkçe `İ`/`I` eşlemesiyle) tekil olsun
- [ ] 1.2 `GET`, `POST /api/user/lists` ile `PUT`, `DELETE /api/user/lists/:id` endpoint'lerini ad doğrulamasıyla ekle; kontrol sırası kimlik, liste sahipliği, gövde
- [ ] 1.3 `GET /api/user/lists/:id/articles` ve `POST`, `DELETE /api/user/lists/:id/articles/:slug` endpoint'lerini ve `?article=` için `hasArticle` alanını ekle; silinen yazıları gösterme ve sayma
- [ ] 1.4 Eşzamanlı istekleri ele al: aynı adla iki oluşturma 201 ve 422 versin, silinmekte olan listeye ya da yazıya ekleme 404 versin, sunucu hatası dönmesin; unit test yaz
- [ ] 1.5 Hesap silinince listelerin silindiğini unit test ile doğrula
- [ ] 1.6 `GET /api/user/export` cevabına `lists` alanını ekle

## conduit-web

- [ ] 2.1 `İşlemler` çubuğuna `Listeye Ekle` düğmesini ve panelini ekle; panel öteki açılır paneller gibi `Escape` ve dışarı tıklamayla kapansın
- [ ] 2.2 `/lists` sayfasını ve `Okuma Listesi` sayfasındaki `Listelerim` linkini ekle; sayfa kodu ilk açılışta indirilsin
- [ ] 2.3 `/lists/:id` sayfasını yazı kartları, sayfalama, çıkarma, ad değiştirme ve onaylı silme ile ekle
- [ ] 2.4 `name` ve `list` hatalarının Türkçe metinlerini ekle (`Liste adı ...`)
