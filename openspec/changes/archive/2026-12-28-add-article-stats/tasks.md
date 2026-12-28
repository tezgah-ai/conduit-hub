## conduit-api

- [ ] 1.1 `GET /api/user/article-stats` endpoint'ini ekle: token zorunlu; yalnızca istek sahibinin yayımlanmış, silinmemiş yazıları; sayfalama yok. Listeden önce, yazı listelerinde olduğu gibi yayın zamanı gelen taslaklar yayımlansın; unit test ekle.
- [ ] 1.2 Okunma, beğeni ve gizlenmemiş yorum sayılarını yazı başına ayrı sorgu atmadan hesapla. Okunma ve beğeni sayıları mevcut `readCount` ve `favoritesCount` ile aynı kurala uysun.
- [ ] 1.3 Sırayı `readCount` (büyükten küçüğe), sonra yayın zamanı (yeni önce), sonra `id` ile sabitle.
- [ ] 1.4 Liste okunurken bir yazı ya da hesap silinirse sunucu hatası dönmesin.

## conduit-web

- [ ] 2.1 `/stats` sayfasını ekle; kodu öteki sayfalar gibi sayfa açılırken indirilsin. Oturumsuz ziyaretçi `/login` sayfasına yönlensin, oturum yüklenirken yönlendirme yapılmasın.
- [ ] 2.2 Tabloyu gerçek `table` öğeleriyle çiz; açık ve koyu temada okunur olsun, 360 px'te uzun başlık satır kırsın ve sayfa yana kaymasın.
- [ ] 2.3 Yazı yoksa `Henüz yayımlanmış yazın yok.` göster; istek ya da oturum alınamazsa `İstek tamamlanamadı` göster. Unit test ekle.
- [ ] 2.4 Kendi profilindeki işlem alanına `İstatistikler` linkini mevcut ayar linkiyle aynı buton biçiminde ekle.
- [ ] 2.5 Seri bölümünde (`.article-series`) yazının sahibine, bölüm listesinin altında `/stats` adresine giden `İstatistikler` metin linkini göster; bölümde seri takip butonu varsa link onun yerinde dursun. Başkasına ve oturumsuz ziyaretçiye gösterme. Unit test ekle.
