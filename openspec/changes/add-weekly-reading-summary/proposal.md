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

- Bugünkü okuma kaydında zaman alanı yoktur, haftaya ayrılamaz: `conduit-api:src/conduit/models/read.py:18`
- Zamanlı okuma geçmişi ve `/history` sayfası bugün üründe yoktur; #605 işi getirecektir [tahmin]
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
