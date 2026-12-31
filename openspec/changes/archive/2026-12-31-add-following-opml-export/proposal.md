# Takip edilen yazarları OPML olarak indirme

## Neden

Haberlerini RSS okuyucusundan izleyen kullanıcı, Conduit'te takip ettiği yazarların RSS adreslerini okuyucusuna bugün tek tek eklemek zorunda.

## Ne değişiyor

Ayarlar sayfasının `Verileriniz` bölümüne `Takip Listesini İndir (OPML)` butonu eklenir. Buton, takip edilen her yazarın RSS adresini taşıyan bir OPML 2.0 dosyası indirir. Kimse takip edilmiyorsa dosya inmez, bunu söyleyen bir mesaj görünür. API'ye oturum isteyen `GET /api/user/following/opml` adresi eklenir.

## Kullanıcı

Oturum açmış ve takip ettiği yazarları RSS okuyucusuna aktarmak isteyen okuyucu.

## Kapsam dışı

- Takip edilen etiketlerin ve serilerin RSS adresleri dosyaya girmez.
- OPML dosyasından Conduit'e takip listesi yükleme (import) yapılmaz.
- Okuyucuda sonradan kendiliğinden güncellenen bir OPML abonelik adresi sunulmaz; dosya indirildiği andaki listedir.
- JSON Feed adresleri dosyaya girmez.
- Mevcut RSS adreslerinin içeriği değişmez.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: OPML endpoint'i.
2. `conduit-web`: Ayarlar sayfasındaki buton ve mesaj; API'deki endpoint'e bağlıdır.

### Mevcut durum

- Her yazarın oturum istemeyen bir RSS adresi var: `/api/rss/authors/<username>` (`conduit-api:src/conduit/api/rss.py:138`, AC-rss-001).
- RSS içindeki web adresleri `WEB_URL` ile ve username tam URL kodlamasıyla kuruluyor (`conduit-api:src/conduit/api/rss.py:43`).
- Takip edilen kullanıcıların adları username sırasıyla okunabiliyor, ama yalnızca veri dışa aktarma için (`conduit-api:src/conduit/repositories/exports.py:227`).
- OPML üreten bir adres yok (`conduit-api:src/conduit/api/users.py:53` yanında yalnızca `/user/export` var).
- Ayarlar sayfasının `Verileriniz` bölümünde yalnızca `Verilerimi İndir` butonu var (`conduit-web:src/SettingsPage.tsx:226`).
- Web, `/api` altındaki istekleri API'ye iletiyor; bu yüzden RSS adresleri web adresinden açılıyor (`conduit-web:vite.config.ts:6`).
- Yazar sessize alınabiliyor; sessize alma takibi değiştirmiyor, yalnızca ana sayfa listelerini ve kişisel akışı etkiliyor (AC-author-muting-006, AC-author-muting-009). OPML'de sessize alınan yazar da yer alır.

### Değişecekler ve eklenecekler

- Yeni endpoint: `GET /api/user/following/opml`.
- `Verileriniz` bölümüne yeni buton, "kimseyi takip etmiyorsunuz" mesajı ve hata gösterimi eklenir.
- Mevcut endpoint'ler, butonlar ve bölüm başlıkları değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
