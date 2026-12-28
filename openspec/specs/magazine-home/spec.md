# magazine-home Specification

## Purpose

Ana sayfadaki akış sekmelerinin ilk sayfasının dergi gibi açılmasını tanımlar: bir manşet, üç kart ve ardından liste.

## Requirements

### Requirement: Manşet sayfadaki en çok beğenilen makaledir
Web uygulaması, ana sayfa sekmelerinin (`Genel Akış`, `Akışım`, `En Beğenilenler`) ilk sayfasında, o sayfadaki makalelerden `favoritesCount` değeri en büyük olanı `.lead-article` olarak en üstte göstermelidir (SHALL). Eşitlikte `createdAt` değeri en yeni olan seçilmelidir (MUST). Sayfadaki favori işlemi, liste yeniden yüklenmeden manşeti değiştirmemelidir (MUST NOT).

#### Scenario: AC-magazine-home-013 En çok beğenilen manşet olur
- **GIVEN** kullanıcının takip ettiği yeni bir yazar sırayla `A`, `B`, `C`, `D`, `E` makalelerini yayımlamıştır; `B` iki, `D` bir kez favorilenmiştir
- **WHEN** kullanıcı `/?feed=following` adresini açar
- **THEN** `.lead-article` başlığı `B` olur
- **AND** `.card-article` başlıkları sırasıyla `E`, `D`, `C` olur
- **AND** iki class'ı da taşımayan tek `.article-preview` kartının başlığı `A` olur

#### Scenario: AC-magazine-home-014 Beğeni eşitse yenisi manşet olur
- **GIVEN** kullanıcının takip ettiği yeni bir yazar sırayla `A`, `B`, `C`, `D`, `E` makalelerini yayımlamıştır; `B` ve `D` birer kez favorilenmiştir
- **WHEN** kullanıcı `/?feed=following` adresini açar
- **THEN** `.lead-article` başlığı `D` olur
- **AND** `.card-article` başlıkları sırasıyla `E`, `C`, `B` olur

#### Scenario: AC-magazine-home-015 Manşet yalnızca ilk sayfadan seçilir
- **GIVEN** kullanıcının takip ettiği yeni bir yazar sırayla 51 makale yayımlamış ve yalnızca ilki (en eskisi) favorilenmiştir
- **WHEN** kullanıcı `/?feed=following` adresini açar
- **THEN** `.lead-article` başlığı en son yayımlanan makalenin başlığı olur
- **AND** sayfada en eski makalenin kartı bulunmaz

#### Scenario: AC-magazine-home-016 Favorilemek manşeti hemen değiştirmez
- **GIVEN** kullanıcının takip ettiği yeni bir yazar sırayla `A`, `B`, `C`, `D`, `E` makalelerini yayımlamıştır, hiçbiri favorilenmemiştir ve kullanıcı `/?feed=following` sayfasındadır
- **WHEN** `A` kartındaki favori düğmesine basar
- **THEN** `A` kartındaki favori sayısı `1` olur
- **AND** `.lead-article` başlığı `E` olarak kalır
- **AND** sayfa yenilendikten sonra `.lead-article` başlığı `A` olur

### Requirement: Manşet, üç kart ve liste
Web uygulaması, manşet dışındaki makaleleri sekmenin sırasıyla göstermeli; sayfada toplam en az dört makale varsa bunların ilk üçünü `.card-article` yapmalıdır (SHALL). Kalanlar `.lead-article` ve `.card-article` class'larını taşımamalıdır (MUST). Manşet dahil hepsi `.article-preview` olmalıdır (MUST).

#### Scenario: AC-magazine-home-001 Genel Akış dergi gibi açılır
- **GIVEN** en az beş yayımlanmış makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** yalnızca ilk `.article-preview` `.lead-article` class'ını taşır
- **AND** yalnızca ikinci, üçüncü ve dördüncü `.article-preview` `.card-article` class'ını taşır

#### Scenario: AC-magazine-home-002 Beğeni yoksa sıra korunur
- **GIVEN** kullanıcının takip ettiği yeni bir yazar sırayla `A`, `B`, `C`, `D`, `E` makalelerini yayımlamıştır ve hiçbiri favorilenmemiştir
- **WHEN** kullanıcı `/?feed=following` adresini açar
- **THEN** `.lead-article` başlığı `E` olur
- **AND** `.card-article` başlıkları sırasıyla `D`, `C`, `B` olur
- **AND** iki class'ı da taşımayan tek `.article-preview` kartının başlığı `A` olur

#### Scenario: AC-magazine-home-003 Tek makale yalnızca manşettir
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın tek makalesi vardır
- **WHEN** kullanıcı `/?feed=following` adresini açar
- **THEN** sayfadaki tek `.article-preview` `.lead-article` class'ını taşır

#### Scenario: AC-magazine-home-004 Üç kartı dolduramayan liste
- **GIVEN** kullanıcının takip ettiği yeni bir yazar sırayla `A`, `B`, `C` makalelerini yayımlamıştır ve hiçbiri favorilenmemiştir
- **WHEN** kullanıcı `/?feed=following` adresini açar
- **THEN** `.lead-article` başlığı `C` olur
- **AND** sayfada `.card-article` öğesi bulunmaz
- **AND** manşetten sonraki kartların başlıkları sırasıyla `B`, `A` olur

#### Scenario: AC-magazine-home-005 Tam dört makale
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın dört makalesi vardır
- **WHEN** kullanıcı `/?feed=following` adresini açar
- **THEN** sayfada bir `.lead-article` ve üç `.card-article` vardır
- **AND** sayfada başka `.article-preview` öğesi bulunmaz

