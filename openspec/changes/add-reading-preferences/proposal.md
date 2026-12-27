# Okuma ayarları: yazı boyutu ve kâğıt zemin

## Neden

Okuyucu makale okurken yazıyı büyütemiyor. Beyaz zemin de gözünü alıyor.

## Ne değişiyor

- Makale sayfasına `Okuma ayarları` butonu gelir. Buton bir panel açar.
- Panelde `Yazı boyutu` seçilir: `Küçük`, `Normal`, `Büyük`, `En büyük`. `Normal` bugünkü boyuttur, her kademe 2 px fark eder.
- Panelde `Zemin` seçilir: `Beyaz`, `Kâğıt`, `Gece`. Kâğıt zemin `#f6efdf` rengidir ve bütün sayfalarda geçerlidir.
- İki seçim de tarayıcıda saklanır.

## Kullanıcı

Makale okuyan herkes. Oturum açmak gerekmez.

## Kapsam dışı

- Yazı tipi seçimi (prototipteki Serif / Sans).
- Seçimlerin hesaba kaydedilmesi ve cihazlar arasında taşınması.
- Makale başlığı, yorumlar, ana sayfa ve editör metinlerinin boyutu.
- Varsayılan yazı boyutunun, yazı tiplerinin ve sayfa yerleşiminin değişmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Makale paragrafları 1.2rem yazı boyutu ve 1.8rem satır yüksekliğiyle gösterilir: `conduit-web:public/styles.css:1348`
- Makale gövdesindeki listeler kendi boyutunu tanımlamaz, sayfanın 1rem boyutunu alır: `conduit-web:public/styles.css:1365`
- Sayfa zemini açık temada beyazdır: `conduit-web:public/styles.css:82`
- Banner, kart, form alanı ve footer zeminleri ayrıca beyaz tanımlıdır: `conduit-web:public/styles.css:1126`
- Tema seçimi `theme` anahtarında `dark` ya da `light` olarak saklanır: `conduit-web:src/theme.ts:37`
- Tema ilk çizimden önce uygulanır: `conduit-web:index.html:9`
- Makale gövdesi `.article-content` içinde Markdown olarak çizilir: `conduit-web:src/ArticlePage.tsx:261`
- Koyu tema butonu seçimi saklar ve cihaz tercihinden önce gelir: AC-theme-011

### Değişecekler ve eklenecekler

- Makale sayfasına okuma ayarları butonu ve paneli eklenir.
- Makale gövdesinin yazı boyutu seçilen kademeye bağlanır.
- Açık temaya kâğıt zemin seçeneği eklenir. Seçilmediği sürece görünüm bugünkü gibidir.
- Koyu temanın renkleri ve navbar'daki `Koyu tema` butonunun davranışı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
