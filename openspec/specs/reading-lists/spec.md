# reading-lists Specification

## Purpose

Giriş yapmış kullanıcının kendine özel, adlandırılmış okuma listeleri açmasını, yazıları bu listelere koyup çıkarmasını ve listeleri yönetmesini tanımlar.

## Requirements

### Requirement: Liste oluşturma ve listeleri görme
Sistem, `POST /api/user/lists` isteğindeki `list.name` ile yeni bir liste açıp 201 döndürmeli, `GET /api/user/lists` isteğinde kullanıcının listelerini ilk açılan başta döndürmelidir (SHALL). Ad baştaki ve sondaki boşluklar atılarak saklanmalı, 1-50 karakter olmalı ve kullanıcının öteki liste adlarından büyük/küçük harf dışında da farklı olmalıdır (MUST). Harf eşlemesi Türkçedir (`İ`-`i`, `I`-`ı`).

#### Scenario: AC-reading-lists-001 Liste açma
- **GIVEN** yeni bir kullanıcının hiç listesi yoktur
- **WHEN** istemci `POST /api/user/lists` isteğini `{"list": {"name": "  Tatil  "}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `list.name` alanı `Tatil` olur
- **AND** `list.articlesCount` alanı `0` olur
- **AND** `list.id` alanı bir tam sayıdır

#### Scenario: AC-reading-lists-002 Listeler açılış sırasıyla gelir
- **GIVEN** yeni bir kullanıcı sırayla `Tatil` ve `İş` listelerini açmıştır
- **WHEN** kullanıcı `GET /api/user/lists` çağırır
- **THEN** HTTP status 200 döner
- **AND** `lists` alanındaki adlar sırasıyla `Tatil`, `İş` olur

#### Scenario: AC-reading-lists-003 Geçersiz ad
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `name` değeri sırasıyla yalnızca boşluk, 51 karakterlik bir metin ve `5` sayısı olan üç oluşturma isteği gönderir
- **THEN** üç cevapta da HTTP status 422 döner
- **AND** gövdeler sırasıyla `{"errors": {"name": ["can't be blank"]}}`, `{"errors": {"name": ["is too long (maximum is 50 characters)"]}}` ve `{"errors": {"name": ["is invalid"]}}` olur
- **AND** `GET /api/user/lists` cevabında `lists` alanı `[]` olur

#### Scenario: AC-reading-lists-004 Aynı ad ikinci kez açılamaz
- **GIVEN** kullanıcının `İş` adlı bir listesi vardır
- **WHEN** kullanıcı `iş` adlı bir liste açmak ister
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"name": ["has already been taken"]}}` olur
- **AND** başka bir kullanıcının `İş` adlı liste açma isteği HTTP status 201 döner

### Requirement: Listenin adını değiştirme ve silme
Sistem, `PUT /api/user/lists/:id` isteğinde listenin adını oluşturmadaki ad kurallarıyla değiştirip 200, `DELETE /api/user/lists/:id` isteğinde listeyi silip 204 döndürmelidir (SHALL). Liste silinince içindeki yazılar, okuma listesi, favoriler ve öteki listeler değişmemelidir (MUST NOT).

#### Scenario: AC-reading-lists-005 Ad değiştirme
- **GIVEN** kullanıcının içinde bir yazı olan `Tatil` adlı listesi vardır
- **WHEN** kullanıcı adı `Yaz Tatili` olarak, ardından `YAZ TATİLİ` olarak değiştirir
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** `list.name` alanı sırasıyla `Yaz Tatili` ve `YAZ TATİLİ` olur
- **AND** `list.articlesCount` alanı `1` olarak kalır

#### Scenario: AC-reading-lists-006 Var olan ada ya da boş ada değiştirilemez
- **GIVEN** kullanıcının `Tatil` ve `İş` adlı listeleri vardır
- **WHEN** kullanıcı `İş` listesinin adını önce `tatil`, sonra yalnızca boşluk yapmak ister
- **THEN** iki cevapta da HTTP status 422 döner
- **AND** gövdeler sırasıyla `{"errors": {"name": ["has already been taken"]}}` ve `{"errors": {"name": ["can't be blank"]}}` olur
- **AND** listenin adı `İş` olarak kalır

#### Scenario: AC-reading-lists-007 Liste silinince yazılara bir şey olmaz
- **GIVEN** bir yazı kullanıcının `Tatil` ve `İş` listelerinde, okuma listesinde ve favorilerindedir
- **WHEN** kullanıcı `Tatil` listesini siler
- **THEN** HTTP status 204 döner
- **AND** `GET /api/user/lists` cevabında yalnızca `articlesCount` değeri `1` olan `İş` listesi bulunur
- **AND** kullanıcının `GET /api/articles/<slug>` cevabında `article.readLater` ve `article.favorited` alanları `true` olur
- **AND** aynı `DELETE` isteği yinelenince HTTP status 404 ve `{"errors": {"list": ["not found"]}}` döner

