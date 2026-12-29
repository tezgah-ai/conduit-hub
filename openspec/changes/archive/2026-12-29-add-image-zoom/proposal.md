# Yazıdaki resme tıklayınca büyüsün

## Neden

Yazıların içindeki resimler okuma kolonuna sığacak kadar küçültülüyor. Okur ayrıntıları göremiyor.

## Ne değişiyor

Makale sayfasında gövdedeki bir resme tıklayınca, dokununca ya da klavyeyle seçince resim ekranı kaplayan bir pencerede büyük görünür. Pencere `Esc` tuşu, resmin dışına tıklamak ya da `Kapat` butonu ile kapanır. Telefonda da aynı biçimde çalışır.

## Kullanıcı

Makale okuyan herkes: oturumsuz ziyaretçi, üye ve yazar. Fare, klavye ya da dokunmatik ekran kullanabilir.

## Kapsam dışı

- Paylaşım linkiyle açılan taslak sayfası ve sürüm önizlemesi
- Kapak görselleri, avatarlar ve yorumlar
- Pencerede özel yakınlaştırma, sürükleme ya da %100 boyut kontrolü (tarayıcının iki parmakla yakınlaştırması engellenmez)
- Resimler arasında ileri ve geri gezinme
- Resim altı yazısı, resmi indirme ya da paylaşma
- Link içindeki resimlerin büyütülmesi

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API ve veritabanı değişmez.

### Mevcut durum

- Makale sayfası gövdeyi `.article-content` içinde `Markdown` bileşeniyle gösterir; tıklama ya da tuş işleyicisi yoktur, resme tıklamak bir şey yapmaz. `conduit-web:src/ArticlePage.tsx:359`
- Gövdedeki resim en fazla kolon genişliği kadar gösterilir. `conduit-web:public/styles.css:2410`
- Gövde HTML'i `markdown-it` ile üretilir; resimlere klavye odağı ya da düğme rolü verilmez. `conduit-web:src/Markdown.tsx:117`
- Aynı `Markdown` bileşenini paylaşılan taslak sayfası ve sürüm önizlemesi de kullanır. `conduit-web:src/DraftPage.tsx:84`, `conduit-web:src/VersionsPage.tsx:129`
- Sayfa, iki parmakla yakınlaştırmayı engellemez. `conduit-web:index.html:5`

### Değişecekler ve eklenecekler

- Makale sayfasındaki gövde resimleri klavyeyle odaklanabilen düğmeler olur.
- Resmi büyük gösteren yeni bir pencere eklenir.
- Öteki sayfalardaki resimler bugünkü gibi kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
