# Okuma ayarları: yazı boyutu, yazı tipi ve kâğıt zemin

## Neden

Okuyucu makale okurken yazıyı büyütemiyor ve yazı tipini değiştiremiyor. Beyaz zemin de gözünü alıyor.

## Ne değişiyor

- Makale sayfasına `Okuma ayarları` butonu gelir. Buton bir panel açar.
- Panelde `Yazı boyutu` seçilir: `Küçük`, `Normal`, `Büyük`, `En büyük`. `Normal` bugünkü boyuttur, her kademe 2 px fark eder.
- Panelde `Yazı tipi` seçilir: `Tırnaklı` ya da `Düz`.
- Panelde `Zemin` seçilir: `Beyaz`, `Kâğıt`, `Gece`. Kâğıt zemin `#f6efdf` rengidir ve yalnızca makale sayfasında görünür.
- Seçimler tarayıcıda saklanır.

## Kullanıcı

Makale okuyan herkes. Oturum açmak gerekmez.

## Kapsam dışı

- Ana sayfada ve makale dışındaki sayfalarda kâğıt zemin.
- Seçimlerin hesaba kaydedilmesi ve cihazlar arasında taşınması.
- Makale başlığı, yorumlar, ana sayfa ve editör metinlerinin boyutu ve yazı tipi.
- Yeni yazı tipi dosyası eklenmesi.
- Varsayılan görünümün ve sayfa yerleşiminin değişmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Makale paragrafları `'Lora', serif` yazı tipi, 1.2rem boyut ve 1.8rem satır yüksekliğiyle gösterilir: `conduit-web:public/styles.css:1348`
- Makale gövdesindeki listeler kendi yazı tipini ve boyutunu tanımlamaz: `conduit-web:public/styles.css:1365`
- Sayfanın genel yazı tipi `'Source Sans Pro', sans-serif`, boyutu 1rem'dir: `conduit-web:public/styles.css:78`
- Sayfa yalnızca `styles.css` yükler, yazı tipi dosyası yüklemez: `conduit-web:index.html:7`
- Sayfa zemini açık temada beyazdır: `conduit-web:public/styles.css:82`
- Banner zemini ayrıca beyaz tanımlıdır: `conduit-web:public/styles.css:1126`
- Makale sayfası `/article/:slug` adresindedir: `conduit-web:src/App.tsx:123`
- Tema seçimi `theme` anahtarında `dark` ya da `light` olarak saklanır: `conduit-web:src/theme.ts:37`
- Tema ilk çizimden önce uygulanır: `conduit-web:index.html:9`
- Koyu tema butonu seçimi saklar ve cihaz tercihinden önce gelir: AC-theme-011

### Değişecekler ve eklenecekler

- Makale sayfasına okuma ayarları butonu ve paneli eklenir.
- Makale gövdesinin yazı boyutu ve yazı tipi seçime bağlanır.
- Makale sayfasının açık görünümüne kâğıt zemin seçeneği eklenir.
- Seçim yapılmadığı sürece görünüm bugünkü gibidir.
- Koyu temanın renkleri ve navbar'daki `Koyu tema` butonunun davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
