## MODIFIED Requirements

### Requirement: Dar ekranda sayfa linkleri alttaki menüdedir
Web uygulaması, 900 px'ten dar ekranda sayfa linklerini ekranın altına sabit bir çubukta, 900 px ve üstünde üstte göstermelidir (SHALL). Marka, `Ayarlar` linki ve `Koyu tema` butonu her genişlikte üstte kalmalıdır (MUST). Her link ve buton sayfada en çok bir kez bulunmalıdır (MUST). Alt çubuğun gizlendiği durumlar ayrı gereksinimlerdedir.

#### Scenario: AC-responsive-layout-001 Telefonda oturumlu kullanıcının menüsü
- **GIVEN** kullanıcı giriş yapmıştır ve ekran 360x740 px'tir
- **WHEN** `/` adresini açar
- **THEN** `Ana Sayfa`, `Listem`, `Yeni Makale`, `Bildirimler` ve `Profil` linkleri ekranın alt kenarına bitişik tek bir sırada, tamamen ekranın içinde görünür
- **AND** bu linklerin her birinde adı yazılıdır ve adının üstünde bir simge ya da avatar vardır
- **AND** bu linklerin her birinin yüksekliği en az 44 px'tir
- **AND** `.navbar-brand`, `Ayarlar` linki ve `Koyu tema` butonu ekranın üst kısmında, tamamen ekranın içinde görünür

#### Scenario: AC-responsive-layout-002 Telefonda oturumsuz ziyaretçinin menüsü
- **GIVEN** `localStorage`'da `jwtToken` yoktur ve ekran 360x740 px'tir
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `Ana Sayfa`, `Giriş Yap` ve `Kayıt Ol` linkleri ekranın alt kenarına bitişik tek bir sırada, tamamen ekranın içinde görünür
- **AND** `.navbar-brand` ve `Koyu tema` butonu ekranın üst kısmında görünür

#### Scenario: AC-responsive-layout-004 Menünün yeri 900 px'te değişir
- **GIVEN** kullanıcı giriş yapmıştır ve `/` sayfasındadır
- **WHEN** ekran genişliği önce 899 px, sonra 900 px yapılır
- **THEN** 899 px'te `Ana Sayfa` linki ekranın alt kenarındadır
- **AND** 900 px'te `Ana Sayfa` linki ekranın üst kısmındadır
- **AND** her iki genişlikte `.navbar` içinde `/` adresine giden `Ana Sayfa` adlı tek bir link vardır

#### Scenario: AC-responsive-layout-005 Alt menüde okunmamış bildirim sayısı
- **GIVEN** giriş yapmış kullanıcının 2 okunmamış bildirimi vardır ve ekran 360x740 px'tir
- **WHEN** `/` adresini açar
- **THEN** alt menüdeki `Bildirimler` linkinde `.notification-count` öğesi `2` metniyle, tamamen ekranın içinde görünür

