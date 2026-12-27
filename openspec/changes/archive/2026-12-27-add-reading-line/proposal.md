# Makale okurken ilerleme çizgisi

## Neden

Okuyucu uzun bir yazıda ne kadarının kaldığını göremiyor. Yorumlar ve etiketler de sayfaya dahil olduğu için tarayıcının kaydırma çubuğu yazının nerede bittiğini söylemiyor.

## Ne değişiyor

- Makale sayfasında ekranın en üstüne ince bir çizgi gelir ve sayfa kaydırıldıkça soldan sağa dolar.
- Çizgi açılışta boştur, makale gövdesinin sonu ekrana geldiğinde doludur. Etiketler ve yorumlar hesaba katılmaz.
- Gövdesi açılışta ekrana tamamen sığan yazıda çizgi çıkmaz.
- Yazının kaç dakika sürdüğü makalenin başında bugün de yazıyor (`<N> dk okuma`); bu kısım değişmez.

## Kullanıcı

Makale okuyan herkes: oturumsuz ziyaretçi ve giriş yapmış kullanıcı.

## Kapsam dışı

- Okuma süresinin hesabı, metni ve yeri.
- Kalan süreyi dakika ya da ilerlemeyi yüzde olarak yazıyla göstermek.
- Kalınan yeri saklamak ve oradan devam etmek (#248).
- Ana sayfa, profil ve okuma listesi kartlarında çizgi.
- Menünün yukarıda sabit kalması (#280).

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek etkilenen repo. API değişmez.

### Mevcut durum

- Makale sayfasının başında yazar ve tarihin yanında `<N> dk okuma` yazar: `conduit-web:src/ArticlePage.tsx:162`, AC-articles-053
- Makale gövdesi `.article-content` içindedir: `conduit-web:src/ArticlePage.tsx:263`
- Etiketler ve yorumlar gövdeden sonra gelir: `conduit-web:src/ArticlePage.tsx:268`, `conduit-web:src/ArticlePage.tsx:278`
- Makale sayfasında kaydırmayı izleyen bir gösterge yoktur: `conduit-web:src/ArticlePage.tsx:142`
- Tasarım prototipinde gövdeye göre dolan 3 px'lik bir çizgi vardır: `conduit-hub:docs/design/kanal.html:55`, `conduit-hub:docs/design/kanal.html:298`

### Değişecekler ve eklenecekler

- Makale sayfasına ilerleme çizgisi eklenir (`reading-line`). Mevcut öğeler aynı kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
