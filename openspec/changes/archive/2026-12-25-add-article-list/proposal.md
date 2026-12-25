# Makale listesi, sayfalama ve etiketler

## Neden

Ziyaretçi okuyacağı makaleyi ana sayfadaki listeden bulur. Bugün makale yalnızca adresi bilinirse açılabiliyor.

## Ne değişiyor

- API'ye `GET /api/articles` (`limit`, `offset`, `tag`, `author`) ve `GET /api/tags` eklenir.
- Web uygulamasının `/` adresine `Global Feed`, makale kartları, etiket kenar çubuğu ve sayfalama eklenir.
- Web uygulamasına yalnızca seçilen etiketin makalelerini sayfalayarak gösteren `/tag/:tag` adresi eklenir.

## Kullanıcı

Conduit'te okuyacak makale arayan herkes (oturumsuz ziyaretçi dahil).

## Kapsam dışı

- Takip edilen yazarların akışı (`GET /api/articles/feed`, `Your Feed` sekmesi, `/?feed=following`).
- `favorited` süzgeci, favorileme ve takip etme: `favorited` ve `following` her zaman `false`, `favoritesCount` her zaman `0` döner; kartta favori butonu gösterilmez.
- Profil sayfası; karttaki yazar linkinin hedefi (`/profile/<username>`) bu işte yapılmaz.
- Yorumlar.
- Arama, başka sıralama seçenekleri ve `limit` için üst sınır.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: liste ve etiket endpoint'leri.
2. `conduit-web`: ana sayfa ve etiket sayfası; yeni endpoint'lere bağımlıdır.

`conduit-hub` kodu değişmez.

### Mevcut durum

- `/api/articles` yolunda yalnızca `POST` tanımlıdır; `GET /api/articles` bugün başarılı cevap vermez. conduit-api:src/conduit/api/articles.py:38
- API health, version, users ve articles router'larını bağlar; `/api/tags` yoktur. conduit-api:src/conduit/main.py:10
- Makalenin etiketleri sırası korunan bir dizi olarak makale satırında tutulur. conduit-api:src/conduit/models/article.py:24
- Tek makale cevabı `body` alanını içerir, `favorited`, `favoritesCount` ve `following` sabittir. conduit-api:src/conduit/api/articles.py:19
- Web'de `/` ve `/tag/:tag` için sayfa yoktur; bu adresler bugün navbar ve footer arasında boş içerik gösterir. conduit-web:src/App.tsx:73
- Makale sayfası `/article/:slug` adresinde hazırdır. conduit-web:src/App.tsx:72
- Navbar'daki `Home` linki `/` adresine gider. conduit-web:src/Navbar.tsx:13

### Değişecekler ve eklenecekler

- `GET /api/articles` ve `GET /api/tags` eklenir; mevcut makale endpoint'lerinin cevapları değişmez.
- `/` ve `/tag/:tag` adreslerinin bugünkü boş içeriği yerine sayfalar gelir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
