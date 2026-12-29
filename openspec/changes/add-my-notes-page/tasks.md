## conduit-api

- [ ] 1.1 `article_notes` tablosuna zaman dilimli, boş olamayan `updated_at` alanını yeni bir migration ile ekle (veritabanı varsayılanı şimdiki zaman): bugünkü tabloda zaman alanı yok, var olan notlar migration zamanını alır
- [ ] 1.2 Notu kaydeden upsert, hem yeni notta hem değiştirmede `updated_at` alanını kayıt zamanına ayarlasın; `GET`, `PUT` ve `DELETE /api/articles/:slug/note` cevapları ve veri indirmedeki `articleNotes` biçimi değişmesin
- [ ] 1.3 `GET /api/user/notes` endpoint'ini ekle: yalnızca token sahibinin notları, son kaydedilen önce (eşitlikte makale `id` değeri büyük olan önce), kimlik kontrolü parametre doğrulamasından önce, `limit`/`offset` kuralları `GET /api/articles` ile aynı
- [ ] 1.4 Silinmiş yazıların notlarını listeden ve `notesCount`'tan çıkar; not, yazı ve yazarı tek okumada tutarlı getir, araya giren silme 500 üretmesin
- [ ] 1.5 `q` aramasını yazı aramasının kurallarıyla (kelimelere ayırma, `%` ve `_` düz metin, 100 karakter sınırı, NUL) yalnızca not metnine uygula
- [ ] 1.6 Sıralama, sahiplik, silinen yazı, arama ve sınır durumları için; ayrıca migration'dan önce yazılmış notun sonradan kaydedilen notun altında kaldığı için unit test yaz

## conduit-web

- [ ] 2.1 `/notes` sayfasını öteki sayfalar gibi kodu ilk açılışta indirilecek biçimde ekle: oturumsuz ziyaretçi `/login` sayfasına gider, oturum doğrulanamazsa `İstek tamamlanamadı` görünür
- [ ] 2.2 Sayfada `Notlarım` başlığını (`Okuma Listesi` başlığıyla aynı görünümde), yazı başlığı linkini, yazar adını ve not metnini (düz metin, satır sonları korunur, uzun kelime sarılır) göster; not satırları yazı kartı olmadığı için `.article-preview` class'ını kullanmasın
- [ ] 2.3 `Okuma Listesi` sayfasında `Listelerim` linkinin yanına `Notlarım` linkini ekle
- [ ] 2.4 `Notlarda ara` kutusunu (öteki yazı kutularının görünümünde, `q` adreste, en çok 100 karakter yazılabilir) ve 20'lik sayfalamayı ekle; geç gelen eski arama cevabı yeni sonucu ezmesin
- [ ] 2.5 Boş liste ve eşleşme yok mesajlarını ekle; istek başarısızsa boş liste mesajı yerine `İstek tamamlanamadı` göster
- [ ] 2.6 Sayfa, arama, sayfalama ve hata durumu için unit test yaz
