# profiles Specification

## Purpose

Herkesin yazar profilini ve yazarın makalelerini görmesini, oturumlu kullanıcının yazarı API ve web uygulaması üzerinden takip edip bırakmasını tanımlar.

## Requirements

### Requirement: Profil okuma
Sistem, `GET /api/profiles/:username` isteğine oturum istemeden 200 ile `profile` nesnesinde `username`, `bio`, `image` ve `following` alanlarını döndürmeli, olmayan kullanıcı için 404 döndürmelidir (SHALL). `following`, yalnızca geçerli token'ın sahibi o kullanıcıyı takip ediyorsa `true` olmalıdır (MUST). Geçersiz token cevabı hataya çevirmemelidir (MUST NOT).

#### Scenario: AC-profiles-001 Oturumsuz profil okuma
- **GIVEN** `bio` ve `image` değerleri dolu bir `jake` kullanıcısı vardır
- **WHEN** istemci `GET /api/profiles/<jake>` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `profile.username` alanı `<jake>` olur
- **AND** `profile.bio` alanı kullanıcının `bio` değeridir
- **AND** `profile.image` alanı kullanıcının `image` değeridir
- **AND** `profile.following` alanı `false` olur

#### Scenario: AC-profiles-002 Olmayan kullanıcının profili
- **GIVEN** `nobody-<benzersiz>` username'li bir kullanıcı yoktur
- **WHEN** istemci `GET /api/profiles/nobody-<benzersiz>` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

#### Scenario: AC-profiles-003 Geçersiz token ile profil okuma
- **GIVEN** bir kullanıcı vardır
- **WHEN** istemci `GET /api/profiles/<username>` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `profile.following` alanı `false` olur

### Requirement: Yazarı takip etme ve bırakma
Sistem, geçerli token taşıyan `POST /api/profiles/:username/follow` isteğiyle yazarı takip etmeli, `DELETE` isteğiyle takibi bırakmalı ve ikisinde de 200 ile güncel Profile döndürmelidir (SHALL). İstekler tekrarlandığında aynı sonucu vermeli ve takip yalnızca istek yapan kullanıcıya ait olmalıdır (MUST). Kullanıcının kendisi için yapılan istek 200 ve `following: false` döndürmeli, takip kaydetmemelidir (MUST).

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

### Requirement: Takip isteği kontrolleri
Sistem, `POST` ve `DELETE /api/profiles/:username/follow` isteklerinde token yoksa ya da geçersizse 401, kullanıcı yoksa 404 döndürmelidir (SHALL). Kimlik kontrolü kullanıcı kontrolünden önce yapılmalıdır (MUST).

#### Scenario: AC-profiles-010 Oturumsuz takip
- **GIVEN** bir yazar vardır
- **WHEN** istemci `POST /api/profiles/<yazar>/follow` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-profiles-011 Oturumsuz takibi bırakma
- **GIVEN** bir yazar vardır
- **WHEN** istemci `DELETE /api/profiles/<yazar>/follow` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-profiles-012 Geçersiz token ile takip
- **GIVEN** bir yazar vardır
- **WHEN** istemci `POST /api/profiles/<yazar>/follow` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-profiles-013 Olmayan kullanıcıyı takip
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `POST /api/profiles/nobody-<benzersiz>/follow` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

#### Scenario: AC-profiles-014 Olmayan kullanıcıyı bırakma
- **GIVEN** kullanıcı giriş yapmıştır
- **WHEN** istemci `DELETE /api/profiles/nobody-<benzersiz>/follow` çağırır
- **THEN** HTTP status 404 döner
- **AND** gövde `{"errors": {"profile": ["not found"]}}` olur

### Requirement: Yazar alanında takip durumu
Sistem, `GET /api/articles`, `GET /api/articles/:slug` ve `GET /api/articles/:slug/comments` cevaplarındaki `author.following` alanını geçerli token sahibinin takip durumuna göre döndürmelidir (SHALL). Token yoksa ya da geçersizse cevap 200 ve `following: false` olmalıdır (MUST).

#### Scenario: AC-profiles-015 Makalede takip durumu
- **GIVEN** kullanıcı bir makalenin yazarını takip etmektedir
- **WHEN** istemci `GET /api/articles/:slug` isteğini kullanıcının token'ı ile gönderir
- **THEN** `article.author.following` alanı `true` olur

#### Scenario: AC-profiles-016 Listede takip durumu
- **GIVEN** yeni `t` etiketli iki makaleden yalnızca birinin yazarını kullanıcı takip etmektedir
- **WHEN** istemci `GET /api/articles?tag=<t>` isteğini kullanıcının token'ı ile gönderir
- **THEN** takip edilen yazarın makalesinde `author.following` alanı `true` olur
- **AND** öteki makalede `author.following` alanı `false` olur

#### Scenario: AC-profiles-017 Yorumda takip durumu
- **GIVEN** kullanıcının takip ettiği bir yazar bir makaleye yorum yapmıştır
- **WHEN** istemci `GET /api/articles/:slug/comments` isteğini kullanıcının token'ı ile gönderir
- **THEN** o yorumun `author.following` alanı `true` olur

#### Scenario: AC-profiles-018 Token'sız okumada takip durumu
- **GIVEN** yazarın en az bir takipçisi vardır
- **WHEN** istemci yazarın makalesi için `GET /api/articles/:slug` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 200 döner
- **AND** `article.author.following` alanı `false` olur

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

### Requirement: Profil sayfasında sayfalama
Web uygulaması, profil sayfasında sayfa başına 20 makale göstermeli ve yazarın makale sayısı 20'den büyükse `.pagination` içinde her sayfa için bir `.page-item` sunmalıdır (SHALL). Etkin sayfa `active` class'ını taşımalıdır (MUST).

#### Scenario: AC-profiles-025 Profilde ikinci sayfa
- **GIVEN** yazarın 21 makalesi vardır ve ziyaretçi `/profile/<yazar>` sayfasındadır
- **WHEN** `.pagination` içinde `2` düğmesine tıklar
- **THEN** adres `/profile/<yazar>?page=2` olur
- **AND** sayfada yalnızca yazarın en eski makalesinin kartı görünür
- **AND** `2` metinli `.page-item` `active` class'ını taşır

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
