# follow-groups Specification

## Purpose

Oturumlu kullanıcının takip ettiği yazarları yalnızca kendisinin gördüğü adlandırılmış gruplara ayırmasını ve bir grubun yazılarını ayrı okumasını tanımlar.

## Requirements

### Requirement: Grup açma ve grupları görme
Sistem, `POST /api/user/groups` isteğindeki `group.name` ile grup açıp 201, `GET /api/user/groups` isteğinde kullanıcının gruplarını (`id`, `name`, alfabetik `authors`) ilk açılan başta döndürmelidir (SHALL). Ad baştaki ve sondaki boşluklar atılarak saklanmalı, 1-50 karakter olmalı ve öteki grup adlarından büyük/küçük harf dışında da (Türkçe `İ`-`i`, `I`-`ı`) farklı olmalıdır (MUST). Kullanıcı en çok 10 grup açabilmelidir (MUST).

#### Scenario: AC-follow-groups-001 Grup açma ve sıra
- **GIVEN** yeni bir kullanıcının hiç grubu yoktur
- **WHEN** kullanıcı sırayla `{"group": {"name": "  Yemek  "}}` ve `{"group": {"name": "Yazılım"}}` gövdeleriyle `POST /api/user/groups` gönderir
- **THEN** iki cevapta da HTTP status 201 döner
- **AND** cevaplardaki `group.name` alanı sırasıyla `Yemek` ve `Yazılım` olur
- **AND** iki cevapta da `group.authors` alanı `[]` olur
- **AND** `GET /api/user/groups` cevabındaki adlar sırasıyla `Yemek`, `Yazılım` olur

#### Scenario: AC-follow-groups-002 Geçersiz ad
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `name` değeri sırasıyla yalnızca boşluk, 51 karakterlik bir metin ve `5` sayısı olan üç oluşturma isteği gönderir
- **THEN** üç cevapta da HTTP status 422 döner
- **AND** gövdeler sırasıyla `{"errors": {"name": ["can't be blank"]}}`, `{"errors": {"name": ["is too long (maximum is 50 characters)"]}}` ve `{"errors": {"name": ["is invalid"]}}` olur
- **AND** `GET /api/user/groups` cevabında `groups` alanı `[]` olur

#### Scenario: AC-follow-groups-003 Aynı ad ikinci kez açılamaz
- **GIVEN** kullanıcının `İş` adlı bir grubu vardır
- **WHEN** kullanıcı `iş` adlı bir grup açmak ister
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"name": ["has already been taken"]}}` olur
- **AND** başka bir kullanıcının `İş` adlı grup açma isteği HTTP status 201 döner

#### Scenario: AC-follow-groups-004 On birinci grup açılamaz
- **GIVEN** kullanıcının 10 grubu vardır
- **WHEN** kullanıcı yeni adlı bir grup daha açmak ister
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"groups": ["limit reached (maximum is 10)"]}}` olur
- **AND** bir grup silindikten sonra aynı istek HTTP status 201 döner

### Requirement: Grubun adını değiştirme ve silme
Sistem, `PUT /api/user/groups/:id` isteğinde grubun adını oluşturmadaki ad kurallarıyla değiştirip 200, `DELETE /api/user/groups/:id` isteğinde grubu silip 204 döndürmelidir (SHALL). Grup silinince takipler ve öteki gruplar değişmemelidir (MUST NOT).

#### Scenario: AC-follow-groups-005 Ad değiştirme
- **GIVEN** kullanıcının içinde bir yazar olan `Yemek` grubu ve `İş` grubu vardır
- **WHEN** kullanıcı `Yemek` grubunun adını önce `Mutfak`, sonra `iş` yapmak ister
- **THEN** ilk cevapta HTTP status 200 döner ve `group.name` alanı `Mutfak` olur
- **AND** ikinci cevapta HTTP status 422 ve `{"errors": {"name": ["has already been taken"]}}` döner
- **AND** `GET /api/user/groups` cevabında `Mutfak` grubunun `authors` alanında yazar durur

