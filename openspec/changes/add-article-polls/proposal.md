# Yazıya anket ekleme

## Neden

Yazar okuyucuya soru sormak ve cevapların dağılımını görmek istiyor; bugün bunu yalnızca yorumlarla yapabiliyor.

## Ne değişiyor

- Yazar, makale sayfasından yazısına bir soru ve 2-5 seçenekli tek bir anket ekler.
- Giriş yapan herkes bir kez oy verir ve oyunu değiştiremez.
- Oy veren sonuçları yüzde olarak görür.
- İlk oydan sonra soru ve seçenekler değiştirilemez, anket kaldırılamaz.

## Kullanıcı

- Yazar: anketi ekler, düzenler, kaldırır; sonuçları görür.
- Oturumlu okuyucu: oy verir, sonuçları görür.
- Oturumsuz ziyaretçi: soruyu ve seçenekleri görür.

## Kapsam dışı

- Oyu geri alma ya da değiştirme.
- Bir yazıda birden çok anket, birden çok seçim, anket bitiş tarihi.
- Kimin neye oy verdiğini gösterme.
- Editör sayfasında anket alanı; makale listelerinde, RSS'te, paylaşılan taslak sayfasında ve çıktıda anket.
- Oy için bildirim ve `İstatistikler` sayfasında anket sayıları.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: anket ve oy saklama, endpoint'ler, dışa aktarma.
2. `conduit-web`: makale sayfasında anket bölümü.

### Mevcut durum

- Makale route'larında anket adresi yoktur; okuma ve güncelleme tek makale cevabı döner: `conduit-api:src/conduit/api/articles.py:285`, `conduit-api:src/conduit/api/articles.py:396`
- Başkasının taslağı okunurken 404 döner: `conduit-api:src/conduit/services/articles.py:102`
- Yazar olmayanın değişikliği 403 alır: `conduit-api:src/conduit/services/articles.py:224`
- Silme yazıyı silinen yazılara taşır, satır kalır: `conduit-api:src/conduit/services/articles.py:357`
- Makale sayfasında metnin altında adres, etiketler, sıradaki yazı ve yorumlar vardır: `conduit-web:src/ArticlePage.tsx:372`
- Dışa aktarılan verilerde anket ve oy yoktur: `conduit-api:src/conduit/services/exports.py:17`
- API hata mesajları web'de Türkçe cümleye çevrilir; tanınmayan alan `İstek tamamlanamadı` olur: `conduit-web:src/api.ts:174`
- Çıktıda yalnızca başlık, yazar adı, gövde ve adres görünür: `openspec/specs/article-print/spec.md`

### Değişecekler ve eklenecekler

- Yeni adresler: `GET`, `PUT`, `DELETE /api/articles/:slug/poll` ve `POST /api/articles/:slug/poll/vote`.
- Makale cevaplarının biçimi değişmez.
- Dışa aktarmaya `articles[].poll` ve `pollVotes` eklenir.
- Makale sayfasında metnin altına anket bölümü eklenir; anketsiz yazıda yazar `Anket ekle` butonunu görür.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
