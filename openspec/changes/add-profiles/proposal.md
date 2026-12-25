# Profil sayfası ve takip

## Neden

Kullanıcı sevdiği yazarların makalelerine ulaşmak ister. Bugün yazar linkleri boş bir sayfaya gider ve yazar takip edilemez.

## Ne değişiyor

- API'ye `GET /api/profiles/:username` ile `POST` ve `DELETE /api/profiles/:username/follow` eklenir.
- Makale ve yorum cevaplarındaki `author.following`, isteği yapan kullanıcının takip durumunu gösterir.
- Web uygulamasına yazarın bilgilerini ve makalelerini sayfalayarak gösteren `/profile/:username` adresi eklenir.
- Profil ve makale sayfasına `Follow {username}` / `Unfollow {username}` düğmesi eklenir.

## Kullanıcı

Yazarın profilini ve makalelerini görmek isteyen ziyaretçi ve yazarı takip etmek isteyen oturumlu kullanıcı.

## Kapsam dışı

- Takip edilen yazarların akışı (`GET /api/articles/feed`, `Your Feed` sekmesi, `/?feed=following`).
- Favorileme: `/profile/:username/favorites` adresi, `Favorited Articles` sekmesi ve favori butonu.
- Takipçi ve takip edilen sayıları ya da listeleri.
- Ana sayfa ve profil kartlarında ya da yorumlarda takip düğmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: takip kaydı, profil endpoint'leri ve `following` alanı.
2. `conduit-web`: profil sayfası ve takip düğmesi; yeni endpoint'lere bağımlıdır.

`conduit-hub` kodu değişmez.

### Mevcut durum

- API'de profil router'ı yoktur; `/api/profiles/...` istekleri bugün başarılı cevap vermez. conduit-api:src/conduit/main.py:10
- Makale ve yorum cevaplarındaki `author.following` her zaman `false` döner. conduit-api:src/conduit/api/formats.py:15
- Makale listesi ve tek makale okuma `Authorization` header'ını okumaz. conduit-api:src/conduit/api/articles.py:34
- Yorum listesi `Authorization` header'ını okumaz. conduit-api:src/conduit/api/comments.py:37
- Kullanıcı username ile bulunabilir. conduit-api:src/conduit/services/users.py:19
- Takip ilişkisini tutan bir tablo yoktur; son migration yorum tablosunu ekler. conduit-api:migrations/versions/0003_create_comments.py:1
- Web'de `/profile/:username` için sayfa yoktur; adres bugün navbar ve footer arasında boş içerik gösterir. conduit-web:src/App.tsx:77
- Makale kartı yazar için `/profile/<username>` linki verir. conduit-web:src/HomePage.tsx:18
- Makale sayfası yazar olmayan kullanıcıya hiçbir düğme göstermez. conduit-web:src/ArticlePage.tsx:75
- Web makaleyi token göndermeden okur. conduit-web:src/api.ts:101

### Değişecekler ve eklenecekler

- Üç profil endpoint'i ve takip kaydı eklenir.
- Makale listesi, tek makale ve yorum listesi geçerli token'ı okur; yalnızca takip edilen yazarın `following` değeri `true` olur. Bugün takip kaydı oluşturulamadığı için mevcut isteklerin cevabı değişmez.
- Token'sız ya da geçersiz token'lı okuma istekleri bugünkü gibi 200 döner.
- `/profile/:username` adresinin bugünkü boş içeriği yerine profil sayfası gelir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
