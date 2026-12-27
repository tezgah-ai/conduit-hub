## conduit-api

- [ ] 1.1 `GET /api/articles/:slug/next` endpoint'ini ekle: makaleyi `get_published` ile bul; yayımlanmış makaleler içinde listelerdeki sırayla (`created_at`, eşitlikte `id`) hemen sonra geleni, yoksa en yenisini seç; kendisinden başka makale yoksa `{"article": null}` döndür.
- [ ] 1.2 Cevabı liste öğesi biçiminde (`body` olmadan) döndür; token `GET /api/articles/:slug` isteğindeki gibi isteğe bağlıdır.
- [ ] 1.3 Unit test: sitede tek yayımlanmış makale varken (yanında taslak olsa da) `article` alanı `null` olur.
- [ ] 1.4 Unit test: yayın zamanı aynı olan makalelerde `next` zinciri her makaleyi bir kez dolaşır; yayın zamanı gelmiş zamanlanmış makale seçilebilir.
- [ ] 1.5 Unit test: seçilen makale ya da yazarı istek sırasında silinirse cevap sunucu hatası olmaz.

## conduit-web

- [ ] 2.1 Yayımlanmış makalenin sayfasında sıradaki makaleyi iste ve etiketlerle yorumlar arasında `.next-article` bölümünde göster; uzun kelimeler satır kırsın.
- [ ] 2.2 Başlık bağlantısına basılınca yeni makaleyi sayfanın en üstünden aç.
- [ ] 2.3 Unit test: `article` alanı `null` ise ya da istek başarısız olursa bölüm görünmez, makale sayfasının geri kalanı aynen çalışır.
