# Makalelerde arama

## Neden

Makale sayısı arttı; kullanıcı aradığı makaleyi sayfa sayfa gezerek bulamıyor.

## Ne değişiyor

Ana sayfaya bir arama kutusu eklenir. Kullanıcı yazdıkça, başlığında, açıklamasında, gövdesinde ya da etiketlerinde aranan kelimelerin hepsi geçen yayımlanmış makaleler en yeniden eskiye listelenir. API tarafında `GET /api/articles` yeni bir `q` parametresi alır.

## Kullanıcı

Oturumlu ya da oturumsuz her ziyaretçi.

## Kapsam dışı

- Alaka düzeyine göre sıralama
- Yazım hatası toleransı, kelime kökü eşleştirmesi ve Türkçe'ye özgü harf eşleştirmesi (`İ`/`i`, `ı`/`I`)
- Yazar adına ya da kullanıcı profillerine göre arama
- Etiket ve profil sayfalarında arama kutusu
- Eşleşen metnin sonuçlarda vurgulanması
- Arama için ayrı bir servis ya da veritabanı indeksi

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: `q` parametresi
2. `conduit-web`: arama kutusu (API'ye bağımlı)

### Mevcut durum

- `GET /api/articles` yalnızca `tag`, `author`, `favorited`, `limit` ve `offset` alır: `conduit-api:src/conduit/api/articles.py:47`
- Tanımlı olmayan `q` parametresi bugün yok sayılır; `GET /api/articles?q=xyz` 200 ile süzülmemiş listeyi döner: `conduit-api:src/conduit/api/articles.py:47`
- Liste yalnızca yayımlanmış makaleleri süzer: `conduit-api:src/conduit/repositories/articles.py:36`
- NUL karakteri içeren süzgeç değeri boş sonuç döner: `conduit-api:src/conduit/services/articles.py:90`
- Ana sayfada arama kutusu yoktur; `/?q=xyz` bugün Global Feed'i gösterir: `conduit-web:src/HomePage.tsx:208`
- Sayfalama linkleri sorgu parametresi taşıyan bir adrese `page` ekleyebilir: `conduit-web:src/HomePage.tsx:84`

### Değişecekler ve eklenecekler

- `GET /api/articles` isteğine `q` parametresi eklenir.
- Bugün yok sayılan `q` parametresi artık listeyi süzer; `GET /api/articles?q=xyz` ve `/?q=xyz` cevapları değişir, 100 karakterden uzun `q` 422 döner.
- Ana sayfaya arama kutusu ve `/?q=<metin>` adresi eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
