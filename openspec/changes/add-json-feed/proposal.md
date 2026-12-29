# Yazar ve etiket yazıları JSON Feed olarak da alınabilsin

## Neden

Kullanıcı yazıları RSS ile takip edebiliyor, ama kullandığı program JSON Feed istiyor.

## Ne değişiyor

RSS'i olan her yazar ve etiket için bir JSON Feed 1.1 adresi eklenir: `/api/json-feed/authors/<username>` ve `/api/json-feed/tags/<etiket>`. Bu adresler RSS ile aynı yazıları, aynı sırayla ve aynı bilgilerle verir. Sayfada yeni bir şey görünmez.

## Kullanıcı

Bir yazarı ya da etiketi JSON Feed okuyan bir programla, oturum açmadan takip eden okuyucu.

## Kapsam dışı

- Web sayfasına link, düğme ya da otomatik keşif etiketi (`<link rel="alternate">`) eklemek.
- RSS'te olmayan bilgiler: yazının gövdesi, kapak görseli, etiket listesi, güncellenme zamanı.
- 20'den eski yazılar için sayfalama (`next_url`).
- RSS'i olmayan listeler için feed (bütün yazılar, kişisel akış, okuma listeleri).
- RSS adreslerinin cevabını değiştirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-api`.

### Mevcut durum

- RSS adresleri `/api/rss/authors/<username>` ve `/api/rss/tags/<etiket>` olarak iki tanedir: `conduit-api:src/conduit/api/rss.py:71`, `conduit-api:src/conduit/api/rss.py:83`.
- Her iki adres yazıları aynı arama servisinden, en çok 20 tane okur: `conduit-api:src/conduit/api/rss.py:21`, `conduit-api:src/conduit/api/rss.py:74`, `conduit-api:src/conduit/api/rss.py:85`.
- RSS öğesi başlık, adres, değişmeyen kimlik, yayın zamanı, açıklama ve yazarın kullanıcı adını taşır: `conduit-api:src/conduit/api/rss.py:56`.
- Olmayan yazar 404 `{"errors": {"profile": ["not found"]}}` alır: `conduit-api:src/conduit/services/users.py:124`.
- Listeleme kuralları (yalnızca yayımlanmış ve silinmemiş yazılar) `openspec/specs/rss/spec.md` içinde yazılıdır (AC-rss-007).
- Web sunucusu `/api` ile başlayan istekleri API'ye iletir: `conduit-web:vite.config.ts:6`.
- JSON Feed adresi yoktur; `/api/json-feed/...` isteği bugün 404 alır. [tahmin]

### Değişecekler ve eklenecekler

- `conduit-api`: iki yeni JSON Feed adresi ve unit test'leri.
- RSS adresleri ve web uygulaması değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
