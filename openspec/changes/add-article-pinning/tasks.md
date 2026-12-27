## conduit-api

- [ ] 1.1 Kullanıcı başına en fazla bir sabit makale tutan kaydı ve migration'ını ekle; makale ya da hesap silinince kayıt da silinsin
- [ ] 1.2 `POST` ve `DELETE /api/articles/:slug/pin` endpoint'lerini ekle (sıra: kimlik, yayımlanmış makale, yazarlık); `updatedAt` değişmesin
- [ ] 1.3 Aynı anda gelen sabitleme isteklerinde ve sabitlenirken silinen makalede sunucu hatası dönmemesini sağla; yazarın en fazla bir sabit makalesi kalsın
- [ ] 1.4 Bütün makale cevaplarına `pinned` alanını ekle; liste cevabında bunu tek sorguyla hesapla
- [ ] 1.5 `GET /api/articles` isteğine `pinnedFirst` parametresini ekle: yalnızca değeri `true` olup `author` da gönderildiğinde etkili olsun, seçili sıranın (`sort` dahil) önüne sabit makaleyi koysun
- [ ] 1.6 Endpoint'ler, sıralama, sayfalama, makale ve hesap silme için unit test yaz

## conduit-web

- [ ] 2.1 Makale tipine `pinned` alanını, sabitleme ve kaldırma isteklerini ve liste isteğine `pinnedFirst` parametresini ekle
- [ ] 2.2 Makale sayfasında yazara yayımlanmış makale için `Pin Article` / `Unpin Article` düğmesini ekle; istek sürerken düğme devre dışı olsun, hatayı mevcut hata listesinde göster
- [ ] 2.3 Profilin `My Articles` sekmesinde listeyi `pinnedFirst=true` ile iste ve sabit makalenin kartında `Pinned` etiketini göster
- [ ] 2.4 Düğme, profil sırası ve etiketin öteki listelerde görünmemesi için unit test yaz
