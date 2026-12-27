# Makalenin altında sıradaki yazı

## Neden

Bir yazıyı bitiren okuyucu, okuyacak başka bir yazı bulmak için ana sayfaya dönmek zorunda kalıyor.

## Ne değişiyor

- Yayımlanmış makalenin sayfasında, gövde ve etiketlerin altında, yorumlardan önce `Sıradaki yazı` bölümü çıkar.
- Bölümde bir makalenin başlığı, açıklaması ve yazarı görünür; başlığa basınca o makale en üstten açılır.
- Sıradaki yazı, okunandan hemen önce yayımlanmış makaledir. En eski makalede en yeni makaleye dönülür.
- Sitede başka yayımlanmış makale yoksa bölüm görünmez.

## Kullanıcı

Makale okuyan ziyaretçi ve oturumlu kullanıcı.

## Kapsam dışı

- Etikete, yazara, takibe, beğeniye ya da okuma geçmişine göre öneri.
- Birden çok öneri ya da öneri listesi.
- Okunmuş makaleleri ve kullanıcının kendi makalelerini atlamak.
- "Önceki yazı" bağlantısı.
- Sayfa sonuna gelince sıradaki makaleyi kendiliğinden açmak ya da altına eklemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: sıradaki makaleyi döndüren endpoint.
2. `conduit-web`: makale sayfasındaki `Sıradaki yazı` bölümü.

### Mevcut durum

- Makale sayfasında etiketlerden sonra doğrudan yorumlar gelir, başka bir makaleye öneri yoktur: `conduit-web:src/ArticlePage.tsx:266`
- API'de bir makalenin komşusunu döndüren endpoint yoktur; tek makale okuması yalnızca istenen makaleyi döndürür: `conduit-api:src/conduit/api/articles.py:154`
- Listeler en yeniden eskiye, zamanı aynı olanlarda `id` sırasıyla dizilir: `conduit-api:src/conduit/repositories/articles.py:134`
- Genel liste taslakları içermez: `conduit-api:src/conduit/repositories/articles.py:91`
- Makale sayfası her `slug` için baştan kurulur: `conduit-web:src/App.tsx:33`

### Değişecekler ve eklenecekler

- Yeni endpoint: `GET /api/articles/:slug/next`.
- Makale sayfasına `Sıradaki yazı` bölümü eklenir.
- Mevcut endpoint'lerin ve sayfa öğelerinin davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
