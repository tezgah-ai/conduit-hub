## conduit-api

- [ ] 1.1 #567'nin eklediği saklı cümle kaydını kullanarak `GET /api/user/sentences` endpoint'ini ekle: yalnızca token sahibinin kayıtları, en son saklanan başta (aynı anda saklananlarda sıra kararlı), `limit` ve `offset` kuralları `GET /api/articles` ile aynı; cevap `sentences` (`text`, `savedAt`, `article`) ve `sentencesCount`.
- [ ] 1.2 Silinmiş yazıların cümlelerini listeden ve sayıdan çıkar; metinden kalkmış cümleyi listede tut.
- [ ] 1.3 `q` araması ekle: `GET /api/user/notes` ile aynı kelime, harf, özel karakter, boşluk, 100 karakter ve NUL kuralları; yalnızca cümle metninde.
- [ ] 1.4 Liste okunurken yazı ya da yazarın hesabı silinirse sunucu hatası dönmemesini sağla.
- [ ] 1.5 Listeleme, sahiplik, silinen yazı ve arama için unit test yaz.

## conduit-web

- [ ] 2.1 `/sentences` sayfasını ekle: `Cümlelerim` başlığı, cümle ve yazı başlığı yazıya link, yazarın adı, boş liste mesajı, oturumsuz ziyaretçiyi `/login`'e yönlendirme.
- [ ] 2.2 `Cümlelerde ara` kutusunu ve sayfa başına 20 kayıtlık sayfalamayı ekle; `q` ve `page` adreste tutulsun.
- [ ] 2.3 `Okuma Listesi` sayfasına `Cümlelerim` linkini ekle.
- [ ] 2.4 Uzun cümlenin dar ekranda satır kırmasını ve koyu temada okunmasını sağla.
- [ ] 2.5 Sayfa, arama, sayfalama ve link için unit test yaz.
