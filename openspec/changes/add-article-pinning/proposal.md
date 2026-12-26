# Makale sabitleme

## Neden

Yazar en sevdiği yazıyı profilinin en üstünde tutmak istiyor. Bugün profil sayfası makaleleri yalnızca en yeniden eskiye gösterdiği için eski bir yazı zamanla aşağıya ve sonraki sayfalara kayar.

## Ne değişiyor

Yazar, yayımlanmış bir makalesini makale sayfasındaki `Pin Article` düğmesiyle profiline sabitler, `Unpin Article` düğmesiyle sabitlemeyi kaldırır. Sabitlenen makale, profilin `My Articles` sekmesinde ilk sırada ve `Pinned` etiketiyle herkese görünür. Aynı anda en fazla bir makale sabit olabilir; yenisini sabitlemek eskisinin yerini alır.

## Kullanıcı

Makale yazan oturumlu kullanıcı; sabitlenen yazıyı ise profili açan herkes görür.

## Kapsam dışı

- Birden fazla makale sabitlemek ve sabit makaleleri sıralamak.
- Başkasının makalesini sabitlemek ya da taslak sabitlemek.
- Ana sayfada, etiket sayfasında, arama sonuçlarında, `Your Feed`, `Most Favorited` ve `Favorited Articles` listelerinde sabit makaleyi öne almak ya da işaretlemek.
- Profil kartlarından ya da editörden sabitleme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: sabitleme kaydı, endpoint'ler, `pinned` alanı ve `pinnedFirst` parametresi.
2. `conduit-web`: düğmeler, profil sırası ve `Pinned` etiketi.

### Mevcut durum

- Makale listesi varsayılan olarak `createdAt` değerine göre en yeniden eskiye, `sort=favorites` ile beğeni sayısına göre döner; yazarın öne aldığı bir makale yoktur. `conduit-api:src/conduit/repositories/articles.py:117`
- `GET /api/articles` `tag`, `author`, `favorited`, `q`, `sort`, `limit` ve `offset` parametrelerini alır. `conduit-api:src/conduit/api/articles.py:49`
- Tek makale ve liste cevapları aynı alanlardan üretilir; `pinned` alanı yoktur. `conduit-api:src/conduit/api/articles.py:16`
- Profil sayfası yazarın makalelerini en yeniden eskiye gösterir. `openspec/specs/profiles/spec.md`
- Profil sayfasının `My Articles` sekmesi listeyi yazar süzgeciyle ister. `conduit-web:src/ProfilePage.tsx:129`
- Makale sayfasında yazara `Edit Article`, yorum açma/kapatma ve `Delete Article` eylemleri gösterilir. `conduit-web:src/ArticlePage.tsx:144`

### Değişecekler ve eklenecekler

- Eklenecek: `POST` ve `DELETE /api/articles/:slug/pin`.
- Eklenecek: bütün makale cevaplarında `pinned` alanı.
- Eklenecek: `GET /api/articles` için `pinnedFirst=true` parametresi; `author` ile birlikte sabit makaleyi ilk sıraya alır. Parametre gönderilmezse sıra bugünkü gibidir.
- Değişecek: profilin `My Articles` sekmesi sabit makaleyi en üstte gösterir. Sabit makalesi olmayan yazarda sayfa bugünkü gibidir.
- Eklenecek: makale sayfasında yazara `Pin Article` / `Unpin Article` düğmesi.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Profil sayfası`: bugün yazarın makaleleri yalnızca en yeniden eskiye gösterilir → bu işten sonra yazarın sabitlediği makale varsa o en üstte, ötekiler en yeniden eskiye gösterilir.
