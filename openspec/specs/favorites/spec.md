# favorites Specification

## Purpose

Oturumlu kullanıcının makaleleri favorilerine ekleyip çıkarmasını ve herkesin favori sayısını ve bir kullanıcının favori makalelerini API ve web uygulaması üzerinden görmesini tanımlar.

## Requirements

### Requirement: Favoriye ekleme ve çıkarma
Sistem, geçerli token taşıyan `POST /api/articles/:slug/favorite` isteğiyle makaleyi kullanıcının favorilerine eklemeli, `DELETE` isteğiyle çıkarmalı ve ikisinde de 200 ile `body` dahil güncel Article döndürmelidir (SHALL). Tekrarlanan istekler aynı sonucu vermeli ve `favoritesCount` değerini yeniden değiştirmemelidir (MUST). Yazar kendi makalesini de favorilerine ekleyebilmelidir (MUST). Favoriye ekleme ve çıkarma makalenin `updatedAt` değerini değiştirmemelidir (MUST NOT).

#### Scenario: AC-favorites-001 Makaleyi favoriye ekleme
- **GIVEN** bir kullanıcı giriş yapmıştır ve başka bir yazarın hiç favorilenmemiş bir makalesi vardır
- **WHEN** istemci `POST /api/articles/<slug>/favorite` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.slug` alanı `<slug>` olur
- **AND** `article.body` alanı makalenin gövdesidir
- **AND** `article.favorited` alanı `true` olur
- **AND** `article.favoritesCount` alanı `1` olur
- **AND** `article.updatedAt` alanı önceki değeridir

#### Scenario: AC-favorites-002 Aynı makaleyi iki kez ekleme
- **GIVEN** kullanıcı bir makaleyi favorilerine eklemiştir ve `favoritesCount` değeri `1` olmuştur
- **WHEN** istemci `POST /api/articles/<slug>/favorite` isteğini yeniden gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.favorited` alanı `true` olur
- **AND** `article.favoritesCount` alanı `1` olur

#### Scenario: AC-favorites-003 Favoriden çıkarma
- **GIVEN** kullanıcı bir makaleyi favorilerine eklemiştir
- **WHEN** istemci `DELETE /api/articles/<slug>/favorite` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.favorited` alanı `false` olur
- **AND** `article.favoritesCount` alanı `0` olur

#### Scenario: AC-favorites-004 Favoride olmayan makaleyi çıkarma
- **GIVEN** bir makale yalnızca başka bir kullanıcının favorilerindedir
- **WHEN** kullanıcı `DELETE /api/articles/<slug>/favorite` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.favorited` alanı `false` olur
- **AND** `article.favoritesCount` alanı `1` olur

#### Scenario: AC-favorites-005 Yazar kendi makalesini favoriye ekler
- **GIVEN** yazarın hiç favorilenmemiş bir makalesi vardır
- **WHEN** yazar `POST /api/articles/<slug>/favorite` çağırır
- **THEN** HTTP status 200 döner
- **AND** `article.favorited` alanı `true` olur
- **AND** `article.favoritesCount` alanı `1` olur

### Requirement: Favori isteği kontrolleri
Sistem, `POST` ve `DELETE /api/articles/:slug/favorite` isteklerinde token yoksa ya da geçersizse 401, makale yoksa 404 döndürmelidir (SHALL). Kimlik kontrolü makale kontrolünden önce yapılmalıdır (MUST).

#### Scenario: AC-favorites-006 Oturumsuz ekleme
- **GIVEN** bir makale vardır
- **WHEN** istemci `POST /api/articles/<slug>/favorite` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** `GET /api/articles/<slug>` cevabında `article.favoritesCount` alanı `0` olur

#### Scenario: AC-favorites-007 Oturumsuz çıkarma
- **GIVEN** bir makale bir kullanıcının favorilerindedir
- **WHEN** istemci `DELETE /api/articles/<slug>/favorite` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur
- **AND** `GET /api/articles/<slug>` cevabında `article.favoritesCount` alanı `1` olur

