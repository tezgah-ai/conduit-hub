## MODIFIED Requirements

### Requirement: Kişisel akış sayfası
Web uygulaması, oturumlu kullanıcıya `/?feed=following` adresinde yalnızca takip edilen yazarların makalelerini en yeniden eskiye, sayfa başına 50 makale olacak şekilde sayfalayarak göstermelidir (SHALL). İkinci ve sonraki sayfaların adresi `/?feed=following&page=N` olmalıdır (MUST). Akış boşsa `.empty-feed-message`, akış alınamazsa `İstek tamamlanamadı` metni gösterilmelidir (MUST). Oturumsuz ziyaretçiye bu adreste `Global Feed` gösterilmelidir (MUST).

#### Scenario: AC-feed-018 Adres kişisel akışı açar
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın bir makalesi ve takip etmediği bir yazarın bir makalesi vardır
- **WHEN** `/?feed=following` adresini doğrudan açar
- **THEN** `Your Feed` linki `active` class'ını taşır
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
- **AND** `Your Feed` linki `active` class'ını taşır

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
- **THEN** `.feed-toggle` içinde `Global Feed` linki `active` class'ını taşır
- **AND** `.feed-toggle` içinde `Your Feed` linki bulunmaz
- **AND** kartlar `GET /api/articles?limit=50&offset=0` cevabındaki makaleleri gösterir
