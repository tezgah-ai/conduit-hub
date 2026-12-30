# Yazıya tepki verme

## Neden

Okuyan kişi her zaman yorum yazmak istemiyor ama yazının kendisinde ne uyandırdığını göstermek istiyor.

## Ne değişiyor

Yayımlanmış yazının altına dört tepki gelir: `Güldürdü`, `Düşündürdü`, `Şaşırttı`, `Duygulandırdı`. Bir kullanıcının bir yazıda en çok bir tepkisi olur. Aynı tepkiye yeniden basınca tepki kalkar, başka birine basınca değişir. Her tepkinin sayısı herkese görünür. Yazarını engellediğiniz yazıya tepki veremezsiniz.

## Kullanıcı

Yazı okuyan oturumlu kullanıcı tepki verir. Oturumsuz ziyaretçi ve yazının yazarı sayıları görür.

## Kapsam dışı

- Tepki için bildirim.
- Kimin hangi tepkiyi verdiğini gösteren liste.
- Ana sayfa, profil ve arama kartlarında, RSS ve JSON feed'de, istatistik sayfasında tepki sayıları.
- Tepkiye göre sıralama ya da süzme.
- Yorumlara tepki, yeni tepki türü tanımlama.
- Taslak sayfasında ve paylaşılan taslak linkinde tepki.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: tepkinin saklanması, endpoint'ler, veri dışa aktarma.
2. `conduit-web`: yazı sayfasındaki tepki alanı.

### Mevcut durum

- Yazıya verilebilen tek hızlı karşılık favoridir: `conduit-api:src/conduit/api/articles.py:586`.
- Yazar kendi yazısını favorileyebilir: `conduit-api:src/conduit/services/favorites.py:12`.
- Yorum beğenisinde kullanıcı kendi yorumunu beğenemez (`AC-comment-likes-006`).
- Engel bugün takibi ve engellenenin yorum yazmasını durdurur (`AC-blocking-009`, `AC-blocking-011`); engellenen kullanıcı yorum beğenebilir (`AC-comment-likes-011`).
- Yayımlanmış yazı isteyen işlemler taslağı yazarı için de bulunamadı sayar: `conduit-api:src/conduit/services/articles.py:127`.
- Yazı sayfasında gövdenin altında kaynaklar, anket ve etiketler vardır: `conduit-web:src/ArticlePage.tsx:431`.
- Sayfanın hata listesi gövdenin üstündedir: `conduit-web:src/ArticlePage.tsx:393`.
- Veri dışa aktarmada tepki alanı yoktur: `conduit-api:src/conduit/services/exports.py:29`.

### Değişecekler ve eklenecekler

- Yeni `GET`, `PUT` ve `DELETE /api/articles/:slug/reactions` endpoint'leri.
- Kullanıcı ve yazı başına en çok bir kayıt tutan yeni tablo.
- Yazı sayfasında `.article-reactions` alanı.
- `GET /api/user/export` cevabına `reactions` alanı.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
