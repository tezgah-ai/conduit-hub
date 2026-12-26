# Yorum düzenleme

## Neden

Bugün yazım hatası yapan kullanıcı yorumunu silip yeniden yazmak zorundadır; yorumun yeri ve tarihi değişir.

## Ne değişiyor

- Yorum sahibi yorumunun metnini `PUT /api/articles/:slug/comments/:id` ile değiştirebilir.
- Comment cevapları `editedAt` alanını taşır.
- Makale sayfasında yorum yerinde düzenlenir ve düzenlenmiş yorumda herkes `Edited` yazısını görür.

## Kullanıcı

Yorumunu düzeltmek isteyen oturumlu kullanıcı; yorumun sonradan değiştiğini bilmesi gereken bütün okuyucular.

## Kapsam dışı

- Eski metnin saklanması ya da düzenleme geçmişi.
- Başkasının yorumunu düzenleme (makale yazarı dahil).
- Düzenleme için süre sınırı ve bildirim.
- Yorum metnine yeni kurallar (uzunluk sınırı, boşluk kırpma, Markdown).

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: endpoint, `editedAt` alanı ve migration.
2. `conduit-web`: düzenleme arayüzü ve `Edited` yazısı; API'ye bağlıdır.

### Mevcut durum

- Yorum adresinde yalnızca `DELETE` tanımlıdır, `PUT` isteği başarılı cevap almaz: `conduit-api:src/conduit/api/comments.py:83`
- Comment cevabı `id`, `createdAt`, `updatedAt`, `body`, `hidden`, `author` alanlarını taşır: `conduit-api:src/conduit/api/comments.py:14`
- `updatedAt` yalnızca yorum oluşturulurken atanır: `conduit-api:src/conduit/models/comment.py:24`
- Yorum eklemede eksik, `null` ya da boş `body` `can't be blank`, saklanamayan ya da string olmayan `body` `is invalid` alır; metin gönderildiği gibi saklanır: `conduit-api:src/conduit/services/validation.py:192`
- Silmede kontrol sırası kimlik, makale, yorum, sahipliktir: `conduit-api:src/conduit/services/comments.py:60`
- Yorumlar `created_at` ve `id` değerine göre sıralanır: `conduit-api:src/conduit/repositories/comments.py:22`
- Bildirim yorum oluşturulurken üretilir: `conduit-api:src/conduit/services/comments.py:30`
- Yorum kartı metni düz gösterir, sahibine yalnızca silme simgesi sunar: `conduit-web:src/Comments.tsx:151`
- Web'deki `Comment` tipinde `editedAt` yoktur: `conduit-web:src/api.ts:281`

### Değişecekler ve eklenecekler

- `comments` tablosuna boş bırakılabilen düzenlenme anı kolonu eklenir; mevcut yorumlar `null` kalır.
- Bütün Comment cevaplarına `editedAt` alanı eklenir; öteki alanlar aynı kalır.
- `PUT /api/articles/:slug/comments/:id` eklenir.
- Makale sayfasına `Edit`, `Save`, `Cancel` düğmeleri ve `Edited` yazısı eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
