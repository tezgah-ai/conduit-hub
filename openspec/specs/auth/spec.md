# auth Specification

## Purpose

Ziyaretçinin hesap açmasını, giriş yapmasını ve JWT ile taşınan oturumunun API'de ve web uygulamasında nasıl davrandığını tanımlar.

## Requirements

### Requirement: Kullanıcı kaydı
Sistem, geçerli `username`, `email` ve `password` taşıyan `POST /api/users` isteğiyle hesap oluşturmalı ve User biçiminde, JWT taşıyan bir cevap döndürmelidir (SHALL). Cevap şifreyi içermemelidir (MUST NOT).

#### Scenario: AC-auth-001 Geçerli bilgilerle kayıt
- **GIVEN** `jake` username'i ve `jake@jake.jake` e-postası kullanılmamıştır
- **WHEN** istemci `POST /api/users` isteğini `{"user": {"username": "jake", "email": "jake@jake.jake", "password": "jakejake"}}` gövdesiyle gönderir
- **THEN** HTTP status 201 döner
- **AND** `Content-Type` header'ı `application/json` ile başlar
- **AND** `user.username` alanı `jake` olur
- **AND** `user.email` alanı `jake@jake.jake` olur
- **AND** `user.bio` alanı `null` olur
- **AND** `user.image` alanı `null` olur
- **AND** `user.token` alanı nokta ile ayrılmış üç parçalı bir JWT'dir
- **AND** `user` nesnesinde `password` alanı bulunmaz

### Requirement: Alan doğrulaması
Sistem, kayıt ve giriş isteklerinde eksik, `null` ya da boş string olan zorunlu alan için `can't be blank`, string olmayan ya da biçimi hatalı alan için `is invalid` mesajını alan adıyla `errors` nesnesinde toplayıp 422 döndürmelidir (SHALL). `user` nesnesi yoksa bütün zorunlu alanlar eksik sayılmalıdır (MUST). Doğrulama, teklik ve kimlik kontrolünden önce yapılmalıdır (MUST).

#### Scenario: AC-auth-002 Kayıtta bütün alanlar eksik
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` isteğini `{"user": {}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["can't be blank"], "email": ["can't be blank"], "password": ["can't be blank"]}}` olur

#### Scenario: AC-auth-003 Boş string ve null alan
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` isteğini `username` değeri `""`, `password` değeri `null` ve geçerli bir `email` ile gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["can't be blank"], "password": ["can't be blank"]}}` olur

#### Scenario: AC-auth-004 Kayıtta geçersiz e-posta
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` isteğini `email` değeri `not-an-email` ve öteki alanları geçerli olacak şekilde gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["is invalid"]}}` olur

#### Scenario: AC-auth-005 String olmayan alan
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` isteğini `username` değeri `5` sayısı ve öteki alanları geçerli olacak şekilde gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["is invalid"]}}` olur

#### Scenario: AC-auth-006 Doğrulama teklik kontrolünden önce gelir
- **GIVEN** `jake` username'li bir kullanıcı kayıtlıdır
- **WHEN** istemci `POST /api/users` isteğini `username` değeri `jake`, `email` değeri `not-an-email` ve geçerli bir `password` ile gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["is invalid"]}}` olur

### Requirement: Username ve e-posta tekliği
Sistem, kullanılmış bir `username` ya da `email` ile yapılan kayıt isteğine 409 döndürmeli ve kullanılmış her alan için `has already been taken` mesajını vermelidir (SHALL). Değerler harf büyüklüğüne bakılmadan karşılaştırılmalı ve bu teklik veritabanında da korunmalıdır (MUST).

#### Scenario: AC-auth-007 Kullanılmış username
- **GIVEN** `jake` username'li bir kullanıcı kayıtlıdır
- **WHEN** istemci aynı username ve kullanılmamış bir e-posta ile `POST /api/users` çağırır
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"]}}` olur

#### Scenario: AC-auth-008 Kullanılmış e-posta
- **GIVEN** `jake@jake.jake` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci aynı e-posta ve kullanılmamış bir username ile `POST /api/users` çağırır
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"email": ["has already been taken"]}}` olur

#### Scenario: AC-auth-009 Username ve e-posta birlikte kullanılmış
- **GIVEN** `jake` username'li ve `jake@jake.jake` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci aynı username ve aynı e-posta ile `POST /api/users` çağırır
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"], "email": ["has already been taken"]}}` olur

