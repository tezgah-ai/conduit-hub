# Haftalık okuma özeti

## Neden

Okuyucu bir haftada ne kadar ve neler okuduğunu göremiyor. Kaç yazı okuduğunu, en çok hangi etiketleri ve yazarları okuduğunu son sekiz hafta için görmek istiyor.

## Ne değişiyor

- Yeni `Okuma Özeti` sayfası son sekiz haftayı, içinde bulunulan hafta en üstte olacak biçimde gösterir.
- Her hafta için okunan yazı sayısı, en çok okunan üç etiket ve üç yazar görünür.
- Özet okuma geçmişinden hesaplanır ve yalnızca sahibine görünür.
- `Okuma Geçmişi` sayfasına özete giden link eklenir.

## Kullanıcı

Giriş yapmış okuyucu.

## Kapsam dışı

- Sekiz haftadan eskiye bakma, tarih aralığı seçme, aylık ya da yıllık özet.
- Grafik, haftalar arası karşılaştırma, okuma süresi toplamı ve hedef koyma.
- Haftanın okunan yazılarının özet sayfasında listelenmesi (liste `Okuma Geçmişi` sayfasındadır).
- Özetin e-posta ya da bildirimle gönderilmesi ve paylaşılması.
- Okuma geçmişinden ayrı bir okuma kaydı tutulması.
- Okuma geçmişi işinden önceki okumalar.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: özet endpoint'i.
2. `conduit-web`: özet sayfası ve linki.

### Mevcut durum

- Okuma geçmişi her kullanıcı ve yazı için tek kayıt ve son okunma zamanını (`read_at`) tutar; yeniden okuma bu zamanı günceller: `conduit-api:src/conduit/models/reading_history.py:13`, AC-reading-history-002
- Geçmişe yalnızca oturumlu kullanıcının, geçmiş tutma açıkken, başkasının yazısını okuması yazılır: `conduit-api:src/conduit/services/reads.py:19`, AC-reading-history-003, AC-reading-history-010
- Geçmiş listesi silinmiş yazıları dışarıda bırakır: `conduit-api:src/conduit/repositories/reading_history.py:35`
- `/history` sayfası vardır; kodu sayfa açılırken indirilir ve oturumsuz ziyaretçi `/login` sayfasına yönlendirilir: `conduit-web:src/App.tsx:27`, `conduit-web:src/App.tsx:281`
- Özet endpoint'i ve özet sayfası yoktur: `conduit-api:src/conduit/api/reading_history.py:15`, `conduit-web:src/paths.ts:7`
- Takvim hesabı Türkiye saatine (sabit UTC+3) göre yapılır: `conduit-api:src/conduit/repositories/articles.py:22`, AC-profile-years-001
- Web tarihleri `tr-TR` biçiminde yazar: `conduit-web:src/format.ts:2`

### Değişecekler ve eklenecekler

- `GET /api/user/reading-summary` eklenir. Yeni tablo ve migration yoktur.
- `/reading-summary` sayfası eklenir.
- `/history` sayfasına `Okuma Özeti` linki eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
