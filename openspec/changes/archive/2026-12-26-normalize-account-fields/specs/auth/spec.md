## ADDED Requirements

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

## MODIFIED Requirements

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
