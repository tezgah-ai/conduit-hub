## MODIFIED Requirements

### Requirement: Yazarı takip etme ve bırakma
Sistem, geçerli token taşıyan `POST /api/profiles/:username/follow` ile yazarı takip etmeli, `DELETE` ile takibi bırakmalı ve ikisinde de 200 ile güncel Profile döndürmelidir (SHALL). Engel varken `POST` bunun istisnasıdır. İstekler tekrarlandığında aynı sonucu vermeli ve takip yalnızca istek yapan kullanıcıya ait olmalıdır (MUST). Kendisi için yapılan istek 200 ve `following: false` döndürmeli, takip kaydetmemelidir (MUST).

#### Scenario: AC-profiles-004 Yazarı takip etme
- **GIVEN** bir kullanıcı giriş yapmıştır ve takip etmediği bir yazar vardır
- **WHEN** istemci `POST /api/profiles/<yazar>/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.username` alanı `<yazar>` olur
- **AND** `profile.following` alanı `true` olur
- **AND** aynı token ile `GET /api/profiles/<yazar>` cevabında `profile.following` alanı `true` olur

#### Scenario: AC-profiles-005 Takibi bırakma
- **GIVEN** kullanıcı bir yazarı takip etmektedir
- **WHEN** istemci `DELETE /api/profiles/<yazar>/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.following` alanı `false` olur
- **AND** aynı token ile `GET /api/profiles/<yazar>` cevabında `profile.following` alanı `false` olur

#### Scenario: AC-profiles-006 Tekrar takip etme
- **GIVEN** kullanıcı bir yazarı takip etmektedir
- **WHEN** istemci `POST /api/profiles/<yazar>/follow` isteğini yeniden gönderir
- **THEN** HTTP status 200 döner
- **AND** `profile.following` alanı `true` olur

#### Scenario: AC-profiles-007 Takip edilmeyen yazarı bırakma
- **GIVEN** kullanıcı bir yazarı takip etmemektedir
- **WHEN** istemci `DELETE /api/profiles/<yazar>/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.following` alanı `false` olur

#### Scenario: AC-profiles-008 Takip kullanıcıya özeldir
- **GIVEN** birinci kullanıcı bir yazarı takip etmektedir
- **WHEN** ikinci kullanıcı kendi token'ı ile `GET /api/profiles/<yazar>` çağırır
- **THEN** `profile.following` alanı `false` olur

#### Scenario: AC-profiles-009 Kullanıcının kendini takip etme isteği
- **GIVEN** bir kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/profiles/<kendi username'i>/follow` çağırır
- **THEN** HTTP status 200 döner
- **AND** `profile.following` alanı `false` olur
- **AND** aynı token ile `GET /api/profiles/<kendi username'i>` cevabında `profile.following` alanı `false` olur

### Requirement: Profil sayfasında takip düğmesi
Web uygulaması, başkasının profilinde duruma göre `Takip et: {username}` ya da `Takibi bırak: {username}` düğmesi göstermeli, sayfa yenilenmeden değiştirmelidir (SHALL). Engellenen profilde düğme olmaz. Oturumsuz tıklama `/login` açmalıdır (MUST). Kendi profilinde yerine `/settings` adresine giden `Profil Ayarlarını Düzenle` linki görünmelidir (MUST). Başarısız istekte düğme değişmemeli, `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-profiles-026 Profilden takip etme
- **GIVEN** oturumlu kullanıcı takip etmediği bir yazarın profilindedir
- **WHEN** `Takip et: <yazar>` düğmesine basar
- **THEN** `Takibi bırak: <yazar>` düğmesi görünür
- **AND** sayfa yenilendikten sonra `Takibi bırak: <yazar>` düğmesi görünür

#### Scenario: AC-profiles-027 Profilden takibi bırakma
- **GIVEN** oturumlu kullanıcı takip ettiği bir yazarın profilindedir
- **WHEN** `Takibi bırak: <yazar>` düğmesine basar
- **THEN** `Takip et: <yazar>` düğmesi görünür
- **AND** kullanıcının token'ı ile `GET /api/profiles/<yazar>` cevabında `profile.following` alanı `false` olur

#### Scenario: AC-profiles-028 Oturumsuz ziyaretçi profilde takip eder
- **GIVEN** oturumsuz ziyaretçi bir yazarın profilindedir
- **WHEN** `Takip et: <yazar>` düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-profiles-029 Kendi profili
- **GIVEN** bir kullanıcı giriş yapmıştır
- **WHEN** `/profile/<kendi username'i>` adresini açar
- **THEN** `/settings` adresine giden `Profil Ayarlarını Düzenle` linki görünür
- **AND** sayfada `Takip et: <kendi username'i>` düğmesi bulunmaz

#### Scenario: AC-profiles-030 Takip isteği başarısız olur
- **GIVEN** oturumlu kullanıcı takip etmediği bir yazarın profilindedir ve takip isteği 500 döner
- **WHEN** `Takip et: <yazar>` düğmesine basar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür
- **AND** `Takip et: <yazar>` düğmesi görünür
