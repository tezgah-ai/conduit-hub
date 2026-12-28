## conduit-api

- [ ] 1.1 Etiket takibi tablosunu ve migration'ını ekle: kullanıcı ve etiket çifti tekildir, kayıt hesapla birlikte silinir; hesap silmenin takipleri sildiğini unit test ile doğrula
- [ ] 1.2 `POST` ve `DELETE /api/tags/{tag}/follow` (etiket `/` içerebilir) ile `GET /api/tags/followed` endpoint'lerini kimlik kontrolü, etiket doğrulaması (en çok 100 karakter, saklanamayan metin reddi) ve unit test'leriyle ekle
- [ ] 1.3 Aynı anda gelen iki takip isteğinin ve isteğin hesap silmeyle çakışmasının sunucu hatası döndürmediğini unit test ile doğrula
- [ ] 1.4 Kişisel akış sorgusuna takip edilen etiketleri ekle: tekil makale ve doğru `articlesCount`; kendi, taslak, silinmiş ve engellenen kullanıcı makaleleri hariç; sayfalamayı ve yayın zamanı gelen taslağın akışa girmesini unit test ile doğrula
- [ ] 1.5 Dışa aktarma cevabına `followedTags` alanını ekle

## conduit-web

- [ ] 2.1 API istemcisine takip etme, takibi bırakma ve takip edilen etiketleri alma çağrılarını ekle
- [ ] 2.2 `/tag/:tag` sayfasına takip düğmesini ekle: ziyaretçiyi `/login`'e yönlendir, hata durumunu göster, etiket değişince önceki etiketin durumunu gösterme
- [ ] 2.3 `/?feed=following` sayfasına `.followed-tags` link listesini ekle; boş akışta da görünsün
- [ ] 2.4 Düğmenin ve listenin açık ve koyu temada okunur olduğunu, 360 px'te 100 karakterlik boşluksuz etiketin sayfayı yana kaydırmadığını sağla ve unit test'leri yaz
- [ ] 2.5 `/?feed=following` kartlarına (manşet, üç kart ve satırlar) `.feed-reason` notunu ekle: `author.following` `false` ise `tagList` sırasındaki takip edilen ilk etiketi `GET /api/tags/followed` cevabından bul; liste yüklenmemiş ya da alınamamışsa not gösterme, kartları yine göster; not açık ve koyu temada, renkli manşette ve 360 px'te okunur olsun; unit test'leri yaz
