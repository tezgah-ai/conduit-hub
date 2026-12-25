# Makale oluşturma, okuma, düzenleme ve silme

## Neden

Makale ürünün ana içeriğidir. Kullanıcı makale yayımlayabilmeli, düzenleyebilmeli ve silebilmeli; herkes makaleyi okuyabilmelidir.

## Ne değişiyor

- API'ye `POST /api/articles`, `GET /api/articles/:slug`, `PUT /api/articles/:slug` ve `DELETE /api/articles/:slug` eklenir.
- Web uygulamasına `/editor`, `/editor/:slug` ve `/article/:slug` sayfaları eklenir.
- Makale gövdesi Markdown'dan üretilen HTML olarak gösterilir; gövdedeki HTML ve script çalıştırılmaz.
- Oturumlu kullanıcının navbar'ına `/editor` adresine giden `New Article` linki eklenir.

## Kullanıcı

Makale yazan giriş yapmış Conduit kullanıcısı ve makaleleri okuyan herkes (oturumsuz ziyaretçi dahil).

## Kapsam dışı

- Makale listeleri ve feed (`GET /api/articles`, `GET /api/articles/feed`), ana sayfa akışı ve sayfalama.
- Etiket listesi (`GET /api/tags`) ve etikete göre filtreleme.
- Yorumlar.
- Favorileme ve takip etme: `favorited` ve `following` her zaman `false`, `favoritesCount` her zaman `0` döner; bu butonlar gösterilmez.
- Profil sayfası (`/profile/<username>`); makale sayfasındaki yazar linkinin hedefi bu işte yapılmaz.
- Taslak kaydetme, önizleme, sürüm geçmişi, silinen makaleyi geri getirme ve resim yükleme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: makale tablosu ve dört endpoint.
2. `conduit-web`: editor ve makale sayfaları, navbar linki; yeni endpoint'lere bağımlıdır.

`conduit-hub` kodu değişmez.

### Mevcut durum

- API yalnızca health, version ve users router'larını bağlar; `/api/articles` altındaki istekler bugün başarılı cevap vermez. conduit-api:src/conduit/main.py:10
- Veritabanında yalnızca kullanıcı tablosunu oluşturan migration vardır. conduit-api:migrations/versions/0001_create_users.py:1
- Token doğrulaması hazırdır: token yoksa `is missing`, geçersizse `is invalid` ile 401 döner. conduit-api:src/conduit/services/users.py:78
- Hata cevapları `{"errors": {...}}` biçimindedir. conduit-api:src/conduit/core/errors.py:13
- Kayıt ve güncellemede eksik, `null` ya da boş alan `can't be blank`, string olmayan alan `is invalid` alır. conduit-api:src/conduit/services/validation.py:36
- Web'de `/editor`, `/editor/:slug` ve `/article/:slug` adresleri yoktur; bu adresler bugün boş içerik gösterir. conduit-web:src/App.tsx:54
- Oturumlu navbar'da `Settings` ve username linki vardır, `New Article` linki yoktur. conduit-web:src/Navbar.tsx:31
- Web'in bağımlılıkları arasında Markdown kütüphanesi yoktur. conduit-web:package.json:13

### Değişecekler ve eklenecekler

- Makale tablosu ve dört makale endpoint'i eklenir.
- `/editor`, `/editor/:slug` ve `/article/:slug` adreslerinin bugünkü boş içeriği yerine sayfalar gelir.
- Oturumlu navbar'a `New Article` linki eklenir.
- Web'e Markdown'ı güvenli HTML'e çeviren bir bağımlılık eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
