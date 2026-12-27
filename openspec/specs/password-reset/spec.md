# password-reset Specification

## Purpose

Şifresini unutan kullanıcının e-postasına gelen tek kullanımlık bağlantıyla yeni şifre belirleyip hesabına tekrar girmesini tanımlar.

## Requirements

### Requirement: Şifre yenileme bağlantısı isteme
Sistem, `POST /api/users/password-reset` isteğindeki `email` kayıtlıysa o adrese yeni şifre belirleme bağlantısı göndermelidir (SHALL). E-posta, girişteki gibi doğrulanmalı ve eşleştirilmelidir (MUST). Geçerli biçimli her e-posta, kayıtlı olsun olmasın, aynı 204 cevabını almalıdır (MUST).

#### Scenario: AC-password-reset-001 Kayıtlı e-postaya bağlantı gider
- **GIVEN** `jake@jake.jake` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci `POST /api/users/password-reset` isteğini `{"user": {"email": "jake@jake.jake"}}` gövdesiyle gönderir
- **THEN** HTTP status 204 döner
- **AND** `GET /api/test/mails?to=jake@jake.jake` cevabında `mails[0].to` alanı `jake@jake.jake` olur
- **AND** `mails[0].body` alanı web uygulamasının adresiyle başlayan, yolu `/reset-password` olan ve `token` parametresi taşıyan bir URL içerir

#### Scenario: AC-password-reset-002 Kayıtlı olmayan e-posta aynı cevabı alır
- **GIVEN** `nobody@jake.jake` e-postalı bir kullanıcı yoktur
- **WHEN** istemci bu e-posta ile `POST /api/users/password-reset` çağırır
- **THEN** HTTP status 204 döner
- **AND** `GET /api/test/mails?to=nobody@jake.jake` cevabında `mails` boş listedir

#### Scenario: AC-password-reset-003 Farklı harf ve kenar boşluğuyla yazılmış e-posta
- **GIVEN** `Jake.Doe@jake.jake` e-postalı bir kullanıcı kayıtlıdır
- **WHEN** istemci `email` değeri `"  jake.doe@JAKE.JAKE  "` ile `POST /api/users/password-reset` çağırır
- **THEN** HTTP status 204 döner
- **AND** `GET /api/test/mails?to=Jake.Doe@jake.jake` cevabında bağlantıyı taşıyan bir mail bulunur

#### Scenario: AC-password-reset-004 E-posta eksik
- **GIVEN** API çalışıyor
- **WHEN** istemci `POST /api/users/password-reset` isteğini `{"user": {}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["can't be blank"]}}` olur

#### Scenario: AC-password-reset-005 Geçersiz e-posta
- **GIVEN** API çalışıyor
- **WHEN** istemci `email` değeri `not-an-email` ile `POST /api/users/password-reset` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"email": ["is invalid"]}}` olur

### Requirement: Bağlantıyla yeni şifre belirleme
Sistem, geçerli bir `token` ve `password` taşıyan `PUT /api/users/password-reset` isteğiyle hesabın şifresini değiştirmeli ve 204 döndürmelidir (SHALL). Eksik ya da boş alan `can't be blank`, tanınmayan ya da artık geçerli olmayan `token` `is invalid` ile 422 almalıdır (MUST). Reddedilen istek şifreyi değiştirmemeli ve bağlantıyı tüketmemelidir (MUST NOT).

#### Scenario: AC-password-reset-006 Yeni şifre belirlenir
- **GIVEN** `jakejake` şifreli kullanıcı bağlantı istemiş ve maildeki token'ı almıştır
- **WHEN** istemci `PUT /api/users/password-reset` isteğini `{"user": {"token": "<token>", "password": "newpassword"}}` gövdesiyle gönderir
- **THEN** HTTP status 204 döner
- **AND** `newpassword` ile `POST /api/users/login` 200 döner
- **AND** `jakejake` ile `POST /api/users/login` 401 döner

#### Scenario: AC-password-reset-007 Kullanılmış bağlantı
- **GIVEN** bir token ile şifre `newpassword` olarak değiştirilmiştir
- **WHEN** istemci aynı token ve `password` değeri `thirdpassword` ile `PUT /api/users/password-reset` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur
- **AND** `newpassword` ile `POST /api/users/login` 200 döner

#### Scenario: AC-password-reset-008 Uydurma token
- **GIVEN** API çalışıyor
- **WHEN** istemci `token` değeri `not-a-real-token` ve dolu bir `password` ile `PUT /api/users/password-reset` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-password-reset-009 Alanlar eksik
- **GIVEN** API çalışıyor
- **WHEN** istemci `PUT /api/users/password-reset` isteğini `{"user": {}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"token": ["can't be blank"], "password": ["can't be blank"]}}` olur

#### Scenario: AC-password-reset-010 Boş şifre bağlantıyı tüketmez
- **GIVEN** kullanıcının geçerli bir token'ı vardır ve boş `password` ile yaptığı istek 422 almıştır
- **WHEN** istemci aynı token ve dolu bir `password` ile `PUT /api/users/password-reset` çağırır
- **THEN** HTTP status 204 döner

### Requirement: Eski bağlantıların geçersizleşmesi
Sistem, aynı hesap için yeni bir bağlantı istendiğinde ya da hesabın şifresi veya e-postası `PUT /api/user` ile değiştiğinde daha önce verilmiş bağlantıları geçersiz saymalıdır (SHALL).

#### Scenario: AC-password-reset-011 Yeni bağlantı eskisini geçersiz kılar
- **GIVEN** kullanıcı art arda iki kez bağlantı istemiştir
- **WHEN** istemci ilk maildeki token ve dolu bir `password` ile `PUT /api/users/password-reset` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

#### Scenario: AC-password-reset-012 Ayarlardan şifre değişince bağlantı geçersizleşir
- **GIVEN** kullanıcı bağlantı istemiş, sonra şifresini `PUT /api/user` ile değiştirmiştir
- **WHEN** istemci maildeki token ve dolu bir `password` ile `PUT /api/users/password-reset` çağırır
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

### Requirement: Test posta kutusu
Sistem, test posta kutusu etkinleştirilmiş ortamda mailleri gerçek adrese göndermeden saklamalı ve `GET /api/test/mails?to=<email>` isteğine o adrese yazılanları en yeni önce olacak şekilde `{"mails": [{"to", "subject", "body"}]}` biçiminde döndürmelidir (SHALL).

#### Scenario: AC-password-reset-013 Mailler en yeni önce listelenir
- **GIVEN** bir kullanıcı art arda iki kez bağlantı istemiştir
- **WHEN** istemci `GET /api/test/mails?to=<email>` çağırır
- **THEN** HTTP status 200 döner
- **AND** `mails` listesinde iki mail bulunur
- **AND** `mails[0].body` içindeki token ile `PUT /api/users/password-reset` 204 döner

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