#### Scenario: AC-favorites-008 Geçersiz token ile ekleme
- **GIVEN** bir makale vardır
- **WHEN** istemci `POST /api/articles/<slug>/favorite` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-favorites-009 Olmayan makaleyi ekleme
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/articles/no-such-article/favorite` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-favorites-010 Olmayan makaleyi çıkarma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `DELETE /api/articles/no-such-article/favorite` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"article": ["not found"]}}` olur

#### Scenario: AC-favorites-011 Oturumsuz istekte kimlik kontrolü önce gelir
- **GIVEN** `no-such-article` slug'lı bir makale yoktur
- **WHEN** istemci `POST /api/articles/no-such-article/favorite` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner

### Requirement: Makale cevaplarında favori alanları
Sistem, Article döndüren bütün cevaplarda (tek makale, liste, güncelleme ve favori istekleri) `favoritesCount` alanında makaleyi favorilerine eklemiş kullanıcı sayısını döndürmelidir (SHALL). `favorited`, yalnızca geçerli token'ın sahibi makaleyi favorilerine eklemişse `true` olmalıdır (MUST). Token yoksa ya da geçersizse okuma istekleri 200 ve `favorited: false` döndürmelidir (MUST).

#### Scenario: AC-favorites-012 favoritesCount bütün kullanıcıların toplamıdır
- **GIVEN** birinci kullanıcı bir makaleyi favorilerine eklemiştir
- **WHEN** ikinci kullanıcı `POST /api/articles/<slug>/favorite` çağırır
- **THEN** `article.favoritesCount` alanı `2` olur
- **AND** `article.favorited` alanı `true` olur

#### Scenario: AC-favorites-013 favorited isteği yapan kullanıcıya göredir
- **GIVEN** yalnızca birinci kullanıcı bir makaleyi favorilerine eklemiştir
- **WHEN** ikinci kullanıcı kendi token'ı ile `GET /api/articles/<slug>` çağırır
- **THEN** `article.favorited` alanı `false` olur
- **AND** `article.favoritesCount` alanı `1` olur

#### Scenario: AC-favorites-014 Tek makale ve liste cevabı tutarlıdır
- **GIVEN** kullanıcı yeni `t` etiketli iki makaleden yalnızca birini favorilerine eklemiştir
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles?tag=<t>` ve favorilenen makale için `GET /api/articles/<slug>` çağırır
- **THEN** iki cevapta da favorilenen makalenin `favorited` alanı `true` olur
- **AND** iki cevapta da favorilenen makalenin `favoritesCount` alanı `1` olur
- **AND** listede öteki makalenin `favorited` alanı `false` olur
- **AND** listede öteki makalenin `favoritesCount` alanı `0` olur

#### Scenario: AC-favorites-015 Oturumsuz ve geçersiz token ile okuma
- **GIVEN** bir makale bir kullanıcının favorilerindedir
- **WHEN** istemci `GET /api/articles/<slug>` isteğini `Authorization` header'ı olmadan ya da `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.favorited` alanı `false` olur
- **AND** `article.favoritesCount` alanı `1` olur

#### Scenario: AC-favorites-016 Güncelleme cevabında favori alanları
- **GIVEN** yazar kendi makalesini favorilerine eklemiştir
- **WHEN** yazar `PUT /api/articles/<slug>` isteğiyle gövdeyi günceller
- **THEN** `article.favorited` alanı `true` olur
- **AND** `article.favoritesCount` alanı `1` olur

#### Scenario: AC-favorites-017 Favorilenmiş makale silinebilir
- **GIVEN** yazarın makalesi bir kullanıcının favorilerindedir
- **WHEN** yazar `DELETE /api/articles/<slug>` çağırır
- **THEN** HTTP status 204 döner
- **AND** `GET /api/articles?favorited=<username>` cevabında `articlesCount` alanı `0` olur

### Requirement: Kullanıcının favorilerini listeleme
Sistem, `GET /api/articles` isteğinde `favorited` parametresiyle yalnızca o username'in favorilerine eklediği makaleleri oturum istemeden döndürmelidir (SHALL). Eşleşme birebir ve büyük/küçük harfe duyarlı olmalı, eşleşen kullanıcı yoksa (boş değer dahil) liste boş dönmelidir (MUST). Sıra makalenin `createdAt` değerine göre en yeniden eskiye olmalı; `tag`, `author`, `limit`, `offset` ve `articlesCount` kuralları birlikte uygulanmalıdır (MUST).

#### Scenario: AC-favorites-018 Favori listesi
- **GIVEN** yazar sırayla `A`, `B`, `C` makalelerini yayımlamış, yeni bir kullanıcı önce `B` sonra `A` makalesini favorilerine eklemiştir
- **WHEN** istemci `GET /api/articles?favorited=<username>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `B`, `A` olur
- **AND** `articlesCount` alanı `2` olur
- **AND** her makalede `favorited` alanı `false` olur
- **AND** her makalede `favoritesCount` alanı `1` olur

