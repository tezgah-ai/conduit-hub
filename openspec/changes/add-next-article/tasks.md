## conduit-api

- [ ] 1.1 `GET /api/articles/:slug/next` endpoint'ini ekle: makaleyi `get_published` ile bul; kendisi ve token sahibinin makaleleri dışındaki yayımlanmış makalelerden, ortak etiketi olan en yenisini (`created_at`, eşitlikte `id`) seç; yoksa en yenisini seç; aday yoksa `{"article": null}` döndür. Yayın zamanı gelmiş zamanlanmış makaleler listelerdeki gibi önce yayımlanmış olsun.
- [ ] 1.2 Cevabı liste öğesi biçiminde (`body` olmadan) döndür; token `GET /api/articles/:slug` isteğindeki gibi isteğe bağlıdır.
- [ ] 1.3 Unit test: başka yayımlanmış makale yokken ya da kalan bütün makaleler okuyucunun kendisininken (yanında taslak olsa da) `article` alanı `null` olur.
- [ ] 1.4 Unit test: yayın zamanı aynı olan adaylarda seçim `id` ile sabittir; yayın zamanı gelmiş zamanlanmış makale seçilebilir; geçersiz token oturumsuz sayılır.
- [ ] 1.5 Unit test: seçilen makale ya da yazarı istek sırasında silinirse cevap sunucu hatası olmaz.

## conduit-web

- [ ] 2.1 Yayımlanmış makalenin sayfasında sıradaki makaleyi, oturum varsa token ile iste ve etiketlerle yorumlar arasında `.next-article` bölümünde göster; uzun kelimeler satır kırsın.
- [ ] 2.2 Başlık bağlantısına basılınca yeni makaleyi sayfanın en üstünden aç.
- [ ] 2.3 Unit test: `article` alanı `null` ise ya da istek başarısız olursa bölüm görünmez, makale sayfasının geri kalanı aynen çalışır.
