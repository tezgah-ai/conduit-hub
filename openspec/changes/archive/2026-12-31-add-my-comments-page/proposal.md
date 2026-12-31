# Yorumlarım sayfası

## Neden

Kullanıcı hangi yazıya ne yazdığını unutuyor. Yorumları yalnızca tek tek makale sayfalarında görülebiliyor.

## Ne değişiyor

- `Okuma Listesi` sayfasına `Yorumlarım` linki ve yalnızca sahibinin gördüğü `/comments` sayfası eklenir.
- Sayfa, kullanıcının yorum ve cevaplarını en yenisi üstte, yazı başlığı ve yazar adıyla gösterir.
- Başlığa ya da `Yoruma git` linkine tıklayınca makale o yoruma kaydırılmış olarak açılır ve yorum işaretlenir.

## Kullanıcı

Yorum yazan, giriş yapmış kullanıcı.

## Kapsam dışı

- Yorumların içinde arama ve süzme.
- Yorumu `/comments` sayfasından düzenlemek ya da silmek.
- Başkalarının yorumlarımın altına yazdığı cevapları bu listede göstermek.
- Başka bir kullanıcının yorum listesini profilinde göstermek.
- Üst menüye yeni bir link eklemek.
- Makale sayfasında her yorum için kopyalanabilir bir link düğmesi.
- Bildirimlerden ilgili yoruma gitmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: kullanıcının kendi yorumlarını döndüren yeni endpoint.
2. `conduit-web`: yeni sayfa, link ve makale sayfasında yoruma kaydırma.

### Mevcut durum

- Yorumlar yalnızca makale başına okunuyor: `conduit-api:src/conduit/api/comments.py:81`. Kullanıcıya göre yorum listeleyen bir endpoint yok: `conduit-api:src/conduit/api/comments.py:53`.
- Yorum listesi gizli yorumu sahibine ve makale yazarına gösteriyor: `conduit-api:src/conduit/services/comments.py:76`.
- Silinmiş makalenin ve taslağın yorumları okunamıyor: `conduit-api:src/conduit/services/articles.py:129`.
- Kişisel not listesi aynı sayfalama ve yetki kalıbıyla çalışıyor: `conduit-api:src/conduit/api/articles.py:152`, `openspec/specs/my-notes/spec.md`.
- Kişisel sayfaların linkleri `Okuma Listesi` sayfasında duruyor: `conduit-web:src/ReadingListPage.tsx:21`.
- Yorum kartlarının adresle hedeflenebilecek bir kimliği yok: `conduit-web:src/Comments.tsx:365`.
- Makale sayfası adresin `#` parçasını yalnızca `##` başlıkları için kullanıyor: `conduit-web:src/useSectionTarget.ts:9`. Bölüm adlarında `_` bulunmadığı için `#yorum_<id>` bir başlıkla çakışmaz: `conduit-web:src/sectionNames.ts:10`.
- Yorumlar makaleden sonra ayrı bir istekle yükleniyor: `conduit-web:src/Comments.tsx:209`.

### Değişecekler ve eklenecekler

- `GET /api/user/comments` eklenir.
- `/comments` sayfası ve `Okuma Listesi` sayfasındaki `Yorumlarım` linki eklenir.
- Makale sayfası `#yorum_<id>` adresinde o yoruma kaydırır ve kartı işaretler.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
