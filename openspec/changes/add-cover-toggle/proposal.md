# Makale kapaklarını hesaptan kapatabilme

## Neden

Renkli makale kapakları bazı okuyucuların dikkatini dağıtıyor. İsteyen kapakları kapatıp yalnızca yazıları görebilmek istiyor ve bu seçimin bütün cihazlarında geçerli olmasını bekliyor.

## Ne değişiyor

- Ayarlar sayfasının `Profil` formuna `Kapakları gizle` onay kutusu gelir; `Ayarları Kaydet` ile kaydedilir. Yeni bölüm açılmaz, menüye bir şey eklenmez.
- Seçim hesapta saklanır: telefonda kapatan kişi bilgisayarda da kapaksız görür.
- Seçim açıkken listelerde ve makale sayfasında kapaklar görünmez ve yer kaplamaz; yazılar kalır.
- Verilerini indiren kullanıcı bu tercihi dosyada görür.

Kapaklar ürüne #246 ile geliyor; bu iş ondan sonra yapılır.

## Kullanıcı

Makale okuyan, giriş yapmış kullanıcı.

## Kapsam dışı

- Giriş yapmamış ziyaretçi için kapakları kapatma.
- Menüye buton ya da link eklemek.
- Editördeki kapak önizlemesini ve profil başlığındaki deseni gizlemek.
- Açık duran başka bir sekmeyi ya da cihazı, sayfa yenilenmeden güncellemek.
- Tek tek makale ya da liste için ayrı kapak seçimi.
- Ana sayfanın manşet, kart ve liste düzenini ya da sırasını değiştirmek.
- Yazar avatarlarını, makale içindeki resimleri ve tema renklerini gizlemek.

## Kısıtlar

Yok

## Başarı kriterleri

Yok

## Etki analizi

### Etkilenen repolar ve sıra

1. `conduit-api`: tercihi kullanıcı hesabında saklar, User cevabında ve veri dışa aktarmada döndürür.
2. `conduit-web`: ayarlar sayfasındaki onay kutusu ve kapakların gizlenmesi.

### Mevcut durum

- Kullanıcı hesabında tercih alanı yoktur: `conduit-api:src/conduit/models/user.py:7`
- User cevabı `username`, `email`, `bio`, `image` ve `token` alanlarından oluşur: `conduit-api:src/conduit/api/users.py:16`
- `PUT /api/user` tanımadığı alanı yok sayar; bugün `{"user": {"hideCovers": true}}` ve `{"user": {"hideCovers": "x"}}` 200 döner, bir şey değişmez: `conduit-api:src/conduit/services/validation.py:137`
- Ayarlar sayfası dört bölümdür: AC-settings-031
- `Profil` formunda onay kutusu yoktur: `conduit-web:src/SettingsPage.tsx:119`
- Web uygulaması kayıtlı token ile açılışta kullanıcıyı API'den okur: `conduit-web:src/session.ts:30`
- Dışa aktarma cevabında tercih alanı yoktur: `conduit-api:src/conduit/api/exports.py:62`
- Bugün makale kartında kapak yoktur: `conduit-web:src/HomePage.tsx:73`
- Bugün makale sayfasının üst bandında kapak yoktur: `conduit-web:src/ArticlePage.tsx:208`
- Profil bandında username'den gelen desen bir `.cover` öğesidir: `conduit-web:src/ProfilePage.tsx:120`, AC-member-pages-001
- Taslaklar listesi profil sayfasının bir sekmesidir, yani üstünde bu band durur: `conduit-web:src/ProfilePage.tsx:153`
- Editördeki kapak önizlemesi de bir `.cover` öğesidir: `conduit-web:src/EditorPage.tsx:152`

### Değişecekler ve eklenecekler

- User cevabına `hideCovers` (`true`/`false`, varsayılan `false`) alanı eklenir.
- `PUT /api/user` `hideCovers` alanını kabul eder ve saklar. Bugün yok sayılan boolean olmayan değer 422 alır.
- `GET /api/user/export` cevabına `hideCovers` alanı eklenir; `user` nesnesi aynı kalır.
- Ayarlar formuna `Kapakları gizle` onay kutusu eklenir.
- Tercihi açık kullanıcıda makale kapakları gizlenir; profil bandındaki desen ve editör önizlemesi kalır. Diğer herkeste görünüm değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Kullanıcı bilgilerini güncelleme`: bugün `PUT /api/user` isteğindeki `hideCovers` yok sayılır → bu işten sonra saklanır ve User cevabında döner.
- `Güncellemede alan doğrulaması`: bugün boolean olmayan `hideCovers` değeri yok sayılır ve 200 döner → bu işten sonra 422 `is invalid` döner.
