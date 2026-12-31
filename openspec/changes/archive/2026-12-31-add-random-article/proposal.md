# Ana sayfadan rastgele bir yazı açma

## Neden

Okuyucu bir şey okumak istiyor ama ne okuyacağını seçemiyor. Tek tıkla, daha önce okumadığı bir yazıya ulaşmak istiyor.

## Ne değişiyor

- Ana sayfaya `Şansıma` düğmesi eklenir; basınca rastgele seçilen bir yazının sayfası açılır.
- Giriş yapmış okuyucuya kendi yazısı, okuduğu yazı, engellediği kişilerin yazısı, sessize aldığı yazarların yazısı ve susturduğu etiketleri taşıyan yazı çıkmaz.
- Açacak yazı kalmadıysa `Açacak yazı kalmadı.` mesajı görünür.
- API'ye `GET /api/random-article` eklenir.

## Kullanıcı

Ana sayfayı açan herkes: ziyaretçi ve giriş yapmış okuyucu.

## Kapsam dışı

- Ziyaretçinin daha önce okuduğu yazıları ayıklamak.
- Etiket, yazar ya da tarih süzgeciyle rastgele seçim.
- Etiket sayfasında, yazı sayfasında ya da menüde `Şansıma` düğmesi.
- Klavye kısayolu.
- Seni engelleyen yazarların yazılarını ayıklamak.
- Açılıp okunmuş sayılmayan, önceki basışta gelen yazıyı hatırlamak.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: rastgele yazı endpoint'i.
2. `conduit-web`: ana sayfadaki düğme ve mesajlar.

### Mevcut durum

- Rastgele yazı veren bir endpoint yok; en yakın örnek tek bir aday döndüren "sıradaki yazı" adresidir: `conduit-api:src/conduit/api/articles.py:366`
- Sıradaki yazı seçimi taslakları, silinmiş yazıları ve okuyucunun kendi yazılarını ayıklar: `conduit-api:src/conduit/repositories/articles.py:206`
- Giriş yapmış kullanıcının başkasının yazısındaki okuması, geçmiş ayarından bağımsız olarak okuyucu kaydına yazılır; okuma geçmişi yalnızca ayar açıkken yazılır: `conduit-api:src/conduit/services/reads.py:23`
- Okuma geçmişinden silmek okuyucu kaydını etkilemez: `AC-reading-history-009`
- Kişisel akış engellenen yazarları, susturulan etiketleri ve sessize alınan yazarları ayıklar: `conduit-api:src/conduit/repositories/articles.py:163`
- Sessize alınan yazarların yazıları ana sayfa listelerinde çıkmaz: `AC-author-muting-011`
- Geçersiz token, oturum istemeyen okumalarda ziyaretçi sayılır: `conduit-api:src/conduit/services/users.py:111`
- Ana sayfa ve etiket sayfası aynı bileşendir; arama kutusu yalnızca ana sayfada çizilir: `conduit-web:src/HomePage.tsx:488`

### Değişecekler ve eklenecekler

- Yeni endpoint `GET /api/random-article`. Yol `/api/articles/` altında değildir; böylece `random` slug'lı bir yazının adresiyle çakışmaz.
- Ana sayfada arama kutusunun yanında `Şansıma` düğmesi ve altında mesaj alanı.
- Mevcut endpoint'lerin cevabı değişmez; veritabanı migration'ı gerekmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
