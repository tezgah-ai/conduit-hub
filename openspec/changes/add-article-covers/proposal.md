# Makale kapakları ve dergi gibi ana sayfa

## Neden

Makaleler listede birbirine benziyor ve ana sayfa düz bir liste olarak açılıyor. İstek, her makalenin kendine ait renkli bir kapağı olması ve ana sayfanın docs/design'daki gibi dergi düzeninde açılması.

## Ne değişiyor

- Her makalenin başlığından desen, ilk etiketinden renk alan bir kapağı olur. Kapak bütün makale kartlarında ve makale sayfasında görünür.
- Makale sayfasında başlığın durduğu üst bant, açık, kâğıt ve koyu görünümde kapağın rengindedir; üstündeki yazılar ve butonlar o rengin yazı rengiyle okunur. Yazının gövdesi sade zeminde kalır.
- Profil ve okuma listesi satırlarında kapak küçük karedir: geniş ekranda solda, telefonda sağda.
- `Kaldığın yerden devam et` butonu kapak renkli bantta okunur renklerle durur; yazdırmada kapak ve kapak rengi basılmaz.
- Ana sayfa sekmelerinin ilk sayfası bir manşet, üç kart ve ardından liste olarak açılır.
- Manşet, o sayfadaki en çok beğenilen makaledir; beğeni eşitse yenisi seçilir. Öteki makaleler sekmenin sırasını korur.
- Ana sayfadaki `conduit` banner'ı kalkar.

## Kullanıcı

Makaleleri okuyan ziyaretçiler ve oturumlu kullanıcılar.

## Kapsam dışı

- Makale sayfasının bugünkü yerleşimini kapak eklemek ve üst bandı boyamak dışında değiştirmek
- Makale gövdesini, yorumları, `İşlemler` çubuğunu, menüyü ve footer'ı kapak rengine boyamak
- Editördeki mevcut kapak önizlemesinin görünümünü değiştirmek
- Profil başlığındaki yazar desenini değiştirmek
- Yeni menü, telefon alt çubuğu, yazı tipleri ve site renkleri
- Kullanıcının kapak yüklemesi ya da seçmesi
- Makale sonundaki "sıradaki yazı" bölümüne kapak ya da manşet

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. Gereken `title` ve `tagList` alanları API cevabında zaten var.

### Mevcut durum

- Makale kartında avatar, yazar, tarih, başlık, açıklama ve etiketler var; kapak yok: `conduit-web:src/HomePage.tsx:70`
- Ana sayfa `.banner` ile açılıyor: `conduit-web:src/HomePage.tsx:280`
- Bütün kartlar aynı biçimde alt alta listeleniyor: `conduit-web:src/HomePage.tsx:210`
- Ana sayfa sayfa başına 50 makale gösteriyor: `conduit-web:src/HomePage.tsx:21`
- `Genel Akış` ve `Akışım` en yeniden eskiyedir, beğeni sırayı etkilemez: `conduit-api:src/conduit/repositories/articles.py:159`
- `En Beğenilenler` favori sayısına, eşitlikte yeniliğe göre sıralanıyor: `conduit-api:src/conduit/repositories/articles.py:162`
- Favorilemek karttaki sayıyı günceller, listeyi yeniden sıralamaz: `conduit-web:src/HomePage.tsx:163`
- Kapak bileşeni var ve yalnızca editörde kullanılıyor: `conduit-web:src/Cover.tsx:11`, `conduit-web:src/EditorPage.tsx:152`
- Editör kapağı etiketsizken `#0d5c3a` zeminlidir: AC-editor-001
- Makale sayfasının `.banner` alanında başlık, açıklama ve yazar bilgisi var, kapak yok: `conduit-web:src/ArticlePage.tsx:203`
- Makale sayfasının bandı bugün beyaz zeminlidir: `conduit-web:public/styles.css:1180`
- Koyu temada bant sayfanın koyu zeminini alır: `conduit-web:public/styles.css:2024`, AC-theme-009
- Kâğıt zeminde bant `#f6efdf` olur: `conduit-web:public/styles.css:2496`, AC-reading-preferences-006
- Banddaki butonlar soluk gösterilir: `conduit-web:public/styles.css:1355`
- Profil ve okuma listesi satırlarında yazar satırı başlığın altındadır: `conduit-web:src/ReadingListPage.tsx:21`, AC-member-pages-012
- Profil sayfasındaki `.cover` stilleri sayfanın tamamına uygulanıyor: `conduit-web:public/styles.css:1626`
- API `tagList` alanını döndürüyor: `conduit-api:src/conduit/api/articles.py:29`
- Etiketler gönderilen sırayla, tekrarsız saklanıyor: `conduit-api:src/conduit/services/validation.py:185`
- Ana sayfa banner metnini isteyen senaryo: AC-localization-002
- Koyu temada ana sayfa banner'ını ölçen senaryo: AC-theme-008
- Ana sayfada `.banner` zeminini ölçen okuma ayarı senaryosu: AC-reading-preferences-012
- `Kaldığın yerden devam et` butonu bandın içinde, başlığın üstünde, `btn-primary` olarak duruyor: `conduit-web:src/ArticlePage.tsx:212`, AC-reading-progress-016
- Okuma listesi kartında yazar satırından sonra `.reading-progress` yazısı var: `conduit-web:src/HomePage.tsx:96`, AC-reading-progress-018
- Yazdırmada bant beyaz zemine basılıyor, `h1` ve yazar satırı dışındaki doğrudan çocukları gizleniyor: `conduit-web:public/styles.css:2752`, `conduit-web:public/styles.css:2775`, AC-article-print-005
- Hiçbir sayfa 360 px'te yana kaymamalıdır: `openspec/specs/responsive-layout/spec.md`

