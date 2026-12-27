## conduit-api

- [ ] 1.1 Okuma kayıtları için model ve migration ekle: makale ile kullanıcı ya da `readerId`; iki durum için ayrı benzersizlik kısıtı; makale ve kullanıcı silinince kayıt da silinsin
- [ ] 1.2 `POST /api/articles/:slug/reads` endpoint'ini ekle: yayımlanmış makale kontrolü, token yoksa ya da geçersizse `readerId` doğrulaması (NUL karakteri `is invalid`), yazarı sayma; aynı anda gelen aynı okuma sunucu hatası vermeden bir kez yazılsın
- [ ] 1.3 `GET /api/articles/:slug/reads` endpoint'ini ekle: sırayla kimlik, yayımlanmış makale, yazarlık kontrolü
- [ ] 1.4 Unit test yaz: aynı anda gelen okumalar, makale silinince kayıtların silinmesi, eski `slug` ile okuma, ayrıştırılamayan gövde, `null`, boşluk ve string olmayan `readerId`

## conduit-web

- [ ] 2.1 Makale sayfasında, taslak değilse güncel `slug` ile okumayı bildir; varsa token'ı, her durumda `localStorage`'da saklanan `readerId` değerini gönder. `readerId` HTTPS olmayan ortamda da üretilebilsin; bildirim hatası sayfayı etkilemesin
- [ ] 2.2 Yazara `.article-meta` içinde `.read-count` öğesini göster; taslakta ya da sayı alınamazsa gösterme
- [ ] 2.3 Unit test yaz: okuma bildirimi, sayının yazara gösterimi, tekil ve çoğul metin
