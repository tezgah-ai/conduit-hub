## ADDED Requirements

### Requirement: Yeni makale bildirimi
Sistem, bir makale ilk kez yayımlandığında yazarın o andaki her takipçisine, `actor` alanı yazarı ve `article` alanı makaleyi gösteren `article` türünde bir bildirim oluşturmalıdır (SHALL). Yazara ve takip etmeyenlere oluşmamalıdır (MUST NOT). Taslak, yayımlanmadan bildirim üretmemelidir (MUST NOT).

#### Scenario: AC-notifications-061 Yayımlanan makale takipçiye bildirilir
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir
- **WHEN** yazar `draft` alanı olmayan bir `POST /api/articles` isteği gönderir ve takipçi `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `article` olur
- **AND** `notifications[0].actor.username` alanı yazarın username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** `notifications[0].read` alanı `false` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-062 Yalnızca takipçiler bildirim alır
- **GIVEN** yeni bir yazarı iki kullanıcı takip etmektedir ve takip etmeyen üçüncü bir yeni kullanıcı vardır
- **WHEN** yazar bir makale yayımlar
- **THEN** iki takipçinin `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** üçüncü kullanıcının cevabında `notificationsCount` alanı `0` olur
- **AND** yazarın cevabında `article` türünde bildirim bulunmaz

#### Scenario: AC-notifications-063 Taslak yayımlanınca bildirilir
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir ve yazar bir taslak oluşturmuştur
- **WHEN** takipçi `GET /api/notifications` çağırır, yazar `PUT /api/articles/<slug>` ile `draft` değerini `false` yapar ve takipçi yeniden çağırır
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notificationsCount` alanı `1` olur
- **AND** ikinci cevapta `notifications[0].type` alanı `article` olur

### Requirement: Zamanlanmış makale bildirimi
Sistem, zamanlanmış makalenin yayın zamanı geldiğinde, başka bir istek gerekmeden `article` bildirimini takipçinin bildirim listesinde ve veri dışa aktarmasında göstermelidir (SHALL). Bildirimin `createdAt` değeri yayın zamanı olmalıdır (MUST). Yayın zamanından sonra gelen takibi bırakma ya da engelleme bu bildirimi önlememelidir (MUST NOT).

#### Scenario: AC-notifications-064 Zamanı gelen makale bildirilir
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir ve yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** takipçi yayın zamanından önce, sonra da yayın zamanı geçince arada başka istek olmadan `GET /api/notifications` çağırır
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notifications[0].type` alanı `article` olur
- **AND** ikinci cevapta `notifications[0].createdAt` alanı seçilen yayın zamanıdır

#### Scenario: AC-notifications-070 Yayın zamanından sonraki engelleme bildirimi önlemez
- **GIVEN** `ali` ve `ayse` yeni bir yazarı takip etmektedir ve yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** yayın zamanı geçince arada başka istek olmadan yazar `ali` kullanıcısını engeller, `ayse` yazarı engeller ve ikisi `GET /api/notifications` çağırır
- **THEN** `ali` kullanıcısının cevabında `notificationsCount` alanı `1` ve `notifications[0].type` alanı `article` olur
- **AND** `ayse` kullanıcısının cevabında `notificationsCount` alanı `1` ve `notifications[0].type` alanı `article` olur

#### Scenario: AC-notifications-072 Dışa aktarma zamanı gelen makalenin bildirimini taşır
- **GIVEN** yeni bir kullanıcı yeni bir yazarı takip etmektedir ve yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** yayın zamanı geçince takipçi arada başka istek olmadan `GET /api/user/export` çağırır
- **THEN** `notifications` alanında `type` değeri `article`, `actor` değeri yazarın username'i, `read` değeri `false` olan tek öğe bulunur
- **AND** bu öğenin `article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** bu öğenin `createdAt` alanı seçilen yayın zamanıdır

### Requirement: Yeni makale bildiriminin kalıcılığı
Sistem, yayımlanmış makale güncellendiğinde yeni bildirim oluşturmamalı ve mevcut olanı okunmamış yapmamalıdır (MUST NOT). Yayımdan sonra takip edene geçmiş makaleler bildirilmemelidir (MUST NOT). Takibi bırakma `article` bildirimlerini silmemeli (MUST NOT), makalenin silinmesi silmelidir (SHALL).

#### Scenario: AC-notifications-065 Güncelleme yeniden bildirmez
- **GIVEN** takipçi, yazarın yeni makalesinin bildirimini okunmuş yapmıştır
- **WHEN** yazar `PUT /api/articles/<slug>` ile başlığı değiştirip `draft: false` gönderir ve takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `0` olur

#### Scenario: AC-notifications-066 Sonradan takip eden bildirim almaz
- **GIVEN** yeni bir yazar bir makale yayımlamıştır
- **WHEN** yeni bir kullanıcı yazarı takip eder ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-067 Takibi bırakınca
- **GIVEN** takipçi, yazarın bir makalesinin bildirimini almış, sonra yazarı takip etmeyi bırakmıştır
- **WHEN** yazar ikinci bir makale yayımlar ve eski takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].article.title` alanı ilk makalenin başlığıdır

#### Scenario: AC-notifications-068 Makale silinince bildirim silinir
- **GIVEN** takipçi, yazarın yeni makalesinin bildirimini almıştır
- **WHEN** yazar `DELETE /api/articles/<slug>` çağırır ve takipçi `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

### Requirement: Bildirimler sayfasında yeni makale bildirimi
Web uygulaması, `article` bildirimini `/notifications` sayfasında `<username>, <title> makalesini yayımladı` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-notifications-069 Yeni makale bildirimi makaleye götürür
- **GIVEN** takipçinin, yazarın yeni makalesi için bir bildirimi vardır
- **WHEN** takipçi `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username>, <title> makalesini yayımladı` olur
- **AND** adres `/article/<slug>` olur
