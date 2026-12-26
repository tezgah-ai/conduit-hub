# Taslak makale

## Neden

Bugün kaydedilen her makale hemen herkese görünür; yazar yarım kalan metnini saklayamaz.

## Ne değişiyor

- `POST` ve `PUT /api/articles` isteğe bağlı `draft` alanını alır; Article cevapları `draft` alanını taşır.
- Taslağı yalnızca yazarı okur, düzenler ve siler. Taslak hiçbir listede ve etiketlerde görünmez, favorilenemez ve yorum almaz.
- `GET /api/articles/drafts` istek yapanın taslaklarını döndürür.
- `draft: false` taslağı yayımlar; yayımlanmış makale taslağa çevrilemez.
- Web'de `Save Draft` düğmesi, profilde `Drafts` sekmesi ve makale sayfasında `Draft` işareti olur.

## Kullanıcı

Makalesini yayımlamadan saklamak isteyen oturumlu yazar.

## Kapsam dışı

- Yayımlanmış makaleyi taslağa geri çevirmek.
- Zamanlanmış yayımlama, otomatik kaydetme ve sürüm geçmişi.
- Taslağı başka bir kullanıcıyla paylaşmak.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: veri modeli, endpoint'ler ve erişim kuralları.
2. `conduit-web`: editor, profil sekmesi ve makale sayfası; API'ye bağlıdır.

### Mevcut durum

- Makalede yayım durumu tutan bir alan yoktur: `conduit-api:src/conduit/models/article.py:15`
- `POST /api/articles` `draft` alanını yok sayar; `{"draft": true}` içeren geçerli istek 201 döner ve makale herkese görünür: `conduit-api:src/conduit/services/validation.py:146`
- `PUT /api/articles/:slug` isteğinde yalnızca `{"draft": true}` gönderilirse bugün 200 döner ve hiçbir şey değişmez: `conduit-api:src/conduit/services/articles.py:108`
- `GET /api/articles/drafts` bugün `drafts` slug'lı makaleyi arar; yoksa 404 döner: `conduit-api:src/conduit/api/articles.py:100`
- `Drafts` başlıklı makale bugün `drafts` slug'ını alabilir, çünkü ayrılmış tek slug `feed`dir: `conduit-api:src/conduit/services/articles.py:17`
- Liste ve akış sorguları bütün makaleleri döndürür ve `createdAt` değerine göre sıralar: `conduit-api:src/conduit/repositories/articles.py:44`
- Etiket listesi bütün makalelerin etiketlerini sayar: `conduit-api:src/conduit/repositories/articles.py:54`
- Yazar olmayan kullanıcının değiştirme isteği 403 alır: `conduit-api:src/conduit/services/articles.py:101`
- Editor'de tek kaydetme düğmesi `Publish Article`'dır: `conduit-web:src/EditorPage.tsx:172`
- Profilde yalnızca `My Articles` ve `Favorited Articles` sekmeleri vardır: `conduit-web:src/ProfilePage.tsx:92`
- Makale sayfası her makalede yorum bölümünü gösterir: `conduit-web:src/ArticlePage.tsx:150`
- Web yorumları token göndermeden okur: `conduit-web:src/api.ts:281`

### Değişecekler ve eklenecekler

- Makaleye yayım durumu eklenir; migration mevcut makaleleri yayımlanmış sayar.
- `draft: true` içeren `POST` artık taslak oluşturur. Boolean olmayan `draft` 422 alır (bugün yok sayılıyor).
- Yayımlanmış makaleye `draft: true` içeren `PUT` artık 422 alır (bugün 200).
- `drafts` ayrılmış slug olur. `Drafts` başlıklı yeni makale başka bir slug alır; `drafts` slug'lı mevcut makalenin slug'ı migration ile değişir.
- `GET /api/articles/drafts` eklenir.
- Listeler, akış ve etiketler yalnızca yayımlanmış makaleleri kullanır.
- Web'e `Save Draft` düğmesi, `/profile/:username/drafts` sayfası ve `Draft` işareti eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Makale okuma`: bugün var olan her `slug` herkese 200 döner → bu işten sonra taslağın `slug`'ı yazarı dışındakilere 404 döner.
- `Makale güncelleme`: bugün `draft` alanı yok sayılır → bu işten sonra `draft: false` taslağı yayımlar; yayımlanmış makalede `draft: true` ve boolean olmayan değer 422 alır.
- `Makaleyi yalnızca yazarı değiştirir`: bugün yazar olmayan kullanıcı 403 alır → bu işten sonra makale taslaksa 404 alır.
