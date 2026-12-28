# Yeni tasarımda hiza ve küçük ekran düzeltmeleri

## Neden

Yeni tasarımda göze takılan küçük kusurlar var: bazı yazılar logoyla aynı hizada değil, telefonda sekmeler ve alt menü iki satıra düşüyor, birkaç öğe sıkışık ya da anlamsız görünüyor. Hepsi tek seferde toparlanacak.

## Ne değişiyor

- Telefonda logo, arama kutusu ve sayfa yazılarıyla aynı yerden başlar.
- Geniş ekranda makale ve profil sayfasının bandındaki yazılar logoyla aynı yerden başlar; kapaklar gizliyken makale bandı da.
- Footer'daki API sürüm yazısı logoyla aynı hizaya gelir.
- Ana sayfa sekmeleri telefonda tek satırda durur; sığmazsa yalnızca sekme satırı yana kayar.
- Telefonda alt menüde `Okuma Listesi` yerine `Listem` yazar.
- Bildirim sayısı varken `Bildirimler` yazısı diğer menü yazılarıyla aynı hizada kalır.
- `Kaldığın yerden devam et` butonunun üstünde ve altında boşluk olur; kapaklar gizliyken de.
- Geniş ekranda manşetin altındaki üç kartın üst çizgileri kalkar.
- Makale kartlarındaki favori sayısının yanında kalp görünür.

## Kullanıcı

Siteyi telefondan ya da bilgisayardan gezen ziyaretçi ve giriş yapmış kullanıcı.

## Kapsam dışı

- Renkler, yazı tipleri ve kapaklar.
- Geniş ekran menüsündeki `Okuma Listesi` adı ve okuma listesi sayfasının başlığı.
- Bandın altındaki sütunların (makale metni, profil listesi) yerini değiştirmek.
- 360 px'ten dar ekranlar.
- 544–899 px arasında logonun ve band yazılarının hizası.
- Üç kartın yerine yeni bir ayırıcı çizgi eklemek.
- `Geri al` hata mesajının hizası gibi listede olmayan diğer görsel bulgular.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-web`: stil dosyası, menü, favori butonu ve ana sayfa sekmeleri.

### Mevcut durum

- Menünün 16 px'lik kendi dolgusu vardır ve container'ın 15 px'ine eklenir; dar telefonda logo sayfa yazılarından içeridedir: `conduit-web:public/styles.css:821`
- Makale bandının yazıları sol kolonda ortalanmış dar bir container'dadır: `conduit-web:public/styles.css:2260`
- Profil bandının sol dolgusu 1140 px genişliğe göre hesaplanır: `conduit-web:public/styles.css:1577`
- Footer yazısı 720 px'lik ortalanmış bir kutudadır: `conduit-web:public/styles.css:1352`
- Sekme satırı alt satıra sarar: `conduit-web:public/styles.css:797`
- Alt menü linkinde her genişlikte `Okuma Listesi` yazar: `conduit-web:src/Navbar.tsx:84`, AC-responsive-layout-001
- Bildirim sayısı `Bildirimler` linkinin içinde ayrı bir öğedir: `conduit-web:src/Navbar.tsx:96`
- `Kaldığın yerden devam et` butonu, bandın `.container` öğesinin üst kenarına sabit konumla yerleşir: `conduit-web:src/ArticlePage.tsx:224`
- Kapaklar açıkken butona yer açan şey `.container` öğesinin 3rem'lik üst boşluğudur: `conduit-web:public/styles.css:2957`
- Kapaklar gizliyken bu boşluk `.container` dışındadır; koda göre buton başlığın üstüne biner (çalıştırılmadı): `conduit-web:public/styles.css:1311`, `conduit-web:src/ArticlePage.tsx:224`
- Kapaklar gizliyken makale bandı sade zemindedir ve `.container` yatayda ortalıdır: AC-cover-visibility-017
- Her `.article-preview` kartının üst çizgisi vardır; yan yana duran üç kartta bu üç kopuk çizgi olur: `conduit-web:public/styles.css:1251`
- Karttaki favori butonu yüklenmeyen bir simge fontuna (`ion-heart`) dayanır; yalnızca sayı görünür ve butonun adı bu sayıdır: `conduit-web:src/FavoriteButton.tsx:55`
- Makale sayfasında aynı buton kalp simgesi ve `Favorilere Ekle (N)` adını taşır: `conduit-web:src/FavoriteButton.tsx:46`

### Değişecekler ve eklenecekler

- Logo, band yazıları ve footer yazısı ortak bir sol hizaya gelir.
- Sekmeler tek satır olur; telefonda ilk sekmenin yazısı logoyla aynı yerden başlar.
- Telefonda `Okuma Listesi` linkinin görünen ve erişilebilir adı `Listem` olarak değişir.
- Karttaki favori butonunun erişilebilir adı bugünkü sayıdan (`1`) `Favorilere Ekle (1)` ya da `Favorilerden Çıkar (1)` olarak değişir; görünen yazı sayı olarak kalır, yanına kalp gelir.
- Bildirim yazısının hizası, devam butonunun boşluğu ve üç kartın çizgileri düzelir.

### Etkilenen mevcut acceptance example'ler

- AC-responsive-layout-001
- AC-responsive-layout-013
- AC-responsive-layout-014

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-responsive-layout-001`: bugün telefonda alt menüde `Okuma Listesi` yazar → bu işten sonra `Listem` yazar.
- `AC-responsive-layout-013`: bugün makale sayfasında gizli olan menü linkleri `Okuma Listesi` adıyla sayılır → bu işten sonra `Listem` adıyla sayılır.
- `AC-responsive-layout-014`: bugün editör sayfalarında gizli olan menü linkleri `Okuma Listesi` adıyla sayılır → bu işten sonra `Listem` adıyla sayılır.
