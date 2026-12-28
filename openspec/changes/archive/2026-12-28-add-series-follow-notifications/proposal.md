# Seri takibi ve yeni bölüm bildirimi

## Neden

Okuyucu bir serinin devamını bekliyor ama yeni bölümü kaçırıyor. Bugün yeni yazıdan haberdar olmanın tek yolu yazarı takip etmek; bu da yazarın bütün yazılarını getiriyor. Yazar da serisinin devamını kaç kişinin beklediğini bilmek istiyor.

## Ne değişiyor

- Seriye ait bir yazının sayfasındaki seri bölümüne `Seriyi takip et` / `Seriyi takibi bırak` butonu gelir.
- Butonun yanında `Yeni yazı çıkınca bildirim gelir` metni görünür; takip ettikten sonra da kalır.
- Takip edilen seride yeni bir yazı yayımlanınca takipçiye bildirim gelir. Yazarı takip etmek gerekmez.
- Yazarı da seriyi de takip eden kişi aynı yazı için tek bildirim alır.
- Takip yazara ve seri adına bağlıdır; harf ve boşluk farkı aynı seri sayılır.
- Yazarın `İstatistikler` tablosunda seriye ait yazının yanında `Seri takipçisi: <n>` yazar.

## Kullanıcı

Bir seriyi okuyan, giriş yapmış üye ve seri yazan yazar.

## Kapsam dışı

- Seri oluşturma, yazıyı seriye ekleme ve bölüm listesinde değişiklik.
- Seriyi toptan yeniden adlandırma ve takipçileri yeni ada taşıma.
- Takip edilen serilerin listelendiği bir sayfa ya da ayar.
- Seri yazılarının kişisel akışa (feed) eklenmesi.
- Takip edilen serilerin veri dışa aktarmasına eklenmesi.
- E-posta ya da push bildirimi.
- Seri takipçi sayısının yazarın istatistik tablosu dışında (yazı sayfası, profil, okuyucular) gösterilmesi.
- Seriyi kimlerin takip ettiğinin listelenmesi ve takipçi sayısının zaman içindeki değişimi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: seri takibi, bildirim üretimi, engelleme, hesap silme ve istatistik cevabındaki takipçi sayısı.
2. `conduit-web`: makale sayfasının seri bölümündeki buton ve istatistik tablosundaki takipçi sayısı (API'ye bağlı).

İşin beklediği #376 (istatistik sayfası) bitti; tablo ve endpoint bugün üründedir.

### Mevcut durum

- Ayrı bir seri kaydı yoktur; seri, yazarın aynı `series_key` değerli makaleleridir: `conduit-api:src/conduit/models/article.py:52`, `AC-article-series-010`.
- Seri adları harf ve `İ`/`I`/`ı`/`i` farkı gözetmeden eşleşir: `conduit-api:src/conduit/services/series.py:4`, `AC-article-series-011`.
- Yeni yazı bildirimi yalnızca yazarın takipçilerine yazılır: `conduit-api:src/conduit/repositories/notifications.py:26`.
- Zamanı gelen yazılar yayımlanırken aynı bildirim üretilir: `conduit-api:src/conduit/repositories/articles.py:27`.
- Engelleme iki yöndeki yazar takiplerini kaldırır: `conduit-api:src/conduit/services/blocks.py:19`.
- Hesap silme takip kayıtlarını siler: `conduit-api:src/conduit/repositories/users.py:90`.
- Seri bölümü yalnızca yayımlanmış, serideki yazının sayfasında çizilir: `conduit-web:src/ArticlePage.tsx:340`, `conduit-web:src/ArticleSeriesSection.tsx:28`.
- Seri bölümünde yazının sahibi `İstatistikler` linkini görür; başkası için orada bir şey yoktur: `conduit-web:src/ArticleSeriesSection.tsx:46`, `AC-article-stats-015`, `AC-article-stats-016`.
- Takip butonu oturumsuz ziyaretçiyi `/login` sayfasına gönderir: `conduit-web:src/FollowButton.tsx:21`.
- Bildirimler sayfası `article` türünü `<username>, <title> makalesini yayımladı` diye gösterir: `conduit-web:src/NotificationsPage.tsx:21`.
- Takip kaydı yalnızca kullanıcılar arasındadır; bir serinin takipçi sayısı bugün tutulmaz: `conduit-api:src/conduit/models/follow.py:7`.
- `GET /api/user/article-stats` öğelerinde seriye ait alan yoktur: `conduit-api:src/conduit/api/articles.py:141`.
- `/stats` tablosunun sütunları `Yazı`, `Okunma`, `Beğeni`, `Yorum`; `Yazı` hücresinde yalnızca başlık linki vardır: `conduit-web:src/StatsPage.tsx:42`, `AC-article-stats-007`.

### Değişecekler ve eklenecekler

- `GET`, `POST` ve `DELETE /api/articles/:slug/series/follow` eklenir.
- Seri takibi kaydı ve migration'ı eklenir.
- Yayımlamadaki bildirim alıcıları yazarın takipçileri ile serinin takipçilerinin birleşimi olur.
- Engelleme ve hesap silme seri takiplerini de kaldırır.
- Makale sayfasının seri bölümüne takip butonu eklenir; yazının sahibi bugünkü gibi `İstatistikler` linkini görür.
- Butonun gösterildiği her durumda yanında `Yeni yazı çıkınca bildirim gelir` metni eklenir.
- `GET /api/user/article-stats` öğelerine `seriesFollowersCount` alanı eklenir.
- İstatistik tablosunun `Yazı` hücresine seri takipçi sayısı eklenir; sütunlar değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Yeni makale bildirimi: bugün yazarı takip etmeyen kimse yeni yazı bildirimi almaz → bu işten sonra yazının serisini takip eden de alır.
