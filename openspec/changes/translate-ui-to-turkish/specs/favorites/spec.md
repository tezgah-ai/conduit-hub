## MODIFIED Requirements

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
Web uygulaması, profil sayfasında `Makaleler` sekmesinin yanında `/profile/:username/favorites` adresine giden `Favori Makaleler` sekmesini sunmalıdır (SHALL). Bu adres oturum istemeden aynı profil bilgisini ve kullanıcının favori makalelerini en yeniden eskiye `.article-preview` kartlarıyla, sayfa başına 20 makale olacak şekilde sayfalayarak göstermelidir (MUST). Favori yoksa `.empty-feed-message`, kullanıcı yoksa `Profil bulunamadı` gösterilmelidir (MUST).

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
