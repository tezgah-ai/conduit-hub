# Yazar ve etiket RSS adresleri

## Neden

Okuyucu yazıları RSS okuyucusundan takip ediyor, ama sitede RSS adresi yok.

## Ne değişiyor

- Her yazarın RSS adresi olur: `/api/rss/authors/<username>`.
- Her etiketin RSS adresi olur: `/api/rss/tags/<etiket>`.
- İki adres de RSS 2.0 döner ve son yirmi yayımlanmış yazıyı yeniden eskiye listeler.
- Taslak, silinmiş ve zamanı gelmemiş yazı listede çıkmaz.

## Kullanıcı

Yazıları bir RSS okuyucusundan takip eden, oturum açmamış okuyucu.

## Kapsam dışı

- Sayfalarda RSS butonu, linki ya da RSS okuyucularının adresi kendiliğinden bulmasını sağlayan `<link rel="alternate">`.
- Yazının tam metni: öğede yalnızca yazının açıklaması bulunur.
- Bütün site, kişisel akış ya da seri için RSS adresi; Atom ve JSON Feed.
- Sayfalama, öğe sayısını seçme, kapak görseli, etiket listesi ve önbellek header'ları (`ETag`, `Last-Modified`).

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-api`: RSS adresleri ve XML üretimi. Tek repo budur.

### Mevcut durum

- RSS adresi ya da RSS ile ilgili bir gereksinim yok; API'ye bağlanan router'lar arasında RSS bulunmuyor: `conduit-api:src/conduit/main.py:22`
- Web sunucusu API'ye yalnızca `/api` ile başlayan adresleri iletiyor: `conduit-web:vite.config.ts:4`
- Liste sorgusu etikete ve yazara göre süzüyor, taslakları dışarıda bırakıyor ve yeniden eskiye sıralıyor: `conduit-api:src/conduit/repositories/articles.py:92`
- Aynı sorgu yolu silinmiş yazıları dışarıda bırakıyor ve okumadan önce zamanı gelen taslakları yayımlıyor: `conduit-api:src/conduit/repositories/articles.py:255`
- Yazar adı birebir eşleşmeyle aranıyor, bulunamayınca 404 `profile: not found` dönüyor: `conduit-api:src/conduit/services/users.py:119`
- Etiket `/` dahil her karakteri içerebiliyor: `conduit-api:src/conduit/api/tags.py:12`
- Web uygulamasının tam adresi `WEB_URL` ile veriliyor: `conduit-api:src/conduit/core/config.py:27`
- Başlık değişince yazının `slug`'ı, dolayısıyla sayfa adresi değişiyor: `conduit-api:src/conduit/services/articles.py:282`

### Değişecekler ve eklenecekler

- İki yeni, oturum istemeyen GET adresi eklenir. Mevcut adreslerin cevabı değişmez.
- Öğelerdeki linkler `WEB_URL` ile kurulan tam sayfa adresleridir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
