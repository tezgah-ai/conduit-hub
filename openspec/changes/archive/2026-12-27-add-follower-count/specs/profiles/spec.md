## ADDED Requirements

### Requirement: Profil cevabında takipçi sayısı
Sistem, `GET /api/profiles/:username` ile `POST` ve `DELETE /api/profiles/:username/follow` cevaplarındaki `profile` nesnesinde, o kullanıcıyı takip edenlerin güncel sayısını `followersCount` alanında tam sayı olarak döndürmelidir (SHALL). Sayı, isteği kimin yaptığından bağımsız olmalıdır (MUST).

#### Scenario: AC-profiles-035 Takipçisi olmayan kullanıcı
- **GIVEN** hiç takipçisi olmayan yeni bir kullanıcı vardır
- **WHEN** istemci `GET /api/profiles/<username>` isteğini gönderir
- **THEN** `profile.followersCount` alanı `0` olur

#### Scenario: AC-profiles-036 Sayı herkese aynıdır
- **GIVEN** bir yazarı iki kullanıcı takip etmektedir
- **WHEN** istemci `GET /api/profiles/<yazar>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `profile.followersCount` alanı `2` olur
- **AND** aynı istek yazarın kendi token'ı ile gönderildiğinde `profile.followersCount` alanı `2` olur

#### Scenario: AC-profiles-037 Takip sayıyı bir kez artırır
- **GIVEN** takipçisi olmayan bir yazar ve giriş yapmış bir kullanıcı vardır
- **WHEN** kullanıcı `POST /api/profiles/<yazar>/follow` isteğini iki kez gönderir
- **THEN** ilk cevapta `profile.followersCount` alanı `1` olur
- **AND** ikinci cevapta `profile.followersCount` alanı `1` olur

#### Scenario: AC-profiles-038 Takibi bırakmak sayıyı bir kez azaltır
- **GIVEN** bir yazarı iki kullanıcı takip etmektedir
- **WHEN** kullanıcılardan biri `DELETE /api/profiles/<yazar>/follow` isteğini iki kez gönderir
- **THEN** ilk cevapta `profile.followersCount` alanı `1` olur
- **AND** ikinci cevapta `profile.followersCount` alanı `1` olur

#### Scenario: AC-profiles-039 Kendini takip sayıyı değiştirmez
- **GIVEN** takipçisi olmayan bir kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/profiles/<kendi username'i>/follow` çağırır
- **THEN** `profile.followersCount` alanı `0` olur

#### Scenario: AC-profiles-040 Silinen hesap sayılmaz
- **GIVEN** bir yazarın tek takipçisi vardır
- **WHEN** takipçi hesabını siler
- **THEN** `GET /api/profiles/<yazar>` cevabında `profile.followersCount` alanı `0` olur

### Requirement: Profil sayfasında takipçi sayısı
Web uygulaması, `/profile/:username` sayfasının `.user-info` bölümündeki `.followers-count` öğesinde yazarın takipçi sayısını `Followers: N` biçiminde herkese göstermelidir (SHALL). Bu sayfadaki takip düğmesiyle takip durumu değiştiğinde sayı sayfa yenilenmeden güncellenmelidir (MUST).

#### Scenario: AC-profiles-041 Kullanıcı kendi takipçi sayısını görür
- **GIVEN** iki takipçisi olan bir kullanıcı giriş yapmıştır
- **WHEN** `/profile/<kendi username'i>` adresini açar
- **THEN** `.followers-count` içinde `Followers: 2` metni görünür

#### Scenario: AC-profiles-042 Ziyaretçi takipçi sayısını görür
- **GIVEN** takipçisi olmayan bir yazar vardır
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.followers-count` içinde `Followers: 0` metni görünür

#### Scenario: AC-profiles-043 Takip edince sayı güncellenir
- **GIVEN** oturumlu kullanıcı takipçisi olmayan bir yazarın profilindedir
- **WHEN** `Follow <yazar>` düğmesine basar
- **THEN** `.followers-count` içinde `Followers: 1` metni görünür

#### Scenario: AC-profiles-044 Takibi bırakınca sayı güncellenir
- **GIVEN** oturumlu kullanıcı tek takipçisi olduğu yazarın profilindedir
- **WHEN** `Unfollow <yazar>` düğmesine basar
- **THEN** `.followers-count` içinde `Followers: 0` metni görünür
