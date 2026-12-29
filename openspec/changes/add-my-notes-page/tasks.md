## conduit-api

- [ ] 1.1 #528'in not modelinde son kaydedilme zamanı yoksa alanı ve migration'ını ekle; not her kaydedildiğinde güncellensin, var olan notlar oluşturulma zamanını alsın
- [ ] 1.2 `GET /api/user/notes` endpoint'ini ekle: yalnızca token sahibinin notları, son kaydedilen önce (eşitlikte sabit ikinci sıra anahtarı), `limit`/`offset` kuralları `GET /api/articles` ile aynı
- [ ] 1.3 Silinmiş yazıların notlarını listeden ve `notesCount`'tan çıkar; not, yazı ve yazarı tek okumada tutarlı getir, araya giren silme 500 üretmesin
- [ ] 1.4 `q` aramasını yazı aramasının kurallarıyla (kelimelere ayırma, `%` ve `_` düz metin, 100 karakter sınırı, NUL) yalnızca not metnine uygula
- [ ] 1.5 Sıralama, sahiplik, silinen yazı, arama ve sınır durumları için unit test yaz

## conduit-web

- [ ] 2.1 Oturum isteyen `/notes` sayfasını ekle: `Notlarım` başlığı, yazı başlığı linki, yazar adı ve not metni (düz metin, satır sonları korunur, uzun kelime sarılır)
- [ ] 2.2 `Okuma Listesi` sayfasında `Listelerim` linkinin yanına `Notlarım` linkini ekle
- [ ] 2.3 `Notlarda ara` kutusunu (`q` adreste, en çok 100 karakter yazılabilir) ve 20'lik sayfalamayı ekle; geç gelen eski arama cevabı yeni sonucu ezmesin
- [ ] 2.4 Boş liste ve eşleşme yok mesajlarını ekle; istek başarısızsa boş liste mesajı yerine `İstek tamamlanamadı` göster
- [ ] 2.5 Sayfa, arama, sayfalama ve hata durumu için unit test yaz
