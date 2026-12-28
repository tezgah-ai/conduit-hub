# Okuma ilerlemesi yazısı ve profil sekmeleri düzelsin

## Neden

Okuma listesindeki `Okundu` / `%40 okundu` yazısı gövde metni gibi büyük ve koyu duruyor; yardımcı bilgi olduğu anlaşılmıyor. Telefonda kendi profilindeki üç sekme tek satıra sığmıyor.

## Ne değişiyor

- Okuma listesindeki ilerleme yazısı tarih gibi küçük ve soluk görünür, yazar satırıyla arasında boşluk kalır.
- 360 px genişlikte kendi profilindeki üç sekme tek satırda durur.

## Kullanıcı

Okuma listesini kullanan oturumlu kullanıcı ve kendi profiline telefondan bakan kullanıcı.

## Kapsam dışı

- İlerleme yazısının metni, ne zaman göründüğü ve ilerlemenin nasıl kaydedildiği.
- Okuma listesine ilerleme çubuğu eklemek.
- 360 px'ten dar ekranlar.
- Favori butonunun biçimi ve profil bandının yerleşimi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- `.reading-progress` öğesi kartta yazar satırından hemen sonra bir `span` olarak basılıyor: `conduit-web:src/HomePage.tsx:121`
- `conduit-web:public/styles.css` içinde `.reading-progress` için kural aramada bulunamadı; yazı sayfanın gövde stilini alıyor. Tarih ise `0.8rem` ve soluk renkte: `conduit-web:public/styles.css:1250`
- Okuma listesi ve profil satırlarında yazar satırının alt boşluğu sıfır: `conduit-web:public/styles.css:1809`
- Profil sekmeleri satır kırabilen bir listede duruyor: `conduit-web:public/styles.css:797`
- Her profil sekmesinin yatay dolgusu `0.875rem`: `conduit-web:public/styles.css:1728`
- `Taslaklar` sekmesi yalnızca kendi profilinde görünüyor: `conduit-web:src/ProfilePage.tsx:144`
- Mevcut telefon senaryosu sekmelerin tek satırda olmasını istemiyor, yalnızca yana kaymayı ölçüyor: AC-member-pages-011

### Değişecekler ve eklenecekler

- `.reading-progress` için stil eklenecek; bugünkü büyük ve koyu görünüm değişecek.
- Profil sekmelerinin dar ekrandaki dolgusu, aralığı ya da yazı boyutu küçültülecek; bugün alt satıra düşen `Taslaklar` ilk satıra çıkacak.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
