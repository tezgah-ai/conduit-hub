# Yazıyı yorumlara kapatma

## Neden

Yazar bazı yazılarına yorum gelmesini istemiyor. Bugün yayımlanmış her makale, giriş yapmış herkesten yorum alır; yazar yalnızca eklenen yorumu sonradan gizleyebilir.

## Ne değişiyor

Yazar, yayımlanmış makalesinin sayfasından yorumları `Close Comments` ile kapatır, `Open Comments` ile yeniden açar. Kapalı makaleye kimse yeni yorum ekleyemez. Mevcut yorumlar görünmeye devam eder.

## Kullanıcı

- Makale yazarı: yorumları makale bazında kapatır ve açar.
- Okur: kapalı makalede yorum formu yerine `Comments are closed` metnini görür.

## Kapsam dışı

- Editor'den ya da makale oluştururken yorumları kapatma; taslağı ve zamanlanmış makaleyi yayımdan önce kapatma.
- Bütün makaleler için tek bir hesap ayarı.
- Belirli kullanıcıların yorumunu engelleme.
- Kapatınca mevcut yorumları silme ya da gizleme.
- Kapalı makalede mevcut yorumun düzenlenmesini engelleme.
- Makale listelerinde yorumların kapalı olduğunu gösterme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: alan, migration, endpoint'ler ve yorum ekleme kontrolü.
2. `conduit-web`: düğme ve kapalı makale görünümü.

### Mevcut durum

- Yorum ekleme kimlik, makale ve alan kontrolünden geçen her isteği kabul eder, 201 döner: `conduit-api:src/conduit/api/comments.py:33`
- Yorum düzenleme, gizleme ve silme ayrı endpoint'lerdir; yorum eklemeden bağımsız çalışır: `conduit-api:src/conduit/api/comments.py:53`
- Yorum ve favori, yalnızca yayımlanmış makalede çalışır; taslak 404 döner: `conduit-api:src/conduit/services/articles.py:74`
- Makalede yorumların durumunu tutan bir alan yoktur: `conduit-api:src/conduit/models/article.py:20`
- Makale cevabının alanları tek yerde üretilir: `conduit-api:src/conduit/api/articles.py:15`
- Makale güncellemesi `updatedAt` değerini değiştirir; kapatma bu yoldan geçmez: `conduit-api:src/conduit/services/articles.py:135`
- Makale sayfası yazara `Edit Article` ve `Delete Article` işlemlerini gösterir: `conduit-web:src/ArticlePage.tsx:112`
- Yorum formu her oturumlu kullanıcıya, giriş linkleri her ziyaretçiye gösterilir: `conduit-web:src/Comments.tsx:160`
- Reddedilen yorumda hata listelenir ve yazılan metin alanda kalır: `conduit-web:src/Comments.tsx:102`

### Değişecekler ve eklenecekler

- `POST` ve `DELETE /api/articles/:slug/comment-lock` eklenir.
- Article cevaplarına `commentsClosed` alanı eklenir; mevcut makaleler `false` olur.
- Kapalı makaleye yorum ekleme 403 `comments closed` döner. Açık makalede davranış aynıdır.
- Makale sayfasına yazar düğmesi ve `Comments are closed` metni eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Yorum ekleme`: bugün geçerli her istek yorum oluşturur → bu işten sonra yazarın kapattığı makale bunun dışındadır.
- `Yorum ekleme kontrolleri`: bugün kimlik ve makale kontrolünden sonra `body` doğrulanır → bu işten sonra arada kapalı makale kontrolü vardır; kapalı makalede hatalı `body` 422 yerine 403 alır.
- `Makale sayfasından yorum ekleme`: bugün her oturumlu kullanıcı formu görür → bu işten sonra kapalı makalede form yoktur.
- `Oturumsuz ziyaretçiye yorum formu yerine linkler`: bugün ziyaretçi her makalede giriş linklerini görür → bu işten sonra kapalı makalede linkler yoktur.
