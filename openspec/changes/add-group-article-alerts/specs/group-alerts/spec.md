## Purpose

Kullanıcının seçtiği takip gruplarındaki yazarların yeni yayımlanan yazılarından bildirimle haberdar olmasını tanımlar.

## ADDED Requirements

### Requirement: Grup başına bildirim ayarı
Sistem her takip grubunda, başta `false` olan bir `notify` değeri saklamalı ve grubu döndüren cevaplarda vermelidir (SHALL). Grubun sahibi `PUT /api/user/groups/:id/notify` isteğiyle `{"notify": <bool>}` göndererek yalnızca o grubun değerini değiştirebilmelidir (MUST). İstek 200 ile grubun `notify` değerini de taşıyan grup cevabını döndürmeli ve tekrarlanabilir olmalıdır (MUST).

#### Scenario: AC-group-alerts-001 Ayar başta kapalıdır
- **GIVEN** `ali` yeni bir takip grubu oluşturmuştur
- **WHEN** `ali` gruplarını okur
- **THEN** grubun `notify` alanı `false` olur

#### Scenario: AC-group-alerts-002 Grupları ayrı ayrı açıp kapatma
- **GIVEN** `ali` kullanıcısının bildirimi kapalı iki grubu vardır
- **WHEN** birinci grup için `{"notify": true}` isteğini iki kez gönderir ve gruplarını okur, sonra `{"notify": false}` gönderip yeniden okur
- **THEN** üç isteğin HTTP status'ü 200 olur
- **AND** ilk okumada birinci grubun `notify` alanı `true`, ikinci grubunki `false` olur
- **AND** ikinci okumada iki grubun `notify` alanı `false` olur

### Requirement: Geçersiz ya da yetkisiz grup bildirim isteği
Grup bildirim isteği token yoksa ya da geçersizse 401 almalıdır (SHALL). Başkasının grubu olmayan grup gibi 404 almalı ve değişmemelidir (MUST). `notify` boolean değilse, yoksa ya da gövde ayrıştırılamıyorsa istek 422 almalı ve grubu değiştirmemelidir (MUST).

#### Scenario: AC-group-alerts-003 Geçersiz gövde
- **GIVEN** `ali` kullanıcısının bildirimi kapalı bir grubu vardır
- **WHEN** grup bildirim isteğini sırayla `{"notify": "true"}`, `{}` ve JSON olmayan bir gövdeyle gönderir
- **THEN** üç isteğin HTTP status'ü 422 olur
- **AND** ilk iki cevabın gövdesi `{"errors": {"notify": ["is invalid"]}}` olur
- **AND** grubun `notify` alanı `false` kalır

#### Scenario: AC-group-alerts-004 Başkasının grubu ve oturumsuz istek
- **GIVEN** `ali` kullanıcısının bildirimi kapalı bir grubu vardır
- **WHEN** `ayse` bu grup için `{"notify": true}` gönderir, sonra aynı istek token olmadan gönderilir
- **THEN** `ayse` kullanıcısının isteği HTTP status 404 alır
- **AND** `ayse` kullanıcısının aldığı gövde `{"errors": {"group": ["not found"]}}` olur
- **AND** tokensız istek HTTP status 401 alır
- **AND** `ali` kullanıcısının grubunda `notify` alanı `false` kalır

### Requirement: Gruptaki yazarın yeni yazısının bildirimi
Sistem, bir yazı ilk kez yayımlandığında, yazarı takip eden ve onu `notify` açık bir grubunda tutan kullanıcıya `group` türünde, `actor` alanı yazarı, `article` alanı yazıyı gösteren bildirim oluşturmalıdır (SHALL). Bu, `article` bildirim türü kapalı olsa da geçerlidir (MUST). `notify` kapalı gruplar ve takip edilmeyen yazarlar bildirim üretmemelidir (MUST NOT).

