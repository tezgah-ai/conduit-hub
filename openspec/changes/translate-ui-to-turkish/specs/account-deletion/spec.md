## MODIFIED Requirements

### Requirement: Ayarlar sayfasından hesap silme
Web uygulaması, `/settings` sayfasında `input[name="currentPassword"]` alanı ve `Hesabı Sil` butonu sunmalıdır (SHALL). Başarılı silmede token silinip ana sayfa açılmalıdır (MUST). API hataları `.error-messages` listesinde Türkçe görünmelidir (MUST).

#### Scenario: AC-account-deletion-013 Formdan silme
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="currentPassword"]` alanına doğru şifresini yazıp `Hesabı Sil` butonuna basar
- **THEN** adres `/` olur
- **AND** `localStorage`'da `jwtToken` anahtarı bulunmaz
- **AND** navbar'da `Giriş Yap` linki görünür
- **AND** `GET /api/profiles/jake` 404 döner

#### Scenario: AC-account-deletion-014 Formda yanlış şifre
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="currentPassword"]` alanına yanlış bir şifre yazıp `Hesabı Sil` butonuna basar
- **THEN** `.error-messages` listesinde `Şifre geçersiz` görünür
- **AND** adres `/settings` olarak kalır
- **AND** navbar'da `jake` linki görünür

#### Scenario: AC-account-deletion-015 Formda boş şifre
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="currentPassword"]` alanını doldurmadan `Hesabı Sil` butonuna basar
- **THEN** `.error-messages` listesinde `Şifre boş bırakılamaz` görünür
- **AND** adres `/settings` olarak kalır