#### Scenario: AC-favorites-019 favorited alanı listeyi isteyene göredir
- **GIVEN** birinci kullanıcı `A` ve `B` makalelerini, ikinci kullanıcı yalnızca `A` makalesini favorilerine eklemiştir
- **WHEN** ikinci kullanıcı kendi token'ı ile `GET /api/articles?favorited=<birinci kullanıcı>` çağırır
- **THEN** `A` makalesinde `favorited` alanı `true` olur
- **AND** `B` makalesinde `favorited` alanı `false` olur

#### Scenario: AC-favorites-020 Favorisi olmayan ya da var olmayan kullanıcı
- **GIVEN** yeni bir kullanıcının hiç favorisi yoktur ve `nobody-<benzersiz>` username'li bir kullanıcı yoktur
- **WHEN** istemci `GET /api/articles?favorited=` parametresine bu iki username'den birini vererek çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

#### Scenario: AC-favorites-021 favorited ve author birlikte
- **GIVEN** kullanıcı iki farklı yazarın birer makalesini favorilerine eklemiştir
- **WHEN** istemci `GET /api/articles?favorited=<username>&author=<ilk yazar>` çağırır
- **THEN** `articles` alanında yalnızca ilk yazarın makalesi döner
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-favorites-022 Favori listesi sayfalanır
- **GIVEN** kullanıcının favorilerinde sırayla yayımlanmış `A`, `B`, `C` makaleleri vardır
- **WHEN** istemci `GET /api/articles?favorited=<username>&limit=1&offset=1` çağırır
- **THEN** `articles` alanındaki tek makalenin başlığı `B` olur
- **AND** `articlesCount` alanı `3` olur

### Requirement: Makale kartında favori düğmesi
Web uygulaması, her `.article-preview` kartında favori sayısını gösteren bir favori düğmesi sunmalıdır (SHALL). Düğme favorilenmemişken `.btn-outline-primary`, favorilenmişken `.btn-primary` class'ını taşımalı ve basıldığında sayfayı yenilemeden durumu ve sayıyı değiştirmelidir (MUST). Oturumsuz ziyaretçi düğmeye basınca `/login` sayfasına gitmelidir (MUST). İstek başarısız olursa düğme ve sayı değişmemeli ve `İstek tamamlanamadı` metni görünmelidir (MUST).

#### Scenario: AC-favorites-023 Karttan favoriye ekleme
- **GIVEN** oturumlu kullanıcı hiç favorilenmemiş bir makalenin kartını görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** düğme `.btn-primary` class'ını taşır
- **AND** düğmede `1` sayısı görünür
- **AND** sayfa yenilendikten sonra düğme `.btn-primary` class'ını taşır

#### Scenario: AC-favorites-024 Karttan favoriden çıkarma
- **GIVEN** oturumlu kullanıcı yalnızca kendisinin favorilediği bir makalenin kartını görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** düğme `.btn-outline-primary` class'ını taşır
- **AND** düğmede `0` sayısı görünür
- **AND** kullanıcının token'ı ile `GET /api/articles/<slug>` cevabında `article.favorited` alanı `false` olur

