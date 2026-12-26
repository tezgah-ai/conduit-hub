# account-deletion Specification

## Purpose

Giriş yapmış kullanıcının kendi hesabını ve hesabına bağlı içeriği API ve `/settings` sayfası üzerinden kalıcı olarak silmesini tanımlar.

## Requirements

### Requirement: Hesabın silinmesi
Sistem, geçerli token ve kullanıcının doğru şifresini taşıyan `DELETE /api/user` isteğiyle hesabı kalıcı olarak silmeli ve 204 döndürmelidir (SHALL).

#### Scenario: AC-account-deletion-001 Doğru şifreyle silme
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `DELETE /api/user` isteğini `{"user": {"password": "<doğru şifre>"}}` gövdesiyle gönderir
- **THEN** HTTP status 204 döner
- **AND** eski token ile `GET /api/user` 401 ve `{"errors": {"token": ["is invalid"]}}` döner
- **AND** eski e-posta ve şifreyle `POST /api/users/login` 401 döner
- **AND** `GET /api/profiles/jake` 404 döner

#### Scenario: AC-account-deletion-002 Silinen username ve e-posta yeniden kullanılabilir
- **GIVEN** makalesi olan bir kullanıcı hesabını silmiştir
- **WHEN** istemci aynı `username` ve `email` ile `POST /api/users` çağırır
- **THEN** HTTP status 201 döner
- **AND** `GET /api/articles?author=<username>` cevabında `articlesCount` `0` olur

### Requirement: Hesapla birlikte içeriğin silinmesi
Sistem, hesabı silinen kullanıcının taslaklar dahil bütün makalelerini ve başka makalelere yazdığı yorumları silmelidir (SHALL). Başkalarının kendi makaleleri ve yorumları kalmalıdır (MUST).

#### Scenario: AC-account-deletion-003 Makaleler silinir
- **GIVEN** kullanıcının başkasından yorum ve favori almış, yalnızca bu makalede kullanılan bir etiket taşıyan yayımlanmış bir makalesi ve bir taslağı vardır
- **WHEN** kullanıcı hesabını siler
- **THEN** HTTP status 204 döner
- **AND** `GET /api/articles/:slug` 404 ve `{"errors": {"article": ["not found"]}}` döner
- **AND** `GET /api/articles?author=<username>` cevabında `articlesCount` `0` olur
- **AND** `GET /api/tags` cevabında o etiket bulunmaz

#### Scenario: AC-account-deletion-004 Başka makalelerdeki yorumlar silinir
- **GIVEN** başka bir yazarın makalesinde hem silinecek kullanıcının hem üçüncü bir kullanıcının yorumu vardır
- **WHEN** silinecek kullanıcı hesabını siler
- **THEN** `GET /api/articles/:slug/comments` cevabında silinen kullanıcının yorumu bulunmaz
- **AND** üçüncü kullanıcının yorumu bulunur
- **AND** makale `GET /api/articles/:slug` ile 200 döner

### Requirement: Hesapla birlikte etkileşimlerin silinmesi
Sistem, hesabı silinen kullanıcının favorilerini, iki yöndeki takip ilişkilerini, aldığı bildirimleri ve eylemleriyle başkalarında oluşan bildirimleri silmelidir (SHALL).

#### Scenario: AC-account-deletion-005 Favori sayısı düşer
- **GIVEN** başka bir yazarın makalesini yalnızca silinecek kullanıcı favorilerine eklemiştir
- **WHEN** kullanıcı hesabını siler
- **THEN** `GET /api/articles/:slug` cevabında `article.favoritesCount` `0` olur

#### Scenario: AC-account-deletion-006 Başkalarının bildirimleri silinir
- **GIVEN** silinecek kullanıcı başka bir kullanıcıyı takip etmiş, makalesini favorilemiş ve ona yorum yazmıştır
- **WHEN** silinecek kullanıcı hesabını siler
- **THEN** öteki kullanıcının `GET /api/notifications` cevabında `notificationsCount` `0` olur
- **AND** `unreadCount` `0` olur

