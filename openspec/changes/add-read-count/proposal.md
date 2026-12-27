# Yazarın okuyucu sayısını görmesi

## Neden

Yazar, yazısını kaç kişinin okuduğunu bilmiyor. Bugün yalnızca favori sayısı görünüyor; okuyup favorilemeyenler hiç sayılmıyor.

## Ne değişiyor

- Yayımlanmış bir makalenin sayfası açıldığında okuma kaydedilir. Oturumlu ya da oturumsuz her okuyucu bir makalede bir kez sayılır.
- Yazarın kendi okuması sayılmaz.
- Yazar, kendi makalesinin sayfasında okuyucu sayısını `1 reader` / `<N> readers` biçiminde görür. Sayıyı başkası göremez.

## Kullanıcı

Makale yayımlamış yazar.

## Kapsam dışı

- Okuyanların kim olduğunu göstermek.
- Sayıyı makale listelerinde, profilde ya da toplu bir istatistik sayfasında göstermek.
- Toplam görüntülenme sayısı, zamana göre grafik, okuma süresi ya da kaydırma takibi.
- Botları ve bilerek şişirme girişimlerini ayıklamak.
- Bu işten önceki okumaları saymak; her makalenin sayısı sıfırdan başlar.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: okuma kaydı ve okuyucu sayısı endpoint'leri.
2. `conduit-web`: okumayı bildirme ve sayıyı yazara gösterme.

### Mevcut durum

- Makale okuma isteği oturum istemez ve hiçbir şey kaydetmez. `conduit-api:src/conduit/api/articles.py:136`
- Makale cevabında okuyucu ya da görüntülenme sayısı alanı yoktur. `conduit-api:src/conduit/api/articles.py:24`
- Oturumsuz okuma, oluşturma cevabındaki `article` nesnesinin aynısını döner. AC-articles-011
- Makale sayfası makaleyi açılışta bir kez ister; okumayı bildiren bir istek göndermez. `conduit-web:src/ArticlePage.tsx:36`
- `.article-meta` yazarı, tarihi ve okuma süresini gösterir. `conduit-web:src/ArticlePage.tsx:116`
- Web'in oturumsuz ziyaretçiyi ayırt eden bir kimliği yoktur; `localStorage`'da oturum token'ı tutulur. `conduit-web:src/session.ts:18`
- Silinen satıra yazan istek bir kez baştan çalışır. `conduit-api:src/conduit/core/retry.py:12`

### Değişecekler ve eklenecekler

- Yeni `POST /api/articles/:slug/reads` okumayı kaydeder; yeni `GET /api/articles/:slug/reads` sayıyı yalnızca yazara döner.
- Okuma kayıtları için yeni bir tablo ve migration eklenir.
- Web, oturumsuz ziyaretçiyi saymak için tarayıcıda rastgele bir okuyucu kimliği saklar.
- Makale sayfası okumayı bildirir ve yazara `.read-count` öğesini gösterir.
- Mevcut makale cevapları değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
