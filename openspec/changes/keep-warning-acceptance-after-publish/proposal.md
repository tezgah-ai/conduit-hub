# Taslakta geçilen içerik uyarısı yayımdan sonra yeniden sorulmasın

## Neden

Okuyucu paylaşım linkiyle açtığı taslakta `Yine de oku` diyor, yazı yayımlanınca aynı uyarı yeniden soruluyor. Onay, yayımlanınca yenilenen `createdAt` değerine bağlı (`#638/1`).

## Ne değişiyor

Paylaşılan taslakta verilen onay, uyarı metni değişmediyse yayımlanan yazıda da geçerli olur. Bunun için paylaşılan taslak cevabı yazının değişmeyen `id` değerini verir ve web uygulaması onayı bu değere bağlar.

## Kullanıcı

Uyarılı bir taslağı paylaşım linkiyle okuyup sonra yayımlanmış hâlini açan okuyucu.

## Kapsam dışı

- Onayın hesaba kaydedilmesi ya da cihazlar arasında taşınması; onay tarayıcıda kalır.
- Uyarı metni değiştiğinde yeniden sorma kuralının değiştirilmesi.
- Bu işten önce taslakta onay verip taslağı bir daha açmadan yayımlanmış yazıya gelen okuyucu; uyarı ona bir kez daha sorulur.
- `createdAt` değerinin yayımlanınca yenilenmesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Önce `conduit-api` (cevaba `id` eklenir), sonra `conduit-web` (onay `id`'ye bağlanır).

### Mevcut durum

- Onay `contentWarningAccepted:<createdAt>` anahtarında uyarı metni olarak saklanıyor: `conduit-web:src/ContentWarning.tsx:25`
- Taslakta onay verip yayımlanmış yazıyı açan okuyucuya uyarı ekranı bugün yeniden gösteriliyor, çünkü yayım `created_at` değerini yeniliyor: `conduit-api:src/conduit/services/articles.py:358`
- Zamanlanmış yayım da `created_at` değerini yayın zamanı yapıyor: `conduit-api:src/conduit/repositories/articles.py:47`
- `GET /api/draft-links/:token` cevabında `id` yok: `conduit-api:src/conduit/api/share_links.py:67`
- Tek makale cevapları yayımda değişmeyen `id` veriyor: `conduit-api:src/conduit/api/articles.py:77`
- Taslak sayfası ve makale sayfası aynı onay mantığını kullanıyor: `conduit-web:src/DraftPage.tsx:20`, `conduit-web:src/ArticlePage.tsx:111`

### Değişecekler ve eklenecekler

- `GET /api/draft-links/:token` cevabına `article.id` eklenir.
- Web uygulaması onayı `createdAt` yerine `id` ile saklar. Bu, taslakta onay verilen yayımlanmış yazının bugünkü cevabını (uyarı ekranı) değiştirir: yazı doğrudan açılır.
- Eski anahtarla saklanmış onaylar geçerli kalır.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Aynı yazıda bir daha sorulmaz`: bugün paylaşılan taslakta verilen onay yayımlanan yazıda geçmiyor ve uyarı yeniden soruluyor → bu işten sonra uyarı metni aynıysa sorulmuyor.
