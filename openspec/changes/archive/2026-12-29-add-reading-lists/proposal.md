# Kendi okuma listelerim

## Neden

Kaydedilen her yazı tek bir okuma listesinde birikiyor; kullanıcı aradığını bulamıyor.

## Ne değişiyor

Kullanıcı `Tatil`, `İş` gibi adlı listeler açar, bir yazıyı birden çok listeye koyar ya da çıkarır, listenin adını değiştirir ve listeyi siler. Listeleri yalnızca sahibi görür. Liste silinince yazılara bir şey olmaz. `Sonra Oku` olduğu gibi kalır; listeler ondan ayrıdır.

## Kullanıcı

Giriş yapmış okuyucu.

## Kapsam dışı

- `Sonra Oku` ve `Okuma Listesi` davranışını değiştirmek ya da oradaki yazıları listelere taşımak.
- Listeyi paylaşmak ya da herkese açmak.
- Listeleri ya da listedeki yazıları elle sıralamak, listede arama yapmak.
- Makale kartlarından (ana sayfa, profil) listeye ekleme.
- Alt menüye ya da üst menüye yeni link eklemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: liste verisi, endpoint'ler ve dışa aktarma.
2. `conduit-web`: makale sayfasındaki düğme ve liste sayfaları.

### Mevcut durum

- Tek okuma listesi vardır; yazı `POST /api/articles/:slug/read-later` ile eklenir (`conduit-api:src/conduit/api/articles.py:479`).
- Okuma listesi kaydı kullanıcı ve yazı çiftidir, liste adı taşımaz (`conduit-api:src/conduit/models/read_later.py:13`).
- Makale sayfasında `Sonra Oku` düğmesi yazar olmayanlara gösterilir (`conduit-web:src/ArticlePage.tsx:300`, `AC-read-later-020`).
- Menüdeki link `Okuma Listesi` / `Listem` adıyla `/reading-list` sayfasına gider (`conduit-web:src/Navbar.tsx:84`).
- `/lists` adresi tanımlı değildir, bulunamadı ekranı açılır (`conduit-web:src/App.tsx:244`).
- Dışa aktarma cevabı okuma listesini `readLaterArticles` olarak içerir (`conduit-api:src/conduit/api/exports.py:96`).

### Değişecekler ve eklenecekler

- Liste ve liste-yazı tabloları (migration), `/api/user/lists` endpoint'leri.
- Dışa aktarmaya `lists` alanı.
- `İşlemler` çubuğuna `Listeye Ekle` düğmesi ve paneli.
- `/lists` ve `/lists/:id` sayfaları, `Okuma Listesi` sayfasına `Listelerim` linki.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
