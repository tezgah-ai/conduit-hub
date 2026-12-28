# Yazılarım ne kadar okunmuş

## Neden

Yazar, yazılarının ne kadar ilgi gördüğünü karşılaştırmak için her yazıyı tek tek açmak zorunda. Okunma, beğeni ve yorum sayılarını bir arada görebileceği bir yer yok.

## Ne değişiyor

- Yazarın yayımlanmış bütün yazılarını okunma, beğeni ve yorum sayılarıyla döndüren yeni bir endpoint: `GET /api/user/article-stats`.
- `/stats` adresinde `İstatistikler` sayfası: sayılar tablo olarak, en çok okunan üstte.
- Kendi profilinde bu sayfaya giden `İstatistikler` linki.
- Seriye ait yazının sayfasındaki seri bölümünde, yazının sahibine seri takip butonunun yerinde `İstatistikler` linki.

## Kullanıcı

Yayımlanmış yazısı olan, oturum açmış yazar.

## Kapsam dışı

- Tarih aralığı, zaman içindeki değişim, grafik ve toplam satırı.
- Sütuna tıklayarak sıralamayı değiştirme.
- Taslakların ve silinen yazıların sayıları.
- Seriye göre gruplama ya da seri sayıları.
- Başka bir yazarın istatistikleri.
- Yorum beğenilerinin sayısı.
- Sayfalama ve dışa aktarma.
- Seri takip butonunun kendisi (#375 ekliyor).
- Serisiz yazıda ya da taslakta, yazı sayfasından istatistiklere link.
- Seri bölümünden açılan istatistik sayfasını o seriye ya da yazıya göre süzmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: yeni endpoint.
2. `conduit-web`: yeni sayfa, profil linki ve seri bölümündeki link (sayfa API'ye bağlı).

İş, #372 (seri) bittikten sonra başlar.

### Mevcut durum

- Okuyucu sayısı yalnızca tek yazı için ve yalnızca yazara döner: `conduit-api:src/conduit/api/articles.py:240`, `AC-read-counts-010`.
- Okuyucu sayısı web'de yalnızca yazı sayfasında gösterilir: `conduit-web:src/ArticlePage.tsx:249`.
- Beğeni (favori) sayısı yazı cevaplarında `favoritesCount` alanıyla döner: `conduit-api:src/conduit/api/articles.py:37`.
- Yorum sayısı döndüren bir alan yok; yorumlar yazı başına liste olarak okunur ve gizli olanlar süzülür: `conduit-api:src/conduit/repositories/comments.py:17`.
- Kendi profilindeki işlem alanında yalnızca `Profil Ayarlarını Düzenle` linki var: `conduit-web:src/ProfilePage.tsx:94`.
- Telefonda alt menüde beş link var: `AC-responsive-layout-001`.
- Seri bölümü yalnızca seriye ait yayımlanmış yazının sayfasında çizilir: `conduit-web:src/ArticlePage.tsx:339`.
- Seri bölümünde bugün seri adı, yazının sırası ve bölüm listesi var; yazının sahibine özel bir öğe yok: `conduit-web:src/ArticleSeriesSection.tsx:27`.
- Yazı sayfası, bakanın yazının sahibi olup olmadığını zaten biliyor: `conduit-web:src/ArticlePage.tsx:155`.

### Değişecekler ve eklenecekler

- Yeni capability `article-stats`: endpoint, sayfa, profil linki ve seri bölümündeki link.
- Mevcut endpoint'lerin cevapları ve menü değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
