# Profilde takipçi sayısı

## Neden

Kullanıcı kaç takipçisi olduğunu göremiyor. Takip kaydı tutuluyor ama sayısı hiçbir yerde gösterilmiyor.

## Ne değişiyor

- Profil sayfasında yazarın takipçi sayısı `Followers: N` olarak görünür.
- Profil endpoint'lerinin cevabındaki `profile` nesnesine `followersCount` alanı eklenir.
- Profil sayfasında takip et ya da bırak düğmesine basılınca sayı sayfa yenilenmeden güncellenir.

## Kullanıcı

Kendi profiline bakıp takipçi sayısını görmek isteyen kullanıcı. Aynı sayıyı başkasının profiline bakan kullanıcı ve oturumsuz ziyaretçi de görür.

## Kapsam dışı

- Takipçilerin listesi (kimlerin takip ettiği).
- Takip edilen kişi sayısı ya da listesi.
- Makale ve yorum cevaplarındaki `author` nesnesine sayı eklemek ve makale sayfasında sayı göstermek.
- Başka kullanıcıların takibiyle sayının açık sayfada kendiliğinden güncellenmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `followersCount` alanını döndürür.
2. `conduit-web`: alanı profil sayfasında gösterir; `conduit-api`'ye bağımlıdır.

### Mevcut durum

- `GET /api/profiles/:username` cevabında `username`, `bio`, `image` ve `following` alanları var, takipçi sayısı yok: `conduit-api:src/conduit/api/formats.py:15`
- Takip et ve bırak istekleri de aynı profil cevabını döndürür: `conduit-api:src/conduit/api/profiles.py:16`
- Makale ve yorumlardaki `author` nesnesi aynı biçimlendiriciyi kullanır: `conduit-api:src/conduit/api/articles.py:32`
- Kullanıcının kendini takibi kaydedilmez: `conduit-api:src/conduit/services/follows.py:12`
- Hesap silinince o kullanıcının takip kayıtları da silinir: `conduit-api:src/conduit/repositories/users.py:57`
- Profil sayfasının `.user-info` bölümü avatar, username ve `bio` gösterir: `conduit-web:src/ProfilePage.tsx:67`
- Profil sayfasında takip düğmesine basılınca yalnızca `following` değeri güncellenir: `conduit-web:src/ProfilePage.tsx:87`

### Değişecekler ve eklenecekler

- `conduit-api`: profil cevabına takipçi sayısı eklenir. Mevcut alanların değerleri değişmez.
- `conduit-web`: `.user-info` bölümüne `.followers-count` öğesi eklenir ve takip düğmesinden sonra sayı sunucunun cevabından güncellenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
