# Makale kapakları ve dergi gibi ana sayfa

## Neden

Makaleler listede birbirine benziyor ve ana sayfa düz bir liste olarak açılıyor. İstek, her makalenin kendine ait renkli bir kapağı olması ve ana sayfanın docs/design'daki gibi dergi düzeninde açılması.

## Ne değişiyor

- Her makalenin başlığından desen, ilk etiketinden renk alan bir kapağı olur. Kapak bütün makale kartlarında ve makale sayfasında görünür.
- Ana sayfa sekmelerinin ilk sayfası bir manşet, üç kart ve ardından liste olarak açılır.
- Manşet, o sayfadaki en çok beğenilen makaledir; beğeni eşitse yenisi seçilir. Öteki makaleler sekmenin sırasını korur.
- Ana sayfadaki `conduit` banner'ı kalkar.

## Kullanıcı

Makaleleri okuyan ziyaretçiler ve oturumlu kullanıcılar.

## Kapsam dışı

- Makale sayfasının yeni yerleşimi (başlık bandı, içindekiler, işlemler menüsü)
- Editörde kapak önizlemesi
- Yeni menü, telefon alt çubuğu, yazı tipleri ve site renkleri
- Kullanıcının kapak yüklemesi ya da seçmesi
- Profil başlığındaki yazar deseni ve makale sonundaki "sıradaki yazı" manşeti

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. Gereken `title` ve `tagList` alanları API cevabında zaten var.

### Mevcut durum

- Makale kartında avatar, yazar, tarih, başlık, açıklama ve etiketler var; kapak yok: `conduit-web:src/HomePage.tsx:44`
- Ana sayfa yeşil `.banner` ile açılıyor: `conduit-web:src/HomePage.tsx:258`
- Bütün kartlar aynı biçimde alt alta listeleniyor: `conduit-web:src/HomePage.tsx:190`
- Ana sayfa sayfa başına 50 makale gösteriyor: `conduit-web:src/HomePage.tsx:20`
- Kartlar API sırasıyla gösteriliyor; `Genel Akış` ve `Akışım` en yeniden eskiyedir, beğeni sırayı etkilemiyor: `conduit-api:src/conduit/repositories/articles.py:128`
- `En Beğenilenler` favori sayısına, eşitlikte yeniliğe göre sıralanıyor: `conduit-api:src/conduit/repositories/articles.py:135`
- Favorilemek karttaki sayıyı günceller, listeyi yeniden sıralamaz: `conduit-web:src/HomePage.tsx:149`
- Makale sayfasının `.banner` alanında başlık ve yazar bilgisi var, kapak yok: `conduit-web:src/ArticlePage.tsx:143`
- API `tagList` alanını döndürüyor: `conduit-api:src/conduit/api/articles.py:29`
- Etiketler gönderilen sırayla, tekrarsız saklanıyor: `conduit-api:src/conduit/services/validation.py:185`
- Ana sayfa banner metnini isteyen senaryo: AC-localization-002
- Koyu temada ana sayfa banner'ını ölçen senaryo: AC-theme-008

### Değişecekler ve eklenecekler

- Yeni kapak bileşeni; bütün listelerde ve makale sayfasında kullanılır.
- Ana sayfaya manşet ve üç kart yerleşimi eklenir.
- `Genel Akış` ve `Akışım` ilk sayfasında en çok beğenilen makale sırasından çıkıp en üste alınır; ilk kart artık en yeni makale olmayabilir.
- Ana sayfa banner'ı ve sloganı kaldırılır.

### Etkilenen mevcut acceptance example'ler

- AC-localization-002
- AC-theme-008

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-localization-002`: bugün ana sayfada `.banner` içinde `Bilginizi paylaşabileceğiniz bir yer.` görünür → bu işten sonra banner ve bu metin yoktur; öteki metinler aynı kalır
- `Ana sayfada Global Feed`: bugün `/` kartları en yeniden eskiye sıralar → bu işten sonra ilk sayfada en çok beğenilen makale en üste alınır, kalanlar en yeniden eskiye durur
- `Kişisel akış sayfası`: bugün `Akışım` kartları en yeniden eskiye sıralar → bu işten sonra ilk sayfada en çok beğenilen makale en üste alınır, kalanlar en yeniden eskiye durur
- `AC-theme-008`: bugün koyu temada `.banner` zemini ve metni de ölçülür → bu işten sonra ana sayfada banner olmadığı için ölçülmez
