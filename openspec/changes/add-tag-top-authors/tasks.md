## conduit-api

- [ ] 1.1 Etiketin yayımlanmış ve silinmemiş makalelerini yazara göre sayan repository sorgusunu ekle: zamanı gelen yazıları önce yayımla, token sahibinin engellediklerini sınırdan önce çıkar, sayıya göre çoktan aza ve username'e göre sırala, beşle sınırla. Sayı ve yazar bilgisi tek sorguda okunsun (aynı anda silinen hesap sunucu hatası üretmesin).
- [ ] 1.2 `GET /api/tags/{tag}/authors` endpoint'ini mevcut etiket yol dönüştürücüsüyle ekle; oturum isteğe bağlı olsun, NUL karakteri içeren etiket boş liste döndürsün.
- [ ] 1.3 Unit test'leri yaz: sıralama ve sınır, sayılmayan makaleler, engel, eşleşmeyen ve `/` içeren etiket.

## conduit-web

- [ ] 2.1 API client'a etiketin yazar listesini okuyan fonksiyonu ekle; saklanan token varsa isteğe koy.
- [ ] 2.2 `/tag/:tag` sayfasında takip ve susturma butonlarının altında `.tag-authors` bölümünü göster: avatar, profil linki, `<sayı> yazı`. Etiket ya da oturum değişince önceki liste taşınmasın; boş ya da hatalı cevapta bölüm çizilmesin.
- [ ] 2.3 Bölümün stilini ekle: açık ve koyu temada okunur olsun, dar ekranda satır kırsın ve uzun username taşmasın.
- [ ] 2.4 Unit test'leri yaz.
