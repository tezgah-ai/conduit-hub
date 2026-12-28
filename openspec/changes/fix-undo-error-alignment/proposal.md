# `Geri al` hata mesajını sayfa içeriğiyle hizala

## Neden

Silinen yazı geri alınamayınca `Makale bulunamadı` mesajı ana sayfada ekranın sol kenarına yapışık duruyor. Sayfa içeriğiyle hizalı değil ve sahipsiz bir şerit gibi görünüyor (`#335/1`).

## Ne değişiyor

`Geri al` başarısız olunca çıkan hata listesi, ana sayfanın içerik sütununda, sayfanın öteki öğeleriyle aynı hizada görünür.

## Kullanıcı

Makalesini sildikten sonra `Geri al` butonuna basan ve geri alma işlemi başarısız olan yazar.

## Kapsam dışı

- `.undo-delete` satırının görünümü, süresi ve davranışı.
- Hata mesajının metni ve ne zaman kaybolduğu.
- Öteki sayfalardaki ve ana sayfanın makale kartlarındaki hata listeleri.
- `#335/1` dışındaki reviewer bulguları.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: geri alma satırının hata listesi.

### Mevcut durum

- Hata listesi hiçbir kapsayıcı olmadan basılır: `conduit-web:src/UndoDelete.tsx:73`
- Bu bileşen ana sayfanın içerik `.container` öğesinin dışında, onun üstünde yer alır: `conduit-web:src/HomePage.tsx:386`
- Listenin yalnızca 2.5rem sol dolgusu vardır; geniş ekranda mesaj ekranın sol kenarına yakın durur: `conduit-web:public/styles.css:1172`
- İçerik sütunu ortalanır ve genişliği ekrana göre sınırlanır: `conduit-web:public/styles.css:299`
- Geri alınamayan yazıda `.error-messages` listesinde `Makale bulunamadı` görünür: AC-article-trash-031

### Değişecekler ve eklenecekler

- `Geri al` hata listesi ekranın sol kenarından içerik sütununa taşınır. Metni ve çıktığı durumlar aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
