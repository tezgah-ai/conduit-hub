# Tek satırlık alt çubukta düğmeler yayılır, sayfa sonunda fazla boşluk kalmaz

## Neden

Tablette yazı okurken alttaki `İşlemler` çubuğunun düğmeleri sola yığılıyor ve sağda büyük bir boşluk kalıyor. Çubuk tek satır olduğu hâlde sayfa sonunda iki satırlık yer ayrılıyor.

## Ne değişiyor

1100 px altında çubuk tek satıra sığdığında düğmeler eskisi gibi eşit aralıklarla yayılır; `Başa dön` en sağdaki düğme olarak kalır. Bu durumda sayfa sonundaki boşluk çubuğun yüksekliği kadar olur; bildirim ve `Bölüm linki` alanı da çubuğun hemen üstünde durur. Çubuk iki satır olduğunda bugünkü yerleşim korunur.

## Kullanıcı

Makaleyi 1100 px'ten dar ekranda, özellikle tablette okuyan herkes: ziyaretçi, oturumlu okuyucu ve yazar.

## Kapsam dışı

- `Başa dön` gizliyken çubukta ona ayrılan yeri kaldırmak; düğme çıkınca öteki düğmeler yine yerinden oynamaz.
- İki satırlık çubuğun düğme dizilişi ve ölçüleri.
- 1100 px ve üstündeki yerleşim.
- Çubuktan açılan panellerin ve yazar menüsünün yüksekliği.
- Editör önizlemesindeki ve paylaşılan taslak sayfasındaki sayfa sonu boşluğu.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- 1100 px altında çubuk satır kırabilen, `space-around` ile dağıtılan sabit bir flex kutusudur: `conduit-web:public/styles.css:3348`
- Aynı genişliklerde `Başa dön` `margin-left: auto` alır; tek satırda boş alanın tamamı düğmenin soluna gider ve öteki düğmeler sola yığılır: `conduit-web:public/styles.css:3361`
- `Başa dön` gizliyken de çubukta yer kaplar (`visibility: hidden`): `conduit-web:public/styles.css:2966`
- Sayfa sonunda çubuk kaç satır olursa olsun 109 px boşluk bırakılır: `conduit-web:public/styles.css:3403`
- Bildirim ve `Bölüm linki` alanı her durumda alttan 117 px yukarıdadır: `conduit-web:public/styles.css:3366`
- `Başa dön` çubuğun son öğesidir: `conduit-web:src/ArticlePage.tsx:402`
- Çubuktaki düğme sayısı oturuma ve yazarlığa göre değişir: `conduit-web:src/ArticlePage.tsx:344`
- Tek satırlık çubuk yaklaşık 57 px yüksekliğindedir [tahmin]

### Değişecekler ve eklenecekler

- Tek satırlık çubukta düğmelerin dağılımı değişir: bugün sola yığılırken eşit aralıklarla yayılır.
- Tek satırlık çubukta sayfa sonu boşluğu, bildirimin ve `Bölüm linki` alanının yeri değişir: bugün iki satıra göre ayarlıyken çubuğun gerçek yüksekliğine uyar.
- `back-to-top` capability'sinde bir gereksinim güncellenir, bir gereksinim eklenir.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Telefonda Başa dön alt çubuktadır: bugün tek satırlık çubukta `Başa dön` sağ kenara yapışır ve öteki düğmeler sola yığılır → bu işten sonra bütün düğmeler eşit aralıklarla yayılır ve `Başa dön` en sağdaki düğme olur.
