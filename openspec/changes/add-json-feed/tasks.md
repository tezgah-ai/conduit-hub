## conduit-api

- [ ] 1.1 `GET /api/json-feed/authors/<username>` ve `GET /api/json-feed/tags/<etiket>` adreslerini ekle. RSS adresleriyle aynı yol eşleşmesini (`/` içeren ad ve etiket dahil), aynı yazar kontrolünü, aynı arama çağrısını, 20 sınırını ve silinen kayıtta yeniden deneme davranışını kullan; `Authorization` header'ını okuma.
- [ ] 1.2 Cevabı JSON Feed 1.1 olarak `application/feed+json; charset=utf-8` ile üret: `version`, `title`, `home_page_url`, `feed_url` (ad ve etiket URL kodlamalı), `description`, `items`. `title` ve `description` RSS `channel` değerleriyle aynı olsun.
- [ ] 1.3 Öğeleri `id` (RSS `guid` ile aynı), `url`, `title`, `content_text`, `date_published` (UTC, saniyeye kadar) ve `authors` alanlarıyla üret. Metinleri HTML escape etme; `content_html` ekleme. Yazar ayrı sorguda okunurken hesabı silinen yazının öğesini RSS'teki gibi atla.
- [ ] 1.4 Unit test'leri yaz: iki adresin alanları ve `Content-Type`, boş liste, olmayan yazar, `/` içeren ad ve etiket, RSS ile aynı yazılar ve sıra, okuma sırasında silinen yazar hesabı (500 dönmemeli).
