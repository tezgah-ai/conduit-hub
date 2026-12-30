## conduit-api

- [ ] 1.1 Kullanıcının adreslerini (`name`, `url`, sıra) saklayan migration ve modeli ekle. Mevcut kullanıcıların listesi boş olsun; hesap silinince adresler de silinsin (unit test).
- [ ] 1.2 `PUT /api/user` için `user.links` doğrulamasını ekle: en çok 5 öğe, `name` en çok 50, `url` en çok 2000 karakter, kenar boşluğu atma, yazı kaynaklarındaki web adresi kuralı; hata alanları `links`, `linkName`, `linkUrl`. Bilinmeyen anahtarlar atlansın.
- [ ] 1.3 Gönderilen listeyi öteki alanlarla aynı transaction'da eskisinin yerine yaz. Aynı anda gelen iki güncellemede listeler karışmasın, 5 sınırı aşılmasın ve sunucu hatası dönmesin; hesap silmeyle yarışta da sunucu hatası dönmesin (unit test).
- [ ] 1.4 `user` cevaplarına ve `profile` cevaplarına (okuma, takip, engelleme) `links` alanını ekle. `author` nesnelerine ve dışa aktarmadaki `user` nesnesine ekleme.
- [ ] 1.5 Dışa aktarma cevabına en üst düzeyde `links` alanını ekle.
- [ ] 1.6 Doğrulama, sıra, migration ve dışa aktarma için unit test'leri yaz.

## conduit-web

- [ ] 2.1 API tiplerine `links` alanını ve `links`, `linkName`, `linkUrl` hatalarının Türkçe karşılıklarını ekle (`Adres adı`, `Web adresi`, `En fazla 5 adres eklenebilir`).
- [ ] 2.2 Ayarlar formunun `Profil` bölümüne, `Ayarları Kaydet` butonundan önce, adres satırlarını ekle (yeni `h2` açma). İki alanı da boş satırı gönderme; `links` alanını yalnızca kullanıcı listeyi değiştirdiyse gönder.
- [ ] 2.3 Profil bandında `bio` altına `.profile-links` listesini ekle; linkler aynı sekmede açılsın ve `rel="noopener noreferrer nofollow"` taşısın. Renkler band yazı rengini izlesin, iki temada okunsun.
- [ ] 2.4 Adres satırları ve listesi için dar ekran stillerini ekle: yatay kaydırma olmasın, butonlar en az 44 px olsun.
- [ ] 2.5 Ayarlar ve profil sayfası için unit test'leri yaz.
