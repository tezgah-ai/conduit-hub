# Popüler etiketlerde yazı sayısı

## Neden

Ana sayfadaki popüler etiketler, her etikette kaç yazı olduğunu söylemiyor. Okuyucu bir etikete tıklamadan orada ne kadar içerik bulacağını bilemiyor.

## Ne değişiyor

Ana sayfanın kenar çubuğundaki her popüler etiket, yayımlanmış yazı sayısıyla birlikte `dragons (3)` biçiminde görünür. `GET /api/tags` cevabına bu sayıları taşıyan `tagCounts` alanı eklenir; `tags` alanı aynı kalır.

## Kullanıcı

Ana sayfaya bakan herkes: oturumsuz ziyaretçi ve oturumlu kullanıcı.

## Kapsam dışı

- Makale kartlarındaki, makale sayfasındaki, editor'deki ve etiket sayfası sekmesindeki etiketlerin yanına sayı eklemek.
- Etiket listesinin sırasını değiştirmek ya da listeyi belli sayıda etiketle sınırlamak.
- Sayıların sayfa açıkken kendiliğinden güncellenmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `GET /api/tags` cevabına `tagCounts` eklenir.
2. `conduit-web`: kenar çubuğu sayıyı gösterir.

### Mevcut durum

- `GET /api/tags` yalnızca `tags` dizisini döndürür; yazı sayısı cevapta yoktur. `conduit-api:src/conduit/api/tags.py:15`
- Etiketler yalnızca yayımlanmış makalelerden alınır, kullanan makale sayısına göre çoktan aza, eşitlikte alfabetik sıralanır. `conduit-api:src/conduit/repositories/articles.py:139`
- Kenar çubuğundaki `Popular Tags` listesi API'den gelen bütün etiketleri yalnızca adlarıyla gösterir. `conduit-web:src/HomePage.tsx:292`
- Web uygulaması cevaptan yalnızca `tags` dizisini okur. `conduit-web:src/api.ts:303`
- Mevcut acceptance test, kenar çubuğundaki her etiket linkinin metninin etiket adına eşit olmasını bekler (AC-article-list-017). `conduit-hub:acceptance/article-list/test_article_list.py:283`

### Değişecekler ve eklenecekler

- `GET /api/tags` cevabına, `tags` dizisindeki her etiket için yayımlanmış yazı sayısını veren `tagCounts` nesnesi eklenir.
- Kenar çubuğundaki etiket linkinin metni değişir: bugün `dragons`, bu işten sonra `dragons (3)`.

### Etkilenen mevcut acceptance example'ler

- AC-article-list-017

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-article-list-017`: bugün kenar çubuğu etiketleri yalnızca adlarıyla gösteriyor → bu işten sonra her etiketi yazı sayısıyla birlikte gösteriyor.