#### Scenario: AC-favorites-025 Oturumsuz ziyaretçi karttaki düğmeye basar
- **GIVEN** oturumsuz ziyaretçi bir makale kartı görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-favorites-026 Favori isteği başarısız olur
- **GIVEN** oturumlu kullanıcı hiç favorilenmemiş bir makalenin kartını görmektedir ve favori isteği 500 döner
- **WHEN** karttaki favori düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** düğme `.btn-outline-primary` class'ını taşır
- **AND** düğmede `0` sayısı görünür

### Requirement: Makale sayfasında favori düğmesi
Web uygulaması, `/article/:slug` sayfasında yazar olmayan ziyaretçi ve kullanıcıya favori sayısını gösteren `Favorilere Ekle` ya da `Favorilerden Çıkar` düğmesini sunmalıdır (SHALL). Düğme favorilenmemişken `.btn-outline-primary`, favorilenmişken `.btn-primary` class'ını taşımalı ve basıldığında sayfayı yenilemeden metni, class'ı ve sayıyı değiştirmelidir (MUST). Oturumsuz ziyaretçi düğmeye basınca `/login` sayfasına gitmelidir (MUST).

#### Scenario: AC-favorites-027 Makale sayfasından favoriye ekleme
- **GIVEN** oturumlu kullanıcı hiç favorilenmemiş bir makalenin sayfasındadır
- **WHEN** `Favorilere Ekle` düğmesine basar
- **THEN** `Favorilerden Çıkar` düğmesi görünür
- **AND** düğme `.btn-primary` class'ını taşır
- **AND** düğmede `1` sayısı görünür
- **AND** sayfa yenilendikten sonra `Favorilerden Çıkar` düğmesi görünür

#### Scenario: AC-favorites-028 Makale sayfasından favoriden çıkarma
- **GIVEN** oturumlu kullanıcı yalnızca kendisinin favorilediği bir makalenin sayfasındadır
- **WHEN** `Favorilerden Çıkar` düğmesine basar
- **THEN** `Favorilere Ekle` düğmesi görünür
- **AND** düğme `.btn-outline-primary` class'ını taşır
- **AND** düğmede `0` sayısı görünür

#### Scenario: AC-favorites-029 Oturumsuz ziyaretçi makale sayfasındaki düğmeye basar
- **GIVEN** oturumsuz ziyaretçi bir makale sayfasındadır
- **WHEN** `Favorilere Ekle` düğmesine basar
- **THEN** adres `/login` olur

### Requirement: Yazara favori düğmesi gösterilmemesi
Web uygulaması, `/article/:slug` sayfasında makalenin yazarına favori düğmesi göstermemelidir (MUST NOT).

#### Scenario: AC-favorites-030 Yazar kendi makalesinde favori düğmesi görmez
- **GIVEN** yazar giriş yapmıştır
- **WHEN** kendi makalesinin sayfasını açar
- **THEN** sayfada `Favorilere Ekle` metinli düğme bulunmaz
- **AND** sayfada `Favorilerden Çıkar` metinli düğme bulunmaz

### Requirement: Profilde favori makaleler
Web uygulaması, profil sayfasında `Makaleler` sekmesinin yanında `/profile/:username/favorites` adresine giden `Favori Makaleler` sekmesini sunmalıdır (SHALL). Bu adres oturum istemeden aynı profil bilgisini ve kullanıcının favori makalelerini en yeniden eskiye `.article-preview` kartlarıyla, sayfa başına 20 makaleyle sayfalayarak göstermelidir (MUST). Favori yoksa `.empty-feed-message`, kullanıcı yoksa `Profil bulunamadı` gösterilmelidir (MUST).