### Requirement: Listeye yazı ekleme ve çıkarma
Sistem, `POST /api/user/lists/:id/articles/:slug` isteğiyle yayımlanmış yazıyı listeye eklemeli, `DELETE` isteğiyle çıkarmalı ve ikisinde de 200 ile güncel `list` döndürmelidir (SHALL). Bir yazı birden çok listede bulunabilmelidir (MUST). Tekrarlanan istekler aynı sonucu vermelidir (MUST). Taslak ya da olmayan yazı 404 almalıdır (MUST).

#### Scenario: AC-reading-lists-008 Bir yazı iki listede
- **GIVEN** kullanıcının `Tatil` ve `İş` listeleri ve başka bir yazarın yayımlanmış bir yazısı vardır
- **WHEN** kullanıcı yazıyı iki listeye de ekler
- **THEN** iki cevapta da HTTP status 200 döner
- **AND** iki cevapta da `list.articlesCount` alanı `1` olur
- **AND** yazının `updatedAt`, `favoritesCount` ve `readLater` değerleri değişmez

#### Scenario: AC-reading-lists-009 Listeden çıkarma
- **GIVEN** bir yazı kullanıcının `Tatil` ve `İş` listelerindedir
- **WHEN** kullanıcı yazıyı `Tatil` listesinden çıkarır
- **THEN** HTTP status 200 döner
- **AND** `list.articlesCount` alanı `0` olur
- **AND** `İş` listesinin `articlesCount` değeri `1` olarak kalır

#### Scenario: AC-reading-lists-010 Tekrarlanan ekleme ve çıkarma
- **GIVEN** bir yazı kullanıcının listesindedir
- **WHEN** kullanıcı ekleme isteğini bir kez daha, ardından çıkarma isteğini iki kez gönderir
- **THEN** üç cevapta da HTTP status 200 döner
- **AND** `list.articlesCount` alanı sırasıyla `1`, `0`, `0` olur

#### Scenario: AC-reading-lists-011 Taslak ve olmayan yazı eklenemez
- **GIVEN** kullanıcının bir listesi ve kendi taslağı vardır, `no-such-article` slug'lı bir yazı yoktur
- **WHEN** kullanıcı bu iki slug'ı listeye eklemek ister
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"article": ["not found"]}}` olur

### Requirement: Listedeki yazıları görme
`GET /api/user/lists/:id/articles` isteği `list`, son eklenen başta `articles` (`body` olmadan) ve `articlesCount` döndürmeli, `limit` ve `offset` kuralları `GET /api/articles` ile aynı olmalıdır (SHALL). `GET /api/user/lists?article=<slug>` her listede `hasArticle` alanını döndürmelidir (MUST). Silinen yazı listede görünmemeli ve sayılmamalı, geri getirilince yeniden görünmelidir (MUST).

#### Scenario: AC-reading-lists-012 Sıra ve sayfalama
- **GIVEN** kullanıcı bir listeye sırayla `A`, `B`, `C` yazılarını eklemiştir
- **WHEN** kullanıcı listenin yazılarını önce parametresiz, sonra `limit=1&offset=1` ile ister
- **THEN** ilk cevaptaki başlıklar sırasıyla `C`, `B`, `A` olur
- **AND** ikinci cevaptaki tek başlık `B` olur
- **AND** iki cevapta da `articlesCount` alanı `3` olur
- **AND** hiçbir yazıda `body` alanı bulunmaz

#### Scenario: AC-reading-lists-013 Yazının hangi listelerde olduğu
- **GIVEN** bir yazı kullanıcının `Tatil` listesinde vardır, `İş` listesinde yoktur
- **WHEN** kullanıcı `GET /api/user/lists?article=<slug>` çağırır
- **THEN** `Tatil` listesinin `hasArticle` alanı `true` olur
- **AND** `İş` listesinin `hasArticle` alanı `false` olur

#### Scenario: AC-reading-lists-014 Silinen ve geri getirilen yazı
- **GIVEN** kullanıcının listesinde başka bir yazarın yazısı vardır
- **WHEN** yazar yazıyı siler, ardından geri getirir ve kullanıcı her adımdan sonra listenin yazılarını ister
- **THEN** silmeden sonra `articlesCount` alanı `0` olur
- **AND** geri getirmeden sonra `articles` alanında yazı bulunur

### Requirement: Listeler yalnızca sahibinindir
Liste istekleri token yoksa ya da geçersizse 401 döndürmelidir (SHALL). Başkasının listesine yapılan her istek, olmayan liste gibi 404 `{"errors": {"list": ["not found"]}}` almalı ve listeyi değiştirmemelidir (MUST). Paylaşım linkiyle salt okunur okuma (`list-links`) dışında hiçbir cevap başka bir kullanıcının listelerini göstermemelidir (MUST NOT).

#### Scenario: AC-reading-lists-015 Başkasının listesi
- **GIVEN** birinci kullanıcının içinde bir yazı olan `Tatil` listesi vardır
- **WHEN** ikinci kullanıcı bu listenin yazılarını ister, adını değiştirmek, yazı eklemek, yazı çıkarmak ve listeyi silmek ister
- **THEN** her cevapta HTTP status 404 döner
- **AND** her gövde `{"errors": {"list": ["not found"]}}` olur
- **AND** ikinci kullanıcının `GET /api/user/lists` cevabında `lists` alanı `[]` olur
- **AND** birinci kullanıcının listesi aynı adla ve `1` yazıyla durur

#### Scenario: AC-reading-lists-016 Token'sız istek
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user/lists` ve `POST /api/user/lists` isteklerini `Authorization` header'ı olmadan gönderir
- **THEN** iki cevapta da HTTP status 401 döner
- **AND** iki cevapta da gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-reading-lists-017 Sayı olmayan ya da çok büyük liste kimliği
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** kullanıcı `abc` ve `99999999999999999999` kimlikli listelerin yazılarını ister
- **THEN** iki cevapta da HTTP status 404 döner
- **AND** iki cevapta da gövde `{"errors": {"list": ["not found"]}}` olur

