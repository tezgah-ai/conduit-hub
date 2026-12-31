# notification-preferences Specification

## Purpose

Kullanıcının hangi bildirim türlerini alacağını API ve web uygulaması üzerinden seçmesini ve bu seçimin yeni bildirimlere etkisini tanımlar.

## Requirements

### Requirement: Bildirim tercihinin saklanması
Sistem her hesap için dokuz türün tercihini saklamalı ve User döndüren cevaplarda `notificationPreferences` nesnesinde `follow`, `comment`, `reply`, `mention`, `favorite`, `article`, `announcement`, `recommendation`, `goal` boolean alanlarıyla vermelidir (SHALL). Yeni ve mevcut hesaplarda hepsi `true` olmalıdır (MUST). `PUT /api/user` yalnızca gönderilen türleri değiştirmelidir (MUST).

#### Scenario: AC-notification-preferences-001 Yeni hesapta hepsi açık
- **GIVEN** yeni kayıt olmuş bir kullanıcı vardır
- **WHEN** istemci kullanıcının token'ı ile `GET /api/user` çağırır
- **THEN** `user.notificationPreferences` nesnesinde `follow`, `comment`, `reply`, `mention`, `favorite`, `article`, `announcement`, `recommendation` ve `goal` alanlarının hepsi `true` olur

#### Scenario: AC-notification-preferences-002 Tek türü kapatma
- **GIVEN** bütün türleri açık bir kullanıcı vardır
- **WHEN** istemci `PUT /api/user` isteğini `{"user": {"notificationPreferences": {"favorite": false}}}` gövdesiyle gönderir
- **THEN** HTTP status 200 döner
- **AND** `user.notificationPreferences.favorite` alanı `false` olur
- **AND** sonraki `GET /api/user` cevabında `favorite` `false`, öteki sekiz alan `true` olur

### Requirement: Geçersiz bildirim tercihi
Sistem, `PUT /api/user` isteğinde `notificationPreferences` bir nesne değilse ya da bilinen bir türün değeri boolean değilse 422 ve `{"errors": {"notificationPreferences": ["is invalid"]}}` döndürmeli, hiçbir alanı değiştirmemelidir (SHALL). Nesnedeki bilinmeyen anahtarlar yok sayılmalıdır (MUST).

#### Scenario: AC-notification-preferences-003 Geçersiz değer
- **GIVEN** bütün türleri açık ve `bio` değeri `null` olan bir kullanıcı vardır
- **WHEN** istemci `bio` değeri `yeni` ve `notificationPreferences` değeri sırasıyla `null` ile `{"follow": false, "comment": "false"}` olan iki `PUT /api/user` isteği gönderir
- **THEN** iki istek de HTTP status 422 alır
- **AND** iki gövde de `{"errors": {"notificationPreferences": ["is invalid"]}}` olur
- **AND** `GET /api/user` cevabında `bio` `null` ve dokuz tür `true` kalır

### Requirement: Kapalı türde bildirim oluşmaması
Sistem, alıcının kapattığı türde yeni bildirim oluşturmamalıdır (MUST NOT). Bu, öteki gereksinimlerdeki bildirim oluşturma kurallarının istisnasıdır. Mevcut bildirimler listede, sayılarda ve okunma durumunda korunmalıdır (SHALL). Tür yeniden açılınca, kapalıyken olan olaylar bildirilmemelidir (MUST NOT).

#### Scenario: AC-notification-preferences-004 Takip, cevap ve yeni makale kapalı
- **GIVEN** `ali` `follow`, `reply` ve `article` türlerini kapatmıştır, bir makalesi, başkasının makalesinde bir yorumu vardır ve `veli` kullanıcısını takip etmektedir
- **WHEN** `veli` `ali`yi takip eder, makalesini favoriler ve yorumlar, `ali`nin yorumuna cevap yazar, başka bir yorumda `ali`yi etiketler ve yeni makale yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabındaki `type` değerleri yalnızca birer `favorite`, `comment` ve `mention` olur
- **AND** `unreadCount` alanı `3` olur

#### Scenario: AC-notification-preferences-005 Favori, yorum ve etiket kapalı
- **GIVEN** `ali` `favorite`, `comment` ve `mention` türlerini kapatmıştır, bir makalesi, başkasının makalesinde bir yorumu vardır ve `veli` kullanıcısını takip etmektedir
- **WHEN** `veli` `ali`yi takip eder, makalesini favoriler ve yorumlar, `ali`nin yorumuna cevap yazar, başka bir yorumda `ali`yi etiketler ve yeni makale yayımlar
- **THEN** `ali` kullanıcısının `GET /api/notifications` cevabındaki `type` değerleri yalnızca birer `follow`, `reply` ve `article` olur
- **AND** `unreadCount` alanı `3` olur

#### Scenario: AC-notification-preferences-006 Eski bildirimler durur
- **GIVEN** yazarın okunmamış bir `favorite` bildirimi vardır
- **WHEN** yazar `favorite` türünü kapatır ve `GET /api/notifications` çağırır
- **THEN** `notifications[0].type` alanı `favorite` olur
- **AND** `notificationsCount` ve `unreadCount` alanları `1` olur

