# Yazıyı sesli dinleme

## Neden

Kullanıcı yoldayken yazıyı okuyamıyor; yazıyı dinleyebilmek istiyor.

## Ne değişiyor

Makale sayfasında gövdenin üstüne `Dinle` düğmesi gelir. Tarayıcının kendi sesli okuma özelliği yazının başlığını ve gövdesini okur; kod kısımları atlanır. Okuma sırasında `Duraklat`, `Sürdür` ve `Durdur` kullanılır. Sayfadan çıkılınca okuma susar. Tarayıcıda sesli okuma özelliği yoksa düğme görünmez.

## Kullanıcı

Makale okuyan herkes (oturumlu ya da oturumsuz); yazar kendi taslağında da kullanabilir.

## Kapsam dışı

- Ses, hız, perde ya da dil seçimi.
- Okunan cümlenin ekranda vurgulanması, ilerleme çubuğu, cümle ileri/geri alma.
- Kaldığı yeri saklama; başka sayfaya gidince ya da yenileyince okuma baştan başlar.
- Açıklama, etiketler, kaynaklar, anket, yorumlar ve notların okunması.
- Paylaşılan taslak linki sayfasında ve editör önizlemesinde `Dinle` düğmesi.
- Sunucuda ses dosyası üretme.
- Ekran kilitliyken ya da uygulama arka plandayken okumanın sürmesini sağlama; bu tarayıcıya bağlıdır.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`.

### Mevcut durum

- Makale sayfasında sesli okuma yoktur; gövde `.article-content` içinde çizilir: `conduit-web:src/ArticlePage.tsx:437`
- Gövde Markdown'dan HTML'e çevrilir; boş olmayan kod bloklarına gövdenin içine `Kopyala` düğmesi eklenir: `conduit-web:src/Markdown.tsx:193`
- Her slug için makale sayfası baştan kurulur: `conduit-web:src/App.tsx:88`
- İçerik uyarılı yazı, yazarı olmayana önce uyarı ekranıyla açılır ve gövde çizilmez: `conduit-web:src/ArticlePage.tsx:197`
- Sayfanın dili `tr`'dir: `conduit-web:index.html:2`

### Değişecekler ve eklenecekler

- Makale sayfasına gövdenin üstünde, gövde metninin dışında sesli okuma düğmeleri eklenir.
- Okunacak metni gövdeden çıkaran ve cümlelere bölen kod ile bunun unit test'leri eklenir.
- API ve veritabanı değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
