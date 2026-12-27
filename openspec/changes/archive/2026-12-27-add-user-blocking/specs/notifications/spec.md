## MODIFIED Requirements

### Requirement: Bildirim oluşturma
Sistem, takipte takip edilene, başkasının makalesine yorumda ve favoride makalenin yazarına bildirim oluşturmalıdır (SHALL). Engellenen kullanıcının eylemi engelleyene bildirim oluşturmaz. Kendi makalesindeki eylem ve kendini takip bildirim oluşturmamalıdır (MUST NOT). Yapılmış takip ya da favorinin tekrarı yeni bildirim oluşturmamalı, mevcut olanı değiştirmemelidir (MUST NOT). Her yorum ayrı bildirim oluşturmalıdır (MUST).

#### Scenario: AC-notifications-001 Takip bildirimi
- **GIVEN** yeni `ali` ve `ayse` kullanıcıları vardır
- **WHEN** `ali` `POST /api/profiles/<ayse>/follow` çağırır ve ardından `ayse` `GET /api/notifications` çağırır
- **THEN** HTTP status 200 döner
- **AND** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `1` olur
- **AND** `notifications[0].id` alanı bir tam sayıdır
- **AND** `notifications[0].type` alanı `follow` olur
- **AND** `notifications[0].actor` alanı `ali` kullanıcısının `username` ve `image` değerlerini taşır
- **AND** `notifications[0].article` alanı `null` olur
- **AND** `notifications[0].createdAt` alanı ISO 8601 biçiminde bir tarih-saattir
- **AND** `notifications[0].read` alanı `false` olur

#### Scenario: AC-notifications-002 Yorum bildirimi
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** başka bir kullanıcı makaleye yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `comment` olur
- **AND** `notifications[0].actor.username` alanı yorum yazanın username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-notifications-003 Favori bildirimi
- **GIVEN** yazarın yayımlanmış bir makalesi vardır
- **WHEN** başka bir kullanıcı makaleyi favoriler ve yazar `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `favorite` olur
- **AND** `notifications[0].actor.username` alanı favorileyenin username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-notifications-004 Kendi makalesindeki eylemler
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** yazar makalesine yorum yazar, makalesini favoriler, kendini takip etme isteği gönderir ve `GET /api/notifications` çağırır
- **THEN** gövde `{"notifications": [], "notificationsCount": 0, "unreadCount": 0}` olur

#### Scenario: AC-notifications-005 Tekrarlanan takip ve favori
- **GIVEN** bir kullanıcı yazarı takip etmiş, makalesini favorilemiş ve yazar bildirimlerini okunmuş yapmıştır
- **WHEN** kullanıcı aynı takip ve favori isteklerini yeniden gönderir ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `2` olur
- **AND** `unreadCount` alanı `0` olur

#### Scenario: AC-notifications-006 İki ayrı yorum
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** aynı kullanıcı makaleye iki yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `2` olur
- **AND** iki bildirimin `type` alanı `comment` olur

#### Scenario: AC-notifications-007 Bildirim yalnızca ilgili kullanıcıya oluşur
- **GIVEN** yazarın makalesine `ali` yorum yazmıştır
- **WHEN** `ayse` aynı makaleye yorum yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

### Requirement: Yorumda etiketleme bildirimi
Sistem, yeni bir yorumun metninde `@<username>` ile etiketlenen kayıtlı kullanıcıya `mention` türünde bir bildirim oluşturmalıdır (SHALL). Yorumu yazanı engelleyen kullanıcıya oluşmaz. Username harf büyüklüğüne bakılmadan eşleşmelidir (MUST). `@` metnin başında ya da harf ve rakam olmayan bir karakterden sonra gelmelidir (MUST). Ardından gelen noktalama ve kesme işaretli ek eşleşmeyi engellememelidir (MUST NOT).

#### Scenario: AC-notifications-037 Etiketlenen kullanıcıya bildirim
- **GIVEN** yazarın yayımlanmış bir makalesi ve makalenin yazarı olmayan `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı `merhaba @<ali>` metinli yorum yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `mention` olur
- **AND** `notifications[0].actor.username` alanı yorum yazanın username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur
- **AND** `unreadCount` alanı `1` olur

#### Scenario: AC-notifications-038 Büyük harf, noktalama ve ek
- **GIVEN** yazarın yayımlanmış bir makalesi ile `ali` ve `ayse` kullanıcıları vardır
- **WHEN** üçüncü bir kullanıcı `Bak (@<ALI>), sonra @<ayse>'ye sor.` metinli yorum yazar; `<ALI>`, `ali` kullanıcısının username'inin büyük harfli hâlidir
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur
- **AND** `ayse` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `1` olur

#### Scenario: AC-notifications-039 Etiket sayılmayan metin
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı `posta@<ali> ve @boyle-biri-yok` metinli yorum yazar
- **THEN** HTTP status 201 döner
- **AND** `comment.body` alanı gönderilen metnin aynısıdır
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur
