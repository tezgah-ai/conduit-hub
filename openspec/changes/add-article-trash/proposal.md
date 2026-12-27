# Silinen yazıyı 30 gün içinde geri getirme

## Neden

Yanlışlıkla silinen yazı, yorumlarıyla birlikte geri dönülmez biçimde kayboluyor.

## Ne değişiyor

- Silinen makale (taslaklar dahil) 30 gün saklanır, sonra kalıcı olarak silinir.
- `Ayarlar` sayfasına `Silinen yazılar` bölümü gelir; yazar buradan `Geri Getir` ile makaleyi geri alır.
- Geri gelen makalenin yorumları, beğenileri, etiketleri, linki, okuyucu sayısı, okuma listesi kayıtları ve bildirimleri eskisi gibidir.
- Silinmiş makale bu sürede hiçbir yerde görünmez; linkini bilen de açamaz.

## Kullanıcı

Makalesini yanlışlıkla silen yazar.

## Kapsam dışı

- Silinen makaleyi 30 gün dolmadan elle kalıcı olarak silmek.
- Silinen makalenin içeriğini geri getirmeden önizlemek ya da düzenlemek.
- Silinen yorumları ve silinen hesapları geri getirmek.
- Silme onayı penceresi ve silmenin hemen ardından "Geri al" bildirimi.
- Bu işten önce silinmiş makaleleri geri getirmek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: silinen makaleyi saklar, gizler, listeler, geri getirir ve süresi dolunca siler.
2. `conduit-web`: ayarlar sayfasındaki `Silinen yazılar` bölümü.

### Mevcut durum

- `DELETE /api/articles/:slug` makale satırını kalıcı olarak siler: `conduit-api:src/conduit/repositories/articles.py:190`
- Yorumlar, favoriler, bildirimler, okumalar, okuma listesi, sabitleme ve eski adresler makaleyle birlikte veritabanında silinir: `conduit-api:src/conduit/models/comment.py:21`, `conduit-api:src/conduit/models/notification.py:51`, `conduit-api:src/conduit/models/article.py:21`
- Silinen makalenin `slug` değeri hemen serbest kalır; aynı başlıklı yeni makale onu alabilir: `conduit-api:src/conduit/services/articles.py:38`
- Zamanlanmış taslaklar arka plan işi olmadan, makale okumalarından önce yayımlanır: `conduit-api:src/conduit/repositories/articles.py:15`
- Hesap silme kullanıcının bütün makale satırlarını siler: `conduit-api:src/conduit/repositories/users.py:96`
- Web'de `Makaleyi Sil` butonu onay sormadan siler: `conduit-web:src/ArticlePage.tsx:238`
- Ayarlar sayfasında dört bölüm vardır: AC-settings-031

### Değişecekler ve eklenecekler

- Yeni endpoint'ler: `GET /api/user/deleted-articles`, `POST /api/user/deleted-articles/:slug/restore`.
- Makale tablosuna silinme zamanı ve migration.
- `DELETE /api/articles/:slug` dışarıya aynı cevabı verir, ama kayıtları 30 gün saklar.
- Silinen makalenin `slug` değeri bugün hemen serbest kalır; bu işten sonra 30 gün ayrılmış kalır.
- Ayarlar sayfasına beşinci bölüm eklenir.

### Etkilenen mevcut acceptance example'ler

- AC-settings-031

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `AC-settings-031`: bugün ayarlar sayfasında dört bölüm var → bu işten sonra `Verileriniz` ile `Oturum` arasında `Silinen yazılar` ile beş bölüm olur.
- Eski makale adresleri: bugün silinen makalenin `slug` değeri hemen başka makaleye verilebiliyor → bu işten sonra kalıcı silinene kadar verilmez; aynı başlıklı yeni makale ekli bir `slug` alır.
- Makale silinince yorumların silinmesi: bugün yorumlar hemen silinir → bu işten sonra gizlenir, kalıcı silmede silinir.
- Geri alınan eylemin bildirimi: bugün makale silinince bildirimleri silinir → bu işten sonra gizlenir ve geri getirmede döner.
- Yeni makale bildiriminin kalıcılığı: bugün makale silinince `article` bildirimi silinir → bu işten sonra gizlenir ve geri getirmede döner.
- Hesap bilgilerini ve yazılanları dışa aktarma, Etkileşimleri dışa aktarma: bugün silinen makale verisi sistemde kalmadığı için dosyada yok → bu işten sonra saklandığı halde dosyaya yine girmez.