#### Scenario: AC-account-deletion-007 Takip edilen ve takip eden hesabın silinmesi
- **GIVEN** bir kullanıcı silinecek kullanıcıyı takip etmektedir ve silinecek kullanıcı da onu takip etmektedir
- **WHEN** silinecek kullanıcı hesabını siler
- **THEN** HTTP status 204 döner
- **AND** kalan kullanıcının `GET /api/articles/feed` cevabında `articlesCount` `0` olur

### Requirement: Silmede şifre ve oturum kontrolü
Sistem, `DELETE /api/user` isteğinde oturum yoksa 401, `user.password` eksik, `null` ya da boşsa `can't be blank`, string değilse ya da yanlışsa `is invalid` ile 422 döndürmelidir (SHALL). Oturum şifreden önce denetlenmeli, reddedilen istek hiçbir şey silmemelidir (MUST).

#### Scenario: AC-account-deletion-008 Yanlış şifre
- **GIVEN** makalesi olan `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `DELETE /api/user` isteğini yanlış bir şifreyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"password": ["is invalid"]}}` olur
- **AND** aynı token ile `GET /api/user` 200 döner
- **AND** makalesi `GET /api/articles/:slug` ile 200 döner

#### Scenario: AC-account-deletion-009 Şifre gönderilmez
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `DELETE /api/user` isteğini gövdesiz gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"password": ["can't be blank"]}}` olur
- **AND** aynı token ile `GET /api/user` 200 döner

#### Scenario: AC-account-deletion-010 String olmayan şifre
- **GIVEN** `jake` kullanıcısı giriş yapmıştır
- **WHEN** istemci `DELETE /api/user` isteğini `{"user": {"password": 5}}` gövdesiyle gönderir
- **THEN** HTTP status 422 döner
- **AND** gövde `{"errors": {"password": ["is invalid"]}}` olur

#### Scenario: AC-account-deletion-011 Token'sız silme
- **GIVEN** API çalışıyor
- **WHEN** istemci `DELETE /api/user` isteğini `Authorization` header'ı ve gövde olmadan gönderir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is missing"]}}` olur

#### Scenario: AC-account-deletion-012 Tekrarlanan silme
- **GIVEN** kullanıcı hesabını silmiştir
- **WHEN** aynı token ve gövdeyle `DELETE /api/user` yeniden gönderilir
- **THEN** HTTP status 401 döner
- **AND** gövde `{"errors": {"token": ["is invalid"]}}` olur

### Requirement: Ayarlar sayfasından hesap silme
Web uygulaması, `/settings` sayfasında `input[name="currentPassword"]` alanı ve `Delete Account` butonu sunmalıdır (SHALL). Başarılı silmede token silinip ana sayfa açılmalıdır (MUST). API hataları `.error-messages` listesinde `<alan> <mesaj>` biçiminde görünmelidir (MUST).

#### Scenario: AC-account-deletion-013 Formdan silme
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="currentPassword"]` alanına doğru şifresini yazıp `Delete Account` butonuna basar
- **THEN** adres `/` olur
- **AND** `localStorage`'da `jwtToken` anahtarı bulunmaz
- **AND** navbar'da `Sign in` linki görünür
- **AND** `GET /api/profiles/jake` 404 döner

#### Scenario: AC-account-deletion-014 Formda yanlış şifre
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="currentPassword"]` alanına yanlış bir şifre yazıp `Delete Account` butonuna basar
- **THEN** `.error-messages` listesinde `password is invalid` görünür
- **AND** adres `/settings` olarak kalır
- **AND** navbar'da `jake` linki görünür

#### Scenario: AC-account-deletion-015 Formda boş şifre
- **GIVEN** `jake` kullanıcısı `/settings` sayfasındadır
- **WHEN** `input[name="currentPassword"]` alanını doldurmadan `Delete Account` butonuna basar
- **THEN** `.error-messages` listesinde `password can't be blank` görünür
- **AND** adres `/settings` olarak kalır
