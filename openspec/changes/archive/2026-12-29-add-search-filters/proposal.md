# Arama sonuçlarını tarihe göre daraltma ve sıralama

## Neden

Arama çok sonuç veriyor. Okuyucu sonuçları yakın tarihe indirebilmeli, en yeni ya da en çok beğenilen diye sıralayabilmeli ve gördüğü sonucu adresle paylaşabilmeli.

## Ne değişiyor

- Ana sayfada arama yapılırken iki seçim kutusu görünür: tarih (`Tüm zamanlar`, `Son bir hafta`, `Son bir ay`, `Son bir yıl`) ve sıralama (`En yeni`, `En çok beğenilen`).
- Seçim adreste `period` ve `sort` parametreleriyle tutulur; yenileme ve paylaşılan link aynı seçimi gösterir.
- `GET /api/articles` yeni `period` parametresini kabul eder. Beğeni sıralaması için mevcut `sort=favorites` kullanılır.

## Kullanıcı

Oturumlu ya da oturumsuz, ana sayfada arama yapan okuyucu.

## Kapsam dışı

- Arama yokken `Genel Akış`, etiket sayfası, profil ve `Akışım` için tarih süzgeci ya da sıralama kutusu.
- Özel tarih aralığı seçmek.
- En çok okunan, en çok yorumlanan ya da ilgililik sıralaması.
- Beğeni sayısını yalnızca seçilen aralıktaki beğenilerden hesaplamak.
- Seçimi kullanıcı ayarı olarak hatırlamak.
- Aramada susturulan etiketli yazıları gizlemek (#490): tarihle daraltılmış ya da beğeniye göre sıralanmış arama da onları gösterir.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `period` parametresi.
2. `conduit-web`: seçim kutuları ve adres parametreleri.

### Mevcut durum

- `GET /api/articles` `q`, `tag`, `author`, `favorited`, `sort`, `limit`, `offset` alır; `period` yoktur, gönderilirse yok sayılır ve bütün eşleşmeler döner: `conduit-api:src/conduit/api/articles.py:63`
- `sort=favorites` aramayla birlikte API'de bugün de çalışır: `conduit-api:src/conduit/services/articles.py:178`
- Liste varsayılan olarak `createdAt`'e göre en yeniden eskiye sıralanır: `conduit-api:src/conduit/repositories/articles.py:258`
- Zamanlanmış makalede `createdAt` yayın zamanıdır: `conduit-api:src/conduit/repositories/articles.py:42`
- Web arama sırasında `sort` göndermez; `/?q=<u>&sort=favorites` bugün en yeniden eskiye gösterir: `conduit-web:src/HomePage.tsx:419`
- Arama kutusu metni değiştirirken adresten yalnızca `page` ve `feed` parametrelerini siler: `conduit-web:src/SearchBox.tsx:30`
- Sayfalama adresi bugün yalnızca `q` taşır: `conduit-web:src/HomePage.tsx:346`

### Değişecekler ve eklenecekler

- API: `period=week|month|year` son 7, 30, 365 günü süzer. Bugün yok sayılan bu parametre artık sonucu değiştirir.
- Web: arama sırasında `.search-filters` kutuları eklenir. `/?q=...` adresindeki `period` ve `sort=favorites` artık sonuca uygulanır.
- Sayfalama adresleri seçimleri de taşır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Makalelerde metin araması: bugün gereksinim sonuçların her zaman en yeniden eskiye sıralandığını söylüyor → bu işten sonra `sort=favorites` gönderilirse beğeni sırası geçerli olduğunu söyler (API cevabı değişmez).
- Ana sayfada arama kutusu: bugün arama adresi yalnızca `/?q=<metin>` → bu işten sonra seçim yapılmışsa `period` ve `sort` parametrelerini de taşır.
