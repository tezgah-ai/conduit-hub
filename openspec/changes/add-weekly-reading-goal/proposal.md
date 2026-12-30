# Haftalık okuma hedefi

## Neden

Okuyucu daha çok okumak istiyor. Bugün her hafta kaç yazı okuduğunu görebiliyor ama kendine bir hedef koyup ilerlemesini ona göre izleyemiyor.

## Ne değişiyor

- Giriş yapmış kullanıcı haftada kaç yazı okuyacağını (1–100) seçer, değiştirir ya da kaldırır.
- `/reading-summary` sayfasının üstünde hedef ve bu hafta okunan yazı sayısı görünür; hedefe ulaşılınca bu yazılır.
- Okuma geçmişi kapalıysa aynı yerde yeni okumaların neden sayılmadığı yazar.
- Hedefi yalnızca sahibi görür; kendi veri dışa aktarma dosyasında da bulunur.

## Kullanıcı

Daha düzenli okumak isteyen, giriş yapmış okuyucu.

## Kapsam dışı

- Hedefle ilgili bildirim, e-posta ya da hatırlatma.
- Geçmiş haftaların hedefe ulaşıp ulaşmadığı, seri (streak) ya da rozet.
- Günlük, aylık ya da yıllık hedef.
- Hedefi başkalarına gösterme ya da paylaşma.
- Üst menüye ya da ana sayfaya hedef göstergesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: hedefin saklanması, okunması, silinmesi ve dışa aktarılması.
2. `conduit-web`: `/reading-summary` sayfasındaki hedef bölümü. API'ye bağlıdır.

### Mevcut durum

- Haftalık okunan yazı sayısı okuma geçmişinden hesaplanıyor; hafta Türkiye saatiyle Pazartesi başlıyor (`conduit-api:src/conduit/services/reading_summary.py:18`).
- Geçmiş tutma kapalıyken okuma geçmişe yazılmıyor (`conduit-api:src/conduit/services/reads.py:21`).
- Özet cevabı geçmiş ayarını `enabled` alanında bildiriyor (`conduit-api:src/conduit/api/reading_history.py:50`).
- Özet sayfası kapalı geçmiş için bir not gösteriyor (`conduit-web:src/ReadingSummaryPage.tsx:68`, AC-reading-summary-012).
- Kullanıcı başına okuma ayarları `users` tablosunda duruyor (`conduit-api:src/conduit/models/user.py:20`).
- Dışa aktarma cevabı kullanıcının ayarlarını en üst düzey alanlarda veriyor (`conduit-api:src/conduit/api/exports.py:146`).
- Okuma hedefi diye bir veri ya da adres yok (`openspec/specs/reading-summary/spec.md`).

### Değişecekler ve eklenecekler

- Yeni adres: `GET`, `PUT`, `DELETE /api/user/reading-goal`.
- `users` tablosuna boş bırakılabilen hedef sütunu (migration).
- `GET /api/user/export` cevabına yeni `weeklyReadingGoal` alanı; öteki alanlar aynı kalır.
- `/reading-summary` sayfasına hedef bölümü; sekiz haftalık liste aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
