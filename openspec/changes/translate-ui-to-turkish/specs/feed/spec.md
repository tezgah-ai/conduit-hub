## MODIFIED Requirements

### Requirement: Ana sayfada akış sekmeleri
Web uygulaması, ana sayfada oturumlu kullanıcıya `.feed-toggle` içinde `Akışım` ve `Genel Akış` sekmelerini göstermeli, ziyaretçiye `Akışım` sekmesini göstermemelidir (SHALL). `/` adresinde etkin sekme `Genel Akış` olmalıdır (MUST). `Akışım` sekmesi `/?feed=following` adresini açmalıdır (MUST).

#### Scenario: AC-feed-013 Oturumlu kullanıcı iki sekmeyi görür
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** `/` adresini açar
- **THEN** `.feed-toggle` içinde `Akışım` linki görünür
- **AND** `.feed-toggle` içinde `Genel Akış` linki `active` class'ını taşır
- **AND** `Akışım` linki `active` class'ını taşımaz

#### Scenario: AC-feed-014 Ziyaretçi Your Feed sekmesini görmez
- **GIVEN** ziyaretçi oturum açmamıştır
- **WHEN** `/` adresini açar
- **THEN** `.feed-toggle` içinde `Akışım` linki bulunmaz

#### Scenario: AC-feed-015 Your Feed sekmesine tıklama
- **GIVEN** oturumlu kullanıcı `/` sayfasındadır; takip ettiği yeni bir yazarın bir makalesi ve takip etmediği bir yazarın bir makalesi vardır
- **WHEN** `Akışım` linkine tıklar
- **THEN** adres `/?feed=following` olur
- **AND** `Akışım` linki `active` class'ını taşır
- **AND** `Genel Akış` linki `active` class'ını taşımaz
- **AND** sayfada yalnızca takip edilen yazarın makalesinin `.article-preview` kartı görünür

#### Scenario: AC-feed-016 Kişisel akıştan Global Feed'e dönüş
- **GIVEN** oturumlu kullanıcı `/?feed=following` sayfasındadır
- **WHEN** `Genel Akış` linkine tıklar
- **THEN** adres `/` olur
- **AND** `Genel Akış` linki `active` class'ını taşır

#### Scenario: AC-feed-017 Etiket sayfasında Your Feed sekmesi
- **GIVEN** oturumlu kullanıcı bir `/tag/<t>` sayfasındadır
- **WHEN** `.feed-toggle` içindeki `Akışım` linkine tıklar
- **THEN** adres `/?feed=following` olur
- **AND** `Akışım` linki `active` class'ını taşır

### Requirement: Kişisel akış sayfası
Web uygulaması, oturumlu kullanıcıya `/?feed=following` adresinde yalnızca takip edilen yazarların makalelerini en yeniden eskiye, sayfa başına 20 makale olacak şekilde sayfalayarak göstermelidir (SHALL). İkinci ve sonraki sayfaların adresi `/?feed=following&page=N` olmalıdır (MUST). Akış boşsa `.empty-feed-message`, akış alınamazsa `İstek tamamlanamadı` metni gösterilmelidir (MUST). Oturumsuz ziyaretçiye bu adreste `Genel Akış` gösterilmelidir (MUST).

#### Scenario: AC-feed-018 Adres kişisel akışı açar
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın bir makalesi ve takip etmediği bir yazarın bir makalesi vardır
- **WHEN** `/?feed=following` adresini doğrudan açar
- **THEN** `Akışım` linki `active` class'ını taşır
- **AND** sayfada yalnızca takip edilen yazarın makalesinin `.article-preview` kartı görünür

#### Scenario: AC-feed-019 Akışta sayfa düğmesine tıklama
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın 21 makalesi vardır ve kullanıcı `/?feed=following` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/?feed=following&page=2` olur
- **AND** sayfada yalnızca yazarın en eski makalesinin kartı görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır

#### Scenario: AC-feed-020 İkinci sayfanın adresi doğrudan açılır
- **GIVEN** oturumlu kullanıcının takip ettiği yeni bir yazarın 21 makalesi vardır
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
- **AND** kartlar `GET /api/articles?limit=20&offset=0` cevabındaki makaleleri gösterir
