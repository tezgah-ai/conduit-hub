# Favori butonu, sıradaki yazı sütunu ve içindekiler boşluğu

## Neden

Üç küçük görünüm hatası birikti: karttaki favori butonu dar ve uzun duruyor, `Sıradaki yazı` bölümünün geniş ekranda sola kaydığı bildirildi ve `İçindekiler`den gidilen başlık ekranın en üstüne yapışıyor.

## Ne değişiyor

- Makale kartındaki favori butonu en az yüksekliği kadar geniş olur.
- `Sıradaki yazı` bölümünün geniş ekranda makale metniyle aynı sütunda durması bir acceptance example ile güvenceye alınır.
- `İçindekiler`den gidilen başlığın üstünde 24 px boşluk kalır.

## Kullanıcı

Makale listelerine bakan ve makale okuyan ziyaretçiler ile giriş yapmış kullanıcılar.

## Kapsam dışı

- Makale sayfasındaki `İşlemler` çubuğunun favori butonu.
- Favori butonunun rengi, simgesi, metni ve davranışı; öteki butonların genişliği.
- `İçindekiler` listesinin yeri, görünümü ve açılıp kapanması.
- `Sıradaki yazı` önerisinin nasıl seçildiği.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Karttaki favori butonu kalp simgesi ile sayıyı gösterir; ana sayfa, profil ve okuma listesi aynı kartı kullanır: `conduit-web:src/HomePage.tsx:76`, `AC-favorites-035`.
- `.btn` en az 44 px yüksekliktedir ama en az genişliği yoktur: `conduit-web:public/styles.css:463`.
- `.btn-sm` yatay dolguyu 0.75rem'e indirir: `conduit-web:public/styles.css:762`.
- `İşlemler` çubuğunun butonlarında en az genişlik zaten 44 px'tir: `conduit-web:public/styles.css:2525`.
- `.next-article` bölümü, makale gövdesiyle aynı `.article-main` kolonunun içindedir: `conduit-web:src/ArticlePage.tsx:373`.
- `.article-main` en çok okuma sütunu genişliğindedir: `conduit-web:public/styles.css:2433`.
- `İçindekiler` bağlantısı başlığı `scrollIntoView({ block: 'start' })` ile görünümün en üstüne getirir: `conduit-web:src/TableOfContents.tsx:39`.
- Gövdedeki `h2` başlıklarında `scroll-margin-top` yoktur: `conduit-web:public/styles.css:2748`.

### Değişecekler ve eklenecekler

- Karttaki favori butonuna, genişliği yüksekliğinden küçük olmayacak bir en az genişlik verilir; kalp ve sayı ortalı kalır.
- Gövdedeki `h2` başlıklarına 24 px `scroll-margin-top` verilir. Bugün başlık ekranın en üst kenarına gelir, bu işten sonra 24 px aşağısında durur.
- `Sıradaki yazı` için yerleşim değişikliği beklenmez; kod okumasına göre bölüm zaten metin sütunundadır `[tahmin]`.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
