# Bildirimler

## Neden

Yazar bugün bir tepki aldığını ancak profilini ve makalelerini tek tek açarak öğrenir.

## Ne değişiyor

- Yeni takipçi, yorum ve favori için ilgili kullanıcıya bir bildirim oluşur.
- Kullanıcı bildirimlerini `GET /api/notifications` ile okur ve `POST /api/notifications/read` ile hepsini okunmuş yapar.
- Geri alınan eylemin (takip, favori, yorum, makale) bildirimi silinir.
- Navbar'da `Notifications` linki ve okunmamış bildirim sayısı görünür; `/notifications` sayfası bildirimleri listeler.

## Kullanıcı

Oturum açmış kullanıcı: takip edilen kişi ve makalesine yorum ya da favori alan yazar.

## Kapsam dışı

- Anlık bildirim (sayfa değişmeden güncellenen sayı), e-posta ve bildirim ayarı.
- Bu işten önceki eylemler için bildirim oluşturmak.
- Tek tek bildirimi okunmuş yapmak ya da silmek.
- Makalenin öteki yorumcularına bildirim, yeni makale bildirimi ve yorum gizleme bildirimi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: bildirim kaydı ve endpoint'ler.
2. `conduit-web`: navbar sayısı ve `/notifications` sayfası; API'ye bağlıdır.

### Mevcut durum

- API'de bildirim router'ı yoktur: `conduit-api:src/conduit/main.py:10`
- Takip isteği yalnızca takip kaydı ekler; tekrarlanan takip bir şey değiştirmez, kendini takip kaydedilmez: `conduit-api:src/conduit/services/follows.py:9`
- Favoriye ekleme tekrarlanabilir ve yazar kendi makalesini de favorileyebilir: `conduit-api:src/conduit/services/favorites.py:10`
- Yorum eklenince yalnızca yorum kaydedilir: `conduit-api:src/conduit/services/comments.py:25`
- Yorumu yalnızca sahibi silebilir: `conduit-api:src/conduit/services/comments.py:57`
- Taslak favori ve yorum almaz: `conduit-api:src/conduit/services/articles.py:74`
- Liste endpoint'leri `limit` ve `offset` için ortak doğrulamayı kullanır ve hatalı değere 422 döner: `conduit-api:src/conduit/services/validation.py:77`
- Oturumlu navbar'da bildirim linki yoktur: `conduit-web:src/Navbar.tsx:31`
- `/notifications` adresi bugün boş içerik gösterir: `conduit-web:src/App.tsx:105`

### Değişecekler ve eklenecekler

- Bildirim tablosu için yeni bir migration.
- `GET /api/notifications` ve `POST /api/notifications/read` endpoint'leri.
- Takip, favori ve yorum işlemleri bildirim oluşturur; geri alma ve silme işlemleri bildirimi siler. Bu isteklerin cevapları değişmez.
- Web'de navbar linki, okunmamış sayısı ve `/notifications` sayfası.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
