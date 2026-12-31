# Makale sayfasında Başa dön düğmesi

## Neden

Uzun bir yazıyı bitiren okuyucu başa dönmek için çok kaydırmak zorunda kalıyor.

## Ne değişiyor

Makale sayfasında bir görünüm yüksekliğinden fazla aşağı inilince `Başa dön` düğmesi çıkar ve basılınca sayfayı en başa götürür. Geniş ekranda sağ altta durur, 1100 px altında alttaki `İşlemler` çubuğunun sağ ucundadır. Klavyeyle de basılabilir.

## Kullanıcı

Makale okuyan herkes: ziyaretçi, oturumlu okuyucu ve yazar.

## Kapsam dışı

- Ana sayfa, profil, listeler, paylaşılan taslak linki ve makale dışındaki öteki sayfalar.
- Klavye kısayolu eklemek.
- Kaydırma animasyonu; dönüş anında olur.
- Başa döndükten sonra eski yere geri götüren bir düğme.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Makale sayfasında başa döndüren bir düğme yok; sayfanın işlemleri `İşlemler` araç çubuğunda: `conduit-web:src/ArticlePage.tsx:332`
- 1100 px altında `İşlemler` çubuğu ekranın altına sabit: `conduit-web:public/styles.css:3234`
- Çubuk tek satırlık bir flex kutusudur, satır kırmaz: `conduit-web:public/styles.css:2836`
- Çubuk düğmeleri en az 44 px, araları en az 8 px: `AC-article-layout-018`
- Sayfa sonunda alt çubuk için sabit 57 px boşluk bırakılıyor: `conduit-web:public/styles.css:3275`
- Oturumlu ve yazar olmayan okuyucunun çubuğunda altı düğme var: `conduit-web:src/ArticlePage.tsx:333`
- 360 px genişlikte bu altı düğmenin yanına yedincisi aynı satıra sığmaz [tahmin]

### Değişecekler ve eklenecekler

- `back-to-top` capability'si: `Başa dön` düğmesi, klavye davranışı ve telefondaki yeri.
- 1100 px altında `İşlemler` çubuğunda düğme için yer her zaman ayrılır; düğme gizliyken yer boş durur.
- Dar telefonda (örnek: 360 px) oturumlu ve yazar olmayan okuyucunun alt çubuğu bugün tek satırken iki satır olur.
- Sayfa sonundaki boşluk ve çubuğun üstünde açılan paneller çubuğun yeni yüksekliğine uyar.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
