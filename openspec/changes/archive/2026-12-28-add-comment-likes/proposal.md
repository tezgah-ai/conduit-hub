# Yorumları beğenme

## Neden

Kullanıcı yazıları beğenebiliyor ama güzel bulduğu bir yorum için aynı şeyi yapamıyor.

## Ne değişiyor

Her yorumun ve cevabın altına kalp ve beğeni sayısı gelir. Oturumlu kullanıcı başkasının yorumunu beğenebilir ve beğenisini geri alabilir. Kendi yorumunu beğenemez, ama aldığı beğeni sayısını görür.

## Kullanıcı

Makale sayfasında yorum okuyan ziyaretçi ve oturumlu kullanıcı; yorumunun beğenildiğini görmek isteyen yorum sahibi.

## Kapsam dışı

- Yorum beğenisi için bildirim.
- Yorumu kimlerin beğendiğinin gösterilmesi.
- Yorumların beğeni sayısına göre sıralanması.
- Profilde beğenilen yorumlar listesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: beğeni kaydı, endpoint'ler, Comment alanları, dışa aktarma.
2. `conduit-web`: yorum kartındaki kalp ve sayı.

### Mevcut durum

- Comment cevabında beğeni alanı yoktur: `conduit-api:src/conduit/api/comments.py:15`
- Yorum için beğeni endpoint'i yoktur; yorum adresleri ekleme, cevap, okuma, düzenleme, gizleme ve silmedir: `conduit-api:src/conduit/api/comments.py:28`
- Gizli yorumu yalnızca makale yazarı ve yorum sahibi görür: `conduit-api:src/conduit/services/comments.py:75`
- Yorum kartının alt satırında yazar, tarih ve `Cevapla`, `Gizle`, `Düzenle`, silme kontrolleri vardır; beğeni yoktur: `conduit-web:src/Comments.tsx:243`
- Makale favorisi kalp ve sayıyla gösterilir, oturumsuz ziyaretçiyi `/login` sayfasına götürür: `conduit-web:src/FavoriteButton.tsx:20`
- Dışa aktarma favorileri ve yazılan yorumları içerir: `conduit-api:src/conduit/api/exports.py:69`

### Değişecekler ve eklenecekler

- Yeni endpoint: `POST` ve `DELETE /api/articles/:slug/comments/:id/like`.
- Bütün Comment cevaplarına `likesCount` ve `liked` alanları eklenir; mevcut alanlar değişmez.
- Beğenileri tutan yeni bir tablo ve migration.
- Dışa aktarmaya `likedComments` alanı eklenir.
- Yorum kartına beğeni düğmesi, kendi yorumunda yalnızca sayı.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
