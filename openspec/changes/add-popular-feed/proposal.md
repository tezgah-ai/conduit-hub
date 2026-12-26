# Ana sayfayı kısaltma ve en çok beğenilenler sekmesi

## Neden

Ana sayfada bir seferde çok fazla makale görünüyor ve kaydırmak yorucu oluyor. Okuyucu ayrıca en çok beğenilen makaleleri bir yerden görebilmek istiyor.

## Ne değişiyor

- Ana sayfadaki listeler (`Global Feed`, `Your Feed`, etiket sayfası) sayfa başına 20 yerine 10 makale gösterir.
- Ana sayfaya herkese açık `Most Favorited` sekmesi eklenir (`/?feed=popular`). Makaleleri beğeni sayısına göre çoktan aza, sayfa başına 10 olacak şekilde listeler.
- `GET /api/articles` isteğe bağlı `sort=favorites` parametresini kabul eder.

## Kullanıcı

Ziyaretçiler ve oturum açmış okuyucular.

## Kapsam dışı

- Profil (`My Articles`, `Favorited Articles`), `Drafts` ve bildirim sayfalarının sayfa boyutu (20 kalır).
- API'nin varsayılan `limit` değeri (20 kalır).
- Zaman aralığına göre popülerlik ("bu hafta en çok beğenilenler").
- Kullanıcının sayfa boyutunu seçmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `sort=favorites` parametresi.
2. `conduit-web`: sayfa boyutu ve yeni sekme; API'deki parametreye bağlıdır.

### Mevcut durum

- Web'de sayfa boyutu 20'dir: `conduit-web:src/HomePage.tsx:15`
- Aynı sabit bildirimler sayfasında da kullanılır: `conduit-web:src/NotificationsPage.tsx:34`
- Profil sayfası ana sayfayla aynı `Feed` bileşenini kullanır: `conduit-web:src/ProfilePage.tsx:123`
- Ana sayfa `feed` parametresinde yalnızca `following` değerini tanır; `/?feed=popular` bugün `Global Feed` gösterir: `conduit-web:src/HomePage.tsx:169`
- `GET /api/articles` bir `sort` parametresi almaz; `sort=favorites` bugün yok sayılır ve 200 ile en yeniden eskiye liste döner: `conduit-api:src/conduit/api/articles.py:47`
- Liste yalnızca zamana ve `id` değerine göre sıralanır: `conduit-api:src/conduit/repositories/articles.py:73`

### Değişecekler ve eklenecekler

- Ana sayfa listelerinde sayfa boyutu 10 olur; 11 ve daha fazla makalede sayfalama görünür.
- `GET /api/articles?sort=favorites` cevabının sırası değişir: en yeniden eskiye yerine beğeni sayısına göre çoktan aza.
- `/?feed=popular` adresi `Global Feed` yerine `Most Favorited` listesini gösterir.
- `.feed-toggle` içine `Most Favorited` sekmesi eklenir.

### Etkilenen mevcut acceptance example'ler

- AC-article-list-020
- AC-article-list-026
- AC-feed-019
- AC-feed-020
- AC-feed-023

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-article-list-020`: bugün `/?page=2` 21. makaleden başlayan 20'lik dilimi gösterir → bu işten sonra 11. makaleden başlayan 10'luk dilimi gösterir.
- `AC-article-list-026`: bugün etiket sayfasının 2. sayfasında tek makale kalması için 21 makale gerekir → bu işten sonra 11 makale yeter.
- `AC-feed-019`: bugün kişisel akışın 2. sayfasında tek makale kalması için 21 makale gerekir → bu işten sonra 11 makale yeter.
- `AC-feed-020`: bugün `/?feed=following&page=2` 21. makaleden başlar → bu işten sonra 11. makaleden başlar.
- `AC-feed-023`: bugün ziyaretçiye `limit=20` dilimi gösterilir → bu işten sonra `limit=10` dilimi gösterilir.
