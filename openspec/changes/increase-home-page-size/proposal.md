# Ana sayfada sayfa başına 50 makale

## Neden

Ana sayfada sık sık sayfa çevirmek gerekiyor. Okuyucu tek sayfada daha çok makale görmek istiyor.

## Ne değişiyor

- Ana sayfanın listeleri (`Global Feed`, `Your Feed`, `Most Favorited` ve etiket sayfası) sayfa başına 10 yerine 50 makale gösterir.
- Sayfa düğmeleri bu listelerde 50'den fazla makale olunca görünür.

## Kullanıcı

Ana sayfadaki listeleri okuyan ziyaretçiler ve oturum açmış kullanıcılar.

## Kapsam dışı

- Profil sayfasındaki makale ve favori listeleri, taslak listesi ve bildirimler sayfası: sayfa başına 20 kalır.
- API'nin varsayılan `limit` değeri: 20 kalır.
- Sayfa boyunu kullanıcının seçmesi.
- Sonsuz kaydırma ve sayfa düğmelerinin görünümü.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: ana sayfanın listeleri 50 makale ister ve sayfa sayısını buna göre hesaplar.

### Mevcut durum

- Ana sayfanın sayfa boyu ayrı bir sabittir ve 10'dur: `conduit-web:src/HomePage.tsx:16`
- Ana sayfa bu sabiti bütün listelerine (`Global Feed`, `Your Feed`, `Most Favorited`, etiket) verir: `conduit-web:src/HomePage.tsx:209`
- Liste isteğinin `limit` ve `offset` değeri verilen sayfa boyundan hesaplanır: `conduit-web:src/HomePage.tsx:152`
- Profil, taslak ve bildirim listeleri ayrı olan 20 değerini kullanır: `conduit-web:src/HomePage.tsx:15`
- API gönderilmeyen `limit` için 20 kullanır: `conduit-api:src/conduit/services/validation.py:15`
- Ana sayfada sayfa başına 10 makale beklenir: `openspec/specs/article-list/spec.md:135`
- `Most Favorited` listesinde sayfa başına 10 makale beklenir: `openspec/specs/article-list/spec.md:224`
- Kişisel akışta sayfa başına 10 makale beklenir: `openspec/specs/feed/spec.md:128`

### Değişecekler ve eklenecekler

- `Global Feed`, `Your Feed`, `Most Favorited` ve etiket sayfası `limit=50` ister; sayfa düğmeleri 50'ye göre hesaplanır.
- Bu listelerin `?page=N` adresleri artık 50'şerlik dilimleri gösterir.
- Profil, taslak ve bildirim listeleri 20 kalır.

### Etkilenen mevcut acceptance example'ler

- AC-article-list-020
- AC-article-list-021
- AC-article-list-022
- AC-article-list-026
- AC-article-list-033
- AC-article-list-034
- AC-article-list-035
- AC-article-list-036
- AC-feed-019
- AC-feed-020
- AC-feed-023

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-article-list-020`: bugün `/?page=2` 11.–20. makaleleri gösterir → bu işten sonra 51.–100. makaleleri gösterir.
- `AC-article-list-021`: bugün `2` düğmesi en az 11 makalede görünür → bu işten sonra en az 51 makalede görünür.
- `AC-article-list-022`: bugün geçersiz `page` ile düğmeler 11 makalede görünür → bu işten sonra en az 51 makalede görünür.
- `AC-article-list-026`: bugün etiket sayfası 11 makalede ikiye bölünür → bu işten sonra 51 makalede bölünür.
- `AC-article-list-033`: bugün `Most Favorited` en çok beğenilen 10 makaleyi gösterir → bu işten sonra 50 makaleyi gösterir.
- `AC-article-list-034`: bugün `Most Favorited` ikinci sayfası 11. makaleden başlar → bu işten sonra 51. makaleden başlar.
- `AC-article-list-035`: bugün `/` 10 kart gösterir → bu işten sonra 50 kart gösterir.
- `AC-article-list-036`: bugün sayfalama 10'dan fazla makalede çıkar → bu işten sonra 50'den fazla makalede çıkar.
- `AC-feed-019`: bugün kişisel akış 11 makalede ikiye bölünür → bu işten sonra 51 makalede bölünür.
- `AC-feed-020`: bugün `/?feed=following&page=2` 11. makaleden başlar → bu işten sonra 51. makaleden başlar.
- `AC-feed-023`: bugün ziyaretçiye `limit=10` cevabındaki makaleler gösterilir → bu işten sonra `limit=50` cevabındakiler gösterilir.
