# Ana sayfada sayfa başına 50 makale

## Neden

Ana sayfada sık sık sayfa çevirmek gerekiyor. Okuyucu tek sayfada daha çok makale görmek istiyor.

## Ne değişiyor

- Ana sayfanın listeleri (`Global Feed`, `Your Feed` ve etiket sayfası) sayfa başına 20 yerine 50 makale gösterir.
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

- Sayfa boyu tek sabittir ve 20'dir: `conduit-web:src/HomePage.tsx:15`
- Liste istekleri `limit` ve `offset` değerini bu sabitten hesaplar: `conduit-web:src/HomePage.tsx:131`
- Sayfa düğmelerinin sayısı aynı sabitten hesaplanır: `conduit-web:src/HomePage.tsx:82`
- Profil sayfası ana sayfayla aynı liste bileşenini kullanır: `conduit-web:src/ProfilePage.tsx:123`
- Bildirimler sayfası aynı sabiti ve sayfa düğmelerini kullanır: `conduit-web:src/NotificationsPage.tsx:34`
- API gönderilmeyen `limit` için 20 kullanır: `conduit-api:src/conduit/services/validation.py:15`
- Ana sayfada sayfa başına 20 makale beklenir: `openspec/specs/article-list/spec.md:135`
- Kişisel akışta sayfa başına 20 makale beklenir: `openspec/specs/feed/spec.md:128`

### Değişecekler ve eklenecekler

- `Global Feed`, `Your Feed` ve etiket sayfası `limit=50` ister; sayfa düğmeleri 50'ye göre hesaplanır.
- `?page=N` adresleri artık 50'şerlik dilimleri gösterir.
- Liste bileşeni ve sayfa düğmeleri sayfa boyunu kullanıldığı yerden alır; profil, taslak ve bildirim listeleri 20 kalır.

### Etkilenen mevcut acceptance example'ler

- AC-article-list-020
- AC-article-list-021
- AC-article-list-022
- AC-article-list-026
- AC-feed-019
- AC-feed-020
- AC-feed-023

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-article-list-020`: bugün `/?page=2` 21.–40. makaleleri gösterir → bu işten sonra 51.–100. makaleleri gösterir.
- `AC-article-list-021`: bugün `2` düğmesi 21 makalede görünür → bu işten sonra en az 51 makalede görünür.
- `AC-article-list-022`: bugün geçersiz `page` ile 21 makalede `1` düğmesi etkin görünür → bu işten sonra düğmeler en az 51 makalede görünür.
- `AC-article-list-026`: bugün etiket sayfası 21 makalede ikiye bölünür → bu işten sonra 51 makalede bölünür.
- `AC-feed-019`: bugün kişisel akış 21 makalede ikiye bölünür → bu işten sonra 51 makalede bölünür.
- `AC-feed-020`: bugün `/?feed=following&page=2` 21. makaleden başlar → bu işten sonra 51. makaleden başlar.
- `AC-feed-023`: bugün ziyaretçiye `limit=20` cevabındaki makaleler gösterilir → bu işten sonra `limit=50` cevabındakiler gösterilir.
