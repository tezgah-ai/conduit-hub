# Okuma geçmişi

## Neden

Okuyucu geçen gün okuduğu yazıyı bulamıyor. Okuduklarını son okunan üstte görebileceği, kendisinin yönettiği ve başka kimsenin göremediği bir listeye ihtiyacı var.

## Ne değişiyor

- Oturumlu okuyucunun açtığı yazılar okuma geçmişine yazılır.
- Yeni `/history` sayfası (`Okuma Geçmişi`) bu yazıları son okunan üstte gösterir.
- Kayıtlar tek tek ya da hep birlikte silinebilir; geçmiş tutma kapatılabilir.
- Geçmiş veri indirmeye eklenir ve hesapla birlikte silinir.

## Kullanıcı

Giriş yapmış okuyucu.

## Kapsam dışı

- Oturumsuz ziyaretçinin geçmişi.
- Bu işten önce yapılan okumaların geçmişe aktarılması.
- Geçmişte arama ya da süzme.
- Okuyucu sayısı, okuma ilerlemesi ve dışa aktarmadaki `readArticles` alanının silinmesi ya da kapatılması.
- Üst menüye yeni link eklenmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: geçmiş kaydı, ayar, endpoint'ler ve dışa aktarma.
2. `conduit-web`: `/history` sayfası ve `Okuma Listesi`ndeki link.

### Mevcut durum

- `POST /api/articles/:slug/reads` oturumlu okumayı kullanıcıyla kaydeder, yazarın kendi okumasını saymaz: `conduit-api:src/conduit/services/reads.py:11`
- Okuma kaydında zaman alanı yoktur, bu yüzden eski okumalar sıralanamaz: `conduit-api:src/conduit/models/read.py:18`
- Web, yayımlanmış yazının sayfası açılınca okumayı bildirir: `conduit-web:src/ArticlePage.tsx:104`
- Okuyucu sayısı bu kayıtlardan hesaplanır: AC-read-counts-001
- Dışa aktarma okunan yazıları zamansız `readArticles` listesi olarak verir: `conduit-api:src/conduit/api/exports.py:145`
- `Okuma Listesi` sayfasında `Listelerim`, `Notlarım` ve `Cümlelerim` linkleri vardır: `conduit-web:src/ReadingListPage.tsx:16`

### Değişecekler ve eklenecekler

- Yeni geçmiş tablosu ve kullanıcıda geçmiş ayarı (migration).
- `GET`, `PUT`, `DELETE /api/user/history` ve `DELETE /api/user/history/:slug`.
- `POST /api/articles/:slug/reads` geçmişe de yazar; cevabı değişmez.
- Dışa aktarmaya `readingHistory` ve `keepReadingHistory` alanları eklenir.
- `/history` sayfası ve `Okuma Listesi` sayfasında linki.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
