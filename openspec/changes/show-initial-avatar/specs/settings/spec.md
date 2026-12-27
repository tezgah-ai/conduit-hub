## MODIFIED Requirements

### Requirement: Ayarların formdan kaydedilmesi
Web uygulaması, `Update Settings` butonuna basılınca form değerlerini kaydetmeli, boş bırakılan şifreyi göndermemelidir (SHALL). Başarılı kayıttan sonra sayfa `/settings` adresinde kalmalı, form ve navbar güncel bilgileri göstermelidir (MUST). API hataları `.error-messages` listesinde `<alan> <mesaj>` biçiminde görünmelidir (MUST).

#### Scenario: AC-settings-015 Formdan kaydetme
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="username"]`, `textarea[name="bio"]` ve `input[name="image"]` alanlarını yeni değerlerle doldurup `Update Settings` butonuna basar
- **THEN** adres `/settings` olarak kalır
- **AND** navbar'da yeni username görünür
- **AND** navbar'daki `.user-pic` resminin `src` değeri yeni `image` değeridir
- **AND** `GET /api/user` yeni `bio` değerini döner

#### Scenario: AC-settings-016 Şifre alanı boşken kaydetme
- **GIVEN** `bio` değeri `null` olan bir kullanıcı `/settings` sayfasındadır
- **WHEN** yalnızca `textarea[name="bio"]` alanını doldurup `Update Settings` butonuna basar
- **THEN** sayfa yenilendiğinde `textarea[name="bio"]` yeni değeri gösterir
- **AND** kullanıcının eski şifresiyle `POST /api/users/login` 200 döner

#### Scenario: AC-settings-017 Formdan şifre değiştirme
- **GIVEN** kullanıcı `/settings` sayfasındadır
- **WHEN** `input[name="password"]` alanına yeni bir şifre yazıp `Update Settings` butonuna basar
- **THEN** `input[name="password"]` alanı boşalır
- **AND** yeni şifreyle `POST /api/users/login` 200 döner
- **AND** eski şifreyle `POST /api/users/login` 401 döner

#### Scenario: AC-settings-018 Formda API hatası
- **GIVEN** iki kullanıcı kayıtlıdır ve biri `/settings` sayfasındadır
- **WHEN** `input[name="username"]` alanına ötekinin username'ini yazıp `Update Settings` butonuna basar
- **THEN** `.error-messages` listesinde `username has already been taken` görünür
- **AND** adres `/settings` olarak kalır
- **AND** navbar'da eski username görünür

#### Scenario: AC-settings-019 Resmi silinen kullanıcı varsayılan avatar görür
- **GIVEN** `image` değeri dolu olan kullanıcı `/settings` sayfasındadır
- **WHEN** `input[name="image"]` alanını boşaltıp `Update Settings` butonuna basar
- **THEN** navbar'daki `.user-pic` resminin `src` değeri `data:image/svg+xml` ile başlar ve SVG'nin `<text>` metni kullanıcının username'inin büyük harfli ilk karakteridir
