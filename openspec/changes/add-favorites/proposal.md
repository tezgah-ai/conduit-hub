# Favoriler

## Neden

Favori sayısı ilgi gören makaleyi gösterir, favori listesi de kullanıcının beğendiklerini saklar.

## Ne değişiyor

- `POST` ve `DELETE /api/articles/:slug/favorite` eklenir.
- `favorited` ve `favoritesCount` alanları gerçek değerleri döndürür.
- `GET /api/articles` isteğine `favorited=<username>` süzgeci eklenir. Bu parametreyi bugün gönderen istek süzülmemiş listeyi alır; bundan sonra süzülmüş listeyi alacaktır.
- Makale kartına ve makale sayfasına favori düğmesi, profile `Favorited Articles` sekmesi (`/profile/:username/favorites`) eklenir.

## Kullanıcı

- Oturumlu kullanıcı: makaleleri favorilerine ekler ve çıkarır.
- Ziyaretçi: favori sayısını ve bir kullanıcının favori makalelerini görür.

## Kapsam dışı

- Favori sayısına ya da favoriye eklenme zamanına göre sıralama.
- Bir makaleyi favorilerine eklemiş kullanıcıların listesi.
- Favori bildirimi.
- `GET /api/articles/feed` ve `Your Feed` sekmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: tablo, endpoint'ler, alanlar ve süzgeç.
2. `conduit-web`: düğmeler ve profil sekmesi; `conduit-api` değişikliğine bağlıdır.

### Mevcut durum

- Her makale cevabında `favorited` `false`, `favoritesCount` `0` sabittir. conduit-api:src/conduit/api/articles.py:24
- `GET /api/articles` yalnızca `tag`, `author`, `limit` ve `offset` parametrelerini okur. `?favorited=<username>` bugün yok sayılır ve 200 ile süzülmemiş liste döner. conduit-api:src/conduit/api/articles.py:36
- Favori endpoint'i yoktur; makale route'ları liste, oluşturma, okuma, güncelleme ve silmedir. conduit-api:src/conduit/api/articles.py:35
- Makale silme kaydı doğrudan siler; yorumlar `ondelete="CASCADE"` ile birlikte silinir. conduit-api:migrations/versions/0003_create_comments.py:25
- Web tipleri `favorited` ve `favoritesCount` alanlarını zaten taşır. conduit-web:src/api.ts:76
- Makale kartında favori düğmesi yoktur. conduit-web:src/HomePage.tsx:23
- Makale sayfasında takip düğmesi ve yazar işlemleri vardır, favori düğmesi yoktur. conduit-web:src/ArticlePage.tsx:76
- Profil sayfasında yalnızca `My Articles` sekmesi vardır. conduit-web:src/ProfilePage.tsx:88
- `/profile/:username/favorites` bugün hiçbir route'a uymaz; navbar ve footer arasında içerik gösterilmez. conduit-web:src/App.tsx:86

### Değişecekler ve eklenecekler

- `conduit-api`: favoriler tablosu (migration), iki endpoint, `favorited` ve `favoritesCount` hesabı, `favorited` süzgeci. Makale silinince favori kayıtları da silinir.
- Değişen davranış: `GET /api/articles?favorited=<username>` artık süzülmemiş liste yerine yalnızca o kullanıcının favorilerini döndürür.
- `conduit-web`: kartta ve makale sayfasında favori düğmesi, profilde `Favorited Articles` sekmesi ve `/profile/:username/favorites` route'u.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
