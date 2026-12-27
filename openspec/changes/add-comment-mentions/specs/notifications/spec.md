## ADDED Requirements

### Requirement: Yorumda etiketleme bildirimi
Sistem, yeni bir yorumun metninde `@<username>` ile etiketlenen kayıtlı kullanıcıya `mention` türünde bir bildirim oluşturmalıdır (SHALL). Username harf büyüklüğüne bakılmadan eşleşmelidir (MUST). `@` metnin başında ya da harf ve rakam olmayan bir karakterden sonra gelmelidir (MUST). Ardından gelen noktalama ve kesme işaretli ek eşleşmeyi engellememelidir (MUST NOT).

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

### Requirement: Etiket bildiriminin sınırları
Sistem, bir yorum için aynı kullanıcıya en çok bir bildirim oluşturmalı ve yorumu yazana etiket bildirimi oluşturmamalıdır (MUST). Makalenin yazarı etiketlendiğinde yalnızca `comment` bildirimi oluşmalıdır (MUST). Metinde geçiş sırasıyla en çok 10 farklı kullanıcıya etiket bildirimi oluşmalıdır (SHALL). Yorumu yazan ve makalenin yazarı bu sayıya girmez.

#### Scenario: AC-notifications-040 Aynı yorumda tekrarlanan etiket
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** üçüncü bir kullanıcı `@<ali> @<ali>` metinli yorum yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur

#### Scenario: AC-notifications-041 Kendini etiketleme
- **GIVEN** yazarın yayımlanmış bir makalesi ve `ali` kullanıcısı vardır
- **WHEN** `ali` `not: @<ali>` metinli yorum yazar ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-042 Makale yazarını etiketleme
- **GIVEN** yeni bir yazarın yayımlanmış bir makalesi vardır
- **WHEN** başka bir kullanıcı `@<yazar>` metinli yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `comment` olur

#### Scenario: AC-notifications-043 On kişi sınırı
- **GIVEN** yazarın yayımlanmış bir makalesi ve 11 ayrı kullanıcı vardır
- **WHEN** başka bir kullanıcı 11 kullanıcının hepsini sırayla etiketleyen bir yorum yazar
- **THEN** HTTP status 201 döner
- **AND** ilk 10 kullanıcının her birinin `notificationsCount` değeri `1` olur
- **AND** on birinci kullanıcının `notificationsCount` değeri `0` olur

### Requirement: Etiket bildiriminin yorum değişikliğinde durumu
Sistem, yorum düzenlenirken eklenen etiket için bildirim oluşturmamalıdır (MUST NOT). Yorum silindiğinde o yorumun etiket bildirimleri silinmelidir (SHALL).

#### Scenario: AC-notifications-044 Düzenlemede eklenen etiket
- **GIVEN** bir kullanıcı etiketsiz bir yorum yazmıştır ve `ali` kullanıcısı vardır
- **WHEN** yorum sahibi yorumu `PUT` ile `@<ali>` metnine çevirir
- **THEN** HTTP status 200 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

#### Scenario: AC-notifications-045 Etiketli yorum silinir
- **GIVEN** bir kullanıcı `ali` kullanıcısını etiketleyen bir yorum yazmıştır
- **WHEN** yorum sahibi yorumu siler
- **THEN** HTTP status 204 döner
- **AND** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `0` olur

### Requirement: Bildirimler sayfasında etiket bildirimi
Web uygulaması, `mention` bildirimini `/notifications` sayfasında Türkçe `<username>, <title> makalesindeki bir yorumda sizden bahsetti` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-notifications-046 Etiket bildirimi makaleye götürür
- **GIVEN** `ali` kullanıcısı bir yorumda etiketlenmiştir
- **WHEN** `ali` `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username>, <title> makalesindeki bir yorumda sizden bahsetti` olur
- **AND** adres `/article/<slug>` olur
