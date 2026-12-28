## conduit-api

- [ ] 1.1 `GET /api/articles/:slug/next` endpoint'ini ekle: makaleyi `get_published` ile bul; adaylar kendisi, `previous` makalesi ve token sahibinin makaleleri dışındaki yayımlanmış makalelerdir. Ortak etiketli ve istenen makaleden eski (`created_at`, eşitlikte `id`) adayların en yenisini seç; yoksa bütün adayların en yenisini seç; aday yoksa `{"article": null}` döndür. Yayın zamanı gelmiş zamanlanmış makaleler listelerdeki gibi önce yayımlanmış olsun.
- [ ] 1.2 Cevabı liste öğesi biçiminde (`body` olmadan) döndür; token `GET /api/articles/:slug` isteğindeki gibi isteğe bağlıdır. `previous` güncel ya da eski `slug` olabilir; tanınmıyorsa yok say.
- [ ] 1.3 Unit test: başka yayımlanmış makale yokken, kalan tek makale `previous` iken ya da kalan bütün makaleler okuyucunun kendisininken (yanında taslak olsa da) `article` alanı `null` olur.
- [ ] 1.4 Unit test: yayın zamanı aynı olan adaylarda sıra `id` ile sabittir; yayın zamanı gelmiş zamanlanmış makale seçilebilir; geçersiz token oturumsuz sayılır; eski `slug` ile verilen `previous` de atlanır; NUL karakterli `previous` sunucu hatası üretmez.
- [ ] 1.5 Unit test: seçilen makale ya da yazarı istek sırasında silinirse cevap sunucu hatası olmaz.

## conduit-web

- [ ] 2.1 Yayımlanmış makalenin sayfasında sıradaki makaleyi, oturum varsa token ile iste ve etiketlerle yorumlar arasında `.next-article` bölümünde göster; uzun kelimeler satır kırsın.
- [ ] 2.2 Başlık bağlantısına basılınca yeni makaleyi sayfanın en üstünden aç ve ayrılınan makalenin `slug` değerini gezinme durumunda (router state) taşı; yeni sayfa bunu `previous` olarak göndersin.
- [ ] 2.3 Unit test: `article` alanı `null` ise ya da istek başarısız olursa bölüm görünmez, makale sayfasının geri kalanı aynen çalışır.
- [ ] 2.4 Unit test: makale doğrudan ya da listeden açılınca `previous` gönderilmez; tarayıcıda geri dönülünce sayfa ilk açılışındaki `previous` değerini kullanır.
- [ ] 2.5 Kâğıt zeminde `.next-article` bölümünü zemine uydur: beyaz zemin kalmasın; başlık, açıklama ve yazar adı en az 4.5 kontrastla okunsun.
