# Yayımlanınca saklanan yazı kaybolmasın

## Neden

Yazar taslağını düzenleyip kaydetmeden çıkarsa ve yazı bu arada yayımlanırsa, editör yeniden açıldığında yazdıkları gelmiyor. Metin tarayıcıda duruyor ama editör onu artık bulamıyor (bulgu `#518/1`).

## Ne değişiyor

Saklanan kopya, yayımlanınca değişen oluşturulma tarihine değil makalenin değişmeyen kimliğine bağlanır. Bunun için tek makale cevabı `article.id` alanını da verir. Yazı yayımlansa da editör `Kaydedilmemiş yazın var` uyarısını gösterir ve `Geri getir` yazılan metni doldurur.

## Kullanıcı

Taslak ya da zamanlanmış yazısını düzenleyen yazar.

## Kapsam dışı

- Bu işten önce yayımlanma yüzünden sahipsiz kalmış kopyaları bulup geri getirmek.
- Kopyayı sunucuda saklamak ya da cihazlar arasında taşımak.
- Saklanan metin ile yayımlanan metin arasındaki farkı göstermek ya da birleştirmek.
- Liste cevaplarına, paylaşılan taslak sayfasına ve veri dışa aktarmaya `id` eklemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: tek makale cevabına `id` eklenir.
2. `conduit-web`: editör kopyayı bu `id` ile saklar.

### Mevcut durum

- Editör kopyayı makalenin `createdAt` değeriyle okur ve yazar: `conduit-web:src/EditorPage.tsx:171`, `conduit-web:src/editorDrafts.ts:32`
- Taslak elle yayımlanınca `createdAt` yayım anı olur: `conduit-api:src/conduit/services/articles.py:343`
- Zamanlanmış yazı yayımlanınca `createdAt` yayın zamanı olur: `conduit-api:src/conduit/repositories/articles.py:47`
- Bu yüzden yayımlanan yazının `/editor/<slug>` adresi bugün uyarı göstermeden açılır ve kopya tarayıcıda sahipsiz kalır: `conduit-web:src/EditorPage.tsx:170`
- Makale cevabında bugün `id` alanı yoktur, veritabanında değişmeyen bir `id` vardır: `conduit-api:src/conduit/api/articles.py:42`, `conduit-api:src/conduit/models/article.py:38`
- Yayımlanmış yazıda yayın zamanı alanı gösterilmez, ama kopya bu değeri taşır ve karşılaştırmaya katar: `conduit-web:src/EditorPage.tsx:422`, `conduit-web:src/EditorPage.tsx:98`

### Değişecekler ve eklenecekler

- Tek makale cevabına değişmeyen, tam sayı `article.id` alanı eklenir. Öteki alanlar aynı kalır.
- Editör düzenlenen makalenin kopyasını `id` ile saklar. Eski biçimde (`createdAt` ile) saklanmış kopya, yazı editörde açılınca yeni anahtara taşınır.
- Yayımlanmış yazıda kopyanın yayın zamanı yok sayılır.
- Değişir: yayımlanma sonrası açılan editör, bugün kayıtlı metni uyarısız gösterirken artık uyarıyı gösterir ve seçim yapılana kadar formu kilitler.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Yazılanın tarayıcıda saklanması`: bugün kaydedilmemiş değişikliği olan yazı yayımlanınca `/editor/<slug>` uyarı göstermiyor → bu işten sonra uyarı `Geri getir` ve `At` butonlarıyla görünüyor.
