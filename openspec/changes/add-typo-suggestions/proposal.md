# Yazım hatasını yazara özel olarak bildirme

## Neden

Okuyucu bir yazıda yazım hatası görünce bunu herkese açık yorum yazmadan yazara iletemiyor.

## Ne değişiyor

- Okuyucu, hatalı cümleyi ve doğrusunu yazarak makalenin yazarına öneri gönderir.
- Yazar bildirim alır, önerileri makale sayfasında görür ve `Düzelttim` ya da `Gerek yok` der.
- Gönderen, verilen cevabı bildirimle öğrenir.
- Yazarın engellediği kullanıcı öneri gönderemez.

## Kullanıcı

- Oturum açmış okuyucu (öneri gönderen).
- Makalenin yazarı (öneriyi gören ve cevaplayan).

## Kapsam dışı

- Önerinin makale metnine otomatik uygulanması.
- Metinden cümle seçerek formu doldurma ve cümlenin makalede geçtiğinin denetlenmesi.
- Gönderenin, gönderdiği önerileri listelemesi, düzenlemesi ya da geri alması.
- Yazarın cevaba açıklama yazması, cevabı değiştirmesi ya da öneriyi silmesi.
- Öneri bildirimlerini ayarlardan kapatma.
- Gönderim sıklığı sınırı ve küfür filtresi.
- Bütün makalelerin önerilerini tek sayfada toplama.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: öneri kaydı, endpoint'ler, bildirimler ve dışa aktarma.
2. `conduit-web`: öneri formu, yazarın listesi ve bildirim metinleri.

### Mevcut durum

- Bildirim türleri `follow`, `favorite`, `comment`, `reply`, `mention` ve `article`'dır; `conduit-api:src/conduit/models/notification.py:48`
- Bildirim cevabı `id`, `type`, `actor`, `article`, `createdAt` ve `read` alanlarını taşır; `conduit-api:src/conduit/api/notifications.py:17`
- Yorumda yazarın engeli 403 ile reddedilir; `conduit-api:src/conduit/services/comments.py:32`
- Yorum istekleri yalnızca yayımlanmış makaleyi kabul eder; `conduit-api:src/conduit/api/comments.py:62`
- Web bildirim metinlerini türe göre seçer; `conduit-web:src/NotificationsPage.tsx:15`
- Makale sayfasında metnin altında yorumlar gösterilir; `conduit-web:src/ArticlePage.tsx:407`
- Dışa aktarma bildirimleri taşır; `conduit-api:src/conduit/services/exports.py:76`

### Değişecekler ve eklenecekler

- Yeni tablo ve migration: yazım önerileri.
- Yeni endpoint'ler: `POST` ve `GET /api/articles/:slug/suggestions`, `PUT /api/articles/:slug/suggestions/:id`.
- Üç yeni bildirim türü; cevap bildirimlerinde ek `suggestion.original` alanı.
- Dışa aktarma cevabına `typoSuggestions` alanı eklenir.
- Makale sayfasına okuyucu için form, yazar için `Yazım önerileri` bölümü eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
