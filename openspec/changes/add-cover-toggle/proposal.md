# Makale kapaklarını hesaptan kapatabilme

## Neden

Renkli makale kapakları bazı okuyucuların dikkatini dağıtıyor. İsteyen kapakları kapatıp yalnızca yazıları görebilmek istiyor ve bu seçimin bütün cihazlarında geçerli olmasını bekliyor.

## Ne değişiyor

- Ayarlar sayfasının `Profil` formuna `Kapakları gizle` onay kutusu gelir; `Ayarları Kaydet` ile kaydedilir. Yeni bölüm açılmaz, menüye bir şey eklenmez.
- Seçim hesapta saklanır: telefonda kapatan kişi bilgisayarda da kapaksız görür.
- Seçim açıkken listelerde ve makale sayfasında kapaklar görünmez ve yer kaplamaz; yazılar kalır.
- Seçim açıkken manşet ve makale sayfasının başlık bandı kapak rengine boyanmaz, sayfa zemininde görünür.
- Verilerini indiren kullanıcı bu tercihi dosyada görür.

## Kullanıcı

Makale okuyan, giriş yapmış kullanıcı.

## Kapsam dışı

- Giriş yapmamış ziyaretçi için kapakları kapatma.
- Menüye buton ya da link eklemek.
- Editördeki kapak önizlemesini, profil başlığındaki deseni ve profil bandının rengini gizlemek.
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
2. `conduit-web`: ayarlar sayfasındaki onay kutusu, kapakların ve kapak renginin gizlenmesi.

### Mevcut durum

- Kullanıcı hesabında tercih alanı yoktur: `conduit-api:src/conduit/models/user.py:7`
- User cevabı `username`, `email`, `bio`, `image` ve `token` alanlarından oluşur: `conduit-api:src/conduit/api/users.py:16`
- `PUT /api/user` tanımadığı alanı yok sayar; bugün `{"user": {"hideCovers": true}}` ve `{"user": {"hideCovers": "x"}}` 200 döner, bir şey değişmez: `conduit-api:src/conduit/services/validation.py:137`
- Ayarlar sayfası beş bölümdür: AC-settings-031
- `Profil` formunda onay kutusu yoktur: `conduit-web:src/SettingsPage.tsx:120`
- Web uygulaması kayıtlı token ile açılışta kullanıcıyı API'den okur: `conduit-web:src/session.ts:30`
- Dışa aktarma cevabında tercih alanı yoktur: `conduit-api:src/conduit/api/exports.py:66`
- Her makale kartında kapak vardır: `conduit-web:src/HomePage.tsx:83`, AC-article-covers-001
- Manşet kapak rengine boyanır: `conduit-web:src/HomePage.tsx:81`, AC-magazine-home-017
- Makale sayfasının başlık bandı kapak rengindedir: `conduit-web:src/ArticlePage.tsx:212`, AC-article-covers-012
- Makale bandında kapak vardır: `conduit-web:src/ArticlePage.tsx:273`
- Geniş ekranda bant, yazı ve kapak olmak üzere iki sütundur: `conduit-web:public/styles.css:2985`
- Profil bandında username'den gelen desen bir `.cover` öğesidir: `conduit-web:src/ProfilePage.tsx:120`, AC-member-pages-001
- Taslaklar listesi profil sayfasının bir sekmesidir, yani üstünde bu band durur: `conduit-web:src/ProfilePage.tsx:153`
- Editördeki kapak önizlemesi de bir `.cover` öğesidir: `conduit-web:src/EditorPage.tsx:152`

### Değişecekler ve eklenecekler

- User cevabına `hideCovers` (`true`/`false`, varsayılan `false`) alanı eklenir.
- `PUT /api/user` `hideCovers` alanını kabul eder ve saklar. Bugün yok sayılan boolean olmayan değer 422 alır.
- `GET /api/user/export` cevabına `hideCovers` alanı eklenir; `user` nesnesi aynı kalır.
- Ayarlar formuna `Kapakları gizle` onay kutusu eklenir.
- Tercihi açık kullanıcıda makale kapakları gizlenir, manşet ve makale bandı kapak rengini bırakır; profil bandındaki desen ve editör önizlemesi kalır. Diğer herkeste görünüm değişmez.

### Etkilenen mevcut acceptance example'ler

Yok

### Protected rule'lar

Yok

## Davranış değişiklikleri

- `Kullanıcı bilgilerini güncelleme`: bugün `PUT /api/user` isteğindeki `hideCovers` yok sayılır → bu işten sonra saklanır ve User cevabında döner.
- `Güncellemede alan doğrulaması`: bugün boolean olmayan `hideCovers` değeri yok sayılır ve 200 döner → bu işten sonra 422 `is invalid` döner.
- `Listelerde ve makale sayfasında kapak`: bugün kapak herkese gösterilir → bu işten sonra `hideCovers` açık olan kullanıcıya gösterilmez.
- `Makale sayfasında kapak bandın içine sığar`: bugün herkes için geçerlidir → bu işten sonra yalnızca kapaklar gizli değilken geçerlidir.
- `Makale sayfasının başlık bandı kapak rengindedir`: bugün bant herkese kapak rengindedir → bu işten sonra `hideCovers` açıkken sayfa zeminindedir.
- `Profil ve okuma listesi satırlarında küçük kare kapak`: bugün her satırda kapak vardır → bu işten sonra `hideCovers` açıkken yoktur.
- `Manşet kendi kapak rengini taşır`: bugün manşet herkese kapak rengindedir → bu işten sonra `hideCovers` açıkken sayfa zeminindedir.
- `Koyu temada okunabilirlik`: bugün koyu temada manşet, kapaklar ve bant kapak rengini korur → bu işten sonra yalnızca kapaklar gizli değilken korur.
- `Zemin seçimi`: bugün bant her zeminde kapak rengindedir → bu işten sonra `hideCovers` açıkken seçilen zemini alır.
