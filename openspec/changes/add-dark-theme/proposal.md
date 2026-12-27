# Koyu tema

## Neden

Web uygulamasının yalnızca açık (beyaz zeminli) görünümü var. Gece okuyan kullanıcının gözü yoruluyor. Telefonunu koyu modda kullanan kullanıcı sitenin de kendiliğinden koyu açılmasını istiyor.

## Ne değişiyor

Site, cihazın ya da tarayıcının tercihi koyuysa koyu temayla, değilse açık temayla açılır. Navbar'a `Koyu tema` butonu eklenir; butona basınca koyu ve açık tema arasında geçiş yapılır. Butonla yapılan seçim aynı tarayıcıda saklanır ve cihaz tercihinden önce gelir.

## Kullanıcı

Oturumlu ya da oturumsuz, siteyi okuyan herkes; özellikle gece ya da loş ortamda okuyanlar.

## Kapsam dışı

- Butonla seçim yaptıktan sonra yeniden cihaz tercihine dönme seçeneği.
- Seçimi kullanıcı hesabında saklamak ve cihazlar arasında eşitlemek.
- Sitenin kendi saat hesabıyla tema değiştirmesi.
- Açık sekmeler arasında butonla yapılan seçimi anında eşitlemek.
- Kendi rengini seçme, ek temalar, yazı boyutu ayarı.
- Açık temanın renklerini değiştirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: cihaz tercihine uyma, tema butonu, seçimin saklanması ve koyu tema renkleri. API değişmez.

### Mevcut durum

- Sayfa zemini cihaz tercihi ne olursa olsun beyazdır ve ikinci bir tema yoktur: `conduit-web:public/styles.css:82`
- Banner, kart, form alanı, footer, sayfalama ve seçili feed sekmesi kendi beyaz zeminini sabit renkle verir: `conduit-web:public/styles.css:1125`, `conduit-web:public/styles.css:912`, `conduit-web:public/styles.css:405`, `conduit-web:public/styles.css:1085`, `conduit-web:public/styles.css:1005`, `conduit-web:public/styles.css:899`
- Navbar linkleri ve marka adı koyu renklerle sabit yazılmıştır; koyu zeminde okunmaz: `conduit-web:public/styles.css:838`, `conduit-web:public/styles.css:834`
- Navbar'da yalnızca linkler vardır, tema butonu yoktur: `conduit-web:src/Navbar.tsx:14`
- Sayfa tek bir stil dosyası yükler ve uygulamadan önce çalışan bir script yoktur: `conduit-web:index.html:7`
- Tarayıcıda saklanan tercihler `localStorage` kullanır: `conduit-web:src/readerId.ts:11`

### Değişecekler ve eklenecekler

- Cihaz tercihi koyu olan kullanıcı siteyi bugünkü açık görünüm yerine koyu temayla görür.
- Navbar'a herkese görünen `Koyu tema` butonu eklenir.
- Butonla yapılan seçim `localStorage`'da `theme` anahtarında saklanır; tema `html` öğesinin `data-theme` değeriyle uygulanır.
- Stil dosyasına koyu tema renkleri eklenir; açık temanın görünümü aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Siteyi açınca görünen tema: bugün cihaz tercihi koyu olsa da açık tema görünür → bu işten sonra butonla seçim yapılmamışsa koyu tema görünür.