#### Scenario: AC-auth-031 Harf büyüklüğü farklı username
- **GIVEN** `jake` username'li bir kullanıcı kayıtlıdır
- **WHEN** istemci `username` değeri `JAKE` ve kullanılmamış bir e-posta ile `POST /api/users` çağırır
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"]}}` olur

#### Scenario: AC-auth-032 Harf büyüklüğü farklı e-posta
- **GIVEN** `foo@x.com` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci `email` değeri `Foo@X.com` ve kullanılmamış bir username ile `POST /api/users` çağırır
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"email": ["has already been taken"]}}` olur

#### Scenario: AC-auth-033 Aynı anda gelen iki kayıt
- **GIVEN** `foo@x.com` e-postası hiçbir harf biçimiyle kullanılmamıştır
- **WHEN** istemci farklı username'lerle, `email` değeri birinde `foo@x.com` ötekinde `FOO@x.com` olan iki `POST /api/users` isteğini aynı anda gönderir
- **THEN** isteklerden biri 201 alır
- **AND** öteki istek 409 alır

### Requirement: Giriş
Sistem, doğru `email` ve `password` ile yapılan `POST /api/users/login` isteğine 200 ve User döndürmelidir (SHALL). `email`, baştaki ve sondaki boşluğu atılıp harf büyüklüğüne bakılmadan eşleştirilmelidir (MUST). Yanlış şifre ve kayıtlı olmayan e-posta aynı 401 cevabını almalıdır (MUST).

#### Scenario: AC-auth-010 Doğru bilgilerle giriş
- **GIVEN** `jake@jake.jake` e-postası ve `jakejake` şifresiyle kayıtlı `jake` kullanıcısı vardır
- **WHEN** istemci bu bilgilerle `POST /api/users/login` çağırır
- **THEN** HTTP status 200 döner
- **AND** `user.username` alanı `jake` olur
- **AND** `user.email` alanı `jake@jake.jake` olur
- **AND** `user.token` alanı `GET /api/user` isteğinde 200 aldıran bir JWT'dir

#### Scenario: AC-auth-011 Yanlış şifre
- **GIVEN** `jake@jake.jake` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci bu e-posta ve yanlış bir şifre ile `POST /api/users/login` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"credentials": ["invalid"]}}` olur

#### Scenario: AC-auth-012 Kayıtlı olmayan e-posta
- **GIVEN** `nobody@jake.jake` e-postalı bir kullanıcı yoktur
- **WHEN** istemci bu e-posta ile `POST /api/users/login` çağırır
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"credentials": ["invalid"]}}` olur

#### Scenario: AC-auth-013 Girişte eksik alanlar
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users/login` isteğini `{"user": {}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["can't be blank"], "password": ["can't be blank"]}}` olur

#### Scenario: AC-auth-014 Girişte geçersiz e-posta
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users/login` isteğini `email` değeri `not-an-email` ve dolu bir `password` ile gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["is invalid"]}}` olur

#### Scenario: AC-auth-034 Farklı harflerle yazılmış e-postayla giriş
- **GIVEN** `Jake.Doe@jake.jake` e-postasıyla kayıtlı bir kullanıcı vardır
- **WHEN** istemci `email` değeri `jake.doe@JAKE.JAKE` ve doğru şifre ile `POST /api/users/login` çağırır
- **THEN** HTTP status 200 döner
- **AND** `user.email` alanı `Jake.Doe@jake.jake` olur

#### Scenario: AC-auth-035 Kenar boşluklu e-postayla giriş
- **GIVEN** `jake@jake.jake` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci `email` değeri `"  jake@jake.jake  "` ve doğru şifre ile `POST /api/users/login` çağırır
- **THEN** HTTP status 200 döner

### Requirement: Mevcut kullanıcı
Sistem, `Authorization: Token <jwt>` header'ı geçerli bir token taşıyan `GET /api/user` isteğine o kullanıcıyı döndürmeli, token yoksa ya da geçersizse 401 döndürmelidir (SHALL).

#### Scenario: AC-auth-015 Geçerli token
- **GIVEN** `jake` kullanıcısı kayıt cevabından bir token almıştır
- **WHEN** istemci `GET /api/user` isteğini `Authorization: Token <jwt>` header'ı ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.username` alanı `jake` olur
- **AND** `user.email` alanı kullanıcının e-postası olur
- **AND** `user.token` alanı boş olmayan bir JWT'dir

