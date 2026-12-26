## conduit-api

- [ ] 1.1 Bir kullanıcının takipçi sayısını veren sorguyu takip repository'sine ve service'ine ekle
- [ ] 1.2 `GET /api/profiles/:username`, `POST` ve `DELETE .../follow` cevaplarındaki `profile` nesnesine `followersCount` ekle; makale ve yorumlardaki `author` nesnesini değiştirme
- [ ] 1.3 Sayı için unit test yaz (takipçisiz, birden çok takipçi, tekrarlanan istek, kendini takip, silinen takipçi) ve mevcut profil testlerindeki beklenen gövdeyi güncelle

## conduit-web

- [ ] 2.1 Profil tipine `followersCount` alanını ekle; `author` nesnelerinde bu alanın bulunmadığını tipte koru
- [ ] 2.2 Profil sayfasının `.user-info` bölümünde `.followers-count` öğesiyle `Followers: N` göster
- [ ] 2.3 Profil sayfasında takip düğmesinden sonra sayıyı sunucunun döndürdüğü profilden güncelle; istek başarısız olursa sayıyı değiştirme. Makale sayfasındaki takip düğmesinin davranışı aynı kalır
- [ ] 2.4 Sayının gösterimi ve güncellenmesi için unit test yaz
