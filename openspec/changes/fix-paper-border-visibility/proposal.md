# Kâğıt zeminde kenarlık ve ayraçları görünür yap

## Neden

Kâğıt zeminde okuma ayarları panelinin kenarlığı ile banner, yorum bölümü ve footer ayraçları neredeyse görünmüyor. Açık gri çizgiler `#f6efdf` zemine çok yakın (`#279/3`).

## Ne değişiyor

- Kâğıt zeminde bu kenarlık ve ayraçlar, `Sıradaki yazı` ayracıyla birlikte, daha koyu bir kâğıt tonuyla (`#e3d9c0`) çizilir.
- Aynı renk değişkenini kullanan öteki makale sayfası çizgileri de (işlem çubuğu, İçindekiler, menü, onay penceresi, etiketler) bu tonu alır.
- Beyaz ve Gece zeminleri bugünkü gibi kalır.

## Kullanıcı

Makaleyi kâğıt zeminde okuyan ziyaretçi ve kullanıcı.

## Kapsam dışı

- Soluk ikincil metinler ve buton yazıları (navbar linkleri, tarih, `Takip et`, `Sonra Oku`, `Linki Kopyala`).
- `--border` kullanmayan buton ve form alanı kenarlıkları.
- Makale sayfasındaki okuma ilerlemesi çizgisi.
- Beyaz ve Gece zeminlerinin renkleri.
- Kâğıt zeminin zemin ve metin renkleri.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Açık temada `--border` değeri `#eee`'dir: `conduit-web:public/styles.css:52`
- Kâğıt kuralları zemin renklerini ve `Sıradaki yazı` bağlantılarını değiştirir, `--border` değerini değiştirmez: `conduit-web:public/styles.css:2494`
- Okuma ayarları panelinin kenarlığı `--border` kullanır: `conduit-web:public/styles.css:2533`
- Banner'ın üst ve alt çizgisi sabit `#eee`'dir: `conduit-web:public/styles.css:1183`
- Footer'ın üst çizgisi sabit `#eee`'dir: `conduit-web:public/styles.css:1143`
- Makale sayfasındaki yorum kartı ve `.card-footer` çizgileri sabit `#eee`'dir: `conduit-web:public/styles.css:1508`
- `hr` çizgileri sabit `#eee`'dir: `conduit-web:public/styles.css:115`
- Makale sayfasında `Sıradaki yazı` bölümünün ve yorumların üstünde birer `hr` vardır: `conduit-web:src/ArticlePage.tsx:324`, `conduit-web:src/ArticlePage.tsx:342`
- İşlem çubuğunun buton kenarlıkları `--border` kullanır: `conduit-web:public/styles.css:2230`
- Dar ekranda İçindekiler ve işlem çubuğu çizgileri `--border` kullanır: `conduit-web:public/styles.css:2379`, `conduit-web:public/styles.css:2391`
- Makale sayfasındaki etiketlerin kenarlığı `--border` kullanır: `conduit-web:public/styles.css:1112`

### Değişecekler ve eklenecekler

- Kâğıt zemin için `--border` `#e3d9c0` olur; bu değişkeni kullanan bütün makale sayfası çizgileri bu tonu alır.
- Sabit `#eee` kullanan banner, footer, yorum kartı ve `hr` çizgileri kâğıt zeminde `--border` değerine bağlanır.
- Kâğıt zeminde bu çizgilerin görünümü değişir; mevcut hiçbir acceptance example değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
