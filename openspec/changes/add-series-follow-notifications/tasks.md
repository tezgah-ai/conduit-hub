## conduit-api

- [ ] 1.1 Seri takibi tablosunu model ve migration olarak ekle: takipçi, seri yazarı ve `series_key` (`services/series.py`) üçlüsü başına tek kayıt; takipçi ya da yazar silinince kayıt da silinir
- [ ] 1.2 `GET`, `POST` ve `DELETE /api/articles/:slug/series/follow` endpoint'lerini 401, 404, engel ve kendi serisi kurallarıyla ekle; takipten önce zamanı gelen yazıları yayımla, bırakmadan önce de aynısını yap
- [ ] 1.3 Yayımlamadaki `article` bildirimini yazarın takipçileri ile yazının serisinin (yazar ve `series_key`) takipçilerinin birleşimine yaz; alıcı başına tek kayıt olsun
- [ ] 1.4 Engellemede iki yöndeki seri takiplerini kaldır; hesap silmede kullanıcının takiplerini ve serilerine gelen takipleri sil
- [ ] 1.5 Unit test: yayımlanmış bir yazı sonradan takip edilen seriye eklenince bildirim oluşmaz; yazı seriden çıkarılınca eski bildirim kalır; takibi bırakmak eski bildirimleri silmez; serinin bütün yazıları silinip seriye yeni yazı yayımlanınca takipçi bildirim alır
- [ ] 1.6 Unit test: aynı anda gelen iki takip isteği, takip ile engelleme ve takip ile hesap silme sunucu hatası üretmez ve tutarsız kayıt bırakmaz; seri yazarı hesabını silebilir
- [ ] 1.7 `GET /api/user/article-stats` öğelerine `seriesFollowersCount` alanını ekle: yazının serisinin (yazar ve `series_key`) takipçi sayısı, serisiz yazıda `null`; sayıları yazı başına ayrı sorgu atmadan hesapla

## conduit-web

- [ ] 2.1 Seri takibi durumunu okuma, takip ve bırakma isteklerini API istemcisine ekle
- [ ] 2.2 `ArticleSeriesSection` içine (`.article-series`) takip butonunu ekle (kendi yazısında buton yerine bugünkü `İstatistikler` linki kalır; oturum geri yüklenirken buton yazara gösterilmez; oturumsuzda `/login`, hata mesajı; başka yazıya geçince önceki yazının durumunu gösterme)
- [ ] 2.3 Butonun açık, koyu ve kâğıt zeminde, dar ekranda öteki takip butonuyla tutarlı görünmesini sağla; takip durumu alınamayınca butonun gizlendiğini unit test ile doğrula
- [ ] 2.4 `/stats` tablosunda seriye ait yazının `Yazı` hücresine, başlık linkinin dışında `.series-followers` öğesiyle `Seri takipçisi: <n>` metnini ekle; dar ekranda ve koyu temada okunur kalsın, sayfayı yana taşırmasın
- [ ] 2.5 Seri takip butonunun yanına, butonun dışında, `Yeni yazı çıkınca bildirim gelir` metnini ekle: buton görünürken (takip etsin etmesin, oturumsuz dahil) görünsün, buton gizliyken görünmesin; dar ekranda, koyu temada ve kâğıt zeminde okunur kalsın, sayfayı yana taşırmasın; takip durumu alınamayınca metnin de gizlendiğini unit test ile doğrula