#### Scenario: AC-magazine-home-006 En Beğenilenlerde manşet
- **GIVEN** en az dört yayımlanmış makale vardır
- **WHEN** ziyaretçi `/?feed=popular` adresini açar
- **THEN** `.lead-article` başlığı `GET /api/articles?sort=favorites&limit=50&offset=0` cevabındaki ilk makalenin başlığı olur
- **AND** sayfada üç `.card-article` vardır

### Requirement: Manşet kendi kapak rengini taşır
Web uygulaması, `hideCovers` açık değilse, `.lead-article` zeminini o makalenin kapak renginde göstermeli (SHALL); manşetteki yazıların bu zemine WCAG kontrast oranı iki temada da en az 4.5 olmalıdır (MUST).

#### Scenario: AC-magazine-home-017 Manşet iki temada da kapak rengindedir
- **GIVEN** en az bir yayımlanmış makale vardır
- **WHEN** ziyaretçi `/` adresini önce açık, sonra koyu temada açar
- **THEN** iki temada da `.lead-article` görünen zemini içindeki `.cover` zemin rengiyle aynıdır
- **AND** iki temada da manşetin başlığı, açıklaması ve yazar adının görünen zemine kontrast oranı en az `4.5` olur

### Requirement: Düz liste gösterilen sayfalar
Web uygulaması, ana sayfa sekmelerinin ikinci ve sonraki sayfalarında, etiket sayfasında ve arama sonuçlarında makaleleri `.lead-article` ve `.card-article` olmadan düz liste olarak göstermelidir (SHALL).

#### Scenario: AC-magazine-home-007 İkinci sayfada manşet yok
- **GIVEN** en az 55 yayımlanmış makale vardır
- **WHEN** ziyaretçi `/?page=2` adresini açar
- **THEN** sayfada `.article-preview` kartları görünür
- **AND** sayfada `.lead-article` ve `.card-article` öğesi bulunmaz

#### Scenario: AC-magazine-home-008 Etiket sayfasında ve aramada manşet yok
- **GIVEN** yeni `t` etiketli, başlıklarında aynı benzersiz sözcük geçen beş makale vardır
- **WHEN** ziyaretçi `/tag/<t>` adresini, sonra `/?q=<sözcük>` adresini açar
- **THEN** iki sayfada da beş `.article-preview` kartı görünür
- **AND** iki sayfada da `.lead-article` ve `.card-article` öğesi bulunmaz

### Requirement: Dergi yerleşimi
Web uygulaması, akış sekmelerinin altında önce manşeti, onun altında kartları, onların altında listeyi göstermeli (SHALL); geniş ekranda üç kart yan yana, dar ekranda alt alta olmalıdır (MUST). Ana sayfada `.banner` bulunmamalıdır (MUST NOT). 360 px ve üstünde uzun metinler sayfayı yana kaydırmamalıdır (MUST NOT).

#### Scenario: AC-magazine-home-009 Geniş ekranda yerleşim
- **GIVEN** tarayıcı genişliği 1280 px'tir ve en az beş yayımlanmış makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** `.lead-article` `.feed-toggle` öğesinin altında ve üç `.card-article` kartının üstündedir
- **AND** üç `.card-article` kartının üst kenarı aynı hizadadır ve kartlar birbirine binmez
- **AND** listenin ilk kartı üç kartın altındadır
- **AND** `.lead-article` başlığının yazı boyutu listenin ilk kartının başlığından büyüktür

#### Scenario: AC-magazine-home-010 Dar ekranda yerleşim
- **GIVEN** tarayıcı genişliği 375 px'tir ve en az beş yayımlanmış makale vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** üç `.card-article` kartı alt alta durur
- **AND** `.lead-article` ve `.card-article` öğelerinin sağ kenarı 375 px'i aşmaz

#### Scenario: AC-magazine-home-011 Ana sayfada banner yok
- **GIVEN** yayımlanmış makaleler vardır
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** sayfada `.home-page .banner` öğesi bulunmaz

#### Scenario: AC-magazine-home-012 Manşet makaleyi açar
- **GIVEN** en az beş yayımlanmış makale vardır ve ziyaretçi `/` sayfasındadır
- **WHEN** `.lead-article` içindeki `.preview-link` linkine tıklar
- **THEN** adres manşetteki makalenin `/article/<slug>` adresi olur

#### Scenario: AC-magazine-home-018 Uzun metinli manşet ve kart telefona sığar
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın beş makalesi vardır; hiçbiri favorilenmemiştir ve en yeni ikisinin başlığında, açıklamasında ve etiketinde 80 karakterlik boşluksuz metin vardır
- **WHEN** kullanıcı `/?feed=following` adresini 360x740 px görünümde açar
- **THEN** `document.documentElement.scrollWidth` değeri `clientWidth` değerini aşmaz
- **AND** `.lead-article` ve ilk `.card-article` içindeki başlık, açıklama ve etiket yatayda tamamen ekranın içindedir

### Requirement: Üç kartın üstünde çizgi yoktur
900 px ve daha geniş ekranda yan yana duran `.card-article` kartlarının üst kenarında çizgi bulunmamalıdır (MUST NOT).

#### Scenario: AC-magazine-home-019 Geniş ekranda kartlar çizgisizdir
- **GIVEN** en az beş yayımlanmış makale vardır
- **WHEN** ziyaretçi `/` adresini 1280 px genişlikte açar
- **THEN** üç `.card-article` öğesinin her birinde görünen bir üst kenar çizgisi yoktur
