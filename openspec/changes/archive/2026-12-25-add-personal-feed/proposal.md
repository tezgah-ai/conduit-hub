# Kişisel akış

## Neden

Genel liste büyüdükçe takip edilen yazarların makaleleri kaybolur.

## Ne değişiyor

- `GET /api/articles/feed` eklenir: oturumlu kullanıcının takip ettiği yazarların makalelerini en yeniden eskiye, `limit`, `offset` ve `articlesCount` ile döndürür.
- Ana sayfaya oturumlu kullanıcı için `Your Feed` sekmesi eklenir.
- `/?feed=following` adresi kişisel akışı açar ve sayfalanır. Bu adresi bugün açan oturumlu kullanıcı `Global Feed` görür; bundan sonra kendi akışını görecektir.

## Kullanıcı

- Oturumlu kullanıcı: takip ettiği yazarların makalelerini ayrı bir sekmede görür.
- Ziyaretçi: `Your Feed` sekmesini görmez, ana sayfayı bugünkü gibi kullanır.

## Kapsam dışı

- Oturumlu kullanıcı için `/` adresinde varsayılan sekmeyi `Your Feed` yapmak.
- `GET /api/articles/feed` isteğinde `tag`, `author` ya da `favorited` süzgeci.
- Yeni makale bildirimi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: feed endpoint'i.
2. `conduit-web`: sekme, adres ve sayfalama; `conduit-api` değişikliğine bağlıdır.

### Mevcut durum

- `GET /api/articles/feed` endpoint'i yoktur; istek tek makale route'una `slug=feed` olarak düşer. conduit-api:src/conduit/api/articles.py:81
- Bu slug'da makale bulunmadığı için bugünkü cevap, token olsun olmasın, 404 `{"errors": {"article": ["not found"]}}` olur. conduit-api:src/conduit/services/articles.py:67
- `feed` slug'ı ayrılmıştır, hiçbir makale bu slug'ı alamaz. conduit-api:src/conduit/services/articles.py:17
- Bir kullanıcının takip ettiği yazarlar veritabanında tutulur ve listede `author.following` için sorgulanır. conduit-api:src/conduit/services/follows.py:20
- `limit` ve `offset` doğrulaması makale listesi için vardır. conduit-api:src/conduit/services/validation.py:61
- Ana sayfa yalnızca `page` parametresini okur. `/?feed=following` bugün, oturum olsun olmasın, `Global Feed` sekmesini etkin gösterir ve bütün makaleleri listeler. conduit-web:src/HomePage.tsx:141
- `.feed-toggle` içinde `Global Feed` ve etiket sayfasında etiket sekmesi vardır. conduit-web:src/HomePage.tsx:166
- Ana sayfa oturum bilgisini almaz. conduit-web:src/App.tsx:73
- Sayfalama linkleri adresin sonuna `?page=N` ekler. conduit-web:src/HomePage.tsx:78

### Değişecekler ve eklenecekler

- `conduit-api`: `GET /api/articles/feed` endpoint'i. Bugünkü 404 yerine token varsa 200, yoksa 401 döner.
- `conduit-web`: oturumlu kullanıcıya `Your Feed` sekmesi, kişisel akış listesi ve `/?feed=following&page=N` sayfalaması.
- Değişen davranış: oturumlu kullanıcı için `/?feed=following` artık bütün makaleler yerine yalnızca takip edilen yazarların makalelerini gösterir. Ziyaretçi için bu adresin davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
