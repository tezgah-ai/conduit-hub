# Bu hafta neler konuşuluyor

## Neden

Okuyucu hangi yazılarda sohbet döndüğünü göremiyor. Ana sayfa yazıları yayın tarihine ya da favori sayısına göre gösteriyor; yorum hareketine göre bir görünüm yok.

## Ne değişiyor

Ana sayfanın kenar çubuğuna `Bu Hafta Konuşulanlar` bölümü eklenir. Bölüm, son yedi günde en çok yorum alan en fazla beş yazıyı yorum sayısıyla gösterir. Listeyi yeni `GET /api/discussed-articles` endpoint'i verir.

## Kullanıcı

Ana sayfaya gelen ziyaretçi ve oturumlu okuyucu.

## Kapsam dışı

- Başka bir süre seçimi (bugün, bu ay) ve beşten uzun liste ya da ayrı bir sayfa.
- Bölümün etiket sayfasında gösterilmesi.
- Bölümün sayfa açıkken kendiliğinden yenilenmesi.
- Engellenen kullanıcıların yorumlarının sayıdan düşülmesi; engel yalnızca yazı sahibine uygulanır.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Önce `conduit-api` (yeni endpoint), sonra `conduit-web` (bölüm).

### Mevcut durum

- Yorum sayısına göre sıralanan bir yazı listesi yok; liste sırası yayın tarihi, `sort=favorites` ise favori sayısıdır: `conduit-api:src/conduit/repositories/articles.py:392`
- Yorum sayısı yalnızca yazarın kendi istatistiklerinde hesaplanıyor ve gizli yorum sayılmıyor: `conduit-api:src/conduit/repositories/articles.py:371`
- Silinen yorum veritabanından kalıcı olarak kaldırılıyor: `conduit-api:src/conduit/repositories/comments.py:93`
- Gizli yorumu yalnızca yazı sahibi ve yorum sahibi görüyor: `conduit-api:src/conduit/models/comment.py:31`
- `Genel Akış` sessize alınan yazarları ve susturulan etiketleri çıkarıyor, engellenen yazarları çıkarmıyor: `conduit-api:src/conduit/repositories/articles.py:201`
- Rastgele yazı engellenen, sessize alınan yazarları ve susturulan etiketleri birlikte eliyor: `conduit-api:src/conduit/repositories/articles.py:288`
- Ana sayfanın kenar çubuğunda yalnızca `Popüler Etiketler` var ve aynı çubuk etiket sayfasında da görünüyor: `conduit-web:src/HomePage.tsx:427`
- Kenar çubuğu 900 px altında listenin altına iner: `conduit-web:public/styles.css:4137`

### Değişecekler ve eklenecekler

- `conduit-api`: oturum istemeyen `GET /api/discussed-articles`. Geçerli token varsa engellenen ve sessize alınan yazarlar ile susturulan etiketler elenir.
- `conduit-web`: `/` adresinde kenar çubuğunda, etiketlerin altında yeni bölüm.
- Mevcut endpoint'lerin ve listelerin cevabı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
