## conduit-api

- [ ] 1.1 Yorumlara varsayılanı açık olan gizlilik sütununu ekleyen migration'ı (mevcut yorumlar açık kalır) ve model alanını yaz
- [ ] 1.2 `POST` ve `DELETE /api/articles/:slug/comments/:id/hide` endpoint'lerini kontrol sırasıyla (kimlik, makale, yorum, makale yazarlığı) ekle
- [ ] 1.3 Yorum listesinde gizli yorumları yalnızca makalenin yazarına ve yorumun sahibine döndür
- [ ] 1.4 Comment cevaplarına `hidden` alanını ekle ve unit test'leri yaz

## conduit-web

- [ ] 2.1 Comment tipine `hidden` alanını ve gizleme/açma isteklerini ekle; yorum listesini oturum token'ı ile iste
- [ ] 2.2 Makale yazarını yorum bileşenine ver; `Hide` / `Unhide` düğmelerini, `Hidden` yazısını ve hata gösterimini ekle
- [ ] 2.3 Unit test'leri yaz