#### Scenario: AC-follow-groups-006 Grup silme
- **GIVEN** takip edilen bir yazar kullanıcının `Yemek` ve `İş` gruplarındadır
- **WHEN** kullanıcı `Yemek` grubunu siler
- **THEN** HTTP status 204 döner
- **AND** `GET /api/user/groups` cevabında yalnızca yazarı içeren `İş` grubu bulunur
- **AND** yazarın profili kullanıcı için `following` alanında `true` döndürür
- **AND** aynı `DELETE` isteği yinelenince HTTP status 404 ve `{"errors": {"group": ["not found"]}}` döner

### Requirement: Gruba yazar ekleme ve çıkarma
Sistem, `POST /api/user/groups/:id/authors/:username` isteğiyle takip edilen yazarı gruba eklemeli, `DELETE` isteğiyle çıkarmalı ve 200 ile güncel `group` döndürmelidir (SHALL). Bir yazar birden çok grupta olabilmeli, tekrarlanan istekler aynı sonucu vermelidir (MUST). Takip edilmeyen yazar ya da kendisi 422, olmayan kullanıcı 404 almalıdır (MUST).

#### Scenario: AC-follow-groups-007 Bir yazar iki grupta
- **GIVEN** kullanıcının `Yemek` ve `Yazılım` grupları ve takip ettiği bir yazar vardır
- **WHEN** kullanıcı yazarı iki gruba da ekler, `Yemek` grubuna ekleme isteğini bir kez daha gönderir
- **THEN** üç cevapta da HTTP status 200 döner
- **AND** üç cevapta da `group.authors` alanı yalnızca yazarın username'ini içerir

#### Scenario: AC-follow-groups-008 Gruptan çıkarma
- **GIVEN** takip edilen bir yazar kullanıcının `Yemek` ve `Yazılım` gruplarındadır
- **WHEN** kullanıcı yazarı `Yemek` grubundan iki kez çıkarır
- **THEN** iki cevapta da HTTP status 200 döner ve `group.authors` alanı `[]` olur
- **AND** `Yazılım` grubunda yazar durur
- **AND** yazarın profili kullanıcı için `following` alanında `true` döndürür

#### Scenario: AC-follow-groups-009 Eklenemeyen kullanıcılar
- **GIVEN** kullanıcının bir grubu ve takip etmediği bir yazar vardır
- **WHEN** kullanıcı gruba sırasıyla bu yazarı, kendisini ve var olmayan bir username'i eklemek ister
- **THEN** ilk iki cevapta HTTP status 422 ve `{"errors": {"author": ["is not followed"]}}` döner
- **AND** üçüncü cevapta HTTP status 404 ve `{"errors": {"profile": ["not found"]}}` döner
- **AND** grubun `authors` alanı `[]` kalır

### Requirement: Takip bitince gruptan düşme
Takip bırakma, engelleme ya da hesap silme ile takip ilişkisi sona erdiğinde sistem yazarı kullanıcının bütün gruplarından çıkarmalıdır (SHALL). Yeniden takip etmek eski üyelikleri geri getirmemelidir (MUST NOT).

#### Scenario: AC-follow-groups-010 Takibi bırakıp yeniden takip etme
- **GIVEN** takip edilen bir yazar kullanıcının iki grubundadır
- **WHEN** kullanıcı yazarın takibini bırakır, sonra yeniden takip eder
- **THEN** `GET /api/user/groups` cevabında iki grubun da `authors` alanı `[]` olur

#### Scenario: AC-follow-groups-011 Engelleme ve hesap silme
- **GIVEN** kullanıcının bir grubunda takip ettiği `a` ve `b` yazarları vardır
- **WHEN** `a` kullanıcıyı engeller ve `b` hesabını siler
- **THEN** `GET /api/user/groups` cevabında grubun `authors` alanı `[]` olur

### Requirement: Grubun yazıları
`GET /api/user/groups/:id/articles` isteği `group`, gruptaki yazarların yayımlanmış yazılarını en yeniden eskiye `articles` (`body` olmadan) ve `articlesCount` alanlarında döndürmeli, `limit` ve `offset` kuralları `GET /api/articles` ile aynı olmalıdır (SHALL). Kişisel akışta gizlenen sessize alınmış yazarlar ve susturulmuş etiketler burada da gizlenmelidir (MUST).

