# Okuma süresi

## Neden

Okuyucu, bir makaleye başlamadan önce ne kadar zaman ayıracağını bilemiyor. Issue, makalenin kaç dakikada okunacağının yazılmasını istiyor.

## Ne değişiyor

Makale sayfasında (`/article/:slug`) yayın tarihinin yanında tahmini okuma süresi `<N> min read` biçiminde görünür. Süre gövdedeki sözcük sayısından, dakikada 200 sözcük hesabıyla ve yukarı yuvarlanarak bulunur; en az 1 dakikadır.

## Kullanıcı

Makale sayfasını açan herkes (oturumlu ya da oturumsuz).

## Kapsam dışı

- Ana sayfa, feed ve profil sayfalarındaki makale kartlarında okuma süresi.
- API cevabına okuma süresi alanı eklenmesi.
- Editor'de yazarken canlı süre gösterimi.
- Sözcükleri boşlukla ayırmayan diller (örnek: Çince, Japonca) için ayrı hesap.
- Görsel ve kod bloğu için ek süre ya da okuma hızı ayarı.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. Süre, sayfanın zaten aldığı gövdeden hesaplanır.

### Mevcut durum

- Makale sayfasında yazar adının altında yalnızca yayın tarihi görünür: `conduit-web:src/ArticlePage.tsx:84`
- Makale sayfası gövdeyi `article.body` olarak alır ve Markdown olarak gösterir: `conduit-web:src/ArticlePage.tsx:143`
- Liste kartlarının verisinde gövde yoktur: `conduit-web:src/api.ts:120`
- Makale sayfasının bugünkü davranışı okuma süresi içermez: `openspec/specs/articles/spec.md`

### Değişecekler ve eklenecekler

- Makale sayfasına okuma süresi eklenir; mevcut tarih, linkler ve butonlar aynı kalır.
- Sözcük sayısından dakika hesaplayan bir fonksiyon eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
