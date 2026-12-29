# Yazılara kişisel not

## Neden

Okuyucu, yazıyı okurken aklına geleni sitede bir yere yazamıyor. Yorum herkese açık olduğu için bu işi görmüyor.

## Ne değişiyor

- Giriş yapan kullanıcı, yayımlanmış her yazının altında yalnızca kendisinin gördüğü bir not tutabilir: yazar, düzenler, siler. Yazı başına tek not vardır.
- Notu, yazının yazarı dahil başka kimse göremez.
- `Verilerimi İndir` dosyasına kullanıcının notları eklenir.

## Kullanıcı

Giriş yapmış okuyucu. Kendi yazısını okuyan yazar da kendi notunu tutabilir.

## Kapsam dışı

- Bütün notların listelendiği ayrı bir sayfa ya da notlarda arama.
- Metinde bir bölümü işaretleyip ona not iliştirme.
- Notta Markdown biçimlendirmesi.
- Notu paylaşma.
- Taslaklara not.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: notun saklanması, not endpoint'leri, veri dışa aktarma.
2. `conduit-web`: yazı sayfasındaki not alanı.

### Mevcut durum

- Yazı sayfasında gövdenin altında etiketler, sıradaki yazı ve yorumlar var; kişisel not alanı yok (`conduit-web:src/ArticlePage.tsx:379`).
- Kullanıcıya ve makaleye bağlı kişisel veri için örnek okuma ilerlemesidir; hesap ya da makale silinince kaydı veritabanı siler (`conduit-api:src/conduit/models/reading_progress.py:15`).
- Okuma ilerlemesi isteği sırayla kimliği, yayımlanmış makaleyi ve gövdeyi denetler (`conduit-api:src/conduit/api/articles.py:390`).
- Silinen (geri getirilebilir) makale `slug` ile bulunamaz (`conduit-api:src/conduit/repositories/articles.py:55`).
- Veri dışa aktarma cevabında not alanı yok (`conduit-api:src/conduit/api/exports.py:87`).
- Yorum metninin üst sınırı 5000 karakterdir (`conduit-api:src/conduit/services/validation.py:19`).

### Değişecekler ve eklenecekler

- Yeni endpoint'ler: `GET`, `PUT` ve `DELETE /api/articles/:slug/note`.
- Yeni tablo ve migration: kullanıcı ile makale başına tek not.
- `GET /api/user/export` cevabına `articleNotes` alanı eklenir; var olan alanlar değişmez.
- Yazı sayfasına, etiketlerin altına `Notum` alanı eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