### Requirement: Makale sayfasında listeye ekleme
Web uygulaması, yayımlanmış yazının `İşlemler` çubuğunda `Listeye Ekle` düğmesi göstermelidir (SHALL). Oturumlu kullanıcıya açılan panel her listeyi adıyla bir onay kutusu olarak ve `Yeni liste adı` alanını `Oluştur` düğmesiyle sunmalıdır (MUST). Oturumsuz ziyaretçi basınca `/login` açılmalıdır (MUST). Başarısız istekte kutu eski hâline dönmeli ve hata görünmelidir (MUST).

#### Scenario: AC-reading-lists-018 Panelden ekleme ve çıkarma
- **GIVEN** `Tatil` ve `İş` listeleri olan oturumlu kullanıcı başka bir yazarın yazısının sayfasındadır
- **WHEN** `Listeye Ekle` düğmesine basıp `Tatil` ve `İş` kutularını işaretler, ardından `İş` kutusunun işaretini kaldırır
- **THEN** sayfa yenilenip panel yeniden açıldığında `Tatil` kutusu işaretlidir
- **AND** `İş` kutusu işaretli değildir

#### Scenario: AC-reading-lists-019 Panelden yeni liste açma
- **GIVEN** hiç listesi olmayan yazar kendi yayımlanmış yazısının sayfasındadır
- **WHEN** `Listeye Ekle` düğmesine basar, `Yeni liste adı` alanına `Tatil` yazıp `Oluştur` düğmesine basar
- **THEN** panelde işaretli bir `Tatil` kutusu görünür
- **AND** kullanıcının `GET /api/user/lists` cevabında `Tatil` listesinin `articlesCount` değeri `1` olur

#### Scenario: AC-reading-lists-020 Oturumsuz ziyaretçi
- **GIVEN** oturumsuz ziyaretçi bir yazının sayfasındadır
- **WHEN** `Listeye Ekle` düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-reading-lists-021 Hatalı ad ve başarısız istek
- **GIVEN** `Tatil` listesi olan kullanıcı panelı açmıştır ve listeye ekleme isteği 500 döner
- **WHEN** `Tatil` kutusunu işaretler, ardından `Yeni liste adı` alanına `tatil` yazıp `Oluştur` düğmesine basar
- **THEN** kutuyu işaretledikten sonra `İstek tamamlanamadı` metni görünür
- **AND** `Tatil` kutusu işaretsizdir
- **AND** `Oluştur` sonrasında `Liste adı zaten kullanılıyor` metni görünür

#### Scenario: AC-reading-lists-022 Telefonda düğme ve panel ekrana sığar
- **GIVEN** 50 karakterlik boşluksuz adlı bir listesi olan kullanıcı, okuma listesine eklediği bir yazının sayfasını 360x740 px görünümde açmıştır
- **WHEN** `Listeye Ekle` düğmesine basar
- **THEN** `İşlemler` çubuğundaki bütün butonlar görünüm alanının içindedir
- **AND** panelin onay kutusu, `Yeni liste adı` alanı ve `Oluştur` düğmesi görünüm alanının içindedir

