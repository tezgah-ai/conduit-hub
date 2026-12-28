## MODIFIED Requirements

### Requirement: Yeni makale bildirimi
Sistem, bir makale ilk kez yayımlandığında yazarın o andaki her takipçisine ve makale bir serideyse o serinin takipçilerine, `actor` alanı yazarı ve `article` alanı makaleyi gösteren `article` türünde bir bildirim oluşturmalıdır (SHALL). Yazara ve ne yazarı ne seriyi takip edene oluşmamalıdır (MUST NOT). Taslak, yayımlanmadan bildirim üretmemelidir (MUST NOT).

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
