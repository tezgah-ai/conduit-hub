## conduit-api

- [ ] 1.1 `GET /api/user/comments` endpoint'ini ekle: kimlik kontrolü parametre doğrulamasından önce; `limit` ve `offset` kuralları `GET /api/articles` ile aynı; yalnızca token sahibinin yorum ve cevapları, `createdAt` (eşitlikte `id`) azalan sırada.
- [ ] 1.2 Silinmiş ve yayımlanmamış makalelerin yorumlarını listeden ve `commentsCount` sayısından çıkar; gizli yorumları `hidden: true` ile döndür.
- [ ] 1.3 Yorum, makale ve yazar adını kayıt sayısıyla artmayan sorgu sayısıyla oku; liste okunurken silinen yorum, makale ya da hesabın sunucu hatası üretmediğini sağla.
- [ ] 1.4 Sıra, sayfalama, yetki, gizli ve silinmiş durumları için unit test yaz.

## conduit-web

- [ ] 2.1 `/comments` route'unu `Notlarım` sayfası gibi ayrı yüklenen bir sayfa olarak ekle; oturumsuz ziyaretçiyi `/login`'e yönlendir, istek başarısız olursa hata mesajını göster.
- [ ] 2.2 `Okuma Listesi` sayfasındaki linklere `Yorumlarım` ekle; linkler 360 px'te taşmasın.
- [ ] 2.3 Sayfada her kayıt için başlık linki, yazar adı, tarih, `CommentText` ile yorum metni, gizliyse `Gizli` etiketi ve `Yoruma git` linki göster; boş durum ve 20'lik sayfalama ekle; uzun metin ve başlık 360 px'te, açık ve koyu temada okunur biçimde sarılsın.
- [ ] 2.4 Makale sayfasında adres `#yorum_<id>` ise yorumlar yüklenince kartı görünüm alanına getir ve `comment-target` class'ı ile görünür biçimde (açık ve koyu temada) vurgula. Üstteki içerik sonradan yüklenip yer değiştirse de okuyan kendisi kaydırana kadar kart görünümde kalsın (`useSectionTarget` davranışı gibi).
- [ ] 2.5 Uyarılı yazıda kaydırmanın `Yine de oku` sonrasında çalıştığını, bulunamayan ya da geçersiz id'de sayfanın normal açıldığını ve `##` başlık linklerinin eskisi gibi çalıştığını unit test ile doğrula.
