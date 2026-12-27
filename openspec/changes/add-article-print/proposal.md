# Yazdırınca yalnızca başlık, yazar ve yazı çıksın

## Neden

Bir yazı kâğıda basıldığında menü, yorum kutusu ve butonlar da çıkıyor. İstek, kâğıtta yalnızca başlığın, yazarın ve yazının olması ve koyu temadayken kâğıdın siyah basılmaması.

## Ne değişiyor

- Makale sayfası yazdırıldığında yalnızca başlık, yazar adı ve makale gövdesi çıkar.
- Koyu temada ve `Kâğıt` zemin seçiliyken de baskı beyaz zemine koyu yazıyla yapılır.
- Uzun kod satırları kâğıtta kesilmez, alt satıra geçer.
- Ekrandaki görünüm değişmez.

## Kullanıcı

Bir makaleyi kâğıda ya da PDF'e basan ziyaretçi ve oturumlu kullanıcı.

## Kapsam dışı

- Ana sayfa, profil, okuma listesi ve öteki sayfaların baskı görünümü
- Siteye `Yazdır` butonu eklemek; yazdırma tarayıcının kendi komutuyla yapılır
- Tarayıcının kâğıda kendi eklediği tarih, adres ve sayfa numarası
- Kenar boşluğu, sayfa boyutu ve sayfa sonlarının yeri için özel ayar

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek etkilenen repo. API değişmez.

### Mevcut durum

- Stil dosyasında baskıya özel kural (`@media print`) yoktur; yazdırınca ekrandaki her şey basılır: `conduit-web:public/styles.css:1`
- Üst menü ve footer makale sayfasında da çizilir: `conduit-web:src/App.tsx:103`, `conduit-web:src/App.tsx:198`
- Üst bantta başlıkla birlikte açıklama, avatar, tarih, okuma süresi ve takip ya da düzenleme butonu vardır: `conduit-web:src/ArticlePage.tsx:203`
- Sayfada İçindekiler ve `İşlemler` çubuğu vardır: `conduit-web:src/ArticlePage.tsx:255`, `conduit-web:src/ArticlePage.tsx:257`
- Gövdenin altında etiketler, sıradaki yazı ve yorumlar vardır: `conduit-web:src/ArticlePage.tsx:315`
- Koyu temada sayfa zemini koyu, yazı açık renklidir ve baskıda da aynı renkler geçerlidir: `conduit-web:public/styles.css:2023`
- `Kâğıt` zeminde sayfa `#f6efdf` rengindedir: `conduit-web:public/styles.css:2494`
- Kod bloğu uzun satırı yatay kaydırmayla gösterir: `conduit-web:public/styles.css:2141`

### Değişecekler ve eklenecekler

- Makale sayfasının baskı görünümü değişir: bugün ekrandaki her şey basılırken bu işten sonra yalnızca başlık, yazar adı ve gövde basılır.
- Makale sayfası baskıda her temada ve zeminde beyaz zemin ve koyu yazı kullanır.
- Baskıda kod bloklarının satırları sarılır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
