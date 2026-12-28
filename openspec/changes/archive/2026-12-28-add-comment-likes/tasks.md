## conduit-api

- [ ] 1.1 Yorum beğenileri için kullanıcı ve yorum çifti başına tek kayıt tutan tabloyu model ve migration ile ekle; yorum ya da kullanıcı silinince kayıtlar da silinsin (makalenin ya da hesabın kalıcı silinmesi dahil)
- [ ] 1.2 `POST` ve `DELETE /api/articles/:slug/comments/:id/like` endpoint'lerini ekle; kontrol sırası kimlik, makale, görülebilen yorum, sahiplik olsun
- [ ] 1.3 Comment döndüren bütün cevaplara (ekleme, cevap, liste, düzenleme, gizleme) `likesCount` ve `liked` alanlarını ekle; listede yorum başına ayrı sorgu atma
- [ ] 1.4 Aynı anda gelen iki beğeni isteği tek kayıt oluştursun; istek sırasında yorum ya da hesap silinirse sunucu hatası dönmesin; bunlar için unit test yaz
- [ ] 1.5 Dışa aktarmaya `likedComments` alanını ekle (silinen makalelerdeki yorumlar hariç)
- [ ] 1.6 Çöp kutusundaki makalede beğeni isteğinin 404 döndüğünü ve makale geri alınınca beğenilerin durduğunu unit test ile doğrula

## conduit-web

- [ ] 2.1 API istemcisindeki `Comment` tipine `likesCount` ve `liked` alanlarını, beğenme ve geri alma çağrılarını ekle
- [ ] 2.2 Yorum ve cevap kartlarına `.comment-like` düğmesini ekle: favorideki kalp simgesi, görünen sayı, erişilebilir ad, istek sürerken devre dışı, oturumsuzda `/login`, hata `.error-messages` listesinde
- [ ] 2.3 Kullanıcının kendi yorumunda düğme yerine, sayı `0`'dan büyükse `.comment-like-count` öğesini göster; oturum henüz yüklenirken düğme gösterme
- [ ] 2.4 Düğmeyi açık, koyu ve kâğıt zeminde okunur yap; telefon genişliğinde kartın alt satırı taşmasın ve dokunma alanı öteki düğmelerle aynı olsun
