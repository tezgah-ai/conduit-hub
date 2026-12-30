## MODIFIED Requirements

### Requirement: Kullanıcı bilgilerini güncelleme
Sistem, geçerli token taşıyan `PUT /api/user` isteğinde yalnızca `user` nesnesinde gönderilen `email`, `username`, `password`, `image`, `bio`, `hideCovers` ve `links` alanlarını değiştirmeli ve güncel User döndürmelidir (SHALL). `bio` ve `image` için `null` ya da boş string değeri `null` olarak saklanmalıdır (MUST). Gönderilmeyen alanlar değişmemelidir (MUST NOT).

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
