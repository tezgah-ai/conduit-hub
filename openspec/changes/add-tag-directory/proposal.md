# Bütün etiketleri gösteren sayfa

## Neden

Okuyucu aradığı etiketi ana sayfadaki kenar çubuğunda kolayca bulamıyor: etiketler yazı sayısına göre dizili, aranamıyor ve süzülemiyor. Bütün etiketlerin harf sırasıyla görülebildiği bir yer isteniyor.

## Ne değişiyor

`/tags` adresinde yeni bir `Etiketler` sayfası açılır. Sayfa, yayımlanmış yazısı olan bütün etiketleri Türkçe harf sırasıyla ve yazı sayılarıyla listeler. Üstteki kutuya yazdıkça liste süzülür; etikete tıklayınca o etiketin yazıları açılır. Kenar çubuğuna sayfaya götüren `Tüm etiketler` linki eklenir.

## Kullanıcı

Konuya göre yazı arayan ziyaretçi ve üye.

## Kapsam dışı

- Kenar çubuğundaki etiket listesinin kısaltılması, sırasının ya da görünümünün değişmesi.
- Yazı sayısına göre sıralama seçeneği, harf başlıklarıyla gruplama ve sayfalama.
- Süzme metninin adreste saklanması.
- Aksansız eşleşme (`isik` yazınca `ışık` bulunmaz).
- Sayfadan etiket takip etme ya da susturma; kişiye göre farklı liste ya da sayı.
- API değişikliği, sitemap'e yeni adres ve üst menüye yeni link.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API gereken veriyi bugün veriyor.

### Mevcut durum

- `GET /api/tags` oturum istemeden bütün etiketleri `tags` ve `tagCounts` alanlarında döndürür: `conduit-api:src/conduit/api/tags.py:24`
- Sayım yalnızca yayımlanmış ve silinmemiş makaleleri kapsar; yazısı kalmayan etiket cevapta yoktur: `conduit-api:src/conduit/repositories/articles.py:418`
- API'nin sırası yazı sayısına göre çoktan aza, eşitlikte alfabetiktir: `conduit-api:src/conduit/repositories/articles.py:420`
- Kenar çubuğu cevaptaki etiketlerin hepsini sayılarıyla, API sırasıyla çizer: `conduit-web:src/HomePage.tsx:427`
- Etiket listesi alınamazsa kenar çubuğu boş kalır, hata gösterilmez: `conduit-web:src/api.ts:1226`
- Etiket sayfası `/tag/:tag` adresindedir: `conduit-web:src/App.tsx:194`
- `/tags` adresi bugün bulunamadı sayfasını gösterir: `conduit-web:src/App.tsx:389`

### Değişecekler ve eklenecekler

- `conduit-web`: `/tags` route'u ve etiket sayfası bileşeni eklenir.
- `conduit-web`: kenar çubuğuna, `.tag-list` dışında `Tüm etiketler` linki eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
