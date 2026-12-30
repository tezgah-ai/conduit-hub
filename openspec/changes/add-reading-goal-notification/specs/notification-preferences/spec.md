## MODIFIED Requirements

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