#### Scenario: AC-follow-groups-012 Yalnızca gruptaki yazarlar
- **GIVEN** kullanıcı `x` ve `y` yazarlarını takip etmekte, yalnızca `x` yazarını `Yemek` grubuna koymuştur; sırayla `x` `A`, `y` `B`, `x` `C` yazısını yayımlamış, `x` bir de taslak kaydetmiştir
- **WHEN** kullanıcı `Yemek` grubunun yazılarını önce parametresiz, sonra `limit=1&offset=1` ile ister
- **THEN** ilk cevaptaki başlıklar sırasıyla `C`, `A` olur
- **AND** ikinci cevaptaki tek başlık `A` olur
- **AND** iki cevapta da `articlesCount` alanı `2` olur
- **AND** hiçbir yazıda `body` alanı bulunmaz

#### Scenario: AC-follow-groups-013 Boş grup ve geçersiz parametre
- **GIVEN** kullanıcının yazarı olmayan bir grubu vardır ve başka yazarların yazıları vardır
- **WHEN** kullanıcı grubun yazılarını önce parametresiz, sonra `limit=-1` ile ister
- **THEN** ilk cevapta `articles` alanı `[]` ve `articlesCount` alanı `0` olur
- **AND** ikinci cevapta HTTP status 422 ve `{"errors": {"limit": ["is invalid"]}}` döner

#### Scenario: AC-follow-groups-014 Sessize alınan yazar ve susturulan etiket
- **GIVEN** kullanıcının grubunda `x` ve `y` yazarları vardır; `x` sessize alınmıştır, `y` susturulan `t` etiketli `A` ve etiketsiz `B` yazılarını yayımlamıştır, `x` `C` yazısını yayımlamıştır
- **WHEN** kullanıcı grubun yazılarını ister
- **THEN** `articles` alanındaki tek başlık `B` olur
- **AND** `articlesCount` alanı `1` olur
- **AND** `GET /api/user/groups` cevabında `x` grupta durur

### Requirement: Gruplar yalnızca sahibinindir
Grup istekleri token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Başkasının, olmayan ya da sayı olmayan kimlikli gruba yapılan her istek 404 `{"errors": {"group": ["not found"]}}` almalı ve grubu değiştirmemelidir (MUST). Hiçbir cevap başka bir kullanıcının gruplarını ya da bir yazarın hangi gruplara konduğunu göstermemelidir (MUST NOT).

#### Scenario: AC-follow-groups-015 Başkasının grubu
- **GIVEN** birinci kullanıcının içinde bir yazar olan `Yemek` grubu vardır ve ikinci kullanıcı aynı yazarı takip etmektedir
- **WHEN** ikinci kullanıcı bu grubun yazılarını ister, adını değiştirmek, yazar eklemek, yazar çıkarmak ve grubu silmek ister
- **THEN** her cevapta HTTP status 404 ve `{"errors": {"group": ["not found"]}}` döner
- **AND** ikinci kullanıcının `GET /api/user/groups` cevabında `groups` alanı `[]` olur
- **AND** birinci kullanıcının grubu aynı ad ve aynı yazarla durur

#### Scenario: AC-follow-groups-016 Token'sız istek ve geçersiz kimlik
- **GIVEN** bir kullanıcı giriş yapmıştır
- **WHEN** `Authorization` header'ı olmadan `GET` ve `POST /api/user/groups` gönderilir, kullanıcı token'ıyla `abc` ve `99999999999999999999` kimlikli grupların yazıları istenir
- **THEN** token'sız iki cevapta HTTP status 401 ve `{"errors": {"token": ["is missing"]}}` döner
- **AND** öteki iki cevapta HTTP status 404 ve `{"errors": {"group": ["not found"]}}` döner

