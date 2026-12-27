# Makaleyi sonra okumak için kaydetme

## Neden

Kullanıcı ilgisini çeken bir makaleyi o an okuyamayabiliyor ve daha sonra kolayca geri dönmek istiyor. Bugünkü favori, herkese açık bir beğenidir: sayıyı artırır, profilde görünür ve yazara bildirim gönderir. Sonra okumak için kaydetme bunlardan ayrı ve kişiye özel olmalıdır.

## Ne değişiyor

- Giriş yapmış kullanıcı makale sayfasındaki `Sonra Oku` düğmesiyle makaleyi okuma listesine ekler ve `Okuma Listesinden Çıkar` düğmesiyle çıkarır.
- Navbar'daki `Okuma Listesi` linki, kaydedilen makaleleri en son kaydedilen üstte olacak şekilde `/reading-list` sayfasında gösterir.
- Okuma listesi yalnızca sahibine görünür. Kaydetme favori sayısını değiştirmez ve yazara bildirim göndermez.

## Kullanıcı

Makale okuyan, giriş yapmış kullanıcı. Oturumsuz ziyaretçi `Sonra Oku` düğmesine basınca giriş sayfasına gider.

## Kapsam dışı

- Makale kartlarında (ana sayfa, etiket, profil) kaydetme düğmesi.
- "Okundu" işareti ve makale açılınca listeden otomatik çıkarma.
- Okuma listesini paylaşma, klasörleme, sıralama seçme ya da listede arama.
- Hatırlatma bildirimi ya da e-posta.
- Oturumsuz ziyaretçi için tarayıcıda saklanan liste.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: kayıt, endpoint'ler ve `readLater` alanı.
2. `conduit-web`: düğme, sayfa ve navbar linki; yeni API'ye bağlıdır.

### Mevcut durum

- Sonra okumak için kaydetme yoktur; makale üzerindeki kişisel işaret yalnızca favoridir: `conduit-api:src/conduit/api/articles.py:185`
- Favori yazara bildirim gönderir: `conduit-api:src/conduit/services/favorites.py:13`
- Favoriler oturumsuz herkese listelenir: AC-favorites-018
- Makale cevabında `favorited` ve `pinned` vardır, `readLater` yoktur: `conduit-api:src/conduit/api/articles.py:24`
- Favori ve yorum gibi işlemler taslakta, yazarı için de, 404 döner: `conduit-api:src/conduit/services/articles.py:87`
- Makale sayfasında favori düğmesi yazar olmayanlara gösterilir: `conduit-web:src/ArticlePage.tsx:168`
- Makale listeleri ortak `Feed` bileşeniyle kart ve sayfalama olarak çizilir: `conduit-web:src/HomePage.tsx:132`
- `/reading-list` adresi boş sayfa gösterir: `conduit-web:src/App.tsx:123`

### Değişecekler ve eklenecekler

- Yeni endpoint'ler: `POST` ve `DELETE /api/articles/:slug/read-later`, `GET /api/user/read-later`.
- Article döndüren bütün cevaplara `readLater` alanı eklenir; mevcut alanların değerleri değişmez.
- Kayıtlar için yeni bir tablo ve migration eklenir; makale ya da hesap silinince kayıtlar da silinir.
- Web'e `/reading-list` sayfası, navbar linki ve makale sayfası düğmesi eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