#### Scenario: AC-group-alerts-005 Açık gruptaki yazar yayımlar
- **GIVEN** `ali` `article` bildirim türünü kapatmış, takip ettiği `veli` yazarını bir grubuna koymuş ve grubun bildirimini açmıştır
- **WHEN** `veli` bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` ve `unreadCount` alanları `1` olur
- **AND** `notifications[0].type` alanı `group` olur
- **AND** `notifications[0].actor.username` alanı `veli` kullanıcısının username'idir
- **AND** `notifications[0].article` alanı `{"slug": <slug>, "title": <title>}` olur

#### Scenario: AC-group-alerts-006 Ayarı kapalı grup
- **GIVEN** `ali` `article` türünü kapatmış ve takip ettiği `veli` yazarını bildirimi hiç açılmamış bir grubuna koymuştur
- **WHEN** `veli` bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-group-alerts-012 Takibi bırakılan yazar
- **GIVEN** `ali` `article` türünü kapatmış, `veli` yazarını bildirimi açık bir grubuna koymuş, sonra takibi bırakmıştır
- **WHEN** `veli` bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-group-alerts-018 Sessize alınan yazar açık grupta
- **GIVEN** `ali` `article` türünü kapatmış, `veli` yazarını bildirimi açık bir grubuna koymuş ve `veli` kullanıcısını sessize almıştır
- **WHEN** `veli` bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `group` olur

### Requirement: Grup bildiriminde yazı başına tek bildirim
Sistem, bir yazı için bir kullanıcıya en çok bir `group` bildirimi oluşturmalıdır (SHALL). Kullanıcıya o yazının `article` ya da `search` bildirimi oluşuyorsa `group` bildirimi oluşmamalı, yazının güncellenmesi yeni `group` bildirimi oluşturmamalıdır (MUST NOT).

#### Scenario: AC-group-alerts-007 Yazar iki açık grupta
- **GIVEN** `ali` `article` türünü kapatmış ve takip ettiği `veli` yazarını bildirimi açık iki grubuna koymuştur
- **WHEN** `veli` bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur

#### Scenario: AC-group-alerts-008 Takip bildirimi zaten geliyor
- **GIVEN** bütün bildirim türleri açık `ali`, takip ettiği `veli` yazarını bildirimi açık bir grubuna koymuştur
- **WHEN** `veli` bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `article` olur

#### Scenario: AC-group-alerts-010 Kayıtlı arama bildirimi de uyuyor
- **GIVEN** `ali` `article` türünü kapatmış, `veli` yazarını bildirimi açık bir gruba koymuş ve `u` arayan kayıtlı aramasının bildirimini açmıştır
- **WHEN** `veli` `u` geçen bir yazı yayımlar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `search` olur

#### Scenario: AC-group-alerts-013 Taslak yayımlanınca bir kez bildirilir
- **GIVEN** `ali` `article` türünü kapatmış, `veli` yazarını bildirimi açık bir gruba koymuştur ve `veli` kullanıcısının bir taslağı vardır
- **WHEN** `veli` taslağı yayımlar, `ali` bildirimlerini okunmuş yapar, `veli` yazının başlığını değiştirir ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `unreadCount` alanı `0` olur

### Requirement: Grup bildirim ayarının zamanı ve kalıcılığı
Grup bildirimi, yayın anındaki grup ayarı ve üyeliğe göre oluşmalıdır (SHALL). Yayın anından sonraki değişiklik bunu etkilememeli, geçmiş yazılar bildirilmemelidir (MUST NOT). Ayarı kapatmak, yazarı gruptan çıkarmak ya da grubu silmek yeni bildirimi durdurmalı, oluşmuş bildirimleri korumalıdır (SHALL).

#### Scenario: AC-group-alerts-011 Kapatma, çıkarma ve silme
- **GIVEN** `ali` `article` türünü kapatmıştır; `veli`, `can` ve `ece` yazarları bildirimi açık üç ayrı grubundadır ve her birinin bir yazısı için `group` bildirimi almıştır
- **WHEN** `ali` `veli` yazarının grubunda ayarı kapatır, `can` yazarını grubundan çıkarır, `ece` yazarının grubunu siler ve üç yazar birer yazı daha yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabında `notificationsCount` alanı `3` olur

#### Scenario: AC-group-alerts-009 Ayar açılmadan önceki yazı
- **GIVEN** `ali` `article` türünü kapatmış, `veli` yazarını bildirimi kapalı bir gruba koymuştur ve `veli` bir yazı yayımlamıştır
- **WHEN** `ali` grubun bildirimini açar ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `0` olur

#### Scenario: AC-group-alerts-014 Yayın zamanından sonra kapatma
- **GIVEN** `ali` `article` türünü kapatmış, `veli` yazarını bildirimi açık bir gruba koymuştur ve `veli` birkaç saniye sonrasına bir yazı zamanlamıştır
- **WHEN** yayın zamanı geçince arada başka istek olmadan `ali` grubun bildirimini kapatır ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `group` olur

### Requirement: Web'de grup bildirimi kutusu
Web uygulaması, `/groups/:id` grup sayfasında `Yeni yazı bildirimi: <grup adı>` erişilebilir adlı, kayıtlı değeri gösteren bir onay kutusu sunmalıdır (SHALL). Değişiklik ayrı düğmeye basmadan kaydedilmeli, kayıt başarısızsa kutu eski değerine dönüp `İstek tamamlanamadı` görünmelidir (MUST).

#### Scenario: AC-group-alerts-015 Kutuyu açma
- **GIVEN** oturumlu kullanıcı bildirimi kapalı grubunun `/groups/:id` sayfasındadır
- **WHEN** işaretsiz görünen `Yeni yazı bildirimi: <grup adı>` kutusunu işaretler ve sayfayı yeniler
- **THEN** kutu işaretli görünür

#### Scenario: AC-group-alerts-016 Kayıt başarısız
- **GIVEN** grup bildirim isteği 500 döner ve kullanıcı bildirimi kapalı grubunun `/groups/:id` sayfasındadır
- **WHEN** `Yeni yazı bildirimi: <grup adı>` kutusunu işaretler
- **THEN** kutu işaretsiz görünür
- **AND** `İstek tamamlanamadı` metni görünür

### Requirement: Bildirimler sayfasında grup bildirimi
Web uygulaması, `group` bildirimini `/notifications` sayfasında `<username>, <title> makalesini yayımladı` metinli bir `.notification-item` öğesi olarak göstermelidir (SHALL). Öğedeki link `/article/<slug>` adresine gitmelidir (MUST).

#### Scenario: AC-group-alerts-017 Bildirim yazıya götürür
- **GIVEN** kullanıcının bir `group` bildirimi vardır
- **WHEN** `/notifications` adresini açıp `.notification-item` içindeki linke tıklar
- **THEN** tıklanan linkin metni `<username>, <title> makalesini yayımladı` olur
- **AND** adres `/article/<slug>` olur
