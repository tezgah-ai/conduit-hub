## conduit-api

- [ ] 1.1 `GET /api/profiles/:username/article-years` adresini ekle: oturum istemez, kullanıcıyı mevcut profil okuma yoluyla bulur (404 cevabı aynı), zamanı gelen yazıları önce yayımlar, taslak ve silinmiş yazıları saymaz, `{"years": [{"year", "count"}]}` döndürür, en yeni yıl önce
- [ ] 1.2 Yılı `createdAt` değerinin Türkiye saatindeki (sabit UTC+3) yılı olarak hesapla; sayım ile liste süzgeci aynı sınırları kullansın
- [ ] 1.3 `GET /api/articles` isteğine `year` parametresini ekle: yalnızca `author` ile birlikte ve `1900`–`2999` arası dört ASCII rakamsa süzer, başka durumda yok sayılır
- [ ] 1.4 Unit test'ler: birden çok yılda sayım ve sıralama; `31 Aralık 21:00 UTC` sınırının iki yanı hem sayımda hem süzgeçte; süresi gelen zamanlanmış yazının sayılması; `pinnedFirst=true` ile seçilen yıl dışındaki sabit yazının listelenmemesi

## conduit-web

- [ ] 2.1 Profilin `Makaleler` sekmesinde yılları `article-years` adresinden al ve `.year-filter` içinde `Tümü` ile `<yıl> (<sayı>)` linklerini göster; yazı yoksa ya da istek başarısızsa bölümü gösterme, listeyi etkileme
- [ ] 2.2 Seçili yılı adresteki `year` parametresinden oku, geçersiz değeri yok say, liste isteğine ve listenin anahtarına kat, sayfalama linklerinde koru; yıl linkleri `page` parametresini taşımasın
- [ ] 2.3 `.year-filter` için stil: dar ekranda satır kırsın, açık ve koyu temada okunur olsun, seçili link `aria-current` taşısın
- [ ] 2.4 Unit test'ler: birden çok yılın sırası ve sayıları, yıl seçimi, adresten okuma ve sayfalama