#### Scenario: AC-auth-016 Token yok
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user` isteğini `Authorization` header'ı olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-auth-017 Geçersiz token
- **GIVEN** API çalışıyor
- **WHEN** istemci `GET /api/user` isteğini `Authorization: Token abc.def.ghi` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-auth-018 Farklı authorization şeması
- **GIVEN** `jake` kullanıcısının geçerli bir token'ı vardır
- **WHEN** istemci `GET /api/user` isteğini `Authorization: Bearer <jwt>` header'ı ile gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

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

### Requirement: Debug interface
Web uygulaması, `window.__conduit_debug__` üzerinde `getToken`, `getAuthState` ve `getCurrentUser` fonksiyonlarını `docs/product/SELECTORS.md`'deki biçimde sunmalıdır (SHALL).

#### Scenario: AC-auth-029 Oturumlu kullanıcıda debug interface
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** test `window.__conduit_debug__` fonksiyonlarını çağırır
- **THEN** `getToken()` `localStorage`'daki `jwtToken` değerini döner
- **AND** `getAuthState()` `authenticated` döner
- **AND** `getCurrentUser()` `username`, `email`, `bio`, `image` ve `token` alanlarını taşıyan, `username` değeri `jake` olan bir nesne döner

#### Scenario: AC-auth-030 Oturumsuz kullanıcıda debug interface
- **GIVEN** `localStorage`'da `jwtToken` yoktur
- **WHEN** ana sayfa açılıp `window.__conduit_debug__` fonksiyonları çağrılır
- **THEN** `getToken()` `null` döner
- **AND** `getAuthState()` `unauthenticated` döner
- **AND** `getCurrentUser()` `null` döner

### Requirement: Kayıtta kenar boşluğu
Sistem, kayıtta `username` ve `email` değerlerinin baştaki ve sondaki boşluğunu atmalı ve değeri kalan harfleri değiştirmeden saklamalıdır (SHALL). Geriye boş değer kalırsa o alan için `can't be blank` ile 422 döndürmelidir (MUST).

#### Scenario: AC-auth-036 Kenar boşluğu atılır ve harfler korunur
- **GIVEN** `JakeDoe` username'i ve `Jake.Doe@jake.jake` e-postası hiçbir harf biçimiyle kullanılmamıştır
- **WHEN** istemci `POST /api/users` isteğini `username` değeri `"  JakeDoe  "`, `email` değeri `"  Jake.Doe@jake.jake  "` ve geçerli bir `password` ile gönderir
- **THEN** HTTP status 201 döner
- **AND** `user.username` alanı `JakeDoe` olur
- **AND** `user.email` alanı `Jake.Doe@jake.jake` olur

#### Scenario: AC-auth-037 Yalnızca boşluktan oluşan alanlar
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` isteğini `username` ve `email` değerleri `"   "` ve geçerli bir `password` ile gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["can't be blank"], "email": ["can't be blank"]}}` olur

#### Scenario: AC-auth-038 Kenar boşluğuyla ayrılan ikinci hesap
- **GIVEN** `jake` username'li ve `jake@jake.jake` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci `POST /api/users` isteğini `username` değeri `" jake "`, `email` değeri `" jake@jake.jake "` ve geçerli bir `password` ile gönderir
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"], "email": ["has already been taken"]}}` olur

### Requirement: Kayıtta uzunluk sınırı
Sistem, kayıtta kenar boşluğu atıldıktan sonra 100 karakteri aşan `username` için `is too long (maximum is 100 characters)`, 254 karakteri aşan `email` için `is too long (maximum is 254 characters)` mesajıyla 422 döndürmelidir (SHALL).

#### Scenario: AC-auth-039 Sınırdaki uzunluklar kabul edilir
- **GIVEN** kullanılacak değerler kayıtlı değildir
- **WHEN** istemci `POST /api/users` isteğini kenarlarında boşluk olan 100 karakterlik bir `username`, 254 karakterlik geçerli bir `email` (64 karakterlik local part) ve geçerli bir `password` ile gönderir
- **THEN** HTTP status 201 döner
- **AND** `user.username` alanı 100 karakterdir
- **AND** `user.email` alanı 254 karakterdir

#### Scenario: AC-auth-040 Sınırı bir karakter aşan alanlar
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` isteğini 101 karakterlik `username`, 255 karakterlik `email` ve geçerli bir `password` ile gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["is too long (maximum is 100 characters)"], "email": ["is too long (maximum is 254 characters)"]}}` olur

#### Scenario: AC-auth-041 Aşırı uzun username sunucu hatası vermez
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users` isteğini rastgele karakterlerden oluşan 100000 karakterlik `username` ve geçerli öteki alanlarla gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["is too long (maximum is 100 characters)"]}}` olur
