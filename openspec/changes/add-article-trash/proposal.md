# Silinen yazıyı geri alma ve kalıcı silme

## Neden

Yanlışlıkla silinen yazı, yorumlarıyla birlikte geri dönülmez biçimde kayboluyor. Yanlışlık çoğu zaman silindiği anda fark ediliyor; hassas bir yazıyı silen yazar ise 30 gün saklanmasını istemiyor.

## Ne değişiyor

- Silinen makale (taslaklar dahil) 30 gün saklanır, sonra kalıcı olarak silinir.
- Silme onay penceresi artık "kalıcı olarak silinir" demez; yazının 30 gün saklanacağını söyler.
- Okuyucuların okuma ilerlemesi silinen makaleyle 30 gün saklanır ve geri getirmede döner.
- Silmenin ardından açılan ana sayfada `Yazı silindi · Geri al` satırı 10 saniye durur.
- `Ayarlar` sayfasına `Silinen yazılar` bölümü gelir; yazar buradan `Geri Getir` ile makaleyi geri alır ya da onay vererek `Kalıcı Sil` ile hemen siler.
- Geri gelen makalenin yorumları, beğenileri, etiketleri, linki, okuyucu sayısı, okuma listesi kayıtları ve bildirimleri eskisi gibidir.
- Silinmiş makale hiçbir yerde görünmez ve sıradaki yazı olarak önerilmez; linkini bilen de açamaz.

## Kullanıcı

Makalesini yanlışlıkla silen ya da silip hemen yok etmek isteyen yazar.

## Kapsam dışı

- Makale sayfasından tek adımda kalıcı silmek; kalıcı silme yalnızca `Silinen yazılar` listesindendir.
- Silinen yazıların hepsini tek seferde kalıcı silmek.
- Silinen makalenin içeriğini geri getirmeden önizlemek ya da düzenlemek.
- Silinen yorumları ve silinen hesapları geri getirmek.
- Silme onayını kaldırmak ya da pencerenin başlığını ve butonlarını değiştirmek.
- Bu işten önce silinmiş makaleleri geri getirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: silinen makaleyi saklar, gizler, listeler, geri getirir, istenince ya da süresi dolunca siler.
2. `conduit-web`: ayarlar sayfasındaki `Silinen yazılar` bölümü ve ana sayfadaki geri alma satırı.

### Mevcut durum

- `DELETE /api/articles/:slug` makale satırını kalıcı olarak siler: `conduit-api:src/conduit/repositories/articles.py:215`
- Yorumlar, favoriler, bildirimler, okumalar, okuma listesi, sabitleme ve eski adresler makaleyle birlikte veritabanında silinir: `conduit-api:src/conduit/models/comment.py:21`, `conduit-api:src/conduit/models/notification.py:51`, `conduit-api:src/conduit/models/article.py:21`
- Silinen makalenin `slug` değeri hemen serbest kalır; aynı başlıklı yeni makale onu alabilir: `conduit-api:src/conduit/services/articles.py:38`
- Zamanlanmış taslaklar arka plan işi olmadan, makale okumalarından önce yayımlanır: `conduit-api:src/conduit/repositories/articles.py:15`
- Sıradaki yazı yayımlanmış makaleler arasından seçilir: `conduit-api:src/conduit/repositories/articles.py:123`
- Hesap silme kullanıcının bütün makale satırlarını siler: `conduit-api:src/conduit/repositories/users.py:96`
- Web'de silme `Diğer işlemler` menüsünden ve onay penceresiyle yapılır: `conduit-web:src/AuthorMenu.tsx:93`, AC-articles-042
- Onay penceresi "Makale ve yorumları kalıcı olarak silinir." der: `conduit-web:src/AuthorMenu.tsx:135`
- Silmeden sonra ana sayfa hiçbir bildirim göstermeden açılır: `conduit-web:src/ArticlePage.tsx:173`
- Okuma ilerlemesi makaleyle birlikte veritabanında silinir: `conduit-api:src/conduit/models/reading_progress.py:18`
- Dışa aktarmanın `readingProgress` alanı kullanıcının ilerlemesi olan bütün makaleleri verir: `conduit-api:src/conduit/repositories/exports.py:73`
- Ayarlar sayfasında dört bölüm vardır: AC-settings-031

### Değişecekler ve eklenecekler

- Yeni endpoint'ler: `GET /api/user/deleted-articles`, `POST /api/user/deleted-articles/:slug/restore`, `DELETE /api/user/deleted-articles/:slug`.
- Makale tablosuna silinme zamanı ve migration.
- `DELETE /api/articles/:slug` dışarıya aynı cevabı verir, ama kayıtları 30 gün saklar.
- Silinen makalenin `slug` değeri bugün hemen serbest kalır; bu işten sonra kalıcı silinene kadar ayrılmış kalır.
- Silme onay penceresinin metni değişir.
- Okuma ilerlemesi kayıtları kalıcı silmeye kadar saklanır; silinen makaleninki dışa aktarmaya girmez.
- Silmeden sonra açılan ana sayfaya geri alma satırı gelir.
- Ayarlar sayfasına beşinci bölüm eklenir.

### Etkilenen mevcut acceptance example'ler

- AC-settings-031

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-settings-031`: bugün ayarlar sayfasında dört bölüm var → bu işten sonra `Verileriniz` ile `Oturum` arasında `Silinen yazılar` ile beş bölüm olur.
- `Silme onayı`: bugün pencere "Makale ve yorumları kalıcı olarak silinir." der → bu işten sonra "Yazı 30 gün saklanır, bu sürede geri alabilirsiniz." der.
- `İlerlemesi olan makale ve hesap silinebilir`: bugün makale silinince okuma ilerlemesi hemen silinir → bu işten sonra saklanır, kalıcı silmede silinir.
- `Okuma ilerlemesini dışa aktarma`: bugün silinen makalenin ilerlemesi sistemde kalmadığı için dosyada yok → bu işten sonra saklandığı halde dosyaya yine girmez.
- `Eski makale adresleri`: bugün silinen makalenin `slug` değeri hemen başka makaleye verilebiliyor → bu işten sonra kalıcı silinene kadar verilmez; aynı başlıklı yeni makale ekli bir `slug` alır.
- `Makale silinince yorumların silinmesi`: bugün yorumlar hemen silinir → bu işten sonra gizlenir, kalıcı silmede silinir.
- `Geri alınan eylemin bildirimi`: bugün makale silinince bildirimleri silinir → bu işten sonra gizlenir ve geri getirmede döner.
- `Yeni makale bildiriminin kalıcılığı`: bugün makale silinince `article` bildirimi silinir → bu işten sonra gizlenir ve geri getirmede döner.
- `Hesap bilgilerini ve yazılanları dışa aktarma`: bugün silinen makale ve yorumları sistemde kalmadığı için dosyada yok → bu işten sonra saklandığı halde dosyaya yine girmez.
- `Etkileşimleri dışa aktarma`: bugün silinen makalenin favori, okuma, okuma listesi ve bildirim kayıtları sistemde kalmadığı için dosyada yok → bu işten sonra saklandığı halde dosyaya yine girmez.
