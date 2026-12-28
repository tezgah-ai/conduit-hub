# Yazıyı sade yazdırma

## Neden

Bir yazı kâğıda basılınca menü, yorum kutusu ve butonlar da çıkıyor. İstek, kâğıtta yalnızca başlığın, yazarın ve yazının olması, koyu temada kâğıdın siyah basılmaması ve sayfanın altında yazının adresinin bulunması.

## Ne değişiyor

- Makale sayfası tarayıcıdan yazdırılınca yalnızca başlık, yazarın adı, yazının gövdesi ve yazının adresi çıkar.
- Adres, gövdenin bittiği yerin altında bir kez yazılır ve ekranda görünmez.
- Koyu temada ve kâğıt zeminde de çıktı beyaz zemine koyu yazıdır.
- Uzun kod satırları kesilmez, alt satıra sarılır.

## Kullanıcı

Bir yazıyı kâğıda ya da PDF'e basan ziyaretçiler ve oturumlu kullanıcılar.

## Kapsam dışı

- Sayfaya `Yazdır` butonu eklemek; yazdırma tarayıcının kendi komutuyla yapılır
- Makale sayfası dışındaki sayfaların çıktısı
- Adresin her kâğıdın altında tekrarlanması ve sayfa numarası
- Tarayıcının kendi eklediği üst ve alt bilgileri değiştirmek
- Yazdırmaya özel yazı boyutu ya da yazı tipi
- Gövdedeki bağlantıların adreslerini kâğıda açık yazmak

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. Gereken başlık, yazar, gövde ve `slug` sayfada zaten var.

### Mevcut durum

- Yazdırmaya özel stil yoktur; dosyadaki `@media` kuralları yalnızca genişliğe bakar: `conduit-web:public/styles.css:299`
- Menü ve footer her sayfada çizilir, bu yüzden makaleyle birlikte basılır: `conduit-web:src/App.tsx:103`, `conduit-web:src/App.tsx:198`
- Makale sayfasında işlem butonları, içindekiler, etiketler, sıradaki yazı ve yorumlar gövdeyle aynı sayfadadır: `conduit-web:src/ArticlePage.tsx:255`, `conduit-web:src/ArticlePage.tsx:315`, `conduit-web:src/ArticlePage.tsx:343`
- Oturumlu okuyucuya yarıda kalan yazıda başlığın üstünde `Kaldığın yerden devam et` butonu gösterilir: `conduit-web:src/ArticlePage.tsx:211`, `AC-reading-progress-016`
- Başlığın altında açıklama, avatar, tarih ve okuma süresi de gösterilir: `conduit-web:src/ArticlePage.tsx:206`
- Koyu temada sayfa zemini koyudur; yazdırma için ayrı bir kural yoktur: `conduit-web:public/styles.css:2023`
- Kâğıt zemin seçiliyken sayfa zemini renklidir: `conduit-web:public/styles.css:2494`
- Uzun kod satırı kendi kutusunda yatay kaydırılır; kâğıtta kaydırma olmadığı için taşan kısım çıkmaz [tahmin]
- Gövdedeki resimler sayfa genişliğine sığdırılır: `conduit-web:public/styles.css:2147`
- Yazının paylaşılan adresi sitenin kökü ve `/article/<slug>` ile kurulur: `conduit-web:src/CopyLinkButton.tsx:20`

### Değişecekler ve eklenecekler

- Makale sayfasının yazdırma görünümü eklenir: başlık, yazar, gövde ve adres dışındaki her şey gizlenir. Bugün basılan menü, butonlar (`Kaldığın yerden devam et` dahil), yorumlar ve öteki bölümler artık basılmaz.
- Yazdırma görünümünde zemin beyaz, yazılar koyu olur.
- Ekrandaki görünüm değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
