## conduit-api

- [ ] 1.1 Password hashing, JWT ve e-posta doğrulama dependency'lerini `pyproject.toml` dependency listesine ekle
- [ ] 1.2 Kullanıcı modelini (`username` ve `email` unique, şifre yalnızca salt'lı hash) ve Alembic migration'ını ekle
- [ ] 1.3 JWT üretme ve doğrulamayı ekle: token süresi 7 gün; secret `JWT_SECRET` environment variable'ından okunur, tanımlı değilse process başlarken rastgele üretilir
- [ ] 1.4 `errors` gövdeli 401, 409 ve 422 cevaplarını üreten hata işlemeyi ekle; mevcut endpoint'lerin davranışını değiştirme
- [ ] 1.5 `POST /api/users`, `POST /api/users/login` ve `GET /api/user` endpoint'lerini repository ve service katmanlarıyla ekle
- [ ] 1.6 Unit test'leri yaz (şifrenin düz metin saklanmadığı dahil)

## conduit-web

- [ ] 2.1 API client'ını ve oturum state'ini ekle: `jwtToken` saklama, açılışta `GET /api/user` ile geri yükleme, 401'de silme, 5xx/ağ hatasında koruma
- [ ] 2.2 `/register` ve `/login` sayfalarını formlar ve `.error-messages` listesiyle ekle
- [ ] 2.3 Navbar'ı oturum durumuna göre güncelle; footer'daki API sürümü davranışını koru
- [ ] 2.4 `window.__conduit_debug__` interface'ini ekle
- [ ] 2.5 Unit test'leri yaz