### Değişecekler ve eklenecekler

- Var olan kapak bileşeni bütün listelerde ve makale sayfasında da kullanılır.
- Profil ve okuma listesi satırlarına küçük kare kapak eklenir.
- Ana sayfaya manşet ve üç kart yerleşimi eklenir.
- `Genel Akış` ve `Akışım` ilk sayfasında en çok beğenilen makale sırasından çıkıp en üste alınır; ilk kart artık en yeni makale olmayabilir.
- Ana sayfa banner'ı ve sloganı kaldırılır.
- Koyu temada manşet, koyu zemin yerine kendi kapak rengini gösterir.
- Makale sayfasının bandı beyaz, kâğıt ya da koyu zemin yerine kapak rengini gösterir; gövdenin zemini bugünkü gibi kalır.
- Banttaki devam butonu marka rengi yerine bandın yazı rengini zemin alır.
- Yazdırma görünümünde kapak gizlenir, bant bugünkü gibi beyaz basılır.

### Etkilenen mevcut acceptance example'ler

- AC-localization-002
- AC-theme-008
- AC-reading-preferences-012
- AC-theme-009
- AC-reading-preferences-006

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-localization-002`: bugün ana sayfada `.banner` içinde `Bilginizi paylaşabileceğiniz bir yer.` görünür → bu işten sonra banner ve bu metin yoktur; öteki metinler aynı kalır
- `Ana sayfada Global Feed`: bugün `/` kartları en yeniden eskiye sıralar → bu işten sonra ilk sayfada en çok beğenilen makale en üste alınır, kalanlar en yeniden eskiye durur
- `Kişisel akış sayfası`: bugün `Akışım` kartları en yeniden eskiye sıralar → bu işten sonra ilk sayfada en çok beğenilen makale en üste alınır, kalanlar en yeniden eskiye durur
- `AC-theme-008`: bugün koyu temada `.banner` zemini ve metni de ölçülür → bu işten sonra ana sayfada banner olmadığı için ölçülmez
- `AC-reading-preferences-012`: bugün ana sayfada `.banner` zemininin de kâğıt renginde olmadığı ölçülür → bu işten sonra ana sayfada banner olmadığı için ölçülmez
- `AC-theme-009`: bugün koyu temada makale sayfasının `.banner` zemini koyudur → bu işten sonra kapak rengindedir
- `AC-reading-preferences-006`: bugün kâğıt zeminde `.banner` `#f6efdf` olur → bu işten sonra kapak renginde kalır
- `Kaldığı yerden devam butonu`: bugün buton marka renginde görünür → bu işten sonra zemini kapağın yazı rengi, yazısı kapak rengidir; ne zaman çıktığı ve ne yaptığı aynı kalır
