## MODIFIED Requirements

### Requirement: Navbar'da bildirim linki ve sayısı
Web uygulaması, oturumlu kullanıcının navbar'ında `/notifications` adresine giden `Bildirimler` linkini göstermeli, oturumsuz ziyaretçiye göstermemelidir (SHALL). Okunmamış bildirim varsa sayısı `.notification-count` içinde görünmeli, yoksa bu öğe bulunmamalıdır (MUST). Sayı sayfa yüklenince ve uygulama içinde sayfa değişince güncellenmelidir (MUST).

#### Scenario: AC-notifications-024 Okunmamış sayısı görünür
- **GIVEN** yeni bir kullanıcının iki okunmamış bildirimi vardır
- **WHEN** kullanıcı oturum açmış olarak `/` adresini açar
- **THEN** navbar'da `/notifications` adresine giden `Bildirimler` metinli link görünür
- **AND** `.notification-count` öğesinin metni `2` olur

#### Scenario: AC-notifications-025 Okunmamış bildirim yokken sayı yoktur
- **GIVEN** yeni bir kullanıcının hiç bildirimi yoktur
- **WHEN** kullanıcı oturum açmış olarak `/` adresini açar
- **THEN** navbar'da `Bildirimler` linki görünür
- **AND** sayfada `.notification-count` öğesi bulunmaz

#### Scenario: AC-notifications-026 Sayfa değişince sayı güncellenir
- **GIVEN** bildirimi olmayan oturumlu kullanıcı `/settings` sayfasındayken başka bir kullanıcı onu takip etmiştir
- **WHEN** navbar'daki `Ana Sayfa` linkine tıklar
- **THEN** `.notification-count` öğesinin metni sayfa yeniden yüklenmeden `1` olur

#### Scenario: AC-notifications-027 Oturumsuz navbar'da link yoktur
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi `/` adresini açar
- **THEN** navbar'da `Bildirimler` linki bulunmaz

### Requirement: Bildirimler sayfası
Web uygulaması, `/notifications` adresinde bildirimleri en yeniden eskiye `.notification-item` öğeleriyle listelemelidir (SHALL). Öğe metni takipte `<username> sizi takip etmeye başladı`, yorumda `<username>, <title> makalesine yorum yaptı`, favoride `<username>, <title> makalesini favorilerine ekledi` olmalıdır (MUST).

#### Scenario: AC-notifications-028 Bildirimlerin listelenmesi
- **GIVEN** yazarı `ali` takip etmiş, sonra makalesine yorum yazmış, sonra makalesini favorilemiştir
- **WHEN** yazar `/notifications` adresini açar
- **THEN** ilk `.notification-item` metni `<ali>, <title> makalesini favorilerine ekledi` olur
- **AND** ikinci `.notification-item` metni `<ali>, <title> makalesine yorum yaptı` olur
- **AND** üçüncü `.notification-item` metni `<ali> sizi takip etmeye başladı` olur
