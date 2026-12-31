## ADDED Requirements

### Requirement: Haftalık hedef bildirimi
Sistem, yeni bir okuma bu haftaki okuma sayısını haftalık hedefin altından hedefe çıkardığında okuyucuya `goal` türünde, `actor` alanı okuyucunun kendisi ve `article` alanı `null` olan bir bildirim oluşturmalıdır (SHALL). Sayı, hedefte gösterilen sayıdır. Hedefi olmayana ve yalnızca hedef koyarak ya da düşürerek ulaşılan durumda bildirim oluşmamalıdır (MUST NOT).

#### Scenario: AC-notifications-073 Hedefe ulaştıran okuma bildirilir
- **GIVEN** haftalık hedefi `2` olan yeni bir kullanıcı ve başka bir yazarın iki yazısı vardır
- **WHEN** kullanıcı birinci yazı için `POST /api/articles/<slug>/reads` çağırıp `GET /api/notifications` ister, sonra ikinci yazı için aynısını yapar
- **THEN** ilk cevapta `notificationsCount` alanı `0` olur
- **AND** ikinci cevapta `notificationsCount` ve `unreadCount` alanları `1` olur
- **AND** `notifications[0].type` alanı `goal` olur
- **AND** `notifications[0].actor.username` alanı kullanıcının kendi username'idir
- **AND** `notifications[0].article` alanı `null` olur

#### Scenario: AC-notifications-074 Aynı yazıyı yeniden okumak hedefe saydırmaz
- **GIVEN** haftalık hedefi `2` olan yeni bir kullanıcı vardır
- **WHEN** kullanıcı aynı yazı için iki kez `POST /api/articles/<slug>/reads` çağırır
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-075 Zaten aşılmış hedefi koymak bildirim getirmez
- **GIVEN** hedefi olmayan yeni bir kullanıcı bu hafta iki yazı okumuştur
- **WHEN** haftalık hedefini `2` yapar ve üçüncü bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-076 Hedefi olmayan kullanıcı
- **GIVEN** haftalık hedefi olmayan yeni bir kullanıcı vardır
- **WHEN** başka bir yazarın yazısını okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-077 Okuma kaydı kapalıyken
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı okuma geçmişini kapatmıştır
- **WHEN** başka bir yazarın yazısını okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Haftada en çok bir hedef bildirimi
Sistem, bir kullanıcıya aynı hafta içinde en çok bir `goal` bildirimi oluşturmalıdır (SHALL). Hedefin değiştirilmesi ya da kaldırılıp yeniden konması bu sınırı sıfırlamamalıdır (MUST NOT). Oluşan bildirim, hedef sonradan değişse ya da kaldırılsa da kalmalıdır (MUST). Yeni haftada hedefe yeniden ulaşılınca yeni bildirim oluşmalıdır (SHALL).

#### Scenario: AC-notifications-078 Hedefi yükseltince ikinci bildirim gelmez
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı bir yazı okuyup `goal` bildirimini almıştır
- **WHEN** hedefini `2` yapar ve ikinci bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-notifications-079 Hedefi kaldırıp yeniden koyunca ikinci bildirim gelmez
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı bir yazı okuyup `goal` bildirimini almıştır
- **WHEN** hedefini kaldırır, yeniden `2` olarak koyar ve ikinci bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

### Requirement: Hedef bildiriminin kapatılması
Sistem, `goal` türünü kapatmış kullanıcıya hedef bildirimi oluşturmamalıdır (MUST NOT). Tür yeniden açılınca, kapalıyken ulaşılan hedef bildirilmemelidir (MUST NOT).

#### Scenario: AC-notifications-080 Kapalıyken ulaşılan hedef bildirilmez
- **GIVEN** haftalık hedefi `1` olan yeni bir kullanıcı `notificationPreferences.goal` değerini `false` yapmış ve bir yazı okumuştur
- **WHEN** türü yeniden açar ve ikinci bir yazıyı okur
- **THEN** `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Bildirimler sayfasında hedef bildirimi
Web uygulaması, `goal` bildirimini `/notifications` sayfasında username göstermeden `Haftalık okuma hedefinize ulaştınız` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/reading-summary` adresine gitmelidir (MUST).

#### Scenario: AC-notifications-081 Hedef bildirimi okuma özetine götürür
- **GIVEN** kullanıcının bir `goal` bildirimi vardır
- **WHEN** `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `Haftalık okuma hedefinize ulaştınız` olur
- **AND** adres `/reading-summary` olur