### Requirement: Profil sayfasında gruba ekleme
Web uygulaması, oturumlu kullanıcıya takip ettiği yazarın profilinde `Gruba Ekle: {username}` düğmesini göstermelidir (SHALL). Açılan panel her grubu onay kutusu olarak ve `Yeni grup adı` alanını `Oluştur` düğmesiyle sunmalı, `Oluştur` yazarı yeni gruba eklemelidir (MUST). Takip edilmeyen yazarda, kendi profilinde ve ziyaretçide düğme görünmemelidir (MUST NOT). Başarısız istekte kutu eski hâline dönmeli ve hata görünmelidir (MUST).

#### Scenario: AC-follow-groups-017 Panelden ekleme ve çıkarma
- **GIVEN** `Yemek` ve `Yazılım` grupları olan oturumlu kullanıcı takip ettiği `veli` yazarının profilindedir
- **WHEN** `Gruba Ekle: <veli>` düğmesine basıp `Yemek` ve `Yazılım` kutularını işaretler, ardından `Yazılım` kutusunun işaretini kaldırır
- **THEN** sayfa yenilenip panel yeniden açıldığında `Yemek` kutusu işaretlidir
- **AND** `Yazılım` kutusu işaretli değildir

#### Scenario: AC-follow-groups-018 Panelden yeni grup açma
- **GIVEN** hiç grubu olmayan oturumlu kullanıcı takip ettiği `veli` yazarının profilindedir
- **WHEN** `Gruba Ekle: <veli>` düğmesine basar, `Yeni grup adı` alanına `Yemek` yazıp `Oluştur` düğmesine basar
- **THEN** panelde işaretli bir `Yemek` kutusu görünür
- **AND** `GET /api/user/groups` cevabında `Yemek` grubunun `authors` alanı yalnızca `<veli>` içerir

#### Scenario: AC-follow-groups-019 Düğme takibe bağlıdır
- **GIVEN** oturumlu kullanıcı takip etmediği `veli` yazarının profilindedir
- **WHEN** `Takip et: <veli>` düğmesine basar, ardından `Takibi bırak: <veli>` düğmesine basar
- **THEN** başlangıçta `Gruba Ekle: <veli>` düğmesi bulunmaz
- **AND** takipten sonra sayfa yenilenmeden görünür
- **AND** takip bırakılınca sayfa yenilenmeden kaybolur

#### Scenario: AC-follow-groups-020 Panelde hata
- **GIVEN** `Yemek` grubu olan kullanıcı takip ettiği yazarın profilinde paneli açmıştır ve gruba ekleme isteği 500 döner
- **WHEN** `Yemek` kutusunu işaretler, ardından `Yeni grup adı` alanına `yemek` yazıp `Oluştur` düğmesine basar
- **THEN** kutuyu işaretledikten sonra `İstek tamamlanamadı` metni görünür
- **AND** `Yemek` kutusu işaretsizdir
- **AND** `Oluştur` sonrasında `Grup adı zaten kullanılıyor` metni görünür

### Requirement: Gruplarım sayfası
Web uygulaması, `Akışım` sayfasında `/groups` adresine giden `Gruplarım` linkini göstermelidir (SHALL). `/groups` sayfası her grubu adı ve `<N> yazar` sayısıyla, grubun sayfasına giden link olarak göstermeli ve yeni grup açtırmalıdır (MUST). Grup yoksa `.empty-feed-message` görünmeli, oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST).

#### Scenario: AC-follow-groups-021 Akıştan Gruplarım'a
- **GIVEN** hiç grubu olmayan oturumlu kullanıcı `/?feed=following` sayfasındadır
- **WHEN** `Gruplarım` linkine tıklar
- **THEN** adres `/groups` olur
- **AND** `.empty-feed-message` metni `Henüz grubunuz yok.` olur

#### Scenario: AC-follow-groups-022 Gruplarım sayfasında grup açma ve sınır
- **GIVEN** 9 grubu olan oturumlu kullanıcı `/groups` sayfasındadır
- **WHEN** `Yeni grup adı` alanına `Yemek` yazıp `Oluştur` düğmesine basar, ardından aynı yoldan `Spor` eklemek ister
- **THEN** sayfada `Yemek` metinli link ve yanında `0 yazar` görünür
- **AND** ikinci denemede `En fazla 10 grup oluşturabilirsiniz` metni görünür
- **AND** `Spor` metinli link bulunmaz

