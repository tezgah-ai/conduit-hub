# Küçük görünüm hatalarını düzelt

## Neden

Üç küçük görünüm hatası kullanımı zorlaştırıyor: telefonda istatistik tablosunun başlıkları harf harf bölünüyor, editörde seri önerileri yayımla çubuğunun arkasında kalıyor, geri alınan yorum beğenisi düğmede hâlâ beğenilmiş gibi görünüyor.

## Ne değişiyor

- Telefonda `/stats` tablosunun sütun başlıkları bölünmeden tek satırda görünür.
- Telefonda seri alanının önerileri açıkken hem alan hem öneriler ekranda, yayımla çubuğuna kapanmadan görünür ve tıklanabilir.
- Beğenilmemiş yorum beğenisi düğmesi, fare üstündeyken ya da odaktayken dolu görünmez.

## Kullanıcı

Yazılarının istatistiklerine telefondan bakan ve telefonda seri yazısı yazan yazarlar; yorum beğenen oturumlu kullanıcılar.

## Kapsam dışı

- Favori, takip ve öteki çerçeveli butonların fare üstündeki görünümü.
- Geniş ekranda istatistik tablosu ve seri önerileri.
- Editördeki öteki alanların yayımla çubuğunun arkasında kalması.
- Üst menü ve profil gibi öteki telefon görünümü bulguları.
- API ve veri değişikliği.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- `body` üzerindeki `overflow-wrap: anywhere` bütün metne miras kalıyor: `conduit-web:public/styles.css:93`
- İstatistik tablosunun `th` ve `td` kuralı bu değeri geri almıyor: `conduit-web:public/styles.css:1768`
- Yayımla çubuğu ekranın altına yapışık ve `z-index: 1` taşıyor: `conduit-web:public/styles.css:1896`
- Öneri listesi alanın altına, en çok 240 px yükseklikte ve `z-index: 2` ile açılıyor: `conduit-web:public/styles.css:1934`
- Liste açılırken alan ya da liste görünür alana kaydırılmıyor; yalnızca işaretli öneri kaydırılıyor: `conduit-web:src/SeriesField.tsx:33`
- Kullanıcının gördüğü "arkada kalma", alan ekranın altındayken alanın çubuğun arkasında, listenin de ekranın dışında kalmasından kaynaklanıyor [tahmin]
- Beğenilmemiş yorum düğmesi `btn-outline-primary` class'ını alıyor: `conduit-web:src/Comments.tsx:151`
- Bu class fare üstündeyken düğmeyi marka rengiyle dolduruyor: `conduit-web:public/styles.css:644`
- Aynı dolgu odakta da uygulanıyor; fareyle basılan düğmede odak kalabiliyor: `conduit-web:public/styles.css:650`

### Değişecekler ve eklenecekler

- İstatistik tablosunun başlık ve sayı hücrelerinde sözcük ortasından bölme kapanır; yazı başlığı linki bugünkü gibi satır kırar.
- Editörde öneri listesi açılırken alan ve liste ekranda görünür kalacak biçimde yerleştirilir.
- Yorum beğenisi düğmesinin beğenilmemiş hâli fare üstünde ve odakta dolgusuz kalır; bugün bu durumda dolu görünüyor. Klavye odağı çerçeveyle belli olur.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