#### Scenario: AC-responsive-layout-006 Çok uzun username menüyü taşırmaz
- **GIVEN** giriş yapmış kullanıcının username'i 100 karakterlik boşluksuz bir metindir
- **WHEN** `/` adresini sırayla 360 px ve 900 px genişlikte açar
- **THEN** iki genişlikte de `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** iki genişlikte de menüdeki her link ve `Koyu tema` butonu yatayda tamamen ekranın içindedir

### Requirement: Makale ve editör sayfalarında alt menü yoktur
900 px'ten dar ekranda `/article/<slug>`, `/editor` ve `/editor/<slug>` sayfalarında alttaki menü, hangi yöne kaydırılırsa kaydırılsın görünmemelidir (MUST NOT). Marka, `Ayarlar` linki ve `Koyu tema` butonu bu sayfalarda da üstte kalmalıdır (MUST).

#### Scenario: AC-responsive-layout-013 Telefonda makale okurken menü yoktur
- **GIVEN** giriş yapmış kullanıcı ve ekrandan uzun bir makale vardır, ekran 360x740 px'tir
- **WHEN** makale sayfasını açar, 600 px aşağı ve ardından 100 px yukarı kaydırır
- **THEN** açılışta ve her iki kaydırmadan sonra `.navbar` içindeki `Ana Sayfa`, `Listem`, `Yeni Makale`, `Bildirimler` ve `Profil` linkleri ekranda görünmez
- **AND** sayfa en üstteyken `.navbar-brand`, `Ayarlar` linki ve `Koyu tema` butonu görünür

#### Scenario: AC-responsive-layout-014 Telefonda yazı yazarken menü yoktur
- **GIVEN** giriş yapmış kullanıcının bir makalesi vardır ve ekran 360x740 px'tir
- **WHEN** `/editor` ve `/editor/<slug>` adreslerini açar, her birinde en alta ve ardından 100 px yukarı kaydırır
- **THEN** iki sayfada da hiçbir anda `.navbar` içindeki `Ana Sayfa`, `Listem`, `Yeni Makale`, `Bildirimler` ve `Profil` linkleri ekranda görünmez

#### Scenario: AC-responsive-layout-015 Geniş ekranda makale ve editörde menü üsttedir
- **GIVEN** giriş yapmış kullanıcı ve bir makale vardır, ekran 900 px genişliktedir
- **WHEN** makale sayfasını ve `/editor` adresini açar
- **THEN** iki sayfada da `Ana Sayfa` linki ekranın üst kısmında görünür

#### Scenario: AC-responsive-layout-016 Makaleden markayla ana sayfaya dönüş
- **GIVEN** ziyaretçi 360x740 px ekranda bir makale sayfasındadır
- **WHEN** `.navbar-brand` linkine basar
- **THEN** adres `/` olur
- **AND** `Ana Sayfa` linki ekranın alt kenarındaki çubukta görünür

## ADDED Requirements

### Requirement: Alt menüde okuma listesi linkinin adı Listem'dir
Web uygulaması, 900 px'ten dar ekranda menüdeki okuma listesi linkinde `Listem` yazmalıdır (SHALL); linkin erişilebilir adı da `Listem` olmalıdır (MUST). 900 px ve üstünde link `Okuma Listesi` yazmaya devam etmelidir (MUST).

#### Scenario: AC-responsive-layout-021 Telefonda Listem okuma listesini açar
- **GIVEN** kullanıcı giriş yapmıştır ve ekran 360x740 px'tir
- **WHEN** `/` adresini açar ve alt menüdeki `Listem` linkine basar
- **THEN** adres `/reading-list` olur
- **AND** sayfa başlığı `Okuma Listesi` olarak görünür
- **AND** ekran 900 px genişliğe getirilince menüdeki aynı linkte `Okuma Listesi` yazar

### Requirement: Alt menüdeki yazılar ve simgeler aynı hizadadır
Web uygulaması, 360 px ile 899 px arasındaki ekranda alt menüdeki her link adını tek satırda, bütün adları ve bütün simgeleri kendi aralarında aynı yükseklikte göstermelidir (SHALL).

#### Scenario: AC-responsive-layout-022 Telefonda alt menü hizası
- **GIVEN** giriş yapmış kullanıcının okunmamış bildirimi vardır ve ekran 360x740 px'tir
- **WHEN** `/` adresini açar
- **THEN** alt menüdeki beş link adının her biri tek satırdır
- **AND** beş link adının üst kenarları arasındaki fark en çok 1 px'tir
- **AND** simgelerin ve avatarın dikey orta noktaları arasındaki fark en çok 1 px'tir

### Requirement: Bildirim sayısı menü hizasını bozmaz
Okunmamış bildirim sayısı görünürken `Bildirimler` yazısı, menüdeki öteki link yazılarıyla her ekran genişliğinde aynı yükseklikte kalmalıdır (SHALL).

#### Scenario: AC-responsive-layout-023 Sayı varken Bildirimler yazısı kaymaz
- **GIVEN** giriş yapmış kullanıcının 2 okunmamış bildirimi vardır
- **WHEN** `/` adresini sırayla 360 px ve 1280 px genişlikte açar
- **THEN** iki genişlikte de `.notification-count` öğesi `2` metniyle görünür
- **AND** iki genişlikte de `Bildirimler` yazısının üst kenarı `Ana Sayfa` yazısının üst kenarından en çok 1 px farklıdır

### Requirement: Ana sayfa sekmeleri telefonda tek satırdadır
900 px'ten dar ekranda ana sayfa sekmeleri tek satırda durmalıdır (SHALL). Sığmazsa yalnızca sekme satırı yana kaymalı, sayfa kaymamalı ve seçili sekme açılışta görünür olmalıdır (MUST). 544 px'ten dar ekranda ilk sekmenin yazısı logoyla aynı yerden başlamalıdır (MUST).

#### Scenario: AC-responsive-layout-024 Üç sekme tek satırdadır
- **GIVEN** kullanıcı giriş yapmıştır ve ekran 360x740 px'tir
- **WHEN** `/` adresini açar
- **THEN** `Akışım`, `Genel Akış` ve `En Beğenilenler` sekme yazılarının üst kenarları arasındaki fark en çok 1 px'tir
- **AND** her sekme yazısı tek satırdır
- **AND** `Akışım` yazısının sol kenarı ile `.navbar-brand` sol kenarı arasındaki fark en çok 1 px olur
- **AND** `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz

#### Scenario: AC-responsive-layout-025 Uzun etiket sekmesi yalnızca satırı kaydırır
- **GIVEN** 80 karakterlik boşluksuz etiketi olan bir makale vardır, kullanıcı giriş yapmıştır ve ekran 360x740 px'tir
- **WHEN** etiketin `/tag/<etiket>` adresini açar
- **THEN** dört sekme tek satırdadır
- **AND** seçili etiket sekmesinin en az bir kısmı ekranın içinde görünür
- **AND** sekme satırı kendi içinde yana kaydırılabilir
- **AND** `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
