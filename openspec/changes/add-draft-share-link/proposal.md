# Taslağı linkle paylaşma

## Neden

Yazar, yazısını yayımlamadan önce bir arkadaşına okutmak istiyor. Bugün taslağı yalnızca yazarı görebiliyor.

## Ne değişiyor

- Yazar kendi taslağının sayfasında bir paylaşım linki (`/draft/<token>`) oluşturur, kopyalar ve istediği zaman iptal eder.
- Linki olan herkes giriş yapmadan taslağın güncel hâlini salt okunur bir sayfada okur.
- Yazı yayımlanınca aynı link normal yazı sayfasına götürür.
- Paylaşım sayfası arama motorlarına `noindex` der; taslak listelerde görünmemeye devam eder.

## Kullanıcı

- Yazar: taslağını yayımlamadan önce başkasına okutur.
- Okuyan: linki alan, hesabı olması gerekmeyen kişi.

## Kapsam dışı

- Link üzerinden yorum, favori, okuma listesi, takip, okuma sayısı ve okuma ilerlemesi.
- Paylaşım sayfasında kapak, içindekiler, okuma ayarları paneli ve okuma çizgisi.
- Linkin süresinin kendiliğinden dolması, parola koruması, belirli kişilere özel link ve bir taslak için birden çok link.
- Linkin kaç kez açıldığını gösterme.
- Yayımlanmış yazının sayfasında paylaşım linkini yönetme.
- Paylaşım linkinin veri dışa aktarmaya eklenmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: linkin saklanması, yönetimi ve linkle okuma.
2. `conduit-web`: yazarın link bölümü ve paylaşım sayfası.

### Mevcut durum

- Taslak, yazarı dışındaki herkes için 404'tür: `conduit-api:src/conduit/services/articles.py:92`, AC-drafts-012.
- Taslaklar makale listelerine ve etiketlere girmez: `conduit-api:src/conduit/repositories/articles.py:106`, `conduit-api:src/conduit/repositories/articles.py:266`, AC-drafts-008.
- Zamanı gelen taslak, makale `slug` ile okunurken yayımlanır: `conduit-api:src/conduit/repositories/articles.py:50`.
- Silinen makale `slug` ile bulunmaz: `conduit-api:src/conduit/repositories/articles.py:51`.
- Taslak sayfasında `Linki Kopyala` butonu yoktur: `conduit-web:src/ArticlePage.tsx:307`, AC-article-link-copy-006.
- Web uygulamasında `/draft/<token>` adresi tanımlı değildir ve `Sayfa bulunamadı` gösterir: `conduit-web:src/App.tsx:213`.
- Web uygulaması robots etiketi taşımıyor: `conduit-web:index.html:3`.

### Değişecekler ve eklenecekler

- Yeni tablo ve migration: makale başına en çok bir paylaşım token'ı; makale ya da hesap kalıcı silinince o da silinir.
- Yeni endpoint'ler: `GET`, `POST`, `DELETE /api/articles/:slug/share-link` ve `GET /api/draft-links/:token`.
- Yeni web sayfası `/draft/:token`.
- Yazarın taslak sayfasına paylaşım linki bölümü.
- Mevcut endpoint'lerin cevapları değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
