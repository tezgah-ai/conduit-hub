# Profilde yazıları yıla göre bulma

## Neden

Çok yazan birinin eski yazılarına ulaşmak için profil sayfasında sayfa sayfa gezmek gerekiyor.

## Ne değişiyor

Profilin `Makaleler` sekmesinde yazarın yazı yazdığı yıllar ve her yılın yazı sayısı görünür. Bir yıla tıklayınca yalnızca o yılın yazıları listelenir ve seçilen yıl adreste kalır. Taslaklar, zamanı gelmemiş yazılar ve silinen yazılar sayılmaz.

## Kullanıcı

Bir yazarın profilini gezen herkes (oturumlu ya da oturumsuz), yazarın kendisi dahil.

## Kapsam dışı

- Ay ya da gün bazında süzme.
- `Favori Makaleler` ve `Taslaklar` sekmelerinde yıl seçimi.
- Ana sayfada, etiket sayfasında ve aramada yıl seçimi.
- Yıl ile birlikte etiket ya da metin süzme arayüzü.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: yazarın yıllarını ve sayılarını veren yeni adres, makale listesine `year` parametresi.
2. `conduit-web`: profil sayfasında yıl seçimi.

### Mevcut durum

- Profil sayfasının `Makaleler` sekmesi yazarın bütün yayımlanmış yazılarını sayfa sayfa listeler; yıla göre süzme yoktur: `conduit-web:src/ProfilePage.tsx:155`
- Listenin anahtarı yalnızca sekme ve sayfadan oluşur: `conduit-web:src/ProfilePage.tsx:156`
- Sayfalama linkleri, sorgu taşıyan bir adrese `&page=` ekleyebilir: `conduit-web:src/HomePage.tsx:165`
- `GET /api/articles` bir `year` parametresi tanımaz; bugün `?author=<u>&year=1999` yazarın bütün yazılarını döndürür: `conduit-api:src/conduit/api/articles.py:75`
- Liste yalnızca taslak olmayan yazıları süzer; tarih süzgeci yalnızca `period` için alt sınırdır: `conduit-api:src/conduit/repositories/articles.py:119`
- Taslak yayımlanınca `createdAt` yayım anı olur: `conduit-api:src/conduit/services/articles.py:307`
- Kartlardaki tarih `createdAt` değerinden, tarayıcının saat diliminde yazılır: `conduit-web:src/format.ts:2`
- Profil sayfası bugün yazarın yazılarını sabit makale üstte, en yeniden eskiye gösterir: AC-profiles-025

### Değişecekler ve eklenecekler

- Yeni `GET /api/profiles/:username/article-years` adresi.
- `GET /api/articles` isteğine `author` ile birlikte çalışan `year` parametresi. Bugün yok sayılan bu parametre artık listeyi süzer.
- Profil sayfasında `.year-filter` yıl seçimi ve adreste `year`.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