#### Scenario: AC-favorites-031 Favori sekmesi
- **GIVEN** bir kullanıcının kendi yazdığı bir makalesi ve favorilerine eklediği başka bir yazarın bir makalesi vardır
- **WHEN** oturumsuz ziyaretçi `/profile/<username>` sayfasında `Favori Makaleler` linkine tıklar
- **THEN** adres `/profile/<username>/favorites` olur
- **AND** `Favori Makaleler` linki `active` class'ını taşır
- **AND** `Makaleler` linki `active` class'ını taşımaz
- **AND** `.user-info` içinde kullanıcının username'i görünür
- **AND** sayfada yalnızca favorilenen makalenin `.article-preview` kartı görünür

#### Scenario: AC-favorites-032 Favorisi olmayan kullanıcının favori sayfası
- **GIVEN** hiç favorisi olmayan bir kullanıcı vardır
- **WHEN** ziyaretçi `/profile/<username>/favorites` adresini açar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.article-preview` öğesi bulunmaz

#### Scenario: AC-favorites-033 Olmayan kullanıcının favori sayfası
- **GIVEN** `nobody-<benzersiz>` username'li bir kullanıcı yoktur
- **WHEN** ziyaretçi `/profile/nobody-<benzersiz>/favorites` adresini açar
- **THEN** sayfada `Profil bulunamadı` metni görünür

#### Scenario: AC-favorites-034 Favori sayfasında ikinci sayfa
- **GIVEN** kullanıcının 21 favori makalesi vardır ve ziyaretçi `/profile/<username>/favorites` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/profile/<username>/favorites?page=2` olur
- **AND** sayfada yalnızca en eski favori makalenin kartı görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır

### Requirement: Karttaki favori düğmesinde kalp
Makale kartındaki favori düğmesi, makale sayfasındaki kalp simgesini sayının yanında göstermeli; favorilenmişken kalbin içi dolu olmalıdır (SHALL). Erişilebilir adı `Favorilere Ekle (<sayı>)` ya da `Favorilerden Çıkar (<sayı>)` olmalıdır (MUST). Görünen yazısı yalnızca sayı olmalıdır (MUST).

#### Scenario: AC-favorites-035 Kartta kalp ve sayı
- **GIVEN** bir makaleyi başka bir kullanıcı favorilemiştir ve giriş yapmış kullanıcı yazarın profilinde makalenin kartını görmektedir
- **WHEN** karttaki favori düğmesine basar
- **THEN** basmadan önce düğmede içi boş bir kalp simgesi ve `1` görünür
- **AND** basmadan önce düğmenin erişilebilir adı `Favorilere Ekle (1)` olur
- **AND** bastıktan sonra düğmede içi dolu bir kalp simgesi ve `2` görünür
- **AND** bastıktan sonra düğmenin erişilebilir adı `Favorilerden Çıkar (2)` olur

### Requirement: Karttaki favori düğmesinin genişliği
Web uygulaması, makale kartındaki favori düğmesini en az yüksekliği kadar geniş göstermelidir (SHALL). Düğmenin yüksekliği en az 44 px kalmalıdır (MUST).

#### Scenario: AC-favorites-036 Ana sayfa kartında düğme dar değildir
- **GIVEN** favorisi olmayan yayımlanmış bir makale ana sayfadaki listededir
- **WHEN** ziyaretçi ana sayfayı 360 px ve 1280 px genişlikte ayrı ayrı açar
- **THEN** iki genişlikte de makale kartlarındaki her favori düğmesinin genişliği yüksekliğinden küçük değildir
- **AND** her düğmenin yüksekliği en az 44 px'tir

#### Scenario: AC-favorites-037 Profil ve okuma listesinde düğme dar değildir
- **GIVEN** giriş yapmış kullanıcı, favorisi olmayan yayımlanmış bir makaleyi okuma listesine eklemiştir
- **WHEN** yazarın profil sayfasını ve kendi okuma listesini 360 px ve 1280 px genişlikte ayrı ayrı açar
- **THEN** iki sayfada ve iki genişlikte de makalenin favori düğmesinin genişliği yüksekliğinden küçük değildir
- **AND** her düğmenin yüksekliği en az 44 px'tir
