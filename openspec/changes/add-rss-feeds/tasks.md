## conduit-api

- [ ] 1.1 `GET /api/rss/authors/<username>` ve `GET /api/rss/tags/<etiket>` adreslerini ekle. İkisi de oturum istemez, `Authorization` header'ını okumaz. Kullanıcı adı ve etiket `/` ve satır sonu dahil her karakteri alabilsin (etiket adreslerindeki convertor gibi).
- [ ] 1.2 Yazıları mevcut liste sorgusu yoluyla oku: ilk 20, yayın zamanı yeniden eskiye, sabit yazı öne alınmadan. Olmayan yazar için mevcut 404 cevabını ver.
- [ ] 1.3 RSS 2.0 XML'ini standart kütüphaneyle üret (`Content-Type: application/rss+xml; charset=utf-8`). `channel` için `title`, `link`, `description`; öğe için `title`, `link`, `guid` (yazı id'sinden türeyen, `isPermaLink="false"`), `pubDate`, `description`, `dc:creator`.
- [ ] 1.4 Linkleri `WEB_URL` ile kur; kullanıcı adını ve etiketi URL kodlamasıyla yaz.
- [ ] 1.5 XML 1.0'da yasak karakterleri bütün metinlerden çıkar; öğenin `description` metnini XML'e yazmadan önce HTML olarak da escape et.
- [ ] 1.6 Yazarın hesabı okuma sırasında silinirse istek sunucu hatası dönmesin.
- [ ] 1.7 Unit test'leri yaz: süzme (taslak, zamanlanmış, silinmiş), 20 sınırı, sıralama, 404, escape, yasak karakterler, `guid`'in başlık değişince aynı kalması, `/` içeren etiket ve kullanıcı adı.
