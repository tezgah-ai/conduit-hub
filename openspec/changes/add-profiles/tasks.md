## conduit-api

- [ ] 1.1 Takip ilişkisini tutan modeli ve migration'ı ekle (takip eden ve takip edilen çifti tekil).
- [ ] 1.2 Takip repository ve service katmanını ekle: tekrarlanan istekler aynı sonucu verir, kendini takip kaydedilmez.
- [ ] 1.3 `GET /api/profiles/:username` ile `POST` ve `DELETE /api/profiles/:username/follow` endpoint'lerini ekle.
- [ ] 1.4 Makale listesi, tek makale ve yorum listesinde token'ı isteğe bağlı oku (geçersiz token hata üretmez) ve `author.following` alanını doldur; listede yazar başına ayrı sorgu yapma.

## conduit-web

- [ ] 2.1 API istemcisine profil, takip ve bırakma çağrılarını ve `author` süzgecini ekle; profil, makale ve liste okumalarında varsa token'ı gönder.
- [ ] 2.2 `/profile/:username` sayfasını ekle: yazar bilgileri, `My Articles` sekmesi, makale kartları, sayfalama, boş ve hata durumları.
- [ ] 2.3 Takip düğmesini ekle ve profil ile makale sayfasında kullan; kendi profilinde `Edit Profile Settings` linkini göster.
