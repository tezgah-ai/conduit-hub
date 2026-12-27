# Telefonda ekrana oturan düzen, alt menü ve tasarımın yazı tipleri ile renkleri

## Neden

Telefonda menü tek satıra sığmıyor ve sayfa sağa sola kayıyor. `docs/design` altında yeni bir görünüm var; yazı tipleri ve renkler ondan gelmeli. Alttaki menü makale okurken ve yazı yazarken yer kaplamamalı.

## Ne değişiyor

- 900 px'ten dar ekranda sayfa linkleri ekranın altındaki sabit çubuğa iner. Marka, `Ayarlar` ve `Koyu tema` üstte kalır.
- Alttaki menüde profil linkinde username yerine `Profil` yazar. 900 px ve üstündeki üst menüde username kalır.
- Makale sayfasında ve editörde alt çubuk hiç görünmez.
- Öteki sayfalarda alt çubuk aşağı kaydırınca gizlenir, yukarı kaydırınca geri gelir.
- Hiçbir sayfa 360 px ve üstünde yana kaymaz.
- Başlık ve arayüz `Schibsted Grotesk`, makale metni `Literata` olur; yazı tipleri siteden servis edilir.
- Açık ve koyu temanın renkleri prototipin renkleri olur.

## Kullanıcı

Siteyi telefondan kullanan okur ve yazar. Renk ve yazı tipi değişikliği masaüstü kullanıcısını da etkiler.

## Kapsam dışı

- Makale kapakları, manşet, kartlar ve yeni akış yerleşimi.
- Makale sayfasının yeni yerleşimi: başlık bandı, içindekiler, işlemler çubuğu ve menüsü, metin boyu ve satır aralığı.
- Editör ve ayarlar sayfalarının yeni yerleşimi ve kapak önizlemesi.
- Yazı boyutu ayarı ve kâğıt rengi zemin.
- Okuma ilerlemesi.
- Prototipteki logo işareti ve buton biçimleri.
- Üstteki bölümün (marka, `Ayarlar`, `Koyu tema`) ekrana yapışması ya da kaydırınca gizlenmesi.
- 900 px ve üstünde menünün gizlenmesi.
- 360 px'ten dar ekranlar.

## Kısıtlar

Yok

## Başarı kriterleri

- `SC-1`: 360 px genişlikte web uygulamasının sayfaları gezildiğinde yana kayan sayfa sayısı 0'dır.

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek etkilenen repo. API değişmez.

### Mevcut durum

- Menü bütün linkleri ve tema butonunu her genişlikte tek bir listede gösterir: `conduit-web:src/Navbar.tsx:18`
- Aynı menü makale ve editör dahil her sayfada üstte çizilir; telefonda da bu sayfalarda bütün sayfa linkleri menüdedir: `conduit-web:src/App.tsx:76`
- Profil linkinde her genişlikte username yazar: `conduit-web:src/Navbar.tsx:76`
- Menü kaydırma yönüne tepki vermez: `conduit-web:src/Navbar.tsx:9`
- Menü listesi satır kırmayan bir flex satırıdır ve dar ekran için kuralı yoktur: `conduit-web:public/styles.css:811`
- Stil dosyası `Source Sans Pro` ve `Lora` adlarını yazar: `conduit-web:public/styles.css:78`
- Sayfa yalnızca `styles.css` yükler, yazı tipi dosyası yüklemez: `conduit-web:index.html:7`
- Ana renk `#33aa44`'tür: `conduit-web:public/styles.css:30`
- Açık temada navbar linkleri yüzde 30 opaklıkta siyahtır: `conduit-web:public/styles.css:838`
- Koyu temanın renkleri ayrı bir blokta tanımlıdır: `conduit-web:public/styles.css:1562`
- Makale gövdesinde ham HTML yorumlanmaz ve tablo kapalıdır; uzun kelime, kod bloğu ve resim taşabilir: `conduit-web:src/Markdown.tsx:14`
- Uzun kelime ve kod bloğu bugün sayfayı yana kaydırır [tahmin]

### Değişecekler ve eklenecekler

- Menü tek DOM olarak kalır; dar ekranda sayfa linkleri alta yerleşir. Linklere simge eklenir, `Ayarlar` ve `Koyu tema` simge olarak görünür; erişilebilir adları değişmez.
- Mevcut davranış değişir: 900 px'ten dar ekranda profil linkinin yazısı ve erişilebilir adı username yerine `Profil` olur.
- Mevcut davranış değişir: telefonda makale ve editör sayfalarında sayfa linkleri artık menüde görünmez. Başka sayfaya marka linkiyle geçilir.
- Telefonda öteki sayfalarda alt çubuk kaydırma yönüne göre gizlenir ve geri gelir.
- Uzun içerik için satır kırma, resim genişliği sınırı ve kod bloğu kaydırması eklenir.
- İki yazı tipi paketi eklenir ve renk değişkenleri tasarımdaki değerlere çekilir.
- Açık temada zemin beyaz kalır; metin, ana renk ve tehlike rengi değişir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
