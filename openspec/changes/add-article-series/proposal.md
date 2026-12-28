# Yazıları seri yapma

## Neden

Yazarlar uzun konuları birkaç yazıya bölüyor, ama okuyan kişi sıradaki bölümü bulamıyor.

## Ne değişiyor

- Editor'e isteğe bağlı bir `Seri adı` alanı eklenir. Aynı yazarın aynı seri adını taşıyan yazıları bir seri olur.
- Serideki bir yazının sayfasında, metnin üstünde seri adı, yazının kaçıncı olduğu, toplam yazı sayısı ve bütün bölümlerin listesi görünür.
- Bölümler yayım tarihine göre, eskiden yeniye sıralanır.
- Seri bilgisi kullanıcının dışa aktarma dosyasına da girer.

## Kullanıcı

- Yazar: yazıyı yazarken ya da sonradan düzenlerken seriye ekler, seriden çıkarır.
- Okuyan (oturumlu ya da oturumsuz): serideki yerini görür ve öteki bölümlere geçer.

## Kapsam dışı

- Bölümlerin elle sıralanması ya da yazıya numara verilmesi.
- Editor'de var olan seri adlarının önerilmesi ya da listeden seçilmesi.
- Bir serinin adını bütün yazılarında tek seferde değiştirme.
- Ayrı bir seri sayfası, serileri listeleme, seriyi takip etme ya da seri bildirimi.
- Birden çok yazarın ortak serisi ve bir yazının birden çok seride olması.
- Ana sayfa, profil ve öteki listelerdeki kartlarda seri gösterimi.
- `Sıradaki yazı` bölümünün davranışı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: seri alanı, seri endpoint'i ve dışa aktarma.
2. `conduit-web`: editor alanı ve makale sayfasındaki seri bölümü.

### Mevcut durum

- Makalede seriye ait bir alan yoktur: `conduit-api:src/conduit/models/article.py:36`.
- Article cevabının alanları tek yerde üretilir ve `series` içermez: `conduit-api:src/conduit/api/articles.py:25`.
- `POST` ve `PUT` isteklerinde tanınmayan `series` alanı bugün yok sayılır, istek başarılı olur: `conduit-api:src/conduit/services/validation.py:176`.
- Yayımlanan taslağın `createdAt` değeri yayım anı olur: `conduit-api:src/conduit/services/articles.py:228`.
- Editor'de başlık, açıklama, gövde, etiket ve yayın zamanı alanları vardır: `conduit-web:src/EditorPage.tsx:164`.
- Makale sayfasında gövdeden önce yalnızca hata listesi bulunur: `conduit-web:src/ArticlePage.tsx:328`.
- Yazdırmada `.article-main` içinde yalnızca gövde ve adres kalır: `conduit-web:public/styles.css:3066`.
- Dışa aktarılan makale alanları arasında seri yoktur: `conduit-api:src/conduit/api/exports.py:26`.

### Değişecekler ve eklenecekler

- Article cevaplarına `series` alanı (string ya da `null`) eklenir.
- `POST /api/articles` ve `PUT /api/articles/:slug` `series` alanını kabul eder ve doğrular.
- Yeni endpoint: `GET /api/articles/:slug/series`.
- Dışa aktarmadaki her makaleye `series` alanı eklenir.
- Editor'e `input[name="series"]`, makale sayfasına `.article-series` bölümü eklenir.
- Veritabanına makalenin seri adını tutan bir migration eklenir. Var olan yazılar serisiz kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
