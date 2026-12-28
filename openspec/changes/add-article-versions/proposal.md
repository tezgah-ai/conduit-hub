# Yazının eski sürümlerini görme ve geri dönme

## Neden

Yayımlanan bir yazı düzeltilince eski hâli kayboluyor. Yanlışlıkla silinen bir paragraf geri getirilemiyor.

## Ne değişiyor

- Yazının başlığı, açıklaması, metni ya da etiketleri değişerek kaydedildiğinde önceki hâli tarihiyle saklanır.
- Yazar eski sürümleri bir listede görür, birini açıp okur ve isterse ona döner. Dönerken şimdiki hâl de sürüm olarak saklanır.
- Sürümleri yalnızca yazar görür.
- Eski sürümler yazarın veri indirme dosyasına da girer.

## Kullanıcı

Kendi yazısını düzenleyen oturumlu yazar.

## Kapsam dışı

- İki sürüm arasındaki farkı gösterme.
- Tek bir sürümü ya da bütün geçmişi silme.
- Kaydetmeden otomatik taslak saklama.
- Yorumların eski hâlleri.
- Seri, yayım zamanı, taslak durumu ve yorum kilidinin geçmişi.
- Bu işten önce üzerine yazılmış hâlleri geri getirme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: sürümlerin saklanması, yeni endpoint'ler, dışa aktarma.
2. `conduit-web`: menü öğesi ve sürüm sayfası.

### Mevcut durum

- Güncelleme alanları makalenin üzerine yazar, önceki değer saklanmaz: `conduit-api:src/conduit/services/articles.py:259`
- Makale tablosunda içerik için tek bir kopya vardır: `conduit-api:src/conduit/models/article.py:42`
- Güncelleme satırı kilitleyerek yapılır: `conduit-api:src/conduit/services/articles.py:243`
- Güncellemede sıra kimlik, varlık, yazarlık, alanlardır: `conduit-api:src/conduit/api/articles.py:351`
- Dışa aktarmadaki makalede sürüm alanı yoktur: `conduit-api:src/conduit/api/exports.py:20`
- Yazar menüsünde sabitleme, yorum kapatma ve silme vardır: `conduit-web:src/AuthorMenu.tsx:74`
- `/article/:slug/versions` adresi bugün tanımsızdır ve bulunamadı sayfasını açar: `conduit-web:src/App.tsx:213`

### Değişecekler ve eklenecekler

- Yeni tablo ve migration: makalenin eski sürümleri. Makale ya da hesap kalıcı silinince sürümler de silinir.
- Yeni endpoint'ler: `GET /api/articles/:slug/versions`, `GET /api/articles/:slug/versions/:id`, `POST /api/articles/:slug/versions/:id/restore`.
- `GET /api/user/export` cevabındaki her makaleye `versions` alanı eklenir.
- Web'de `Diğer işlemler` menüsüne `Eski Sürümler` ve yeni `/article/:slug/versions` sayfası eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
