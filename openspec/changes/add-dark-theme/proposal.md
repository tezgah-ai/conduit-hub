# Koyu tema

## Neden

Web uygulamasının yalnızca açık (beyaz zeminli) görünümü var. Gece okuyan kullanıcının gözü yoruluyor.

## Ne değişiyor

Navbar'a `Koyu tema` butonu eklenir. Butona basınca bütün sayfalar koyu zemin ve açık renkli yazıyla gösterilir, yeniden basınca açık temaya dönülür. Seçim aynı tarayıcıda saklanır. Varsayılan görünüm bugünkü açık tema olarak kalır.

## Kullanıcı

Oturumlu ya da oturumsuz, siteyi okuyan herkes; özellikle gece ya da loş ortamda okuyanlar.

## Kapsam dışı

- İşletim sisteminin ya da tarayıcının koyu tema tercihini (`prefers-color-scheme`) kendiliğinden izlemek.
- Seçimi kullanıcı hesabında saklamak ve cihazlar arasında eşitlemek.
- Saate göre otomatik tema değiştirme.
- Açık sekmeler arasında temayı anında eşitlemek.
- Kendi rengini seçme, ek temalar, yazı boyutu ayarı.
- Açık temanın renklerini değiştirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: tema butonu, seçimin saklanması ve koyu tema renkleri. API değişmez.

### Mevcut durum

- Sayfa zemini beyazdır ve ikinci bir tema yoktur: `conduit-web:public/styles.css:82`
- Banner, kart, form alanı, footer, sayfalama ve seçili feed sekmesi kendi beyaz zeminini sabit renkle verir: `conduit-web:public/styles.css:1125`, `conduit-web:public/styles.css:912`, `conduit-web:public/styles.css:405`, `conduit-web:public/styles.css:1085`, `conduit-web:public/styles.css:1005`, `conduit-web:public/styles.css:899`
- Navbar linkleri ve marka adı koyu renklerle sabit yazılmıştır; koyu zeminde okunmaz: `conduit-web:public/styles.css:838`, `conduit-web:public/styles.css:834`
- Navbar'da yalnızca linkler vardır, tema butonu yoktur: `conduit-web:src/Navbar.tsx:14`
- Sayfa tek bir stil dosyası yükler: `conduit-web:index.html:7`
- Tarayıcıda saklanan tercihler `localStorage` kullanır: `conduit-web:src/readerId.ts:11`

### Değişecekler ve eklenecekler

- Navbar'a herkese görünen `Koyu tema` butonu eklenir.
- Seçim `localStorage`'da `theme` anahtarında saklanır ve `html` öğesinin `data-theme` değeriyle uygulanır.
- Stil dosyasına koyu tema renkleri eklenir; açık temanın görünümü aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
