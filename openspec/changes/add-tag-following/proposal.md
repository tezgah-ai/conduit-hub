# Etiket takibi

## Neden

Kullanıcı bugün yalnızca yazarları takip edebiliyor. İlgilendiği bir konudaki yazıları, yazarını takip etmediği sürece `Akışım` içinde göremiyor.

## Ne değişiyor

- Oturumlu kullanıcı bir etiketi etiket sayfasından (`/tag/<etiket>`) takip edebilir ve takibi bırakabilir.
- `Akışım`, takip edilen yazarların yazılarına ek olarak takip edilen etiketleri taşıyan yazıları da gösterir.
- Hem yazardan hem etiketten (ya da birden çok etiketten) gelen yazı bir kez görünür.
- Engellenen kullanıcının yazısı etiket üzerinden akışa girmez.
- `Akışım` sayfasında takip edilen etiketler listelenir.
- Takip edilen etiketler veri dışa aktarımına girer.

## Kullanıcı

Belirli konuları, yazarından bağımsız olarak izlemek isteyen oturumlu kullanıcı.

## Kapsam dışı

- Takip edilen etiketteki yeni yazı için bildirim.
- Etiketi ana sayfanın kenar çubuğundan, yazı sayfasından ya da ayarlardan takip etme.
- Etiket önerme, etiket arama ve etiketin takipçi sayısı.
- Etiketlerin büyük/küçük harf ya da yazım farklarını birleştirme.
- Engelin `Genel Akış`, `En Beğenilenler`, etiket sayfası ve arama listelerine uygulanması.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: etiket takibi kaydı, endpoint'ler, akış sorgusu, dışa aktarma.
2. `conduit-web`: etiket sayfasındaki düğme ve `Akışım` sayfasındaki etiket listesi; API'ye bağımlıdır.

### Mevcut durum

- Kişisel akış yalnızca takip edilen yazarların yayımlanmış makalelerini döndürür: `conduit-api:src/conduit/repositories/articles.py:118`.
- Hiç kimseyi takip etmeyen kullanıcı bugün `{"articles": [], "articlesCount": 0}` alır: `AC-feed-005`.
- Etiketler makalenin üzerinde serbest metin dizisi olarak durur: `conduit-api:src/conduit/models/article.py:44`.
- Etiket süzgeci birebir ve büyük/küçük harfe duyarlı eşleşir: `conduit-api:src/conduit/repositories/articles.py:108`.
- Makale etiketlerine uzunluk sınırı uygulanmaz: `conduit-api:src/conduit/services/validation.py:195`.
- Engelleme iki yöndeki yazar takiplerini kaldırır ve yenisini reddeder: `AC-blocking-008`, `AC-blocking-009`.
- Etiket sayfasında yalnızca etiket adını taşıyan etkin sekme vardır, takip düğmesi yoktur: `conduit-web:src/HomePage.tsx:436`.
- Dışa aktarma takip edilen yazarları içerir: `AC-data-export-004`.

### Değişecekler ve eklenecekler

- Yeni endpoint'ler: `POST` ve `DELETE /api/tags/:tag/follow`, `GET /api/tags/followed`.
- `GET /api/articles/feed` cevabı, etiket takip eden kullanıcı için o etiketlerin yazılarını da içerir. Etiket takip etmeyen kullanıcının cevabı değişmez.
- `GET /api/user/export` cevabına `followedTags` alanı eklenir.
- Etiket sayfasına takip düğmesi, `Akışım` sayfasına takip edilen etiketler eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Kişisel akış listesi`: bugün akış yalnızca takip edilen yazarların makalelerinden oluşur → bu işten sonra takip edilen etiketleri taşıyan makaleler de akışa girer.
- `Kişisel akış sayfası`: bugün `Akışım` yalnızca takip edilen yazarların makalelerini gösterir → bu işten sonra takip edilen etiketlerin makalelerini de gösterir.
