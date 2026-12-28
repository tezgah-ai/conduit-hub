## MODIFIED Requirements

### Requirement: Kullanıcı bilgilerini güncelleme
Sistem, geçerli token taşıyan `PUT /api/user` isteğinde yalnızca `user` nesnesinde gönderilen `email`, `username`, `password`, `image`, `bio` ve `hideCovers` alanlarını değiştirmeli ve güncel User döndürmelidir (SHALL). `bio` ve `image` için `null` ya da boş string değeri `null` olarak saklanmalıdır (MUST). Gönderilmeyen alanlar değişmemelidir (MUST NOT).

#### Scenario: AC-settings-001 Gönderilen alanlar değişir
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"bio": "I like to skateboard", "image": "https://example.com/jake.png"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.bio` alanı `I like to skateboard` olur
- **AND** `user.image` alanı `https://example.com/jake.png` olur
- **AND** `user.username` alanı değişmez
- **AND** `user.email` alanı değişmez
- **AND** `user.token` alanı `GET /api/user` isteğinde 200 aldıran bir JWT'dir
- **AND** `user` nesnesinde `password` alanı bulunmaz

#### Scenario: AC-settings-002 Username ve e-posta değişir
- **GIVEN** `jake` kullanıcısı giriş yapmıştır ve yeni username ile e-posta kullanılmamıştır
- **WHEN** istemci `PUT /api/user` isteğini yeni `username` ve `email` ile gönderir
- **THEN** HTTP status 200 döner
- **AND** aynı token ile `GET /api/user` yeni `username` değerini döner
- **AND** aynı token ile `GET /api/user` yeni `email` değerini döner

#### Scenario: AC-settings-003 Boş string ve null bio ile image'ı temizler
- **GIVEN** kullanıcının `bio` ve `image` değerleri doludur
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"bio": "", "image": null}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.bio` alanı `null` olur
- **AND** `user.image` alanı `null` olur

#### Scenario: AC-settings-004 Boş güncelleme hiçbir şeyi değiştirmez
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.username`, `user.email`, `user.bio` ve `user.image` alanları önceki değerleridir

#### Scenario: AC-settings-005 Şifre değişikliği
- **GIVEN** kullanıcı `jakejake` şifresiyle kayıtlıdır ve giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"password": "newpassword"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `newpassword` ile `POST /api/users/login` 200 döner
- **AND** `jakejake` ile `POST /api/users/login` 401 döner

### Requirement: Güncellemede alan doğrulaması
Sistem, `PUT /api/user` isteğinde gönderilen `email`, `username` ya da `password` değeri `null` veya boş string ise `can't be blank`; bir metin alanı string değilse (`bio` ve `image` için `null` hariç), `hideCovers` boolean değilse ya da `email` biçimi hatalıysa `is invalid` mesajıyla 422 döndürmelidir (SHALL). Reddedilen istek hiçbir alanı değiştirmemelidir (MUST NOT).

#### Scenario: AC-settings-006 Boş ve null zorunlu alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"email": "", "username": null, "password": ""}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["can't be blank"], "username": ["can't be blank"], "password": ["can't be blank"]}}` olur

#### Scenario: AC-settings-007 Geçersiz alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"email": "not-an-email", "bio": 5}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["is invalid"], "bio": ["is invalid"]}}` olur

#### Scenario: AC-settings-008 Reddedilen istek kısmen uygulanmaz
- **GIVEN** `jake` kullanıcısının `bio` değeri `null` olarak durmaktadır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"bio": "yeni", "email": "not-an-email"}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** `GET /api/user` cevabında `user.bio` alanı `null` kalır
