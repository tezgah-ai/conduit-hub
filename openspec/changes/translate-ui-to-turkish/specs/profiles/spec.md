## MODIFIED Requirements

### Requirement: Profil sayfası
Web uygulaması, `/profile/:username` adresinde oturum istemeden `.profile-page` içinde `.user-info` bölümünde avatarı (`.user-img`), username'i ve `bio` değerini, altında etkin `Makaleler` sekmesini ve yalnızca o yazarın `.article-preview` kartlarını, sabit makale üstte, kalanı en yeniden eskiye göstermelidir (SHALL). Olmayan kullanıcıda `Profil bulunamadı`, profil alınamazsa `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-profiles-019 Ziyaretçi profili ve makaleleri görür
- **GIVEN** `bio` değeri dolu bir yazarın bir makalesi ve başka bir yazarın bir makalesi vardır
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.user-info` içinde yazarın username'i görünür
- **AND** `.user-info` içinde yazarın `bio` metni görünür
- **AND** `.profile-page` içinde `Makaleler` linki `active` class'ını taşır
- **AND** sayfada yalnızca yazarın makalesinin `.article-preview` kartı görünür

#### Scenario: AC-profiles-020 Resmi olmayan yazarın profili
- **GIVEN** `image` değeri `null` olan bir yazar vardır
- **WHEN** ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.user-img` öğesinin `src` değeri `data:image/svg+xml` ile başlar
- **AND** bu SVG'nin `<text>` metni yazarın username'inin büyük harfli ilk karakteridir

#### Scenario: AC-profiles-021 Makalesi olmayan yazar
- **GIVEN** hiç makalesi olmayan bir kullanıcı vardır
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** `.empty-feed-message` görünür

#### Scenario: AC-profiles-022 Olmayan kullanıcının profil sayfası
- **GIVEN** `nobody-<benzersiz>` username'li bir kullanıcı yoktur
- **WHEN** ziyaretçi `/profile/nobody-<benzersiz>` adresini açar
- **THEN** sayfada `Profil bulunamadı` metni görünür

#### Scenario: AC-profiles-023 Profil alınamaz
- **GIVEN** `GET /api/profiles/:username` isteği 500 döner
- **WHEN** ziyaretçi `/profile/<username>` adresini açar
- **THEN** sayfada `İstek tamamlanamadı` metni görünür

#### Scenario: AC-profiles-024 Yazar linki profili açar
- **GIVEN** ziyaretçi bir yazarın makale sayfasındadır
- **WHEN** `.article-meta` içindeki `.author` linkine tıklar
- **THEN** adres `/profile/<yazar>` olur
- **AND** `.user-info` içinde yazarın username'i görünür

### Requirement: Profil sayfasında takip düğmesi
Web uygulaması, başkasının profilinde takip durumuna göre `Takip et: {username}` ya da `Takibi bırak: {username}` düğmesi göstermeli, düğme durumu sayfayı yenilemeden değiştirmelidir (SHALL). Oturumsuz ziyaretçi düğmeyle `/login` adresine gitmelidir (MUST). Kendi profilinde düğme yerine `/settings` adresine giden `Profil Ayarlarını Düzenle` linki görünmelidir (MUST). İstek başarısızsa düğme değişmemeli, `İstek tamamlanamadı` görünmelidir (MUST).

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

### Requirement: Profil sayfasında takipçi sayısı
Web uygulaması, `/profile/:username` sayfasının `.user-info` bölümündeki `.followers-count` öğesinde yazarın takipçi sayısını `Takipçi: N` biçiminde herkese göstermelidir (SHALL). Bu sayfadaki takip düğmesiyle takip durumu değiştiğinde sayı sayfa yenilenmeden güncellenmelidir (MUST).

#### Scenario: AC-profiles-041 Kullanıcı kendi takipçi sayısını görür
- **GIVEN** iki takipçisi olan bir kullanıcı giriş yapmıştır
- **WHEN** `/profile/<kendi username'i>` adresini açar
- **THEN** `.followers-count` içinde `Takipçi: 2` metni görünür

#### Scenario: AC-profiles-042 Ziyaretçi takipçi sayısını görür
- **GIVEN** takipçisi olmayan bir yazar vardır
- **WHEN** oturumsuz ziyaretçi `/profile/<yazar>` adresini açar
- **THEN** `.followers-count` içinde `Takipçi: 0` metni görünür

#### Scenario: AC-profiles-043 Takip edince sayı güncellenir
- **GIVEN** oturumlu kullanıcı takipçisi olmayan bir yazarın profilindedir
- **WHEN** `Takip et: <yazar>` düğmesine basar
- **THEN** `.followers-count` içinde `Takipçi: 1` metni görünür

#### Scenario: AC-profiles-044 Takibi bırakınca sayı güncellenir
- **GIVEN** oturumlu kullanıcı tek takipçisi olduğu yazarın profilindedir
- **WHEN** `Takibi bırak: <yazar>` düğmesine basar
- **THEN** `.followers-count` içinde `Takipçi: 0` metni görünür

### Requirement: Makale sayfasında takip düğmesi
Web uygulaması, `/article/:slug` sayfasında yazar olmayan ziyaretçi ve kullanıcıya takip durumuna göre `Takip et: {username}` ya da `Takibi bırak: {username}` düğmesini göstermelidir (SHALL). Oturumsuz ziyaretçi düğmeye basınca `/login` sayfasına gitmelidir (MUST). Makalenin yazarına takip düğmesi gösterilmemelidir (MUST NOT).

#### Scenario: AC-profiles-031 Makale sayfasından takip etme
- **GIVEN** oturumlu kullanıcı takip etmediği bir yazarın makale sayfasındadır
- **WHEN** `Takip et: <yazar>` düğmesine basar
- **THEN** `Takibi bırak: <yazar>` düğmesi görünür
- **AND** sayfa yenilendikten sonra `Takibi bırak: <yazar>` düğmesi görünür

#### Scenario: AC-profiles-032 Makale sayfasından takibi bırakma
- **GIVEN** oturumlu kullanıcı takip ettiği bir yazarın makale sayfasındadır
- **WHEN** `Takibi bırak: <yazar>` düğmesine basar
- **THEN** `Takip et: <yazar>` düğmesi görünür
- **AND** kullanıcının token'ı ile `GET /api/profiles/<yazar>` cevabında `profile.following` alanı `false` olur

#### Scenario: AC-profiles-033 Oturumsuz ziyaretçi makale sayfasında takip eder
- **GIVEN** oturumsuz ziyaretçi bir makale sayfasındadır
- **WHEN** `Takip et: <yazar>` düğmesine basar
- **THEN** adres `/login` olur

#### Scenario: AC-profiles-034 Yazar kendi makalesinde takip düğmesi görmez
- **GIVEN** yazar giriş yapmıştır
- **WHEN** kendi makalesinin sayfasını açar
- **THEN** sayfada `Takip et: <kendi username'i>` düğmesi bulunmaz