### Requirement: Listelerim sayfası
Web uygulaması, `Okuma Listesi` sayfasında `/lists` adresine giden `Listelerim` linkini göstermelidir (SHALL). `/lists` sayfası her listeyi adı ve `<N> yazı` sayısıyla, listenin sayfasına giden link olarak göstermeli ve yeni liste açtırmalıdır (MUST). Liste yoksa `.empty-feed-message` görünmeli, oturumsuz ziyaretçi `/login` sayfasına yönlendirilmelidir (MUST).

#### Scenario: AC-reading-lists-023 Okuma listesinden Listelerim'e
- **GIVEN** hiç listesi olmayan oturumlu kullanıcı `/reading-list` sayfasındadır
- **WHEN** `Listelerim` linkine tıklar
- **THEN** adres `/lists` olur
- **AND** `.empty-feed-message` metni `Henüz listeniz yok.` olur

#### Scenario: AC-reading-lists-024 Listelerim sayfasında liste açma
- **GIVEN** oturumlu kullanıcı `/lists` sayfasındadır
- **WHEN** `Yeni liste adı` alanına `İş` yazıp `Oluştur` düğmesine basar
- **THEN** sayfada `İş` metinli bir link görünür
- **AND** yanında `0 yazı` metni görünür

#### Scenario: AC-reading-lists-025 Oturumsuz ziyaretçi
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/lists` adresini açar
- **THEN** adres `/login` olur

### Requirement: Liste sayfası
`/lists/:id` sayfası liste adını başlık yapmalı, yazılarını son eklenen üstte, sayfa başına 20 `.article-preview` kartıyla ve her kartta `Listeden Çıkar` düğmesiyle göstermelidir (SHALL). `Adını Değiştir` ve onay isteyen `Listeyi Sil` düğmeleri bulunmalıdır (MUST). Kullanıcının olmayan liste adresi `Sayfa bulunamadı` ekranını göstermelidir (MUST).

#### Scenario: AC-reading-lists-026 Listeyi açıp yazı çıkarma
- **GIVEN** kullanıcı `Tatil` listesine sırayla `A` ve `B` yazılarını eklemiştir
- **WHEN** `/lists` sayfasında `Tatil` linkine tıklar ve `B` kartındaki `Listeden Çıkar` düğmesine basar
- **THEN** başlık `Tatil` olur
- **AND** yalnızca `A` yazısının kartı görünür
- **AND** sayfa yenilendikten sonra da yalnızca `A` yazısının kartı görünür

#### Scenario: AC-reading-lists-027 Sayfadan ad değiştirme
- **GIVEN** kullanıcı `Tatil` listesinin sayfasındadır
- **WHEN** `Adını Değiştir` düğmesine basar, `Liste adı` alanına `Gezi` yazıp `Kaydet` düğmesine basar
- **THEN** başlık `Gezi` olur
- **AND** `/lists` sayfasında `Gezi` linki görünür

#### Scenario: AC-reading-lists-028 Sayfadan liste silme
- **GIVEN** kullanıcı içinde yazı olan `Tatil` listesinin sayfasındadır
- **WHEN** `Listeyi Sil` düğmesine basıp `Vazgeç` der, ardından yeniden basıp onay penceresindeki `Listeyi Sil` düğmesine basar
- **THEN** `Vazgeç` sonrasında başlık `Tatil` olarak kalır
- **AND** onaydan sonra adres `/lists` olur
- **AND** `Tatil` linki görünmez

#### Scenario: AC-reading-lists-029 Boş liste ve ikinci sayfa
- **GIVEN** kullanıcının boş bir listesi ve 21 yazı eklenmiş bir listesi vardır
- **WHEN** boş listenin sayfasını açar, ardından dolu listenin sayfasında `.pagination` içinde `2` düğmesine tıklar
- **THEN** boş listede `.empty-feed-message` metni `Bu listede yazı yok.` olur
- **AND** ikinci sayfada yalnızca ilk eklenen yazının kartı görünür

#### Scenario: AC-reading-lists-030 Başkasının liste adresi
- **GIVEN** birinci kullanıcının `Tatil` listesi vardır ve ikinci kullanıcı giriş yapmıştır
- **WHEN** ikinci kullanıcı listenin `/lists/<id>` adresini açar
- **THEN** `.not-found-page` içinde `Sayfa bulunamadı` metni görünür
- **AND** sayfada `Tatil` metni görünmez
