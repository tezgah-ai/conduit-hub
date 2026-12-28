## conduit-api

- [ ] 1.1 Seri takibi tablosunu (kullanıcı ve seri başına tek kayıt, ikisinden biri silinince kayıt da silinir) model ve migration olarak ekle; #372'nin seri modelini kullan
- [ ] 1.2 `GET`, `POST` ve `DELETE /api/articles/:slug/series/follow` endpoint'lerini 401, 404, engel ve kendi serisi kurallarıyla ekle; takipten önce zamanı gelen yazıları yayımla, bırakmadan önce de aynısını yap
- [ ] 1.3 Yayımlamadaki `article` bildirimini yazar ve seri takipçilerinin birleşimine yaz; alıcı başına tek kayıt olsun
- [ ] 1.4 Engellemede iki yöndeki seri takiplerini kaldır; hesap silmede kullanıcının takiplerini ve serilerine gelen takipleri sil
- [ ] 1.5 Unit test: yayımlanmış bir yazı sonradan seriye eklenince (#372 buna izin veriyorsa) bildirim oluşmaz; yazı seriden çıkarılınca eski bildirim kalır; takibi bırakmak eski bildirimleri silmez
- [ ] 1.6 Unit test: aynı anda gelen iki takip isteği, takip ile engelleme ve takip ile hesap silme sunucu hatası üretmez ve tutarsız kayıt bırakmaz; seri yazarı hesabını silebilir

## conduit-web

- [ ] 2.1 Seri takibi durumunu okuma, takip ve bırakma isteklerini API istemcisine ekle
- [ ] 2.2 Makale sayfasında seri bilgisinin yanına takip butonunu ekle (kendi yazısında gösterme, oturumsuzda `/login`, hata mesajı)
- [ ] 2.3 Butonun açık ve koyu temada, dar ekranda öteki takip butonuyla tutarlı görünmesini sağla ve unit test yaz