#### Scenario: AC-notification-preferences-007 Yeniden açınca yalnızca yeniler gelir
- **GIVEN** yazar `favorite` türünü kapatmışken `ali` makalesini favorilemiştir
- **WHEN** yazar türü yeniden açar, `ayse` makaleyi favoriler ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].actor.username` alanı `ayse` kullanıcısının username'idir

### Requirement: Yorumda açık kalan bildirim türü
Sistem, bir yorum bir kişi için birden çok türe uyuyorsa `comment`, `reply`, `mention` sırasındaki ilk açık türde tek bildirim oluşturmalıdır (SHALL). Uyan türlerin hepsi kapalıysa bildirim oluşmamalıdır (MUST NOT). Tercih cevap yazılırken değişse de `comment` ve `reply` kararları aynı `comment` değerinden verilmelidir (MUST).

#### Scenario: AC-notification-preferences-008 Yorum kapalıyken makale yazarı etiketlenir
- **GIVEN** yazar `comment` türünü kapatmıştır, `mention` türü açıktır
- **WHEN** başka bir kullanıcı yazarın makalesine `@<yazar>` metinli yorum yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `mention` olur

#### Scenario: AC-notification-preferences-009 Cevap kapalıyken yorum sahibi etiketlenir
- **GIVEN** `ali` `reply` türünü kapatmıştır, `mention` türü açıktır ve üçüncü bir yazarın makalesinde yorumu vardır
- **WHEN** `veli` bu yoruma `@<ali> haklısın` metinli cevap yazar ve `ali` `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `mention` olur

#### Scenario: AC-notification-preferences-014 Yorum kapalıyken makale yazarının yorumuna cevap
- **GIVEN** yeni bir yazar `comment` türünü kapatmıştır, `reply` ve `mention` türleri açıktır ve kendi makalesinde yorumu vardır
- **WHEN** `veli` bu yoruma `@<yazar> haklısın` metinli cevap yazar ve yazar `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `reply` olur

### Requirement: Yayın zamanından sonraki tercih değişikliği
Sistem, zamanlanmış makalenin yayın zamanından sonra yapılan tercih değişikliğini o makalenin bildirimine uygulamamalıdır (MUST NOT). Bildirim yayın zamanındaki tercihe göre oluşmalıdır (SHALL).

#### Scenario: AC-notification-preferences-010 Yayımdan sonra kapatma
- **GIVEN** `ali` yeni bir yazarı takip etmektedir ve yazar birkaç saniye sonrasına bir makale zamanlamıştır
- **WHEN** yayın zamanı geçince arada başka istek olmadan `ali` `article` türünü kapatır ve `GET /api/notifications` çağırır
- **THEN** `notificationsCount` alanı `1` olur
- **AND** `notifications[0].type` alanı `article` olur

### Requirement: Ayarlarda bildirim tercihleri
`/settings` sayfasının `Bildirimler` bölümü, dokuz tür için hesaptaki değerle açılan `input[name="notify-<tür>"]` onay kutuları göstermelidir (SHALL). Kutu değişince yalnızca o tür, ayrı bir butona basmadan kaydedilmelidir (MUST). Bu kayıt `Profil` formundaki kaydedilmemiş değerleri kaydetmemeli ve silmemelidir (MUST NOT).

#### Scenario: AC-notification-preferences-011 Kutular ve etiketleri
- **GIVEN** yeni bir kullanıcı giriş yapmıştır
- **WHEN** `/settings` adresini açar
- **THEN** `notify-follow`, `notify-comment`, `notify-reply`, `notify-mention`, `notify-favorite`, `notify-article`, `notify-announcement`, `notify-recommendation`, `notify-goal` adlı dokuz onay kutusu işaretli görünür
- **AND** erişilebilir adları sırayla `Yeni takipçi`, `Makalelerime yorum`, `Yorumlarıma cevap`, `Yorumda benden bahsedilmesi`, `Makalelerimin favorilenmesi`, `Takip ettiklerimden yeni makale`, `Takip ettiklerimden duyuru`, `Takip ettiklerimden yazı önerisi`, `Haftalık okuma hedefine ulaşınca` olur

#### Scenario: AC-notification-preferences-012 Kutu değişince kaydedilir
- **GIVEN** kullanıcı `/settings` sayfasında `textarea[name="bio"]` alanına yazmış ama kaydetmemiştir
- **WHEN** `Makalelerimin favorilenmesi` kutusunun işaretini kaldırır
- **THEN** `GET /api/user` cevabında `notificationPreferences.favorite` `false` olur
- **AND** `textarea[name="bio"]` alanında yazılan metin durur
- **AND** `GET /api/user` cevabında `bio` değişmemiştir
- **AND** sayfa yenilenince kutu işaretsiz görünür

### Requirement: Bildirim tercihi kaydedilemediğinde
Web uygulaması, tercih kaydı başarısız olursa kutuyu kayıtlı değerine döndürmeli ve `Bildirimler` bölümündeki `.error-messages` listesinde hatayı göstermelidir (SHALL).

#### Scenario: AC-notification-preferences-013 Sunucu hatası
- **GIVEN** kullanıcı `/settings` sayfasındadır ve `PUT /api/user` isteği 500 döner
- **WHEN** `Yeni takipçi` kutusunun işaretini kaldırır
- **THEN** kutu yeniden işaretli görünür
- **AND** `Bildirimler` bölümünde `İstek tamamlanamadı` metni görünür
