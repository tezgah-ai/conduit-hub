# Düzeltme: add-popular-feed (2 bulgu)

## Neden

#118 işinden iki reviewer bulgusu açık kaldı. İkinci sayfa testi kendi verisiyle beğeni sırasını en yeniden eskiye sıradan ayıramıyor. Sayfalama düğmelerinin layout düzeltmesi de stylesheet yerine inline style olarak duruyor.

## Ne değişiyor

- `AC-article-list-034` senaryosunun ön koşulu, iki sıranın ikinci sayfasının farklı olmasını garanti edecek biçimde sıkılaştırılır.
- `.page-item` öğesinin `display: inline-block` kuralı inline style'dan `public/styles.css` dosyasına taşınır.

## Kullanıcı

Kullanıcı bir fark görmez: sayfalama bugünkü gibi görünür ve çalışır. Düzeltme, testin hatalı sıralamayı yakalaması ve kodun bakımı içindir.

## Kapsam dışı

- Sıralama, sayfa boyu, sekmeler ve `GET /api/articles` davranışı.
- Sayfalamanın görünümünü değiştirmek.
- Listedeki iki bulgu dışındaki reviewer bulguları.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

- `conduit-web`: tek service repo. `AC-article-list-034` testinin güncellenmesi hub'daki acceptance test'lerdedir.

### Mevcut durum

- `.page-item` öğesine `display: inline-block` inline style olarak veriliyor: `conduit-web:src/HomePage.tsx:102`
- Stylesheet'teki `.page-item` kuralı `display: inline` diyor: `conduit-web:public/styles.css:963`
- Ortak `Pagination` bileşenini makale listeleri ve bildirim sayfası kullanıyor: `conduit-web:src/HomePage.tsx:195`, `conduit-web:src/NotificationsPage.tsx:54`
- Profil sayfası da aynı listeyi kullanıyor: `conduit-web:src/ProfilePage.tsx:128`
- İkinci sayfa testi 51 makale oluşturuyor ve hiçbirini favorilemiyor: `conduit-hub:acceptance/article-list/test_article_list.py:514`

### Değişecekler ve eklenecekler

- `AC-article-list-034` ön koşulu: testin kendi en eski makalesi bir kez favorilenir ve iki sıranın ikinci sayfası farklı olur. Beklenen sonuçlar aynı kalır.
- `public/styles.css` içindeki `.page-item` kuralı `display: inline-block` olur; bileşendeki inline style kalkar.

### Etkilenen mevcut acceptance example'ler

- AC-article-list-034

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-article-list-034`: bugün ön koşul yalnızca en az 51 makale istiyor → bu işten sonra en eskisi favorilenmiş 51 makale ve ikinci sayfaları farklı iki sıra istiyor. Ürünün davranışı değişmez.
