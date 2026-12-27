## MODIFIED Requirements

### Requirement: Şifre yenileme sayfaları
Web uygulaması `/login` sayfasında `/forgot-password` adresine giden `Şifremi unuttum` linki, o sayfada e-posta formu, `/reset-password?token=...` sayfasında yeni şifre formu sunmalıdır (SHALL). API hataları `.error-messages` listesinde Türkçe görünmelidir (MUST). Yeni şifre formunda `token` hatası `Şifre yenileme bağlantısı geçersiz ya da süresi dolmuş` olmalıdır (MUST).

#### Scenario: AC-password-reset-014 Giriş sayfasındaki link
- **GIVEN** ziyaretçi `/login` sayfasındadır
- **WHEN** `Şifremi unuttum` linkine tıklar
- **THEN** adres `/forgot-password` olur
- **AND** sayfada `input[name="email"]` alanı ve `Yenileme bağlantısı gönder` butonu görünür

#### Scenario: AC-password-reset-015 Formdan bağlantı isteme
- **GIVEN** kayıtlı bir kullanıcının ziyaretçisi `/forgot-password` sayfasındadır
- **WHEN** `input[name="email"]` alanına e-postasını yazıp `Yenileme bağlantısı gönder` butonuna basar
- **THEN** sayfada `Bu e-postaya ait bir hesap varsa yenileme bağlantısı gönderdik.` metni görünür
- **AND** test posta kutusunda o adrese bağlantı taşıyan bir mail bulunur

#### Scenario: AC-password-reset-016 Bağlantıdan yeni şifre belirleme
- **GIVEN** ziyaretçi maildeki bağlantıyı açmıştır
- **WHEN** `input[name="password"]` alanına yeni şifre yazıp `Şifreyi yenile` butonuna basar
- **THEN** adres `/login` olur
- **AND** sayfada `Şifreniz yenilendi. Yeni şifrenizle giriş yapın.` metni görünür
- **AND** yeni şifreyle `POST /api/users/login` 200 döner

#### Scenario: AC-password-reset-017 Geçersiz bağlantıyla form gönderme
- **GIVEN** ziyaretçi `/reset-password?token=not-a-real-token` sayfasındadır
- **WHEN** bir şifre yazıp `Şifreyi yenile` butonuna basar
- **THEN** `.error-messages` listesinde `Şifre yenileme bağlantısı geçersiz ya da süresi dolmuş` görünür
- **AND** adres `/reset-password` yolunda kalır

#### Scenario: AC-password-reset-018 Boş e-posta formu
- **GIVEN** ziyaretçi `/forgot-password` sayfasındadır
- **WHEN** alanı doldurmadan `Yenileme bağlantısı gönder` butonuna basar
- **THEN** `.error-messages` listesinde `E-posta boş bırakılamaz` görünür
