# Okuyucu sayısını Türkçe göster

## Neden

Web arayüzü Türkçe, ama makale sayfasındaki okuyucu sayısı İngilizce (`3 readers`) kalmış.

## Ne değişiyor

Makale sayfasında okuyucu sayısı `<N> okuyucu` biçiminde gösterilir (`0 okuyucu`, `1 okuyucu`, `3 okuyucu`).

## Kullanıcı

Kendi yayımlanmış makalesinin sayfasını açan yazar. Sayıyı bugün olduğu gibi yalnızca yazar görür.

## Kapsam dışı

- Sayının kimlere gösterildiği, nasıl hesaplandığı ve sayfadaki yeri değişmez.
- API cevapları (`readCount` alanı) değişmez.
- Arayüzün diğer metinleri taranmaz ya da değiştirilmez.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek etkilenen service repo'su.

### Mevcut durum

- Makale sayfası sayıyı 1 ise `1 reader`, değilse `<N> readers` olarak yazıyor: `conduit-web:src/ArticlePage.tsx:164`
- Sayı yalnızca yazar için ve API cevap verdiyse gösteriliyor: `conduit-web:src/ArticlePage.tsx:162`
- Mevcut spec İngilizce metni istiyor: `openspec/specs/read-counts/spec.md:108`
- Unit test'ler İngilizce metni bekliyor: `conduit-web:tests/read-counts.test.tsx:284`

### Değişecekler ve eklenecekler

- Okuyucu sayısının metni `<N> readers` / `1 reader` yerine `<N> okuyucu` olur (değişiyor).
- Sıfır okuyucu durumu için yeni bir acceptance example eklenir (`0 okuyucu`).

### Etkilenen mevcut acceptance example'ler

- AC-read-counts-015
- AC-read-counts-016

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-read-counts-015`: bugün yazar `2 readers` görüyor → bu işten sonra `2 okuyucu` görür.
- `AC-read-counts-016`: bugün yazar `1 reader` görüyor → bu işten sonra `1 okuyucu` görür.
