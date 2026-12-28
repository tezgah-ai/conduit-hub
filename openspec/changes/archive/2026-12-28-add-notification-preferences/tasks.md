## conduit-api

- [ ] 1.1 Kullanıcıya altı bildirim tercihini ekleyen migration'ı ve model alanlarını yaz; mevcut ve yeni hesaplarda hepsi açık olsun
- [ ] 1.2 User cevaplarına ve dışa aktarmaya `notificationPreferences` nesnesini ekle
- [ ] 1.3 `PUT /api/user`'da `notificationPreferences`'ı doğrula ve yalnızca gönderilen türleri güncelle; güncellemeden önce zamanı gelen makaleleri yayımla (`publish_due`)
- [ ] 1.4 Takip, favori ve yeni makale (yazar ve seri takipçileri) bildirimlerini alıcının tercihine göre oluştur
- [ ] 1.5 Yorum ve cevapta her alıcı için `comment`, `reply`, `mention` sırasındaki ilk açık türü seç; `mention` kapalı kullanıcıyı 10 etiket sınırına sayma
- [ ] 1.6 Unit test'ler: her türün kapalı hâli, seri takipçisi, `comment` kapalı makale yazarının yorumuna cevapta `reply`, 10 etiket sınırı, engel kurallarının korunması, migration

## conduit-web

- [ ] 2.1 `User` tipine `notificationPreferences`'ı ekle ve `/settings` sayfasına `Profil`den sonra `Bildirimler` bölümünü altı onay kutusuyla yerleştir
- [ ] 2.2 Kutu değişince yalnızca o türü `PUT /api/user` ile kaydet; istek sürerken kutuyu devre dışı bırak, hata olursa eski değere döndürüp bölümde hatayı göster
- [ ] 2.3 Tercih kaydından sonra `Profil` formunun kaydedilmemiş değerlerini koru; formun `hideCovers` karşılaştırmasının bu cevaptan etkilenip başka cihazdaki seçimi ezmediğinden emin ol
- [ ] 2.4 Unit test'ler: kutuların açılışı, anında kayıt, hata durumu, 360 px'te bölümün taşmaması
