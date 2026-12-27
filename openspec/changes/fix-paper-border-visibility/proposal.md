# Kâğıt zeminde kenarlık ve ayraçları görünür yap

## Neden

Kâğıt zeminde okuma ayarları panelinin kenarlığı ile banner, yorum bölümü ve footer ayraçları neredeyse görünmüyor. Açık gri çizgiler `#f6efdf` zemine çok yakın (`#279/3`).

## Ne değişiyor

- Kâğıt zeminde bu kenarlık ve ayraçlar daha koyu bir kâğıt tonuyla (`#e3d9c0`) çizilir.
- Beyaz ve Gece zeminleri bugünkü gibi kalır.

## Kullanıcı

Makaleyi kâğıt zeminde okuyan ziyaretçi ve kullanıcı.

## Kapsam dışı

- Soluk ikincil metinler ve butonlar (navbar linkleri, tarih, `Takip et`, `Sonra Oku`, `Linki Kopyala`).
- Buton ve form alanı kenarlıkları.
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

- Açık temada `--border` değeri `#eee`'dir ve kâğıt zemin için ayrıca tanımlanmaz: `conduit-web:public/styles.css:52`
- Kâğıt kuralları yalnızca zemin renklerini değiştirir: `conduit-web:public/styles.css:1851`
- Okuma ayarları panelinin kenarlığı `--border` kullanır: `conduit-web:public/styles.css:1876`
- Banner'ın üst ve alt çizgisi `--border` değil, sabit `#eee`'dir: `conduit-web:public/styles.css:1130`
- Footer'ın üst çizgisi sabit `#eee`'dir: `conduit-web:public/styles.css:1090`
- Makale sayfasındaki yorum kartı ve `.card-footer` çizgileri sabit `#eee`'dir: `conduit-web:public/styles.css:1436`
- Makale ile yorumlar arasındaki `hr` çizgisi sabit `#eee`'dir: `conduit-web:public/styles.css:113`
- Makale sayfasındaki etiketlerin kenarlığı da `--border` kullanır: `conduit-web:public/styles.css:1059`

### Değişecekler ve eklenecekler

- Kâğıt zemin için `--border` `#e3d9c0` olur; panel ve etiket kenarlıkları bu tonu alır.
- Sabit `#eee` kullanan banner, footer, yorum kartı ve `hr` çizgileri kâğıt zeminde `--border` değerine bağlanır.
- Kâğıt zeminde bu çizgilerin görünümü değişir; mevcut hiçbir acceptance example değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