#### Scenario: AC-follow-groups-023 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/groups` adresini açar
- **THEN** adres `/login` olur

### Requirement: Grup sayfası
`/groups/:id` sayfası grup adını başlık yapmalı, her üyeyi `.group-author` öğesinde profil linki ve `Gruptan Çıkar: {username}` düğmesiyle, grubun yazılarını sayfa başına 20 `.article-preview` kartıyla göstermelidir (SHALL). `Adını Değiştir` ve onay isteyen `Grubu Sil` düğmeleri bulunmalıdır (MUST). Kullanıcının olmayan grup adresi `Sayfa bulunamadı` ekranını göstermelidir (MUST).

#### Scenario: AC-follow-groups-024 Gruba tıklayınca yalnızca o yazarlar
- **GIVEN** kullanıcı `x` ve `y` yazarlarını takip etmekte, yalnızca `x` yazarını `Yemek` grubuna koymuştur; ikisinin de birer yazısı vardır
- **WHEN** `/groups` sayfasında `Yemek` linkine tıklar
- **THEN** başlık `Yemek` olur
- **AND** yalnızca `x` yazarının yazısının kartı görünür
- **AND** `.group-author` içinde yalnızca `x` görünür

#### Scenario: AC-follow-groups-025 Sayfadan üye çıkarma
- **GIVEN** kullanıcı yazısı olan tek üyeli grubunun sayfasındadır
- **WHEN** `Gruptan Çıkar: <username>` düğmesine basar
- **THEN** sayfa yenilenmeden `.empty-feed-message` metni `Bu grupta yazar yok.` olur
- **AND** sayfada `.article-preview` kartı bulunmaz

#### Scenario: AC-follow-groups-026 Sayfadan ad değiştirme ve silme
- **GIVEN** kullanıcı `Yemek` grubunun sayfasındadır
- **WHEN** `Adını Değiştir` ile `Grup adı` alanına `Mutfak` yazıp `Kaydet` düğmesine basar, `Grubu Sil` düğmesine basıp `Vazgeç` der, yeniden basıp onay penceresindeki `Grubu Sil` düğmesine basar
- **THEN** kayıttan sonra başlık `Mutfak` olur
- **AND** `Vazgeç` sonrasında başlık `Mutfak` olarak kalır
- **AND** onaydan sonra adres `/groups` olur
- **AND** `Mutfak` linki görünmez

#### Scenario: AC-follow-groups-027 Yazısız grup ve ikinci sayfa
- **GIVEN** kullanıcının yazısı olmayan bir yazarı içeren grubu ve 21 yazısı olan bir yazarı içeren grubu vardır
- **WHEN** ilk grubun sayfasını açar, ardından ikinci grubun sayfasında `.pagination` içinde `2` düğmesine tıklar
- **THEN** ilk grupta `.empty-feed-message` metni `Bu grupta yazı yok.` olur
- **AND** ikinci sayfada yalnızca en eski yazının kartı görünür

#### Scenario: AC-follow-groups-028 Başkasının grup adresi
- **GIVEN** birinci kullanıcının `Yemek` grubu vardır ve ikinci kullanıcı giriş yapmıştır
- **WHEN** ikinci kullanıcı grubun `/groups/<id>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** sayfada `Yemek` metni görünmez

#### Scenario: AC-follow-groups-029 Telefonda panel ve grup sayfası
- **GIVEN** ekran 360x740 px'tir; kullanıcının 50 karakterlik boşluksuz adlı bir grubunda takip ettiği bir yazar vardır
- **WHEN** yazarın profilinde `Gruba Ekle: <username>` düğmesine basar, ardından grubun sayfasını açar
- **THEN** panelin onay kutusu, `Yeni grup adı` alanı ve `Oluştur` düğmesi görünüm alanının içindedir
- **AND** grup sayfası yatay kaydırılamaz
