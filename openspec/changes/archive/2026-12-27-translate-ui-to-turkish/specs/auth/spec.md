## MODIFIED Requirements

### Requirement: Kayıt ve giriş formları
Web uygulaması, `/register` sayfasında `Kayıt Ol` başlıklı ve `/login` sayfasında `Giriş Yap` başlıklı formlar sunmalı, başarılı işlemden sonra token'ı `localStorage`'da `jwtToken` anahtarıyla saklayıp ana sayfayı açmalıdır (SHALL). API hataları `.error-messages` listesinde Türkçe, her mesaj ayrı bir `li` olarak görünmelidir (MUST). Doğrulama API'ye bırakılmalı, tarayıcının kendi form doğrulaması gönderimi engellememelidir (MUST NOT).

#### Scenario: AC-auth-019 Formdan kayıt
- **GIVEN** ziyaretçi `/register` sayfasındadır
- **WHEN** `input[name="username"]`, `input[name="email"]` ve `input[name="password"]` alanlarını kullanılmamış geçerli bilgilerle doldurup `Kayıt Ol` butonuna basar
- **THEN** adres `/` olur
- **AND** navbar'da kullanıcının username'i görünür
- **AND** `localStorage`'daki `jwtToken` değeri boş değildir

#### Scenario: AC-auth-020 Formdan giriş
- **GIVEN** kayıtlı bir kullanıcının ziyaretçisi `/login` sayfasındadır
- **WHEN** `input[name="email"]` ve `input[name="password"]` alanlarını doğru bilgilerle doldurup `Giriş Yap` butonuna basar
- **THEN** adres `/` olur
- **AND** navbar'da kullanıcının username'i görünür
- **AND** `localStorage`'daki `jwtToken` değeri boş değildir

#### Scenario: AC-auth-021 Kullanılmış e-posta ile formdan kayıt
- **GIVEN** `jake@jake.jake` e-postalı bir kullanıcı kayıtlıdır ve ziyaretçi `/register` sayfasındadır
- **WHEN** kullanılmamış bir username, bu e-posta ve bir şifre ile formu gönderir
- **THEN** `.error-messages` listesinde `E-posta zaten kullanılıyor` görünür
- **AND** adres `/register` olarak kalır

#### Scenario: AC-auth-022 Boş kayıt formu
- **GIVEN** ziyaretçi `/register` sayfasındadır
- **WHEN** hiçbir alanı doldurmadan `Kayıt Ol` butonuna basar
- **THEN** `.error-messages` listesinde `Kullanıcı adı boş bırakılamaz` görünür
- **AND** `.error-messages` listesinde `E-posta boş bırakılamaz` görünür
- **AND** `.error-messages` listesinde `Şifre boş bırakılamaz` görünür

#### Scenario: AC-auth-023 Formdan yanlış şifre
- **GIVEN** kayıtlı bir kullanıcının ziyaretçisi `/login` sayfasındadır
- **WHEN** doğru e-posta ve yanlış şifre ile formu gönderir
- **THEN** `.error-messages` listesinde `E-posta ya da şifre hatalı` görünür
- **AND** adres `/login` olarak kalır
- **AND** `localStorage`'da `jwtToken` anahtarı bulunmaz

### Requirement: Navbar oturum durumunu gösterir
Web uygulaması, oturumsuz kullanıcıya navbar'da `Ana Sayfa`, `Giriş Yap` (`/login`) ve `Kayıt Ol` (`/register`) linklerini, oturumlu kullanıcıya `Ana Sayfa` linki ile `/profile/<username>` adresine giden username linkini göstermelidir (SHALL).

#### Scenario: AC-auth-024 Oturumsuz navbar
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ziyaretçi ana sayfayı açar
- **THEN** navbar'da `/login` adresine giden `Giriş Yap` linki görünür
- **AND** navbar'da `/register` adresine giden `Kayıt Ol` linki görünür
- **AND** navbar'da `Ana Sayfa` linki görünür

#### Scenario: AC-auth-025 Oturumlu navbar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** ana sayfa açılır
- **THEN** navbar'da `/profile/jake` adresine giden `jake` linki görünür
- **AND** navbar'da `Giriş Yap` linki bulunmaz
- **AND** navbar'da `Kayıt Ol` linki bulunmaz

### Requirement: Kalıcı oturum
Web uygulaması, sayfa yüklenirken `localStorage`'daki `jwtToken` ile oturumu geri yüklemelidir (SHALL). `GET /api/user` 401 dönerse token silinmeli ve kullanıcı oturumsuz sayılmalıdır (MUST). İstek 5xx ya da ağ hatasıyla sonuçlanırsa token korunmalıdır (MUST).

#### Scenario: AC-auth-026 Yenilemede oturum korunur
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** sayfa yenilenir
- **THEN** navbar'da `jake` linki görünür
- **AND** `window.__conduit_debug__.getAuthState()` `authenticated` döner

#### Scenario: AC-auth-027 Geçersiz token ile açılış
- **GIVEN** `localStorage`'da `jwtToken` değeri `abc.def.ghi` olarak durmaktadır
- **WHEN** ana sayfa açılır
- **THEN** navbar'da `Giriş Yap` linki görünür
- **AND** `localStorage`'da `jwtToken` anahtarı bulunmaz
- **AND** `window.__conduit_debug__.getAuthState()` `unauthenticated` döner

#### Scenario: AC-auth-028 Kullanıcı sorgusu sunucu hatası alır
- **GIVEN** `localStorage`'da bir `jwtToken` vardır ve `GET /api/user` HTTP 500 döner
- **WHEN** ana sayfa açılır
- **THEN** `window.__conduit_debug__.getAuthState()` `unavailable` döner
- **AND** `localStorage`'daki `jwtToken` değeri değişmez
