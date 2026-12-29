# Yazarken kaybolmasın

## Neden

Editörde yazılan metin yalnızca açık sayfada durur. Sekme kapanınca ya da sayfadan ayrılınca hepsi kaybolur.

## Ne değişiyor

- Editörde yazılanlar tarayıcıda kendiliğinden saklanır (yeni makale ve düzenlenen her makale için ayrı).
- Editöre dönünce `Kaydedilmemiş yazın var` uyarısı çıkar; yazar `Geri getir` ya da `At` seçer.
- Yazı kaydedilince (yayımla, taslak, zamanla) saklanan kopya silinir.

## Kullanıcı

Editörde makale yazan ya da düzenleyen oturumlu kullanıcı.

## Kapsam dışı

- Kopyanın sunucuda saklanması ya da başka cihaza, tarayıcıya taşınması.
- Kopyanın `Verilerimi indir` dosyasına eklenmesi.
- Yorum, ayarlar gibi editör dışındaki formlar.
- Sekme kapanırken tarayıcının onay sorması.
- Saklanan birden çok sürümün listesi.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. API değişmez.

### Mevcut durum

- Form değerleri yalnızca sayfanın belleğinde durur; tarayıcıda saklanmaz: `conduit-web:src/EditorPage.tsx:86`
- `/editor` bugün her açılışta boş formla gelir: `conduit-web:src/EditorPage.tsx:53`
- `/editor/:slug` bugün makalenin sunucudaki değerleriyle açılır: `conduit-web:src/EditorPage.tsx:72`
- Başarılı kayıt makale sayfasına götürür, reddedilen kayıt hataları gösterip formda kalır: `conduit-web:src/EditorPage.tsx:145`
- Çıkış yalnızca token'ı siler: `conduit-web:src/session.ts:81`
- Token, kullanıcının değişmeyen id'sini `sub` alanında taşır: `conduit-api:src/conduit/core/security.py:30`
- Hesap silme ayarlar sayfasından yapılır: `conduit-web:src/SettingsPage.tsx:96`

### Değişecekler ve eklenecekler

- Editör yazılanı `localStorage`'a kaydeder; kopya hesaba ve yazıya göre ayrılır.
- Kopya varken editör uyarı gösterir ve seçim yapılana kadar formu kilitler. Bugün editöre dönen kullanıcı doğrudan yazılabilir bir form görür; bu durumda artık önce seçim yapar.
- Başarılı kayıt ve hesap silme kopyayı siler.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- Editöre kaydedilmemiş yazıyla dönmek: bugün form (yeni makalede boş, düzenlemede kayıtlı değerlerle) hemen yazılabilir → bu işten sonra uyarı çıkar ve form `Geri getir` ya da `At` seçilene kadar kilitlidir.
