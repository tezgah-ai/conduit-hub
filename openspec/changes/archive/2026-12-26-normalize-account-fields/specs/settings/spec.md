## ADDED Requirements

### Requirement: Güncellemede kenar boşluğu ve uzunluk sınırı
Sistem, `PUT /api/user` isteğinde `username` ve `email` kenar boşluğunu atmalı (SHALL). Boş kalan alan `can't be blank`, 100 karakteri aşan `username` `is too long (maximum is 100 characters)`, 254 karakteri aşan `email` `is too long (maximum is 254 characters)` ile 422 almalı ve hiçbir alan değişmemelidir (MUST).

#### Scenario: AC-settings-026 Güncellemede kenar boşluğu atılır
- **GIVEN** `jake` kullanıcısı giriş yapmıştır ve yeni değerler kullanılmamıştır
- **WHEN** istemci `PUT /api/user` isteğini `username` değeri `"  JakeNew  "` ve `email` değeri `"  Jake.New@jake.jake  "` ile gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.username` alanı `JakeNew` olur
- **AND** `user.email` alanı `Jake.New@jake.jake` olur

#### Scenario: AC-settings-027 Yalnızca boşluktan oluşan alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"username": "   ", "email": "   "}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["can't be blank"], "email": ["can't be blank"]}}` olur
- **AND** `GET /api/user` eski `username` değerini döner

#### Scenario: AC-settings-028 Sınırı aşan alanlar
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini 101 karakterlik `username`, 255 karakterlik `email` ve `bio` değeri `yeni` ile gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"username": ["is too long (maximum is 100 characters)"], "email": ["is too long (maximum is 254 characters)"]}}` olur
- **AND** `GET /api/user` cevabında `user.bio` alanı değişmemiştir

## MODIFIED Requirements

### Requirement: Güncellemede username ve e-posta tekliği
Sistem, başka bir kullanıcının `username` ya da `email` değerini harf büyüklüğüne bakılmadan isteyen güncellemeye `has already been taken` mesajıyla 409 döndürmeli ve hiçbir alanı değiştirmemelidir (SHALL). Kullanıcının kendi mevcut `username` ve `email` değeri, harfleri farklı yazılsa da kullanılmış sayılmamalıdır (MUST NOT).

#### Scenario: AC-settings-009 Başkasının username'i
- **GIVEN** iki kullanıcı kayıtlıdır
- **WHEN** biri `PUT /api/user` isteğini ötekinin `username` değeriyle gönderir
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"]}}` olur
- **AND** `GET /api/user` isteği yapan kullanıcının eski username'ini döner

#### Scenario: AC-settings-010 Başkasının e-postası
- **GIVEN** iki kullanıcı kayıtlıdır
- **WHEN** biri `PUT /api/user` isteğini ötekinin `email` değeriyle gönderir
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"email": ["has already been taken"]}}` olur

#### Scenario: AC-settings-011 Kendi username ve e-postası
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini kendi mevcut `username` ve `email` değerleriyle gönderir
- **THEN** HTTP status 200 döner

#### Scenario: AC-settings-029 Başkasının değerleri farklı harflerle
- **GIVEN** iki kullanıcı kayıtlıdır
- **WHEN** biri `PUT /api/user` isteğini ötekinin `username` ve `email` değerlerinin büyük harfli halleriyle gönderir
- **THEN** HTTP status 409 döner
- **AND** gövde `{"errors": {"username": ["has already been taken"], "email": ["has already been taken"]}}` olur
- **AND** `GET /api/user` isteği yapan kullanıcının eski username'ini döner

#### Scenario: AC-settings-030 Kendi username'inin harflerini değiştirme
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"username": "Jake"}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.username` alanı `Jake` olur
