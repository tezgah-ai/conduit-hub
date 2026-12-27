## MODIFIED Requirements

### Requirement: Ayarlar sayfası formu
Web uygulaması, oturumlu kullanıcıya `/settings` sayfasında `input[name="image"]`, `input[name="username"]`, `textarea[name="bio"]`, `input[name="email"]` ve `input[name="password"]` alanlarını ve `Ayarları Kaydet` butonunu sunmalıdır (SHALL). Şifre alanı boş, öteki alanlar kullanıcının mevcut bilgileriyle dolu açılmalıdır (MUST).

#### Scenario: AC-settings-014 Form mevcut bilgilerle dolu açılır
- **GIVEN** `bio` ve `image` değerleri dolu olan `jake` kullanıcısı giriş yapmıştır
- **WHEN** `/settings` sayfasını açar
- **THEN** `input[name="username"]` değeri kullanıcının username'idir
- **AND** `input[name="email"]` değeri kullanıcının e-postasıdır
- **AND** `textarea[name="bio"]` değeri kullanıcının `bio` değeridir
- **AND** `input[name="image"]` değeri kullanıcının `image` değeridir
- **AND** `input[name="password"]` değeri boştur

### Requirement: Ayarların formdan kaydedilmesi
Web uygulaması, `Ayarları Kaydet` butonuna basılınca form değerlerini kaydetmeli, boş bırakılan şifreyi göndermemelidir (SHALL). Başarılı kayıttan sonra sayfa `/settings` adresinde kalmalı, form ve navbar güncel bilgileri göstermelidir (MUST). API hataları `.error-messages` listesinde Türkçe görünmelidir (MUST).

#### Scenario: AC-settings-015 Formdan kaydetme
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="username"]`, `textarea[name="bio"]` ve `input[name="image"]` alanlarını yeni değerlerle doldurup `Ayarları Kaydet` butonuna basar
- **THEN** adres `/settings` olarak kalır
- **AND** navbar'da yeni username görünür
- **AND** navbar'daki `.user-pic` resminin `src` değeri yeni `image` değeridir
- **AND** `GET /api/user` yeni `bio` değerini döner

#### Scenario: AC-settings-016 Şifre alanı boşken kaydetme
- **GIVEN** `bio` değeri `null` olan bir kullanıcı `/settings` sayfasındadır
- **WHEN** yalnızca `textarea[name="bio"]` alanını doldurup `Ayarları Kaydet` butonuna basar
- **THEN** sayfa yenilendiğinde `textarea[name="bio"]` yeni değeri gösterir
- **AND** kullanıcının eski şifresiyle `POST /api/users/login` 200 döner

#### Scenario: AC-settings-017 Formdan şifre değiştirme
- **GIVEN** kullanıcı `/settings` sayfasındadır
- **WHEN** `input[name="password"]` alanına yeni bir şifre yazıp `Ayarları Kaydet` butonuna basar
- **THEN** `input[name="password"]` alanı boşalır
- **AND** yeni şifreyle `POST /api/users/login` 200 döner
- **AND** eski şifreyle `POST /api/users/login` 401 döner

#### Scenario: AC-settings-018 Formda API hatası
- **GIVEN** iki kullanıcı kayıtlıdır ve biri `/settings` sayfasındadır
- **WHEN** `input[name="username"]` alanına ötekinin username'ini yazıp `Ayarları Kaydet` butonuna basar
- **THEN** `.error-messages` listesinde `Kullanıcı adı zaten kullanılıyor` görünür
- **AND** adres `/settings` olarak kalır
- **AND** navbar'da eski username görünür

#### Scenario: AC-settings-019 Resmi silinen kullanıcı varsayılan avatar görür
- **GIVEN** `image` değeri dolu olan kullanıcı `/settings` sayfasındadır
- **WHEN** `input[name="image"]` alanını boşaltıp `Ayarları Kaydet` butonuna basar
- **THEN** navbar'daki `.user-pic` resminin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni kullanıcının username'inin büyük harfli ilk karakteridir

### Requirement: Navbar'da ayarlar linki
Web uygulaması, oturumlu kullanıcının navbar'ında `/settings` adresine giden `Ayarlar` linkini göstermelidir (SHALL).

#### Scenario: AC-settings-020 Navbar'da Settings linki
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** navbar'daki `Ayarlar` linkine tıklar
- **THEN** adres `/settings` olur

### Requirement: Oturumu kapatma
Web uygulaması, `/settings` sayfasındaki `Çıkış Yap` butonuna basılınca `localStorage`'daki `jwtToken` değerini silmeli, kullanıcıyı oturumsuz saymalı ve ana sayfayı açmalıdır (SHALL).

#### Scenario: AC-settings-021 Logout
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `Çıkış Yap` butonuna basar
- **THEN** adres `/` olur
- **AND** `localStorage`'da `jwtToken` anahtarı bulunmaz
- **AND** `window.__conduit_debug__.getAuthState()` `unauthenticated` döner
- **AND** navbar'da `Giriş Yap` linki görünür
- **AND** navbar'da `Ayarlar` linki bulunmaz
