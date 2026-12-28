## MODIFIED Requirements

### Requirement: Kişisel akış listesi
Sistem, geçerli token taşıyan `GET /api/articles/feed` isteğine 200 ile yalnızca token sahibinin takip ettiği yazarların ya da etiketlerin makalelerini `articles` ve `articlesCount` alanlarında döndürmelidir (SHALL). Makaleler `createdAt` değerine göre en yeniden eskiye sıralanmalı, Multiple Articles biçiminde olmalı ve `body` alanı taşımamalıdır (MUST).

#### Scenario: AC-feed-001 Takip edilen yazarların makaleleri en yeniden eskiye döner
- **GIVEN** yeni bir kullanıcı yeni `x` ve `y` yazarlarını takip etmektedir; sırayla `x` `A`, `y` `B`, `x` `C` makalesini, ardından takip edilmeyen `z` yazarı `D` makalesini yayımlamıştır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** HTTP status 200 döner
- **AND** `articles` alanındaki başlıklar sırasıyla `C`, `B`, `A` olur
- **AND** `articlesCount` alanı `3` olur

#### Scenario: AC-feed-002 Akıştaki makalenin alanları
- **GIVEN** kullanıcının takip ettiği yeni bir yazarın etiketli tek bir makalesi vardır ve kullanıcı bu makaleyi favorilerine eklemiştir
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** `articles[0]` nesnesinin `slug`, `title`, `description`, `tagList`, `createdAt`, `updatedAt`, `favorited`, `favoritesCount` ve `author` alanları aynı token ile `GET /api/articles/:slug` cevabındaki değerlere eşittir
- **AND** `articles[0].author.following` alanı `true` olur
- **AND** `articles[0].favorited` alanı `true` olur
- **AND** `articles[0]` nesnesinde `body` alanı bulunmaz

#### Scenario: AC-feed-003 Kullanıcının kendi makalesi akışta yer almaz
- **GIVEN** kullanıcının kendi yayımladığı bir makalesi ve takip ettiği yeni bir yazarın bir makalesi vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** `articles` alanında yalnızca takip edilen yazarın makalesi döner
- **AND** `articlesCount` alanı `1` olur

#### Scenario: AC-feed-004 Takibi bırakılan yazar akıştan çıkar
- **GIVEN** kullanıcı makalesi olan tek bir yazarı takip etmiş, sonra takibi bırakmıştır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** `articles` alanı `[]` olur
- **AND** `articlesCount` alanı `0` olur

#### Scenario: AC-feed-005 Kimseyi takip etmeyen kullanıcı
- **GIVEN** yeni bir kullanıcı kimseyi takip etmemektedir ve başka yazarların makaleleri vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/articles/feed` çağırır
- **THEN** HTTP status 200 döner
- **AND** gövde `{"articles": [], "articlesCount": 0}` olur

### Requirement: Kişisel akış sayfası
Web uygulaması, oturumlu kullanıcıya `/?feed=following` adresinde yalnızca kişisel akışın makalelerini en yeniden eskiye (ilk sayfada manşet en üstte), sayfa başına 50 göstermelidir (SHALL). Sonraki sayfaların adresi `/?feed=following&page=N` olmalıdır (MUST). Akış boşsa `.empty-feed-message`, alınamazsa `İstek tamamlanamadı` metni gösterilmelidir (MUST). Oturumsuz ziyaretçiye bu adreste `Genel Akış` gösterilmelidir (MUST).

#### Scenario: AC-feed-018 Adres kişisel akışı açar
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın bir makalesi ve takip etmediği bir yazarın bir makalesi vardır
- **WHEN** `/?feed=following` adresini doğrudan açar
- **THEN** `Akışım` linki `active` class'ını taşır
- **AND** sayfada yalnızca takip edilen yazarın makalesinin `.article-preview` kartı görünür

#### Scenario: AC-feed-019 Akışta sayfa düğmesine tıklama
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın 51 makalesi vardır ve kullanıcı `/?feed=following` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?feed=following&page=2` olur
- **AND** sayfada yalnızca yazarın en eski makalesinin kartı görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-feed-020 İkinci sayfanın adresi doğrudan açılır
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın 51 makalesi vardır
- **WHEN** `/?feed=following&page=2` adresini açar
- **THEN** sayfada yalnızca yazarın en eski makalesinin kartı görünür
- **AND** `Akışım` linki `active` class'ını taşır

#### Scenario: AC-feed-021 Boş akış
- **GIVEN** oturumlu kullanıcı kimseyi takip etmemektedir
- **WHEN** `/?feed=following` adresini açar
- **THEN** `.empty-feed-message` görünür
- **AND** sayfada `.article-preview` öğesi bulunmaz

#### Scenario: AC-feed-022 Akış alınamaz
- **GIVEN** oturumlu kullanıcı için `GET /api/articles/feed` isteği 500 döner
- **WHEN** `/?feed=following` adresini açar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** sayfada `.empty-feed-message` öğesi bulunmaz

#### Scenario: AC-feed-023 Ziyaretçi kişisel akış adresini açar
- **GIVEN** ziyaretçi oturum açmamıştır ve yayımlanmış makaleler vardır
- **WHEN** `/?feed=following` adresini açar
- **THEN** `.feed-toggle` içinde `Genel Akış` linki `active` class'ını taşır
- **AND** `.feed-toggle` içinde `Akışım` linki bulunmaz
- **AND** kartlar `GET /api/articles?limit=50&offset=0` cevabındaki makaleleri gösterir
