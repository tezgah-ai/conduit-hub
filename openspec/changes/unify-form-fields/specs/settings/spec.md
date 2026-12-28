## ADDED Requirements

### Requirement: Ayarlar sayfasının başlığı
`/settings` sayfasının `Ayarlarınız` başlığı bölümlerle aynı sol hizada durmalıdır (SHALL). Yazı boyutu ve kalınlığı `Bildirimler` sayfasının başlığıyla aynı olmalıdır (MUST).

#### Scenario: AC-settings-036 Başlık solda ve kalın
- **GIVEN** giriş yapmış kullanıcı vardır
- **WHEN** `/settings` ve `/notifications` adreslerini sırayla 1280 px ve 360 px genişlikte açar
- **THEN** iki genişlikte de `Ayarlarınız` yazısının sol kenarı ile `Profil` başlığının sol kenarı arasındaki fark en çok 1 px olur
- **AND** iki genişlikte de `Ayarlarınız` başlığının `font-weight` değeri `800` olur
- **AND** iki genişlikte de `Ayarlarınız` başlığının `font-size` değeri `Bildirimler` başlığınınkiyle aynıdır
