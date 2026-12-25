## conduit-api

- [ ] 1.1 Favoriler tablosu için model ve migration ekle: `(user_id, article_id)` birleşik primary key, `article_id` için `ondelete="CASCADE"`
- [ ] 1.2 Favoriye ekleme, çıkarma, sayı ve kullanıcıya göre durum sorgularını ekle; liste için sayı ve durum makale başına ayrı sorgu olmadan alınsın
- [ ] 1.3 `POST` ve `DELETE /api/articles/{slug}/favorite` endpoint'lerini ekle (sıra: kimlik, varlık; tekrarlanan istek aynı sonucu verir, `updatedAt` değişmez)
- [ ] 1.4 Bütün Article cevaplarında `favorited` ve `favoritesCount` alanlarını gerçek değerlerle doldur
- [ ] 1.5 `GET /api/articles` isteğine `favorited` süzgecini ekle
- [ ] 1.6 Unit test'leri ekle

## conduit-web

- [ ] 2.1 API istemcisine favoriye ekleme, çıkarma ve `favorited` süzgecini ekle
- [ ] 2.2 Favori düğmesi bileşenini ekle (class'lar, sayı, oturumsuzda `/login`, hata mesajı)
- [ ] 2.3 Düğmeyi makale kartına ve yazar olmayanlar için makale sayfasına yerleştir
- [ ] 2.4 `/profile/:username/favorites` route'unu ve profilde `My Articles` / `Favorited Articles` sekmelerini ekle
- [ ] 2.5 Unit test'leri ekle
