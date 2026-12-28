# Makale kodu arkadan inemediğinde açık olan uygulamayı koru

## Neden

Makale sayfasının kodu arkadan indirilemediğinde iki durumda ziyaretçi açık olan uygulamayı kaybediyor. Bağlantı hâlâ kopukken karta tıklayınca tarayıcının kendi hata sayfası çıkıyor (`#307/1`). İndirme sonucu beklenirken başka sayfaya geçen ziyaretçinin o sayfası, indirme başarısız olunca yeniden yükleniyor ve yazdığı metin kayboluyor (`#307/8`).

## Ne değişiyor

- Bağlantı kopukken makale kartına tıklayan ziyaretçi, menüsü yerinde duran "Sayfa yüklenemedi" ekranını ve "Yeniden dene" butonunu görür.
- İndirme sonucu beklenirken makale sayfasından ayrılan ziyaretçinin açık olan sayfası yeniden yüklenmez.
- Her iki durumdan sonra bağlantı düzelince makale yine açılabilir.

## Kullanıcı

Bağlantısı zayıf ya da kesilip gelen ziyaretçi ve giriş yapmış kullanıcı.

## Kapsam dışı

- Bağlantı hâlâ kopukken "Yeniden dene" butonuna basılınca ne olduğu: buton bugünkü gibi sayfayı sunucudan baştan yükler.
- Öteki sayfaların (giriş, editör, ayarlar, profil vb.) kod indirme davranışı.
- Çevrimdışı okuma, otomatik yeniden deneme ve bağlantı durumu uyarısı.
- Listedeki iki bulgu dışındaki bulgular.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

Yalnızca `conduit-web`. `conduit-api` değişmez; acceptance test'ler `conduit-hub`'dadır.

### Mevcut durum

- Arkadan indirme başarısız olduysa ve karta tıklayınca kod yine alınamazsa, sunucuya erişilip erişilemediğine bakılmadan makale adresi tarayıcıda baştan yüklenir: `conduit-web:src/articlePageLoader.tsx:34`
- Bu yükleme, o anda açık olan adresi kullanır (`window.location.href`); ziyaretçi başka sayfaya geçtiyse o sayfa yeniden yüklenir: `conduit-web:src/articlePageLoader.tsx:35`
- Kod, arkadan indirme bitene kadar beklenir; bu sırada menüden başka sayfaya geçilebilir: `conduit-web:src/articlePageLoader.tsx:28`
- Sayfa kodu alınamayınca "Sayfa yüklenemedi" ve "Yeniden dene" gösteren sınır vardır; adres değişince sıfırlanır: `conduit-web:src/PageBoundary.tsx:32`
- Makale sayfasının `lazy` bileşeni modül düzeyinde bir kez oluşturulur; reddedilen yükleme aynı belgede saklanır: `conduit-web:src/articlePageLoader.tsx:40`
- Arkadan indirme başarısız olduktan sonra bağlantı düzelmişse karta tıklayınca makale açılır: AC-page-loading-013
- Bağlantı tümden kopukken baştan yükleme, tarayıcının kendi hata sayfasını gösterir: [tahmin]

### Değişecekler ve eklenecekler

- Baştan yüklemeden önce makale adresine erişilebildiği kontrol edilir; erişilemiyorsa "Sayfa yüklenemedi" ekranı gösterilir. Bugün bu durumda baştan yükleme yapılıyor, bu davranış değişir.
- Ziyaretçi artık makale sayfasında değilse baştan yükleme yapılmaz. Bugün açık olan sayfa yeniden yükleniyor, bu davranış değişir.
- Başarısız bir denemeden sonra yeni bir makale kartı tıklaması kodu yeniden dener.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

Yok
