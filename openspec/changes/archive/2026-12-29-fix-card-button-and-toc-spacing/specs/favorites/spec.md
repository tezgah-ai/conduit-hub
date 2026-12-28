## ADDED Requirements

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
