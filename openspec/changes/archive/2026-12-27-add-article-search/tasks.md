## conduit-api

- [ ] 1.1 `GET /api/articles` endpoint'ine `q` parametresini ekle: baştaki ve sondaki boşluğu at; boşsa süzme; 100 karakterden uzunsa 422 `{"errors": {"q": ["is too long (maximum is 100 characters)"]}}`; NUL içeriyorsa boş sonuç dön
- [ ] 1.2 Makale sorgusuna arama koşulunu ekle: her kelime başlık, açıklama, gövde ya da etiketlerden birinde büyük/küçük harfe duyarsız parça olarak geçsin; `%`, `_` ve `\` kaçışlansın; taslak süzgeci, öteki süzgeçler, sıralama ve sayfalama aynen uygulansın
- [ ] 1.3 Arama için unit test'leri ekle

## conduit-web

- [ ] 2.1 `fetchArticles` isteğine `q` parametresini ekle
- [ ] 2.2 `/` sayfasında `.feed-toggle` üstüne `.search-form` içinde `input[name="q"]` kutusunu (`maxLength` 100) ekle; Enter sayfayı yeniden yüklemesin
- [ ] 2.3 Kutuyu adresteki `q` ile eşle: yazarken kısa bir bekleme (yaklaşık 300 ms) sonra adresi geçmişe yeni kayıt eklemeden güncelle, `page` ve `feed` parametrelerini kaldır; adres dışarıdan değişince kutu da değişsin; yazarken kutu odağını ve sondaki boşluğu korusun; adresteki 100 karakterden uzun `q` ilk 100 karaktere kısaltılsın
- [ ] 2.4 Arama sonuçlarını mevcut liste bileşeniyle göster; sayfalama linkleri `q` değerini korusun; eski bir aramanın geç gelen cevabı yenisinin üstüne yazılmasın
- [ ] 2.5 Arama kutusu için unit test'leri ekle
