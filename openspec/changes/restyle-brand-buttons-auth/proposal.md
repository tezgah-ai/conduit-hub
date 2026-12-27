# Logo, hap butonlar ve giriş, kayıt, şifre sayfaları tasarıma göre

## Neden

Site arkadaşlara gösterildiğinde sıradan bulundu. Sayfa yerleşimleriyle ilgili öteki işlerde yer almayan üç parça kaldı: logo, butonların biçimi ve giriş, kayıt, şifre sayfaları. Bunların `docs/design`'daki gibi olması isteniyor.

## Ne değişiyor

- Menüdeki `conduit` yazısının soluna tasarımdaki kanal işareti gelir; yazı kalınlaşır.
- Sitedeki bütün butonlar hap biçiminde, en az 44 px yüksekliğinde ve kalın yazılı olur.
- Giriş, kayıt, `Şifremi unuttum` ve `Şifre yenileme` sayfaları tasarımın form görünümünü alır: dar kolon, sola yaslı büyük başlık, alanların üstünde görünür etiketler, yuvarlak köşeli alanlar ve kolon genişliğinde buton.

## Kullanıcı

Siteyi gezen ziyaretçi ve kullanıcı; giriş yapan, hesap açan ya da şifresini yenileyen kişi.

## Kapsam dışı

- Buton renkleri, hangi butonun dolu olacağı ve buton metinleri.
- Butonların menüye taşınması, simgeli hale gelmesi ya da yerlerinin değişmesi.
- Buton olmayan sekmeler, etiketler, sayfa numaraları ve yorum silme simgesi.
- Yazı tipleri, site genelindeki renk paleti, menü düzeni ve telefondaki alt çubuk.
- Ayarlar ve editör sayfalarındaki form alanları.
- Tarayıcı sekmesindeki simge (favicon).
- Giriş, kayıt ve şifre işlemlerinin davranışı ve hata metinleri.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Menüdeki marka yalnızca `conduit` yazısıdır, işaret yoktur: `conduit-web:src/Navbar.tsx:15`
- Marka `Lora` adlı yazı tipi ve 1.5rem boyutla yazılır: `conduit-web:public/styles.css:796`
- Butonların köşe yarıçapı 0.5rem'dir ve en az yükseklik tanımı yoktur: `conduit-web:public/styles.css:447`
- Küçük butonlar daha da küçük dolgu ve yazıyla çizilir: `conduit-web:public/styles.css:726`
- Yorum düzenlemede `Kaydet` ile `Vazgeç` arasında yalnızca bir boşluk karakteri vardır: `conduit-web:src/Comments.tsx:58`
- Giriş ve kayıt sayfasında başlık ortalıdır: `conduit-web:src/AuthPage.tsx:60`
- Giriş ve kayıt alanlarının görünür etiketi yoktur, yalnızca `placeholder` vardır: `conduit-web:src/AuthPage.tsx:80`
- Giriş ve kayıt butonu sağa yaslıdır: `conduit-web:src/AuthPage.tsx:94`
- İki şifre sayfası aynı tek alanlı formu kullanır: `conduit-web:src/PasswordPages.tsx:18`
- Prototipte giriş, kayıt ve şifre ekranı yoktur; yalnızca ortak form ve buton parçaları vardır [tahmin]

### Değişecekler ve eklenecekler

- Navbar markasına kanal işareti eklenir (`brand-mark`).
- `.btn` butonlarının biçimi değişir (`button-style`).
- Dört sayfanın yerleşimi değişir ve alanlara görünür etiket eklenir; `placeholder` metinleri aynı kalır (`auth-pages`).

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
